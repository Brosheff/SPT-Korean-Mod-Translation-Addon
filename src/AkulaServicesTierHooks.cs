using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BepInEx;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    // Akula 1.3.1: the Services account status uses a raw English tier name
    // from AkulaIds.TierNames, not a .Localized() key. Its private TierName(int)
    // is called only while formatting the Services panel's account label.
    // Replace that DISPLAY return value only; never change TierNames, account
    // tiers, pricing, repayment, persistence or server/network data.
    internal static class AkulaServicesTierHooks
    {
        private const string AssemblyName = "Akula.Client";
        private const string PluginType = "Akula.Client.AkulaPlugin";
        private const string PanelType = "Akula.Client.Ui.AkulaServicesPanel";
        private const string Profile = "com.lovedoctor.akula";
        private const string Channel = "small_ui";
        private static readonly object Gate = new object();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static bool enabled;
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(Profile, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                enabled = true;
                owner = harmony;
                profiles = data;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            var count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>())
                count += Patch(assembly);
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                owner = null;
                profiles = null;
                Patched.Clear();
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { Patch(args.LoadedAssembly); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("akula-tier-lateload", () =>
                    "Akula tier label translation skipped: " + ex.Message);
            }
        }

        private static int Patch(Assembly assembly)
        {
            if (assembly == null || assembly.GetName().Name != AssemblyName) return 0;
            var plugin = assembly.GetType(PluginType, false);
            var panel = assembly.GetType(PanelType, false);
            if (plugin == null || panel == null) return 0;
            var attributes = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attributes.Length != 1 || !(attributes[0] is BepInPlugin metadata) ||
                metadata.GUID != Profile || metadata.Version.ToString() != "1.3.1") return 0;
            var method = panel.GetMethod("TierName", BindingFlags.NonPublic | BindingFlags.Static,
                null, new[] { typeof(int) }, null);
            if (method == null || !method.IsStatic || method.ReturnType != typeof(string)) return 0;
            lock (Gate)
            {
                if (!enabled || owner == null || Patched.Contains(assembly)) return 0;
                owner.Patch(method, postfix: new HarmonyMethod(typeof(AkulaServicesTierHooks), nameof(AfterTierName)));
                Patched.Add(assembly);
                return 1;
            }
        }

        private static void AfterTierName(int tier, ref string __result)
        {
            try
            {
                // Unknown tier/fallback is not an audited display string.
                if (tier < 1 || tier > 5 || !LocaleMode.IsKoreanMode() ||
                    profiles == null || string.IsNullOrEmpty(__result)) return;
                __result = profiles.Translate(Profile, Channel, __result, LocaleMode.CurrentCulture());
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("akula-tier-render", () =>
                    "Akula tier label kept unchanged: " + ex.Message);
            }
        }
    }
}
