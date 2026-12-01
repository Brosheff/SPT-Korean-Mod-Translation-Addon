using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BepInEx;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    // Ready or Not Shields 0.5.0: translate only the five item-inspection
    // labels returned by its own private language selector. Never alter shield
    // attributes, label identifiers, cached ItemAttribute objects, or UI state.
    internal static class HawksRonShieldsUiHooks
    {
        private const string ProfileId = "com.hawks.ronshields";
        private const string PluginGuid = "com.hawks.ronshields.client";
        private const string PluginVersion = "0.5.0";
        private const string AssemblyName = "Hawks.RonShields.Client";
        private const string PluginTypeName = "Hawks.RonShields.Shields";
        private const string PreviewTypeName = "Hawks.RonShields.ShieldItemPreview";
        private const string Channel = "small_ui";

        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static Harmony harmony;
        private static EditableProfiles profiles;
        private static bool enabled;

        internal static int Enable(Harmony owner, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (owner == null) throw new ArgumentNullException(nameof(owner));
            if (data == null || !data.HasRules(ProfileId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                harmony = owner;
                profiles = data;
                enabled = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            int count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>())
                count += PatchAssembly(assembly);
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                Patched.Clear();
                harmony = null;
                profiles = null;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("ronshields-r002-late", () =>
                    "Ready or Not Shields item preview language hook unavailable: " + ex.Message);
            }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null ||
                !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            var plugin = assembly.GetType(PluginTypeName, false);
            var preview = assembly.GetType(PreviewTypeName, false);
            if (plugin == null || preview == null) return 0;
            var attrs = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attrs.Length != 1 || !(attrs[0] is BepInPlugin metadata) ||
                !string.Equals(metadata.GUID, PluginGuid, StringComparison.Ordinal) ||
                !string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)) return 0;

            var local = AccessTools.Method(preview, "Local", new[] { typeof(string), typeof(string), typeof(string) });
            if (local == null || !local.IsStatic || local.ReturnType != typeof(string)) return 0;
            lock (Gate)
            {
                if (!enabled || harmony == null || !Patched.Add(assembly)) return 0;
                try
                {
                    harmony.Patch(local, postfix: new HarmonyMethod(typeof(HawksRonShieldsUiHooks), nameof(AfterLocal)));
                }
                catch
                {
                    Patched.Remove(assembly);
                    throw;
                }
            }
            return 1;
        }

        private static void AfterLocal(string __0, ref string __result)
        {
            // The source chooses Chinese/Japanese first; retain that result and
            // never translate in English or unsupported language modes.
            if (!enabled || profiles == null || !LocaleMode.IsKoreanMode() ||
                string.IsNullOrEmpty(__0) || !string.Equals(__result, __0, StringComparison.Ordinal)) return;
            try
            {
                var translated = profiles.Translate(ProfileId, Channel, __0);
                if (translated != null) __result = translated;
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("ronshields-r002-translate", () =>
                    "Ready or Not Shields item preview label translation skipped: " + ex.Message);
            }
        }
    }
}
