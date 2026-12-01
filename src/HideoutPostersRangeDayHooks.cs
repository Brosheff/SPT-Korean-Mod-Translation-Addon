using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    // Hideout Posters 0.5.22 / RDTranslate.Tr ONLY.
    // Fix two untranslated Korean resource entries without editing Range Day
    // achievements, score calculation, stored preferences or display labels.
    internal static class HideoutPostersRangeDayHooks
    {
        private const string Profile = "praedlab.hideoutposters";
        private const string Channel = "small_ui";
        private const string PluginType = "PraEDLab.HideoutPosters.PostersPlugin";
        private const string OwnerType = "PraEDLab.HideoutPosters.RDTranslate";
        private static EditableProfiles profiles;
        private static Harmony harmony;
        private static bool active;
        private static readonly HashSet<Assembly> patched = new HashSet<Assembly>();
        private static readonly Dictionary<Assembly, PropertyInfo> codeProperties = new Dictionary<Assembly, PropertyInfo>();
        
        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(Profile, Channel)) return 0;
            harmony = patcher;
            profiles = data;
            active = true;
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
            var plugin = assembly.GetType(PluginType, false);
            var owner = assembly.GetType(OwnerType, false);
            if (plugin == null || owner == null) return 0;
            var flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;
            var ver = plugin.GetField("Ver", flags);
            if (ver == null || !ver.IsLiteral || !Equals(ver.GetRawConstantValue(), "0.5.22"))
            { Warn("version", "Hideout Posters Range Day source version differs from 0.5.22; skipped."); return 0; }
            var tr = owner.GetMethod("Tr", flags, null, new[] { typeof(string) }, null);
            var code = owner.GetProperty("Code", flags);
            if (tr == null || !tr.IsStatic || tr.ReturnType != typeof(string) ||
                code == null || code.PropertyType != typeof(string) || code.GetMethod == null || !code.GetMethod.IsStatic)
            { Warn("signature", "RDTranslate.Tr/Code signature changed; Range Day translation skipped."); return 0; }
            try
            {
                var callback = typeof(HideoutPostersRangeDayHooks).GetMethod(nameof(AfterTr), BindingFlags.NonPublic | BindingFlags.Static);
                harmony.Patch(tr, postfix: new HarmonyMethod(callback));
                codeProperties[assembly] = code;
                patched.Add(assembly);
                return 1;
            }
            catch (Exception ex)
            {
                Warn("patch", ex.Message);
                harmony.UnpatchSelf();
                codeProperties.Remove(assembly);
                return 0;
            }
        }

        private static void AfterTr(MethodBase __originalMethod, ref string __result)
        {
            // Harmony provides the exact static target method for this callback.
            if (!active || profiles == null || !LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(__result)) return;
            try
            {
                // Respect the upstream Range Day language selector. F12 English/French/etc.
                // must not be overridden because the game's locale is Korean.
                var assembly = __originalMethod?.DeclaringType?.Assembly;
                if (assembly == null || !codeProperties.TryGetValue(assembly, out var codeProperty)) return;
                var code = codeProperty.GetValue(null) as string;
                if (string.Equals(code, "ko", StringComparison.Ordinal))
                    __result = profiles.Translate(Profile, Channel, __result);
            }
            catch (Exception ex) { Warn("translate", ex.Message); }
        }

        private static void Warn(string id, string message)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-posters-r004-range-" + id, () => message);
        }

        internal static void Disable()
        {
            if (active) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            active = false;
            codeProperties.Clear();
            patched.Clear();
            harmony = null;
            profiles = null;
        }
    }
}
