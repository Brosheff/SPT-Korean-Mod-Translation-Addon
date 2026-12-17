using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // That's Lit 1.416.2 and its optional Fika Sync extension.  The mod stores
    // raw readings and cached English GUI lines; never mutate those fields,
    // per-player labels, counters, network values, version checks or log strings.
    // Only the GUILayout.Label string argument in verified rendering methods changes.
    internal static class ThatsLitUiHooks
    {
        private const string CoreAssembly = "ThatsLit.Core";
        private const string SyncAssembly = "ThatsLit.Sync";
        private const string CoreProfile = "bastudio.thatslit";
        private const string SyncProfile = "bastudio.thatslit.sync";
        private const string UiChannel = "small_ui";
        private const string ErrorChannel = "error_screens";
        private const BindingFlags AnyMethod = BindingFlags.Public | BindingFlags.NonPublic |
                                               BindingFlags.Instance | BindingFlags.Static;
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> PatchedAssemblies = new HashSet<Assembly>();
        private static readonly MethodInfo StyledLabel = typeof(GUILayout).GetMethod("Label", AnyMethod, null,
            new[] { typeof(string), typeof(GUIStyle), typeof(GUILayoutOption[]) }, null);
        private static readonly MethodInfo SimpleLabel = typeof(GUILayout).GetMethod("Label", AnyMethod, null,
            new[] { typeof(string), typeof(GUILayoutOption[]) }, null);
        private static readonly MethodInfo CoreStyled = typeof(ThatsLitUiHooks).GetMethod(nameof(DrawCoreStyled), AnyMethod);
        private static readonly MethodInfo CoreSimple = typeof(ThatsLitUiHooks).GetMethod(nameof(DrawCoreSimple), AnyMethod);
        private static readonly MethodInfo ErrorStyled = typeof(ThatsLitUiHooks).GetMethod(nameof(DrawErrorStyled), AnyMethod);
        private static readonly MethodInfo SyncStyled = typeof(ThatsLitUiHooks).GetMethod(nameof(DrawSyncStyled), AnyMethod);
        private static readonly MethodInfo SyncSimple = typeof(ThatsLitUiHooks).GetMethod(nameof(DrawSyncSimple), AnyMethod);
        private static Harmony patcher;
        private static EditableProfiles profiles;
        private static bool enabled;
        private static object koreanFont;
        private static bool fontSearched;
        private static readonly Dictionary<GUIStyle, GUIStyle> KoreanStyles = new Dictionary<GUIStyle, GUIStyle>();

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null ||
                (!data.HasRules(CoreProfile, UiChannel) && !data.HasRules(SyncProfile, UiChannel))) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                enabled = true;
                patcher = harmony;
                profiles = data;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            var count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) count += PatchAssembly(assembly);
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                patcher = null;
                profiles = null;
                PatchedAssemblies.Clear();
                KoreanStyles.Clear();
                if (koreanFont is UnityEngine.Object asset) UnityEngine.Object.Destroy(asset);
                koreanFont = null;
                fontSearched = false;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex) { Warn("late-load", ex); }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null) return 0;
            var name = assembly.GetName().Name;
            var core = string.Equals(name, CoreAssembly, StringComparison.Ordinal);
            var sync = string.Equals(name, SyncAssembly, StringComparison.Ordinal);
            if (!core && !sync) return 0;
            lock (Gate)
            {
                if (!enabled || patcher == null || !PatchedAssemblies.Add(assembly)) return 0;
            }

            var count = 0;
            if (core)
            {
                var player = assembly.GetType("ThatsLit.ThatsLitPlayer", false);
                count += PatchMethod(player, "OnGUIInfo", Type.EmptyTypes, false);
                count += PatchMethod(player, "OnGUI", Type.EmptyTypes, false);
                count += PatchMethod(player, "OnGUIScoreCalc", new[] { typeof(GUIStyle) }, false);
                var utility = assembly.GetType("ThatsLit.Utility", false);
                var meterTypes = new[] { typeof(int), typeof(bool), typeof(GUIStyle) };
                count += PatchMethod(utility, "GUILayoutFoliageMeter", meterTypes, false);
                count += PatchMethod(utility, "GUILayoutTerrainMeter", meterTypes, false);
                if (profiles.HasRules(CoreProfile, ErrorChannel))
                {
                    var checker = assembly.GetType("DrakiaXYZ.VersionChecker.VersionChecker", false);
                    var drawer = checker?.GetMethods(AnyMethod).FirstOrDefault(m =>
                        m.Name == "ErrorLabelDrawer" && m.ReturnType == typeof(void) &&
                        m.GetParameters().Length == 1 &&
                        m.GetParameters()[0].ParameterType.FullName == "BepInEx.Configuration.ConfigEntryBase");
                    count += PatchTarget(drawer, true, false);
                }
            }
            else if (profiles.HasRules(SyncProfile, UiChannel))
            {
                count += PatchMethod(assembly.GetType("ThatsLit.Sync.ThatsLitSyncPlugin", false),
                    "OnMainPlayerGUI", Type.EmptyTypes, true);
            }
            return count;
        }

        private static int PatchMethod(Type type, string name, Type[] parameters, bool sync)
        {
            return PatchTarget(type?.GetMethod(name, AnyMethod, null, parameters, null), false, sync);
        }

        private static int PatchTarget(MethodInfo target, bool versionError, bool sync)
        {
            if (target == null || target.ReturnType != typeof(void) ||
                StyledLabel == null || SimpleLabel == null) return 0;
            try
            {
                var method = versionError ? nameof(TranspileError) : sync ? nameof(TranspileSync) : nameof(TranspileCore);
                patcher.Patch(target, transpiler: new HarmonyMethod(typeof(ThatsLitUiHooks), method));
                return 1;
            }
            catch (Exception ex)
            {
                // Do not unpatch another mod's Harmony owner.  An unsuccessful
                // localized patch leaves the source rendering method intact.
                try { patcher.Unpatch(target, HarmonyPatchType.All, patcher.Id); }
                catch { /* Source remains the fallback. */ }
                Warn("install-" + target.Name, ex);
                return 0;
            }
        }

        private static IEnumerable<CodeInstruction> TranspileCore(IEnumerable<CodeInstruction> instructions) =>
            TranspileLabels(instructions, CoreStyled, CoreSimple, "core");

        private static IEnumerable<CodeInstruction> TranspileSync(IEnumerable<CodeInstruction> instructions) =>
            TranspileLabels(instructions, SyncStyled, SyncSimple, "sync");

        private static IEnumerable<CodeInstruction> TranspileError(IEnumerable<CodeInstruction> instructions) =>
            TranspileLabels(instructions, ErrorStyled, null, "version");

        private static IEnumerable<CodeInstruction> TranspileLabels(IEnumerable<CodeInstruction> instructions,
            MethodInfo styledReplacement, MethodInfo simpleReplacement, string target)
        {
            var original = instructions.ToList();
            var replacements = 0;
            foreach (var instruction in original)
            {
                if ((instruction.opcode != OpCodes.Call && instruction.opcode != OpCodes.Callvirt) ||
                    !(instruction.operand is MethodInfo called)) continue;
                var to = called == StyledLabel ? styledReplacement :
                    called == SimpleLabel ? simpleReplacement : null;
                if (to == null) continue;
                instruction.operand = to;
                instruction.opcode = OpCodes.Call;
                replacements++;
            }
            if (replacements == 0)
                SPT.EditableTranslations.MinimalLog.WarnOnce("thatslit-ui-shape-" + target,
                    () => "That's Lit GUI Label overload changed; localized labels unavailable for " + target + ".");
            return original;
        }

        private static void DrawCoreStyled(string source, GUIStyle style, GUILayoutOption[] options) =>
            GUILayout.Label(Translate(CoreProfile, UiChannel, source), DisplayStyle(style), options);
        private static void DrawCoreSimple(string source, GUILayoutOption[] options) =>
            GUILayout.Label(Translate(CoreProfile, UiChannel, source), DisplayStyle(GUI.skin.label), options);
        private static void DrawSyncStyled(string source, GUIStyle style, GUILayoutOption[] options) =>
            GUILayout.Label(Translate(SyncProfile, UiChannel, source), DisplayStyle(style), options);
        private static void DrawSyncSimple(string source, GUILayoutOption[] options) =>
            GUILayout.Label(Translate(SyncProfile, UiChannel, source), DisplayStyle(GUI.skin.label), options);
        private static void DrawErrorStyled(string source, GUIStyle style, GUILayoutOption[] options) =>
            GUILayout.Label(Translate(CoreProfile, ErrorChannel, source), DisplayStyle(style), options);

        private static string Translate(string profile, string channel, string source)
        {
            if (source == null || profiles == null || !LocaleMode.IsKoreanMode()) return source;
            try { return profiles.Translate(profile, channel, source, LocaleMode.CurrentCulture()); }
            catch (Exception ex)
            {
                Warn("translate-" + channel, ex);
                return source;
            }
        }

        private static GUIStyle DisplayStyle(GUIStyle source)
        {
            if (source == null || !LocaleMode.IsKoreanMode()) return source;
            try
            {
                if (!fontSearched)
                {
                    fontSearched = true;
                    foreach (var family in new[] { "Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "NanumGothic" })
                    {
                        koreanFont = ImguiFontCompat.CreateOSFont(family, 16, true);
                        if (koreanFont != null) break;
                    }
                }
                if (koreanFont == null) return source;
                if (!KoreanStyles.TryGetValue(source, out var clone))
                {
                    clone = new GUIStyle(source);
                    ImguiFontCompat.SetStyleFont(clone, koreanFont);
                    KoreanStyles.Add(source, clone);
                }
                // The original HUD can update its font size from F12 at runtime.
                clone.fontSize = source.fontSize;
                return clone;
            }
            catch (Exception ex)
            {
                Warn("gui-font", ex);
                return source; // A missing Korean font must never abort the mod HUD.
            }
        }

        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("thatslit-display-" + key,
                () => "That's Lit display-only translation skipped: " + ex.Message);
        }
    }
}
