using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using HarmonyLib;
using SPT.EditableTranslations;

namespace SPT.ModKoreanAddon
{
    // Smoker 1.0.6: the mod composes its energy-effect hover in
    // EnergyDrainIcon.Text(percent, secondsLeft), NOT NotificationManager.
    // Touch the returned caption only. The drain, timer, icon, health panel
    // list, and the Smoker mod's own event flow remain unchanged.
    internal static class SmokerEnergyTooltipHooks
    {
        private const string Profile = "com.mybutthasarash.smoker";
        private const string Channel = "small_ui";
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static EditableProfiles profiles;
        private static Harmony harmony;
        private static FieldInfo shown;
        private static MethodInfo markPanels;
        private static bool active;

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(Profile, Channel)) return 0;
            harmony = patcher;
            profiles = data;
            active = true;
            AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            int count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) count += TryPatch(assembly);
            return count;
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs e)
        {
            if (!active) return;
            try { TryPatch(e.LoadedAssembly); }
            catch (Exception ex) { Warn("load", ex.Message); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || Patched.Contains(assembly)) return 0;
            var plugin = assembly.GetType("Smoker.Client.SmokerPlugin", false);
            if (plugin == null) return 0;

            const BindingFlags flags = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
            var version = plugin.GetField("Version", flags);
            var guid = plugin.GetField("Guid", flags);
            var icon = assembly.GetType("Smoker.Client.EnergyDrainIcon", false);
            var method = icon?.GetMethod("Text", flags, null, new[] { typeof(float), typeof(int) }, null);
            var shownField = icon?.GetField("_shown", flags);
            var mark = icon?.GetMethod("MarkPanels", flags, null, Type.EmptyTypes, null);
            if (version == null || !version.IsLiteral || !Equals(version.GetRawConstantValue(), "1.0.6") ||
                guid == null || !guid.IsLiteral || !Equals(guid.GetRawConstantValue(), Profile) ||
                method == null || !method.IsStatic || method.ReturnType != typeof(string) ||
                shownField == null || !shownField.IsStatic || mark == null || !mark.IsStatic || mark.ReturnType != typeof(void))
            {
                Warn("signature", "Smoker 1.0.6 energy tooltip signature differs; hook not installed.");
                return 0;
            }

            try
            {
                var postfix = typeof(SmokerEnergyTooltipHooks).GetMethod(nameof(AfterText),
                    BindingFlags.Static | BindingFlags.NonPublic);
                harmony.Patch(method, postfix: new HarmonyMethod(postfix));
                shown = shownField;
                markPanels = mark;
                Patched.Add(assembly);
                return 1;
            }
            catch (Exception ex)
            {
                Warn("patch", ex.Message);
                return 0;
            }
        }

        private static void AfterText(ref string __result)
        {
            if (!active || profiles == null || !LocaleMode.IsKoreanMode() ||
                string.IsNullOrEmpty(__result)) return;
            // Match only the two whole Smoker 1.0.6 English tooltip shapes.
            // Numbers and the seconds countdown are captured by TextRules.
            try { __result = profiles.Translate(Profile, Channel, __result); }
            catch (Exception ex) { Warn("translate", ex.Message); }
        }

        // The native DrainLine base description is constructed once per dose;
        // discard only that cached description on a language change, then ask
        // Smoker's already-known health panels to rebuild their own entries.
        internal static void RefreshLanguage()
        {
            if (!active || shown == null || markPanels == null) return;
            try
            {
                if (shown.GetValue(null) == null) return;
                shown.SetValue(null, null);
                markPanels.Invoke(null, null);
            }
            catch (Exception ex) { Warn("refresh", ex.Message); }
        }

        internal static void Disable()
        {
            if (active) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            active = false;
            profiles = null;
            harmony = null;
            shown = null;
            markPanels = null;
            Patched.Clear();
        }

        private static void Warn(string action, string detail)
        {
            MinimalLog.WarnOnce("smoker-106-tooltip-" + action,
                () => "Smoker 1.0.6 energy tooltip translation skipped: " + detail);
        }
    }
}
