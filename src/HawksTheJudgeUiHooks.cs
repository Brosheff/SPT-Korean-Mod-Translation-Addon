using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using BepInEx;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // The Judge 0.1.0: only the final IMGUI display calls made by the
    // Viewmodel F9 window and the same DrawControls custom F12 drawer.
    // Never translate ConfigDefinition, pose dictionary keys, action names,
    // input hooks, offsets, GUI event return values or saved configuration.
    internal static class HawksTheJudgeUiHooks
    {
        private const string AssemblyName = "Hawks.TheJudge.Client";
        private const string PluginType = "Hawks.TheJudge.TheJudgePlugin";
        private const string ViewType = "Hawks.TheJudge.JudgeViewmodel";
        private const string AxisType = "Hawks.TheJudge.JudgeViewmodel+Axis";
        private const string PluginGuid = "team.aminus.thejudge.client";
        private const string PluginVersion = "0.1.0";
        private const string ProfileId = "team.aminus.thejudge";
        private const string Channel = "small_ui";
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly Type[] NoArguments = Type.EmptyTypes;
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static bool enabled;
        private static object koreanFont;
        private static bool koreanFontChecked;
        private static bool createdFont;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null) throw new ArgumentNullException(nameof(harmony));
            if (data == null || !data.HasRules(ProfileId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                owner = harmony;
                profiles = data;
                enabled = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            int count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) count += TryPatch(assembly);
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                Patched.Clear();
                profiles = null;
                owner = null;
                if (createdFont && koreanFont is UnityEngine.Object asset) UnityEngine.Object.Destroy(asset);
                koreanFont = null;
                createdFont = false;
                koreanFontChecked = false;
            }
        }

        // OnGUI/DrawControls creates labels from the original English on every
        // repaint. Language changes therefore need no mutation of stored UI state.
        internal static void RefreshLanguage() { }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("judge-r002-late", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            var plugin = assembly.GetType(PluginType, false);
            var view = assembly.GetType(ViewType, false);
            var axis = assembly.GetType(AxisType, false);
            if (plugin == null || view == null || axis == null) return 0;
            var attributes = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attributes.Length != 1 || !(attributes[0] is BepInPlugin metadata) ||
                !string.Equals(metadata.GUID, PluginGuid, StringComparison.Ordinal) ||
                !string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)) return 0;

            const BindingFlags instance = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public | BindingFlags.DeclaredOnly;
            var onGui = view.GetMethod("OnGUI", instance, null, NoArguments, null);
            var drawWindow = view.GetMethod("DrawWindow", instance, null, new[] { typeof(int) }, null);
            var drawControls = view.GetMethod("DrawControls", instance, null, NoArguments, null);
            var drawAxis = axis.GetMethod("Draw", instance, null, NoArguments, null);
            if (onGui == null || drawWindow == null || drawControls == null || drawAxis == null ||
                onGui.IsStatic || drawWindow.IsStatic || drawControls.IsStatic || drawAxis.IsStatic ||
                onGui.ReturnType != typeof(void) || drawWindow.ReturnType != typeof(void) ||
                drawControls.ReturnType != typeof(void) || drawAxis.ReturnType != typeof(void)) return 0;

            lock (Gate)
            {
                if (!enabled || owner == null || !Patched.Add(assembly)) return 0;
                try
                {
                    owner.Patch(onGui, transpiler: new HarmonyMethod(typeof(HawksTheJudgeUiHooks), nameof(TranslateOnGui)));
                    owner.Patch(drawWindow, transpiler: new HarmonyMethod(typeof(HawksTheJudgeUiHooks), nameof(TranslateDrawWindow)));
                    owner.Patch(drawControls, transpiler: new HarmonyMethod(typeof(HawksTheJudgeUiHooks), nameof(TranslateDrawControls)));
                    owner.Patch(drawAxis, transpiler: new HarmonyMethod(typeof(HawksTheJudgeUiHooks), nameof(TranslateAxis)));
                    return 4;
                }
                catch
                {
                    owner.UnpatchSelf();
                    Patched.Remove(assembly);
                    throw;
                }
            }
        }

        private static IEnumerable<CodeInstruction> TranslateOnGui(IEnumerable<CodeInstruction> instructions) =>
            Redirect(instructions, 1, "OnGUI");
        private static IEnumerable<CodeInstruction> TranslateDrawWindow(IEnumerable<CodeInstruction> instructions) =>
            Redirect(instructions, 1, "DrawWindow");
        private static IEnumerable<CodeInstruction> TranslateDrawControls(IEnumerable<CodeInstruction> instructions) =>
            Redirect(instructions, 9, "DrawControls");
        private static IEnumerable<CodeInstruction> TranslateAxis(IEnumerable<CodeInstruction> instructions) =>
            Redirect(instructions, 4, "Axis.Draw");

        private static IEnumerable<CodeInstruction> Redirect(IEnumerable<CodeInstruction> instructions, int expected, string label)
        {
            var code = instructions.ToList();
            int count = 0;
            foreach (var instruction in code)
            {
                if ((instruction.opcode != OpCodes.Call && instruction.opcode != OpCodes.Callvirt) ||
                    !(instruction.operand is MethodInfo method) || method.DeclaringType != typeof(GUILayout)) continue;
                var parameters = method.GetParameters().Select(p => p.ParameterType).ToArray();
                string wrapper = null;
                if (method.Name == "Label" && method.ReturnType == typeof(void) &&
                    parameters.SequenceEqual(new[] { typeof(string), typeof(GUILayoutOption[]) })) wrapper = nameof(DrawLabel);
                else if (method.Name == "Button" && method.ReturnType == typeof(bool) &&
                    parameters.SequenceEqual(new[] { typeof(string), typeof(GUILayoutOption[]) })) wrapper = nameof(DrawButton);
                else if (method.Name == "Toggle" && method.ReturnType == typeof(bool) &&
                    parameters.SequenceEqual(new[] { typeof(bool), typeof(string), typeof(GUILayoutOption[]) })) wrapper = nameof(DrawToggle);
                else if (method.Name == "Window" && method.ReturnType == typeof(Rect) &&
                    parameters.SequenceEqual(new[] { typeof(int), typeof(Rect), typeof(GUI.WindowFunction), typeof(string), typeof(GUILayoutOption[]) })) wrapper = nameof(DrawWindowCaption);
                if (wrapper == null) continue;
                var replacement = typeof(HawksTheJudgeUiHooks).GetMethod(wrapper, BindingFlags.Static | BindingFlags.NonPublic);
                if (replacement == null) throw new MissingMethodException(typeof(HawksTheJudgeUiHooks).FullName, wrapper);
                instruction.opcode = OpCodes.Call;
                instruction.operand = replacement;
                count++;
            }
            // If the original renderer changed, never apply a partial translation
            // to controls whose unknown extra calls could change interactions.
            if (count != expected)
                throw new InvalidOperationException("The Judge " + label + " IMGUI call structure changed (" + count + "/" + expected + ")");
            return code;
        }

        private static string TranslateRaw(string original)
        {
            if (!enabled || profiles == null || !LocaleMode.IsKoreanMode() || original == null) return original;
            return profiles.Translate(ProfileId, Channel, original);
        }

        private static string TranslateLabel(string original)
        {
            if (!enabled || profiles == null || !LocaleMode.IsKoreanMode() || original == null) return original;
            try
            {
                // Pose values remain English dictionary keys in the source;
                // translate only the rendered copy after the full label is built.
                const string current = "Current pose: ";
                const string saved = "Saved ";
                if (original.StartsWith(current, StringComparison.Ordinal))
                    return TranslateRaw(current + TranslateRaw(original.Substring(current.Length)));
                if (original.StartsWith(saved, StringComparison.Ordinal))
                    return TranslateRaw(saved + TranslateRaw(original.Substring(saved.Length)));
                return TranslateRaw(original);
            }
            catch (Exception ex) { Warn("judge-r002-translate", ex); return original; }
        }

        private static bool HasHangul(string text) => text != null && text.Any(ch => ch >= '\uAC00' && ch <= '\uD7A3');

        private static object KoreanFont()
        {
            if (koreanFontChecked) return koreanFont;
            koreanFontChecked = true;
            try
            {
                var fontType = typeof(GUIStyle).GetProperty("font")?.PropertyType;
                if (fontType != null)
                    foreach (var candidate in Resources.FindObjectsOfTypeAll(fontType))
                        if (ImguiFontCompat.HasKoreanGlyphs(candidate)) { koreanFont = candidate; return koreanFont; }
                foreach (var family in new[] { "Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "NanumGothic" })
                    if (ImguiFontCompat.InstalledFontNames().Any(name => string.Equals(name, family, StringComparison.OrdinalIgnoreCase)))
                    {
                        var font = ImguiFontCompat.CreateOSFont(family, 16, true);
                        if (font == null) continue;
                        koreanFont = font;
                        createdFont = true;
                        return koreanFont;
                    }
            }
            catch (Exception ex) { Warn("judge-r002-font-search", ex); }
            return null;
        }

        private static string ForStyle(string source, GUIStyle style, out object previous, out bool changed)
        {
            previous = null;
            changed = false;
            var translated = TranslateLabel(source);
            if (string.Equals(source, translated, StringComparison.Ordinal) || !HasHangul(translated)) return translated;
            if (style == null) return source;
            try
            {
                previous = ImguiFontCompat.GetStyleFont(style);
                if (ImguiFontCompat.HasKoreanGlyphs(previous)) return translated;
                var fallback = KoreanFont();
                if (fallback == null) return source;
                ImguiFontCompat.SetStyleFont(style, fallback);
                changed = true;
                return translated;
            }
            catch (Exception ex) { Warn("judge-r002-font", ex); return source; }
        }

        private static void Restore(GUIStyle style, object previous, bool changed)
        {
            if (changed) try { ImguiFontCompat.SetStyleFont(style, previous); } catch (Exception) { /* Removed GUI skin */ }
        }

        private static void DrawLabel(string text, GUILayoutOption[] options)
        {
            var style = GUI.skin?.label;
            var display = ForStyle(text, style, out var originalFont, out var changed);
            try { GUILayout.Label(display, options); }
            finally { Restore(style, originalFont, changed); }
        }
        private static bool DrawButton(string text, GUILayoutOption[] options)
        {
            var style = GUI.skin?.button;
            var display = ForStyle(text, style, out var originalFont, out var changed);
            try { return GUILayout.Button(display, options); }
            finally { Restore(style, originalFont, changed); }
        }
        private static bool DrawToggle(bool value, string text, GUILayoutOption[] options)
        {
            var style = GUI.skin?.toggle;
            var display = ForStyle(text, style, out var originalFont, out var changed);
            try { return GUILayout.Toggle(value, display, options); }
            finally { Restore(style, originalFont, changed); }
        }
        private static Rect DrawWindowCaption(int id, Rect window, GUI.WindowFunction draw, string title, GUILayoutOption[] options)
        {
            var style = GUI.skin?.window;
            var display = ForStyle(title, style, out var originalFont, out var changed);
            try { return GUILayout.Window(id, window, draw, display, options); }
            finally { Restore(style, originalFont, changed); }
        }
        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce(key, () => "The Judge F9/F12 translation skipped: " + ex.Message);
        }
    }
}
