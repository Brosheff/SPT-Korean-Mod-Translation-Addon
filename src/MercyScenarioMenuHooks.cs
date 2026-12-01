using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using HarmonyLib;
using SPT.EditableTranslations;

namespace SPT.ModKoreanAddon
{
    // Mercy 1.0.0 R008: translate only the string returned by ScenarioUi.BuildMenu.
    // ScenarioPreset, ParamDef, ParamValues and their comparison/storage values remain English.
    internal static class MercyScenarioMenuHooks
    {
        private const string AssemblyName = "Mercy";
        private const string PluginGuid = "com.mybutthasarash.mercy";
        private const string PluginVersion = "1.0.0";
        private const string Channel = "scenario_ui";
        private const BindingFlags AllStatic = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;
        private const BindingFlags AllInstance = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance;
        private static EditableProfiles profiles;
        private static Harmony owner;
        private static Type scenarioType;
        private static Type presetType;
        private static FieldInfo dirty;
        private static bool drawPatched;
        private static FieldInfo scenarioStyle;
        private static FieldInfo presetParams;
        private static FieldInfo presetValues;
        private static MethodInfo valuesText;
        private static bool enabled;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(PluginGuid, Channel)) return 0;
            if (enabled) return 0;
            owner = harmony;
            profiles = data;
            enabled = true;
            AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            try
            {
                int patched = 0;
                foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) patched += Patch(assembly);
                return patched;
            }
            catch
            {
                Disable();
                harmony.UnpatchSelf();
                throw;
            }
        }

        internal static void Disable()
        {
            if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            enabled = false;
            profiles = null;
            owner = null;
            scenarioType = null;
            presetType = null;
            currentProperty = null;
            dirty = null;
            presetParams = null;
            presetValues = null;
            valuesText = null;
            drawPatched = false;
            scenarioStyle = null;
        }

        internal static void RefreshLanguage()
        {
            // The menu text is cached for up to .25s. Rebuild in the chosen language;
            // never mutate ScenarioPreset.Name, ParamDef.Options or ParamValues.
            try { if (dirty != null) dirty.SetValue(null, true); }
            catch (Exception ex) { Warn("refresh", ex); }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { Patch(args.LoadedAssembly); }
            catch (Exception ex)
            {
                Warn("late-install", ex);
                owner?.UnpatchSelf();
                Disable();
            }
        }

        private static int Patch(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            var plugin = assembly.GetType("Mercy.MercyPlugin", false);
            var guid = plugin?.GetField("PluginGuid", BindingFlags.Public | BindingFlags.Static);
            var version = plugin?.GetField("PluginVersion", BindingFlags.Public | BindingFlags.Static);
            if (guid == null || version == null || !guid.IsLiteral || !version.IsLiteral ||
                !Equals(guid.GetRawConstantValue(), PluginGuid) || !Equals(version.GetRawConstantValue(), PluginVersion)) return 0;
            var ui = assembly.GetType("Mercy.ScenarioUi", false);
            var preset = assembly.GetType("Mercy.ScenarioPreset", false);
            var values = assembly.GetType("Mercy.ParamValues", false);
            if (ui == null || preset == null || values == null) return 0;
            if (scenarioType == ui) return 0;
            var menu = ui.GetMethod("BuildMenu", AllStatic, null, Type.EmptyTypes, null);
            var draw = ui.GetMethod("Draw", AllStatic, null, new[] { typeof(UnityEngine.Rect), typeof(string) }, null);
            var current = ui.GetProperty("Current", AllStatic);
            var dirtyField = ui.GetField("_dirty", AllStatic);
            var paramsField = preset.GetField("Params", AllInstance);
            var valuesField = preset.GetField("Values", AllInstance);
            var textMethod = values.GetMethods(AllInstance).FirstOrDefault(x =>
                x.Name == "Text" && x.ReturnType == typeof(string) && x.GetParameters().Length == 1 &&
                x.GetParameters()[0].ParameterType.FullName == "Mercy.ParamDef");
            if (menu == null || menu.ReturnType != typeof(string) || current == null ||
                dirtyField == null || dirtyField.FieldType != typeof(bool) || draw == null || draw.ReturnType != typeof(void) || paramsField == null ||
                valuesField == null || textMethod == null)
                throw new MissingMemberException("Mercy 1.0.0 scenario menu signature changed");
            // Patch one dedicated producer. Never intercept the global IMGUI API,
            // or the ScenarioUi input / launch / log / overlay paths.
            owner.Patch(menu, postfix: new HarmonyMethod(typeof(MercyScenarioMenuHooks), nameof(AfterBuildMenu)));
            // Draw performs CalcHeight and GUI.Box. Patch the UI-only string argument,
            // not BuildOverlay: the latter also feeds the original log inspection command.
            owner.Patch(draw, prefix: new HarmonyMethod(typeof(MercyScenarioMenuHooks), nameof(BeforeDraw)));
            drawPatched = true;
            scenarioStyle = ui.GetField("_style", AllStatic);
            scenarioType = ui;
            presetType = preset;
            presetParams = paramsField;
            presetValues = valuesField;
            valuesText = textMethod;
            dirty = dirtyField;
            currentProperty = current;
            return 1;
        }

        private static PropertyInfo currentProperty;

        private static void AfterBuildMenu(ref string __result)
        {
            if (!enabled || !LocaleMode.IsKoreanMode() || profiles == null || __result == null ||
                !__result.StartsWith("<b>Mercy: Debug Scenarios</b>", StringComparison.Ordinal)) return;
            try
            {
                var p = currentProperty?.GetValue(null, null);
                if (p == null || p.GetType() != presetType)
                {
                    __result = MercyScenarioDisplayText.Menu(__result, Translate);
                    return;
                }
                var type = p.GetType();
                var name = type.GetField("Name", AllInstance)?.GetValue(p) as string;
                var tests = type.GetField("Tests", AllInstance)?.GetValue(p) as string;
                var watch = type.GetField("Watch", AllInstance)?.GetValue(p) as string;
                var prereq = type.GetField("Prereq", AllInstance)?.GetValue(p) as string;
                string text = __result;
                if (!string.IsNullOrEmpty(tests))
                    text = text.Replace("<color=#C5C3B2>" + tests + "</color>",
                        "<color=#C5C3B2>" + Translate(tests) + "</color>");
                if (!string.IsNullOrEmpty(watch) && !string.IsNullOrEmpty(prereq))
                    text = text.Replace("Watch: " + watch + "\nNeeds: " + prereq + "</color>",
                        "관찰 항목: " + Translate(watch) + "\n필요 조건: " + Translate(prereq) + "</color>");
                if (!string.IsNullOrEmpty(name))
                {
                    text = text.Replace("Scenario: < " + name + " >", "시나리오: < " + Translate(name) + " >");
                }
                var parameterValues = presetValues.GetValue(p);
                var parameters = presetParams.GetValue(p) as IEnumerable;
                if (parameterValues != null && parameters != null)
                {
                    foreach (var def in parameters)
                    {
                        var label = def?.GetType().GetField("Label", AllInstance)?.GetValue(def) as string;
                        var value = def != null ? valuesText.Invoke(parameterValues, new[] { def }) as string : null;
                        if (label == null || value == null) continue;
                        var originalRow = label + ": < " + value + " >";
                        var localizedRow = Translate(label) + ": < " + Translate(value) + " >";
                        // Only actual parameter rows, not logs/help text that happens
                        // to contain a similar English phrase.
                        text = text.Replace("<b>> " + originalRow, "<b>> " + localizedRow);
                        text = text.Replace(">   " + originalRow, ">   " + localizedRow);
                    }
                }
                __result = MercyScenarioDisplayText.Menu(text, Translate);
            }
            catch (Exception ex) { Warn("render", ex); /* preserve original result */ }
        }

        // OnGUI -> Draw(Rect, string) -> GUIContent -> GUIStyle.CalcHeight -> GUI.Box.
        // Only the overlay payload is translated. Logs keep their original English data.
        private static void BeforeDraw(ref string __1)
        {
            if (enabled && drawPatched && scenarioStyle != null)
            {
                try { MercyGuiTextHooks.EnsureScenarioFont(scenarioStyle.GetValue(null) as UnityEngine.GUIStyle); }
                catch (Exception ex) { Warn("scenario-font", ex); }
            }
            if (!enabled || !drawPatched || !LocaleMode.IsKoreanMode() || profiles == null || __1 == null) return;
            try { __1 = MercyScenarioDisplayText.Overlay(__1, Translate); }
            catch (Exception ex) { Warn("overlay", ex); }
        }

        private static string Translate(string source)
        {
            return source == null ? null : (profiles?.Translate(PluginGuid, Channel, source) ?? source);
        }

        private static void Warn(string step, Exception ex)
        {
            MinimalLog.WarnOnce("mercy-r008-" + step, () => "Mercy scenario menu translation skipped (" + step + "): " + ex.Message);
        }
    }
}
