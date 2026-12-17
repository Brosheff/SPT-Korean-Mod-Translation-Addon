using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using HarmonyLib;
using Newtonsoft.Json.Linq;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Tarkova-Cola 4.0.2 builds its own language list in L.LoadFiles and reads it
    // from L.T/L.CfgText. Add our Korean language to THAT list after community
    // files have been loaded. No files are written into the original mod folder.
    // Missing original keys (including blank F12 descriptions) keep their original fallback.
    internal static class TarkovaColaNativeLocaleHooks
    {
        private const string PluginTypeName = "TarkovaCola.Client.Plugin";
        private const string LocaleTypeName = "TarkovaCola.Client.L";
        private const string TargetGuid = "com.tarkovacola.server";
        private const string TargetVersion = "4.0.2";
        private static readonly object Gate = new object();
        private static Harmony owner;
        private static Dictionary<string, string> korean;
        private static bool enabled;
        private static bool patched;
        private static bool researchPatched;
        private static MethodInfo researchText;
        private static Type localeType;
        private static object ownedLanguage;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, string addonRoot)
        {
            if (harmony == null || string.IsNullOrEmpty(addonRoot)) return 0;
            var file = Path.Combine(addonRoot, "native-locales", "tarkovacola", "client", "kr.json");
            if (!File.Exists(file)) return 0;
            Dictionary<string, string> texts;
            try
            {
                var root = JObject.Parse(File.ReadAllText(file));
                if ((string)root["_language"] != "한국어" || (string)root["_culture"] != "kr" ||
                    !(root["texts"] is JObject entries)) return 0;
                texts = new Dictionary<string, string>(StringComparer.Ordinal);
                foreach (var pair in entries.Properties())
                {
                    if (pair.Value.Type != JTokenType.String || string.IsNullOrEmpty(pair.Name) ||
                        string.IsNullOrWhiteSpace((string)pair.Value)) return 0;
                    texts.Add(pair.Name, (string)pair.Value);
                }
                if (texts.Count == 0) return 0;
            }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("tarkovacola-native-json", () =>
                    "Tarkova-Cola native Korean locale unavailable: " + error.Message);
                return 0;
            }
            lock (Gate)
            {
                if (enabled) return 0;
                enabled = true;
                owner = harmony;
                korean = texts;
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
                if (localeType != null && ownedLanguage != null)
                {
                    try
                    {
                        var list = localeType.GetField("_langs", BindingFlags.NonPublic | BindingFlags.Static)
                            ?.GetValue(null) as IList;
                        list?.Remove(ownedLanguage);
                    }
                    catch { /* Original mod may already be unloading. */ }
                }
                enabled = false;
                patched = false;
                researchPatched = false;
                researchText = null;
                owner = null;
                korean = null;
                localeType = null;
                ownedLanguage = null;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("tarkovacola-native-late", () =>
                    "Tarkova-Cola late language patch skipped: " + error.Message);
            }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null) return 0;
            var pluginType = assembly.GetType(PluginTypeName, false);
            if (pluginType == null) return 0;
            var metadata = pluginType.GetCustomAttributesData().FirstOrDefault(a =>
                a.AttributeType.FullName == "BepInEx.BepInPlugin" && a.ConstructorArguments.Count == 3);
            if (metadata == null ||
                !string.Equals(metadata.ConstructorArguments[0].Value as string, TargetGuid, StringComparison.Ordinal) ||
                !string.Equals(metadata.ConstructorArguments[2].Value as string, TargetVersion, StringComparison.Ordinal))
                return 0;
            var type = assembly.GetType(LocaleTypeName, false);
            var load = type?.GetMethod("LoadFiles", BindingFlags.Static | BindingFlags.NonPublic,
                null, Type.EmptyTypes, null);
            var languageType = type?.GetNestedType("Lang", BindingFlags.NonPublic);
            var list = type?.GetField("_langs", BindingFlags.Static | BindingFlags.NonPublic);
            if (load == null || load.ReturnType != typeof(void) || languageType == null || list == null ||
                languageType.GetField("Texts") == null || languageType.GetField("Culture") == null ||
                languageType.GetField("Name") == null || languageType.GetField("Code") == null)
                return 0;
            lock (Gate)
            {
                if (!enabled || patched || owner == null) return 0;
                owner.Patch(load, postfix: new HarmonyMethod(typeof(TarkovaColaNativeLocaleHooks)
                    .GetMethod(nameof(AfterLoadFiles), BindingFlags.NonPublic | BindingFlags.Static)));
                patched = true;
                localeType = type;
            }
            // The research button caches its label during MenuTaskBar.Awake. Its
            // ResearchDock.LateUpdate moves the button but never refreshes the
            // text when the language changes. Restrict the refresh to that
            // mod-owned button; do not change its callbacks or layout anchors.
            var count = 1;
            var researchDock = assembly.GetType("TarkovaCola.Client.ResearchDock", false);
            var lateUpdate = researchDock?.GetMethod("LateUpdate", BindingFlags.Instance | BindingFlags.NonPublic);
            var translate = type.GetMethod("T", BindingFlags.Static | BindingFlags.NonPublic,
                null, new[] { typeof(string) }, null);
            if (lateUpdate != null && lateUpdate.ReturnType == typeof(void) && translate != null &&
                translate.ReturnType == typeof(string))
            {
                try
                {
                    owner.Patch(lateUpdate, postfix: new HarmonyMethod(typeof(TarkovaColaNativeLocaleHooks)
                        .GetMethod(nameof(AfterResearchDockUpdate), BindingFlags.NonPublic | BindingFlags.Static)));
                    researchText = translate;
                    researchPatched = true;
                    count++;
                }
                catch (Exception error)
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("tarkovacola-research-patch", () =>
                        "Tarkova-Cola optional research button refresh unavailable: " + error.Message);
                }
            }
            // If Tarkova-Cola's Awake already ran before our plugin, its _cfg is
            // initialized. Inject for Auto/Korean right now. Do not modify a
            // ConfigEntry's stored value or its existing AcceptableValueList.
            var config = type.GetField("_cfg", BindingFlags.Static | BindingFlags.NonPublic);
            if (config?.GetValue(null) != null) InjectIfMissing();
            return count;
        }

        private static void AfterResearchDockUpdate(object __instance)
        {
            if (!enabled || !researchPatched || researchText == null ||
                !(__instance is Component dock) || dock.gameObject == null ||
                dock.gameObject.name != "TarkovaCola_Research") return;
            try
            {
                var label = dock.transform.Find("Label")?.GetComponent<TMP_Text>();
                if (label == null) return;
                var translated = researchText.Invoke(null, new object[] { "btn.research" }) as string;
                if (string.IsNullOrEmpty(translated) || translated == "btn.research" ||
                    string.Equals(label.text, translated, StringComparison.Ordinal)) return;

                // The original calculates Width from this text's preferred width.
                // Keep the source button height, positions and click action intact.
                var width = dock.GetType().GetField("Width", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (width != null && width.FieldType == typeof(float))
                {
                    var delta = label.GetPreferredValues(translated).x - label.GetPreferredValues(label.text).x;
                    width.SetValue(dock, Math.Max(24f, (float)width.GetValue(dock) + delta));
                }
                label.text = translated;
            }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("tarkovacola-research-refresh", () =>
                    "Tarkova-Cola research label refresh skipped: " + error.Message);
            }
        }

        private static void AfterLoadFiles()
        {
            // At this point original kr.json (if any) has already been loaded.
            // Never replace a community translation or change another language.
            InjectIfMissing();
        }

        private static void InjectIfMissing()
        {
            try
            {
                lock (Gate)
                {
                    if (!enabled || !patched || localeType == null || korean == null) return;
                    var list = localeType.GetField("_langs", BindingFlags.Static | BindingFlags.NonPublic)
                        ?.GetValue(null) as IList;
                    if (list == null) return;
                    var langType = localeType.GetNestedType("Lang", BindingFlags.NonPublic);
                    if (langType == null) return;
                    var code = langType.GetField("Code");
                    var culture = langType.GetField("Culture");
                    foreach (var lang in list)
                    {
                        if (string.Equals(code?.GetValue(lang) as string, "kr", StringComparison.OrdinalIgnoreCase) ||
                            string.Equals(culture?.GetValue(lang) as string, "kr", StringComparison.OrdinalIgnoreCase))
                            return;
                    }
                    var item = Activator.CreateInstance(langType, true);
                    code?.SetValue(item, "kr");
                    culture?.SetValue(item, "kr");
                    langType.GetField("Name")?.SetValue(item, "한국어");
                    langType.GetField("Texts")?.SetValue(item,
                        new Dictionary<string, string>(korean, StringComparer.Ordinal));
                    list.Add(item);
                    ownedLanguage = item;
                }
            }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("tarkovacola-native-inject", () =>
                    "Tarkova-Cola Korean language registration skipped: " + error.Message);
            }
        }
    }
}
