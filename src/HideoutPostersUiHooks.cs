using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Hideout Posters 0.5.22 / FreePlace ONLY. Never changes source filenames,
    // selected image IDs, input fields, callbacks, ConfigEntry values or poster saves.
    internal static class HideoutPostersUiHooks
    {
        private const string Profile = "praedlab.hideoutposters";
        private const string Channel = "small_ui";
        private const string OwnerType = "PraEDLab.HideoutPosters.FreePlace";
        private const string PluginType = "PraEDLab.HideoutPosters.PostersPlugin";
        private static EditableProfiles profiles;
        private static Harmony harmony;
        private static bool active;
        private static readonly HashSet<Assembly> patched = new HashSet<Assembly>();
        private static readonly Dictionary<string, FieldInfo> fields = new Dictionary<string, FieldInfo>();
        private static ConditionalWeakTable<TMP_Text, State> states = new ConditionalWeakTable<TMP_Text, State>();
        private static readonly List<WeakReference> live = new List<WeakReference>();
        private static TMP_FontAsset koreanFont;
        private static int nextFontSearchFrame;
        private static object guiKoreanFont;
        private static bool guiFontSearched;

        private sealed class State
        {
            internal string Source, Applied;
            internal TMP_FontAsset OriginalFont, AppliedFont;
        }

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(Profile, Channel)) return 0;
            harmony = patcher; profiles = data; active = true;
            AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            var count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) count += Patch(assembly);
            return count;
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            if (!active) return;
            try { Patch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("load", ex.Message); }
        }

        private static int Patch(Assembly assembly)
        {
            if (assembly == null || patched.Contains(assembly)) return 0;
            Type owner = assembly.GetType(OwnerType, false), plugin = assembly.GetType(PluginType, false);
            if (owner == null || plugin == null) return 0;
            // Prevent translating a lookalike assembly or an incompatible source version.
            var ver = plugin.GetField("Ver", BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic);
            if (ver == null || !ver.IsLiteral || !Equals(ver.GetRawConstantValue(), "0.5.22"))
            { Warn("version", "Hideout Posters FreePlace version differs from verified 0.5.22; skipped."); return 0; }
            const BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static;
            MethodInfo txt = owner.GetMethod("Txt", flags, null, new[] { typeof(string), typeof(Transform), typeof(string), typeof(float), typeof(Color), typeof(TextAlignmentOptions), typeof(bool) }, null);
            if (txt == null || txt.ReturnType != typeof(TextMeshProUGUI))
            { Warn("signature", "FreePlace.Txt signature changed; display patches skipped."); return 0; }
            // Require the exact source-audited methods before installing any patch.
            string[] names = { "UpdateHud", "Select", "RefreshGrid", "DoReload", "DrawPicker", "OnGUI" };
            var methods = new Dictionary<string, MethodInfo>();
            foreach (string name in names)
            {
                Type[] args = name == "Select" ? new[] { typeof(string) } : Type.EmptyTypes;
                var m = owner.GetMethod(name, flags, null, args, null);
                if (m == null || m.ReturnType != typeof(void))
                { Warn("signature", "FreePlace." + name + " signature changed; display patches skipped."); return 0; }
                methods[name] = m;
            }
            try
            {
                var callbacks = typeof(HideoutPostersUiHooks);
                MethodInfo Fn(string name) => callbacks.GetMethod(name, BindingFlags.Static | BindingFlags.NonPublic);
                harmony.Patch(txt, postfix: new HarmonyMethod(Fn(nameof(AfterTxt))));
                harmony.Patch(methods["UpdateHud"], postfix: new HarmonyMethod(Fn(nameof(AfterHud))));
                harmony.Patch(methods["Select"], postfix: new HarmonyMethod(Fn(nameof(AfterSelect))));
                harmony.Patch(methods["RefreshGrid"], postfix: new HarmonyMethod(Fn(nameof(AfterGrid))));
                harmony.Patch(methods["DoReload"], postfix: new HarmonyMethod(Fn(nameof(AfterGrid))));
                harmony.Patch(methods["DrawPicker"], transpiler: new HarmonyMethod(Fn(nameof(TranslateGuiLabelCalls))));
                harmony.Patch(methods["OnGUI"], transpiler: new HarmonyMethod(Fn(nameof(TranslateGuiLabelCalls))));
                patched.Add(assembly);
                return 7;
            }
            catch (Exception ex)
            {
                Warn("patch", "FreePlace display patch incomplete: " + ex.Message);
                // Plugin owns a dedicated Harmony, so no other mod's patches are affected.
                harmony.UnpatchSelf();
                patched.Remove(assembly);
                return 0;
            }
        }

        private static void Warn(string id, string message)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-posters-r003-" + id, () => message);
        }

        private static void AfterTxt(string __0, string __2, TextMeshProUGUI __result)
        {
            // User-supplied image names and editable input text are not display labels.
            if (__0 == "Name" || __0 == "Text" || __0 == "Measure") return;
            Apply(__result, __2);
        }

        private static void AfterHud(object __instance)
        {
            ApplyFields(__instance, "hudText", "hudShadow", "infoTx");
        }
        private static void AfterSelect(object __instance)
        {
            // pvName is the user's actual filename, deliberately excluded.
            ApplyFields(__instance, "pvInfo", "pvSize", "favTx", "plTxt");
        }
        private static void AfterGrid(object __instance)
        {
            ApplyFields(__instance, "folderTx", "sortTx", "countTx", "pvInfo", "pvSize", "favTx", "plTxt");
        }

        private static void ApplyFields(object instance, params string[] names)
        {
            if (!active || instance == null) return;
            foreach (string name in names)
            {
                try
                {
                    FieldInfo f;
                    if (!fields.TryGetValue(name, out f))
                    {
                        f = instance.GetType().GetField(name, BindingFlags.Instance | BindingFlags.NonPublic);
                        fields[name] = f;
                    }
                    var label = f?.GetValue(instance) as TMP_Text;
                    if (label != null) Apply(label, label.text);
                }
                catch (Exception ex) { Warn("field-" + name, ex.Message); }
            }
        }

        private static void Apply(TMP_Text label, string current)
        {
            if (!active || profiles == null || label == null || current == null) return;
            try
            {
                State state;
                if (!states.TryGetValue(label, out state))
                {
                    state = new State { Source = current, Applied = current, OriginalFont = label.font };
                    states.Add(label, state); live.Add(new WeakReference(label));
                }
                else if (!string.Equals(current, state.Applied, StringComparison.Ordinal) &&
                         !string.Equals(current, state.Source, StringComparison.Ordinal))
                {
                    // The original mod rewrote this label or reused the object.
                    state.Source = current;
                }
                var translated = LocaleMode.IsKoreanMode() ? profiles.Translate(Profile, Channel, state.Source) : state.Source;
                if (translated == null) translated = state.Source;
                if (LocaleMode.IsKoreanMode() && HasHangul(translated))
                {
                    if (!EnsureFont(label, state, translated))
                    {
                        // Do not display missing-glyph boxes; retain source if no Korean font exists.
                        translated = state.Source;
                        Warn("font", "No loaded TMP font covers Hideout Posters Korean UI; source text retained.");
                    }
                }
                else if (state.AppliedFont != null && label.font == state.AppliedFont)
                {
                    label.font = state.OriginalFont;
                    state.AppliedFont = null;
                }
                if (!string.Equals(label.text, translated, StringComparison.Ordinal)) label.text = translated;
                state.Applied = translated;
            }
            catch (Exception ex) { Warn("label", ex.Message); }
        }

        private static bool HasHangul(string text)
        {
            foreach (char c in text ?? string.Empty)
                if (c >= '\uac00' && c <= '\ud7a3') return true;
            return false;
        }
        private static bool HasHangulFont(TMP_FontAsset font, string text)
        {
            if (font == null || font.material == null) return false;
            foreach (char c in text)
                if (c >= '\uac00' && c <= '\ud7a3' && !font.HasCharacter(c)) return false;
            return true;
        }
        private static bool EnsureFont(TMP_Text label, State state, string text)
        {
            if (HasHangulFont(label.font, text)) return true;
            var font = HasHangulFont(koreanFont, text) ? koreanFont : null;
            if (font == null && Time.frameCount >= nextFontSearchFrame)
            {
                // Do not repeatedly enumerate Unity fonts on every UI Update frame.
                nextFontSearchFrame = Time.frameCount + 300;
                foreach (var candidate in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
                    if (HasHangulFont(candidate, text)) { font = candidate; break; }
            }
            if (font == null) return false;
            koreanFont = font;
            if (state.AppliedFont == null) state.OriginalFont = label.font;
            label.font = font; state.AppliedFont = font;
            return true;
        }

        // Exactly two audited IMGUI methods: DrawPicker fallback and OnGUI HUD.
        // Replace only the terminal GUI.Label(Rect,string,GUIStyle), never source arrays.
        private static IEnumerable<CodeInstruction> TranslateGuiLabelCalls(IEnumerable<CodeInstruction> instructions, MethodBase original)
        {
            // The audited DrawPicker has exactly three GUI.Label calls: window title,
            // action hint, then Path.GetFileNameWithoutExtension(files[i]). The last
            // call displays the user's *own* filename and must never be translated.
            // OnGUI has two GUI.Label calls, both displaying the HUD text/shadow.
            var isPicker = original != null && original.Name == "DrawPicker";
            var isHud = original != null && original.Name == "OnGUI";
            var labelOrdinal = 0;
            var wrapper = typeof(HideoutPostersUiHooks).GetMethod(nameof(GuiLabel), BindingFlags.NonPublic | BindingFlags.Static);
            foreach (var ins in instructions)
            {
                if ((ins.opcode == OpCodes.Call || ins.opcode == OpCodes.Callvirt) && ins.operand is MethodInfo m &&
                    m.DeclaringType == typeof(GUI) && m.Name == "Label")
                {
                    var a = m.GetParameters();
                    if (m.ReturnType == typeof(void) && a.Length == 3 && a[0].ParameterType == typeof(Rect) &&
                        a[1].ParameterType == typeof(string) && a[2].ParameterType == typeof(GUIStyle))
                    {
                        labelOrdinal++;
                        // Never intercept the dynamically generated image filename.
                        if ((isPicker && labelOrdinal <= 2) || (isHud && labelOrdinal <= 2))
                        { ins.opcode = OpCodes.Call; ins.operand = wrapper; }
                    }
                }
                yield return ins;
            }
        }
        private static void GuiLabel(Rect rect, string source, GUIStyle style)
        {
            var rendered = source;
            if (active && profiles != null && LocaleMode.IsKoreanMode() && !string.IsNullOrEmpty(source))
            {
                try
                {
                    rendered = profiles.Translate(Profile, Channel, source);
                    if (rendered != source && HasHangul(rendered) && style != null &&
                        !ImguiFontCompat.HasKoreanGlyphs(ImguiFontCompat.GetStyleFont(style)))
                    {
                        if (!guiFontSearched)
                        {
                            guiFontSearched = true;
                            guiKoreanFont = ImguiFontCompat.CreateOSFont("Malgun Gothic", 18, persist: true);
                        }
                        if (guiKoreanFont != null)
                        {
                            style = new GUIStyle(style);
                            ImguiFontCompat.SetStyleFont(style, guiKoreanFont);
                        }
                        else rendered = source;
                    }
                }
                catch (Exception ex) { rendered = source; Warn("imgui", ex.Message); }
            }
            GUI.Label(rect, rendered, style);
        }

        internal static void RefreshLanguage()
        {
            if (!active) return;
            for (var i = live.Count - 1; i >= 0; --i)
            {
                var label = live[i].Target as TMP_Text;
                if (label == null) { live.RemoveAt(i); continue; }
                Apply(label, label.text);
            }
        }

        internal static void Disable()
        {
            if (active) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            active = false;
            foreach (var reference in live)
            {
                var label = reference.Target as TMP_Text;
                if (label == null || !states.TryGetValue(label, out var state)) continue;
                if (string.Equals(label.text, state.Applied, StringComparison.Ordinal)) label.text = state.Source;
                if (state.AppliedFont != null && label.font == state.AppliedFont) label.font = state.OriginalFont;
            }
            live.Clear(); states = new ConditionalWeakTable<TMP_Text, State>();
            fields.Clear(); patched.Clear(); profiles = null; harmony = null;
            koreanFont = null; nextFontSearchFrame = 0; guiKoreanFont = null; guiFontSearched = false;
        }
    }
}
