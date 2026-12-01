using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BepInEx;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Improved Tab UI 1.0.0: reuse its own Korean localization for kr-en, and
    // translate only the one hard-coded navigator title. No tab IDs, saved
    // settings, input actions, layout, or other plugins are modified.
    internal static class ImprovedTabUiHooks
    {
        private const string PluginGuid = "com.hj.improvedtabui";
        private const string PluginVersion = "1.0.0";
        private const string AssemblyName = "ImprovedTabUI";
        private const string PluginTypeName = "ImprovedTabUI.Plugin";
        private const string UiTextTypeName = "ImprovedTabUI.UI.UiText";
        private const string WindowTypeName = "ImprovedTabUI.UI.NavigatorWindow";
        private const string ProfileId = "com.hj.improvedtabui";
        private const string Channel = "small_ui";
        private const string TitleSource = "TAB NAVIGATOR";

        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static string[] english;
        private static string[] korean;
        private static bool enabled;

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
            var count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>())
                count += TryPatch(assembly);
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
                english = null;
                korean = null;
                Patched.Clear();
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("improved-tab-r003-late", () =>
                    "Improved Tab UI optional language hook skipped: " + ex.Message);
            }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null ||
                !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            var plugin = assembly.GetType(PluginTypeName, false);
            var nativeText = assembly.GetType(UiTextTypeName, false);
            var window = assembly.GetType(WindowTypeName, false);
            if (plugin == null || nativeText == null || window == null) return 0;
            var attrs = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attrs.Length != 1 || !(attrs[0] is BepInPlugin metadata) ||
                !string.Equals(metadata.GUID, PluginGuid, StringComparison.Ordinal) ||
                !string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)) return 0;

            const BindingFlags staticFlags = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
            const BindingFlags instanceFlags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
            var getter = nativeText.GetMethod("Get", staticFlags, null, new[] { typeof(int) }, null);
            var build = window.GetMethod("BuildHeader", instanceFlags, null,
                new[] { typeof(RectTransform) }, null);
            var refresh = window.GetMethod("ApplyLanguage", instanceFlags, null, Type.EmptyTypes, null);
            var languageField = nativeText.GetField("Languages", staticFlags);
            if (getter == null || !getter.IsStatic || getter.ReturnType != typeof(string) ||
                build == null || build.IsStatic || build.ReturnType != typeof(void) ||
                refresh == null || refresh.IsStatic || refresh.ReturnType != typeof(void) ||
                languageField == null || !languageField.IsStatic) return 0;

            // Refer to the original author's complete kr/en arrays instead of
            // copying all 15 strings into a second catalog. Fail closed when
            // the source layout does not match version 1.0.0.
            var catalog = languageField.GetValue(null) as IDictionary;
            var sourceEnglish = catalog?["en"] as string[];
            var sourceKorean = catalog?["kr"] as string[];
            if (sourceEnglish == null || sourceKorean == null ||
                sourceEnglish.Length != 15 || sourceKorean.Length != 15) return 0;

            lock (Gate)
            {
                if (!enabled || owner == null || !Patched.Add(assembly)) return 0;
                try
                {
                    english = sourceEnglish;
                    korean = sourceKorean;
                    owner.Patch(getter, postfix: new HarmonyMethod(typeof(ImprovedTabUiHooks), nameof(AfterGet)));
                    owner.Patch(build, postfix: new HarmonyMethod(typeof(ImprovedTabUiHooks), nameof(AfterHeader)));
                    owner.Patch(refresh, postfix: new HarmonyMethod(typeof(ImprovedTabUiHooks), nameof(AfterHeader)));
                }
                catch
                {
                    // A failure after the first Patch must not leave one or two
                    // untracked postfixes installed. This Harmony owner is
                    // reserved exclusively for Improved Tab UI.
                    owner.UnpatchSelf();
                    Patched.Remove(assembly);
                    english = null;
                    korean = null;
                    throw;
                }
            }
            return 3;
        }

        private static void AfterGet(int __0, ref string __result)
        {
            if (!enabled || english == null || korean == null ||
                __0 < 0 || __0 >= english.Length ||
                !string.Equals(__result, english[__0], StringComparison.Ordinal)) return;
            try
            {
                // The upstream helper does not have a kr-en dictionary entry.
                // Keep its ordinary kr and all other languages unmodified.
                if (string.Equals(LocaleMode.Refresh(), LocaleMode.Bilingual, StringComparison.OrdinalIgnoreCase))
                    __result = korean[__0];
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("improved-tab-r003-culture", () =>
                    "Improved Tab UI native Korean lookup skipped: " + ex.Message);
            }
        }

        private static void AfterHeader(Component __instance)
        {
            if (!enabled || profiles == null || __instance == null) return;
            try
            {
                // BuildHeader creates Body/Header/Title exactly once. The source
                // ApplyLanguage updates other labels but never this title.
                var titleTransform = __instance.transform.Find("Body/Header/Title");
                var title = titleTransform == null ? null : titleTransform.GetComponent<TextMeshProUGUI>();
                if (title == null) return;
                var translated = profiles.Translate(ProfileId, Channel, TitleSource, LocaleMode.Korean);
                if (string.IsNullOrEmpty(translated) ||
                    (!string.Equals(title.text, TitleSource, StringComparison.Ordinal) &&
                     !string.Equals(title.text, translated, StringComparison.Ordinal))) return;

                var culture = LocaleMode.Refresh();
                title.text = LocaleMode.IsKoreanCulture(culture) ? translated : TitleSource;
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("improved-tab-r003-title", () =>
                    "Improved Tab UI navigator title translation skipped: " + ex.Message);
            }
        }
    }
}
