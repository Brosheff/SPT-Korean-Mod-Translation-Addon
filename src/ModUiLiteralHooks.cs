using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    // Localizes hard-coded IMGUI literals in explicitly scoped client mods.
    // The original mod assemblies are never rewritten. If a future mod update
    // removes/renames a target, that target is skipped and the original UI remains usable.
    internal static class ModUiLiteralHooks
    {
        private const string ProfileId = "7Bpencil.WeaponCamoAndStickers.UI";
        private const string UiChannel = "ui_literals";
        private const string ExternalChannel = "external_ui_literals";
        private const string PlacementChannel = "equipment_placements";

        private static readonly HashSet<string> TargetAssemblies = new HashSet<string>(StringComparer.Ordinal)
        {
            "7Bpencil.WeaponCamoAndStickers",
            "7Bpencil.EquipmentStickers",
            "7Bpencil.MaterialEditor",
        };

        private static readonly OpCode[] OneByteOpCodes = new OpCode[0x100];
        private static readonly OpCode[] TwoByteOpCodes = new OpCode[0x100];
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> PatchedAssemblies = new HashSet<Assembly>();
        private static Harmony harmony;
        private static EditableProfiles profiles;
        private static bool enabled;

        static ModUiLiteralHooks()
        {
            foreach (var field in typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static))
            {
                if (field.FieldType != typeof(OpCode)) continue;
                var op = (OpCode)field.GetValue(null);
                var value = unchecked((ushort)op.Value);
                if (value < 0x100) OneByteOpCodes[value] = op;
                else if ((value & 0xff00) == 0xfe00) TwoByteOpCodes[value & 0xff] = op;
            }
        }

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> loadedAssemblies, EditableProfiles data)
        {
            if (patcher == null) throw new ArgumentNullException(nameof(patcher));
            if (data == null) throw new ArgumentNullException(nameof(data));
            if (!data.HasRules(ProfileId, UiChannel) && !data.HasRules(ProfileId, ExternalChannel) && !data.HasRules(ProfileId, PlacementChannel)) return 0;

            lock (Gate)
            {
                if (enabled) return 0;
                harmony = patcher;
                profiles = data;
                enabled = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }

            var count = 0;
            foreach (var assembly in loadedAssemblies ?? Enumerable.Empty<Assembly>())
                count += TryPatchAssembly(assembly);
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                harmony = null;
                profiles = null;
                PatchedAssemblies.Clear();
            }
        }

        internal static void RefreshLanguage()
        {
            Assembly[] assemblies;
            lock (Gate)
            {
                if (!enabled || profiles == null) return;
                assemblies = PatchedAssemblies.ToArray();
            }

            var changed = 0;
            foreach (var assembly in assemblies)
                changed += RefreshExistingUiState(assembly);
            if (changed > 0)
                {}
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try
            {
                var count = TryPatchAssembly(args.LoadedAssembly);
                if (count > 0)
                    {}
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("ModUiLiteralHooks:108", () => "Weapon Camo & Stickers late-load UI hook skipped: " + ex.Message);
            }
        }

        private static int TryPatchAssembly(Assembly assembly)
        {
            if (assembly == null || !TargetAssemblies.Contains(assembly.GetName().Name)) return 0;

            lock (Gate)
            {
                if (!enabled || harmony == null || profiles == null || !PatchedAssemblies.Add(assembly)) return 0;
            }

            var count = 0;
            var failed = 0;
            var types = SafeTypes(assembly);

            // Common/short labels are patched only in known or self-identified UI types.
            // This prevents strings such as "Back" or "Texture" from changing internal data/logging.
            foreach (var type in types)
            {
                if (!IsUiType(type)) continue;
                PatchType(type, UiChannel, UiTranspilerMethod, ref count, ref failed);
            }

            // Long/unique external UI strings are safe to discover assembly-wide. This makes the
            // context-menu/error translations survive method or class renames in future releases.
            foreach (var type in types)
                PatchType(type, ExternalChannel, ExternalTranspilerMethod, ref count, ref failed);

            // Context menu keys are also used as dictionary identifiers. Never translate
            // the "APPLY PAINT" / "CHANGE MATERIAL" ldstr values at their source.
            // Only the second (display-caption) key argument in this specific button builder
            // can be localized without mutating the interaction ID or callback.
            if (assembly.GetName().Name == "7Bpencil.WeaponCamoAndStickers" &&
                profiles.HasRules(ProfileId, UiChannel))
            {
                var contextType = assembly.GetType(
                    "SevenBoldPencil.WeaponCamoAndStickers.Patch_InteractionButtonsContainer_CreateDynamicContextButton", false);
                var contextMethod = contextType?.GetMethod("AddButton",
                    BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
                if (contextMethod != null)
                    PatchMethod(contextMethod, UiChannel, ContextCaptionTranspilerMethod, ref count, ref failed,
                        requireLiteral: false);
            }

            // The immutable StartDecalTransform names are read by the equipment editor
            // when it draws placement buttons. Translate the *caption* at this exact
            // consumer, never the underlying transform (also passed to SwitchStartTransform).
            // Likewise, the SelectBone StringCache holds a display string across redraws;
            // translate its result on display so changing language works without modifying
            // a cached bone-path key or a saved decal.
            if (assembly.GetName().Name == "7Bpencil.EquipmentStickers")
            {
                var editorType = assembly.GetType("SevenBoldPencil.EquipmentStickers.CamoEditor", false);
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
                if (editorType != null)
                {
                    PatchMethod(editorType.GetMethod("DrawStartTransformsList", flags), PlacementChannel,
                        PlacementCaptionTranspilerMethod, ref count, ref failed, requireLiteral: false);
                    PatchMethod(editorType.GetMethod("DrawDecalEditUI_Transform", flags), UiChannel,
                        BoneCaptionTranspilerMethod, ref count, ref failed, requireLiteral: false);
                }
            }

            // BepInEx normally runs plugin Awake methods before Start. Some UI labels therefore
            // already live in arrays/dictionaries by the time this addon installs its transpilers.
            // Translate that already-created state too; future instances remain covered by IL hooks.
            var stateCount = RefreshExistingUiState(assembly);

            var version = assembly.GetName().Version?.ToString() ?? "unknown";
            return count;
        }


        private static int RefreshExistingUiState(Assembly assembly)
        {
            try
            {
                switch (assembly.GetName().Name)
                {
                    case "7Bpencil.WeaponCamoAndStickers":
                        return RefreshMainEditorResources(assembly);
                    case "7Bpencil.MaterialEditor":
                        return RefreshMaterialEditorResources(assembly);
                    case "7Bpencil.EquipmentStickers":
                        return RefreshEquipmentState(assembly);
                    default:
                        return 0;
                }
            }
            catch (Exception ex)
            {
                // Existing-state repair is only a compatibility fallback. Never make it fatal.
                SPT.EditableTranslations.MinimalLog.WarnOnce("ModUiLiteralHooks:178", () => "Weapon Camo & Stickers existing UI state skipped: " + ex.Message);
                return 0;
            }
        }

        private static int RefreshMainEditorResources(Assembly assembly)
        {
            // 1.22.0-preview.6: the five displayed toolbar arrays belong to CamoEditor,
            // not Plugin.CamoEditorResources. The paired *Typed arrays hold selection IDs;
            // never translate or reorder those arrays or change the selected indices.
            const string editorType = "SevenBoldPencil.WeaponCamoAndStickers.CamoEditor";
            var count = 0;
            count += RefreshStaticStringArray(assembly, editorType, "DecalSettingsToolbar_Paint_Weapons");
            count += RefreshStaticStringArray(assembly, editorType, "DecalSettingsToolbar_Eraser_Weapons");
            count += RefreshStaticStringArray(assembly, editorType, "DecalSettingsToolbar_Paint");
            count += RefreshStaticStringArray(assembly, editorType, "DecalSettingsToolbar_Eraser");
            count += RefreshStaticStringArray(assembly, editorType, "DecalTypesToolbar");

            // Refresh GUIContent created earlier in a live main editor as well.
            count += RefreshActiveEditorTooltips(assembly, "SevenBoldPencil.WeaponCamoAndStickers.Plugin");
            return count;
        }

        private static int RefreshMaterialEditorResources(Assembly assembly)
        {
            // MaterialEditor owns its own CamoEditor instance, while its GUIContent
            // comes from WeaponCamoAndStickers.CamoEditorStyle. Both need refreshing
            // on language changes, including while the material editor is open.
            var count = RefreshStaticStringArray(assembly, "SevenBoldPencil.MaterialEditor.CamoEditor", "SettingsScreens");
            count += RefreshActiveEditorTooltips(assembly, "SevenBoldPencil.MaterialEditor.Plugin");
            return count;
        }

        private static int RefreshActiveEditorTooltips(Assembly assembly, string pluginTypeName)
        {
            var pluginType = assembly.GetType(pluginTypeName, false);
            if (pluginType == null) return 0;

            const BindingFlags staticFlags = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
            const BindingFlags instanceFlags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            var instance = pluginType.GetField("Instance", staticFlags)?.GetValue(null);
            if (instance == null) return 0;

            // SevenBoldPencil.Common.Option<T> exposes readonly HasValue/Value fields.
            var editorOption = pluginType.GetField("CamoEditor", instanceFlags)?.GetValue(instance);
            var optionType = editorOption?.GetType();
            var hasEditor = optionType?.GetField("HasValue", instanceFlags)?.GetValue(editorOption);
            if (!(hasEditor is bool isPresent) || !isPresent) return 0;

            var editor = optionType.GetField("Value", instanceFlags)?.GetValue(editorOption);
            var style = editor?.GetType().GetField("CamoEditorStyle", instanceFlags)?.GetValue(editor);
            return RefreshEditorTooltips(style);
        }

        private static int RefreshEditorTooltips(object style)
        {
            if (style == null || style.GetType().FullName != "SevenBoldPencil.WeaponCamoAndStickers.CamoEditorStyle")
                return 0;

            const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            var count = 0;
            foreach (var field in style.GetType().GetFields(flags))
            {
                if (field.FieldType.FullName != "UnityEngine.GUIContent") continue;

                var content = field.GetValue(style);
                if (content == null) continue;
                var tooltipProperty = field.FieldType.GetProperty("tooltip", flags);
                if (tooltipProperty == null || !tooltipProperty.CanRead || !tooltipProperty.CanWrite) continue;
                var current = tooltipProperty.GetValue(content, null) as string;
                if (current == null) continue;

                var source = profiles?.RestoreExact(ProfileId, UiChannel, current) ?? current;
                var desired = LocaleMode.IsKoreanMode()
                    ? (profiles?.Translate(ProfileId, UiChannel, source) ?? source)
                    : source;
                if (string.Equals(current, desired, StringComparison.Ordinal)) continue;
                tooltipProperty.SetValue(content, desired, null);
                count++;
            }
            return count;
        }

        private static int RefreshStaticStringArray(Assembly assembly, string typeName, string fieldName)
        {
            var type = assembly.GetType(typeName, false);
            if (type == null) return 0;
            const BindingFlags flags = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
            return RefreshStringArrayField(null, type, fieldName, flags);
        }

        private static int RefreshStringArrayField(object instance, Type type, string fieldName, BindingFlags flags)
        {
            string[] values;
            try { values = type.GetField(fieldName, flags)?.GetValue(instance) as string[]; }
            catch { return 0; }
            if (values == null) return 0;

            var count = 0;
            for (var i = 0; i < values.Length; i++)
            {
                var current = values[i];
                if (current == null) continue;
                var source = profiles?.RestoreExact(ProfileId, UiChannel, current) ?? current;
                var desired = LocaleMode.IsKoreanMode()
                    ? (profiles?.Translate(ProfileId, UiChannel, source) ?? source)
                    : source;
                if (string.Equals(current, desired, StringComparison.Ordinal)) continue;
                values[i] = desired;
                count++;
            }
            return count;
        }

        private static int RefreshEquipmentState(Assembly assembly)
        {
            // EquipmentStickers has no StartDecalTransforms field in 1.22.0-preview.6.
            // Its arrays belong to DecalTransformsPerBodyPart / DecalTransformsPerItemType
            // and contain immutable geometry + the original names consumed by selection.
            // Do not change those objects, their bones, or the BonesReadableNames cache.
            // GUI button captions are translated at their read sites above; only the
            // current editor's display-only tooltips need a language-change refresh.
            return RefreshActiveEditorTooltips(assembly, "SevenBoldPencil.EquipmentStickers.Plugin");
        }

        private static Type[] SafeTypes(Assembly assembly)
        {
            try { return assembly.GetTypes(); }
            catch (ReflectionTypeLoadException ex) { return ex.Types.Where(t => t != null).ToArray(); }
        }

        private static bool IsUiType(Type type)
        {
            for (var current = type; current != null; current = current.DeclaringType)
            {
                var name = current.Name;
                if (name.IndexOf("CamoEditor", StringComparison.OrdinalIgnoreCase) >= 0) return true;
                if (name == "PresetsWindow" || name == "TexturesWindow" || name.EndsWith("StringCache", StringComparison.Ordinal)) return true;
            }

            // If upstream renames an editor class but it still draws IMGUI directly, keep working.
            return DeclaresUnityImmediateModeGuiCall(type);
        }

        private static readonly HarmonyMethod UiTranspilerMethod = MakeTranspiler(nameof(TranslateUiLiterals));
        private static readonly HarmonyMethod ExternalTranspilerMethod = MakeTranspiler(nameof(TranslateExternalLiterals));
        private static readonly HarmonyMethod PlacementCaptionTranspilerMethod = MakeTranspiler(nameof(TranslatePlacementCaptions));
        private static readonly HarmonyMethod BoneCaptionTranspilerMethod = MakeTranspiler(nameof(TranslateBoneCaptions));
        private static readonly HarmonyMethod ContextCaptionTranspilerMethod = MakeTranspiler(nameof(TranslateContextCaption));
        private static readonly MethodInfo UiRuntimeTranslator = typeof(ModUiLiteralHooks).GetMethod(nameof(TranslateUiRuntime), BindingFlags.Static | BindingFlags.NonPublic);
        private static readonly MethodInfo ExternalRuntimeTranslator = typeof(ModUiLiteralHooks).GetMethod(nameof(TranslateExternalRuntime), BindingFlags.Static | BindingFlags.NonPublic);
        private static readonly MethodInfo PlacementRuntimeTranslator = typeof(ModUiLiteralHooks).GetMethod(nameof(TranslatePlacementRuntime), BindingFlags.Static | BindingFlags.NonPublic);
        private static readonly MethodInfo BoneCaptionRuntimeTranslator = typeof(ModUiLiteralHooks).GetMethod(nameof(TranslateBoneCaptionRuntime), BindingFlags.Static | BindingFlags.NonPublic);

        private static HarmonyMethod MakeTranspiler(string name)
        {
            return new HarmonyMethod(typeof(ModUiLiteralHooks).GetMethod(name, BindingFlags.Static | BindingFlags.NonPublic))
            {
                priority = Priority.Last,
            };
        }

        private static void PatchConstructors(Type type, string channel, HarmonyMethod transpiler, ref int count, ref int failed)
        {
            const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
            ConstructorInfo[] constructors;
            try { constructors = type.GetConstructors(flags); }
            catch { failed++; return; }
            foreach (var constructor in constructors)
                PatchMethod(constructor, channel, transpiler, ref count, ref failed);
        }

        private static void PatchType(Type type, string channel, HarmonyMethod transpiler, ref int count, ref int failed)
        {
            const BindingFlags flags = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
            MethodBase[] members;
            try
            {
                members = type.GetMethods(flags).Cast<MethodBase>().Concat(type.GetConstructors(flags)).Distinct().ToArray();
            }
            catch
            {
                failed++;
                return;
            }

            foreach (var method in members)
                PatchMethod(method, channel, transpiler, ref count, ref failed);
        }

        private static void PatchMethod(MethodBase method, string channel, HarmonyMethod transpiler, ref int count, ref int failed,
            bool requireLiteral = true)
        {
            try
            {
                if (method == null || method.IsAbstract || method.ContainsGenericParameters || method.GetMethodBody() == null) return;
                if (requireLiteral && !ContainsTranslatableLiteral(method, channel)) return;
                harmony.Patch(method, transpiler: transpiler);
                count++;
            }
            catch
            {
                // Compatibility is fail-open: one changed/unpatchable method must not disable the mod or flood the log.
                failed++;
            }
        }

        private static bool DeclaresUnityImmediateModeGuiCall(Type type)
        {
            const BindingFlags flags = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
            IEnumerable<MethodBase> members;
            try { members = type.GetMethods(flags).Cast<MethodBase>().Concat(type.GetConstructors(flags)); }
            catch { return false; }

            foreach (var method in members)
            {
                try
                {
                    if (ReferencesUnityImmediateModeGui(method)) return true;
                }
                catch { }
            }
            return false;
        }

        private static bool ReferencesUnityImmediateModeGui(MethodBase method)
        {
            return VisitIl(method, (op, token) =>
            {
                if (op.OperandType != OperandType.InlineMethod) return false;
                MethodBase called;
                try { called = method.Module.ResolveMethod(token, GetTypeArguments(method.DeclaringType), GetMethodArguments(method)); }
                catch { return false; }
                var owner = called?.DeclaringType?.FullName;
                return owner == "UnityEngine.GUI" || owner == "UnityEngine.GUILayout";
            });
        }

        private static bool ContainsTranslatableLiteral(MethodBase method, string channel)
        {
            return VisitIl(method, (op, token) =>
            {
                if (op.OperandType != OperandType.InlineString) return false;
                string source;
                try { source = method.Module.ResolveString(token); }
                catch { return false; }
                return profiles?.CanTranslate(ProfileId, channel, source) == true;
            });
        }

        private static bool VisitIl(MethodBase method, Func<OpCode, int, bool> tokenVisitor)
        {
            MethodBody body;
            try { body = method?.GetMethodBody(); }
            catch { return false; }
            var il = body?.GetILAsByteArray();
            if (il == null) return false;

            var offset = 0;
            while (offset < il.Length)
            {
                var first = il[offset++];
                OpCode op;
                if (first == 0xfe)
                {
                    if (offset >= il.Length) return false;
                    op = TwoByteOpCodes[il[offset++]];
                }
                else
                {
                    op = OneByteOpCodes[first];
                }

                var operandStart = offset;
                var operandSize = GetOperandSize(op.OperandType, il, operandStart);
                if (operandSize < 0 || operandStart + operandSize > il.Length) return false;

                switch (op.OperandType)
                {
                    case OperandType.InlineString:
                    case OperandType.InlineMethod:
                        if (operandSize == 4)
                        {
                            var token = BitConverter.ToInt32(il, operandStart);
                            if (tokenVisitor(op, token)) return true;
                        }
                        break;
                }
                offset += operandSize;
            }
            return false;
        }

        private static int GetOperandSize(OperandType type, byte[] il, int offset)
        {
            switch (type)
            {
                case OperandType.InlineNone: return 0;
                case OperandType.ShortInlineBrTarget:
                case OperandType.ShortInlineI:
                case OperandType.ShortInlineVar: return 1;
                case OperandType.InlineVar: return 2;
                case OperandType.InlineBrTarget:
                case OperandType.InlineField:
                case OperandType.InlineI:
                case OperandType.InlineMethod:
                case OperandType.InlineSig:
                case OperandType.InlineString:
                case OperandType.InlineTok:
                case OperandType.InlineType:
                case OperandType.ShortInlineR: return 4;
                case OperandType.InlineI8:
                case OperandType.InlineR: return 8;
                case OperandType.InlineSwitch:
                    if (offset + 4 > il.Length) return -1;
                    var count = BitConverter.ToInt32(il, offset);
                    if (count < 0 || count > (il.Length - offset - 4) / 4) return -1;
                    return 4 + count * 4;
                default: return -1;
            }
        }

        private static Type[] GetTypeArguments(Type type)
        {
            return type != null && type.IsGenericType ? type.GetGenericArguments() : null;
        }

        private static Type[] GetMethodArguments(MethodBase method)
        {
            return method != null && method.IsGenericMethod ? method.GetGenericArguments() : null;
        }

        // Source 1.20.0: Patch_InteractionButtonsContainer_CreateDynamicContextButton.AddButton
        // passes interaction.Key twice to CreateContextButton. The first is the original
        // identifier; the second is the visible caption. The method must still have
        // exactly those two property/field reads or we leave it unchanged (fail open).
        private static IEnumerable<CodeInstruction> TranslateContextCaption(IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            var reads = new List<int>();
            for (var i = 0; i < codes.Count; i++)
            {
                var instruction = codes[i];
                var isGetter = (instruction.opcode == OpCodes.Call || instruction.opcode == OpCodes.Callvirt)
                    && instruction.operand is MethodInfo method
                    && method.Name == "get_Key"
                    && method.ReturnType == typeof(string);
                var isField = instruction.opcode == OpCodes.Ldfld
                    && instruction.operand is FieldInfo field
                    && field.Name == "Key"
                    && field.FieldType == typeof(string);
                if (isGetter || isField) reads.Add(i);
            }

            if (reads.Count != 2)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("camo-context-caption-shape", () =>
                    "Weapon Camo & Stickers context button signature changed; caption translation skipped.");
                return codes;
            }

            codes.Insert(reads[1] + 1, new CodeInstruction(OpCodes.Call, UiRuntimeTranslator));
            return codes;
        }

        private static IEnumerable<CodeInstruction> TranslateUiLiterals(IEnumerable<CodeInstruction> instructions)
        {
            return TranslateLiterals(instructions, UiChannel, UiRuntimeTranslator);
        }

        private static IEnumerable<CodeInstruction> TranslateExternalLiterals(IEnumerable<CodeInstruction> instructions)
        {
            return TranslateLiterals(instructions, ExternalChannel, ExternalRuntimeTranslator);
        }

        // Translate exactly the display read of StartDecalTransform.Name. A missing or
        // changed getter is fail-open; do not guess at the shape of a future version.
        private static IEnumerable<CodeInstruction> TranslatePlacementCaptions(IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            var matches = new List<int>();
            for (var i = 0; i < codes.Count; i++)
            {
                var c = codes[i];
                if ((c.opcode == OpCodes.Call || c.opcode == OpCodes.Callvirt)
                    && c.operand is MethodInfo method
                    && method.Name == "get_Name" && method.ReturnType == typeof(string)
                    && method.DeclaringType?.FullName == "SevenBoldPencil.EquipmentStickers.StartDecalTransform")
                    matches.Add(i);
            }
            if (matches.Count != 1) return codes;
            codes.Insert(matches[0] + 1, new CodeInstruction(OpCodes.Call, PlacementRuntimeTranslator));
            return codes;
        }

        // The source StringCache<string>.Get returns a cached combined caption. The
        // numeric StringCache<float> results must remain unchanged. This is scoped to
        // CamoEditor.DrawDecalEditUI_Transform by registration above.
        private static IEnumerable<CodeInstruction> TranslateBoneCaptions(IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            var matches = new List<int>();
            for (var i = 0; i < codes.Count; i++)
            {
                var c = codes[i];
                if ((c.opcode != OpCodes.Call && c.opcode != OpCodes.Callvirt)
                    || !(c.operand is MethodInfo method)
                    || method.Name != "Get" || method.ReturnType != typeof(string)) continue;
                var owner = method.DeclaringType;
                if (owner == null || !owner.IsGenericType ||
                    owner.GetGenericTypeDefinition().FullName != "SevenBoldPencil.Common.StringCache`1") continue;
                if (owner.GetGenericArguments()[0] == typeof(string)) matches.Add(i);
            }
            if (matches.Count != 1) return codes;
            codes.Insert(matches[0] + 1, new CodeInstruction(OpCodes.Call, BoneCaptionRuntimeTranslator));
            return codes;
        }

        private static string TranslateBoneCaptionRuntime(string current)
        {
            if (string.IsNullOrEmpty(current) || profiles == null) return current;
            const string sourcePrefix = "Select Bone | ";
            var localizedPrefix = profiles.Translate(ProfileId, UiChannel, sourcePrefix);
            string suffix;
            if (current.StartsWith(sourcePrefix, StringComparison.Ordinal))
                suffix = current.Substring(sourcePrefix.Length);
            else if (!string.IsNullOrEmpty(localizedPrefix) &&
                     current.StartsWith(localizedPrefix, StringComparison.Ordinal))
                suffix = current.Substring(localizedPrefix.Length);
            else return current;

            // Source strings and both cached-language variants are accepted, but
            // paths/selection values never enter this display-only method.
            var sourceBone = profiles.RestoreExact(ProfileId, UiChannel, suffix);
            if (!LocaleMode.IsKoreanMode()) return sourcePrefix + sourceBone;
            return localizedPrefix + profiles.Translate(ProfileId, UiChannel, sourceBone);
        }

        private static string TranslateUiRuntime(string source)
        {
            return TranslateRuntime(source, UiChannel);
        }

        private static string TranslateExternalRuntime(string source)
        {
            return TranslateRuntime(source, ExternalChannel);
        }

        private static string TranslatePlacementRuntime(string source)
        {
            if (source == null || profiles == null) return source;
            var original = profiles.RestoreExact(ProfileId, PlacementChannel, source);
            return LocaleMode.IsKoreanMode()
                ? profiles.Translate(ProfileId, PlacementChannel, original)
                : original;
        }

        private static string TranslateRuntime(string source, string channel)
        {
            if (!LocaleMode.IsKoreanMode() || profiles == null) return source;
            return profiles.Translate(ProfileId, channel, source);
        }

        private static IEnumerable<CodeInstruction> TranslateLiterals(
            IEnumerable<CodeInstruction> instructions, string channel, MethodInfo runtimeTranslator)
        {
            foreach (var instruction in instructions)
            {
                var shouldTranslate = false;
                if (instruction.opcode == OpCodes.Ldstr && instruction.operand is string source && profiles != null)
                {
                    shouldTranslate = profiles.CanTranslate(ProfileId, channel, source);
                }

                yield return instruction;
                if (shouldTranslate)
                {
                    // Keep the original literal in IL and decide at execution time. This is what
                    // allows EFT's interface language to switch between English/other languages
                    // and kr/kr-en without repatching the third-party mod.
                    yield return new CodeInstruction(OpCodes.Call, runtimeTranslator);
                }
            }
        }
    }
}
