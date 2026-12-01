using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BepInEx;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // BodyCamera 1.0.0 F8 settings menu only. Never patch BodyCamOverlay,
    // mutate BodyCamMenuText arrays, ConfigEntry keys/values, or button actions.
    internal static class BodyCameraMenuHooks
    {
        private const string AssemblyName = "BodyCamera";
        private const string PluginTypeName = "BodyCamera.Plugin";
        private const string MenuTypeName = "BodyCamera.BodyCamMenu";
        private const string PluginGuid = "BodyCamera";
        private const string PluginVersion = "1.0.0";
        private const string ProfileId = "BodyCamera";
        private const string Channel = "small_ui";
        private const BindingFlags PrivateStatic = BindingFlags.NonPublic | BindingFlags.Static;

        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static FieldInfo uiStyleField;
        private static object koreanFont;
        private static bool fontAttempted;
        [ThreadStatic] private static bool translatingThisLabel;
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
            int count = 0;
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
                // Plugin owns UnpatchSelf on its dedicated Harmony instance.
                Patched.Clear();
                owner = null;
                profiles = null;
                uiStyleField = null;
                koreanFont = null;
                fontAttempted = false;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("bodycamera-r001-load", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal))
                return 0;
            var plugin = assembly.GetType(PluginTypeName, false);
            var menu = assembly.GetType(MenuTypeName, false);
            if (plugin == null || menu == null) return 0;
            var attrs = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attrs.Length != 1 || !(attrs[0] is BepInPlugin metadata) ||
                !string.Equals(metadata.GUID, PluginGuid, StringComparison.Ordinal) ||
                !string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)) return 0;

            var text = menu.GetMethod("Text", PrivateStatic, null,
                new[] { typeof(string), typeof(float), typeof(float), typeof(float), typeof(Color), typeof(bool), typeof(bool) }, null);
            var width = menu.GetMethod("TextW", PrivateStatic, null,
                new[] { typeof(string), typeof(float), typeof(bool), typeof(bool) }, null);
            // The addon's compile-only references omit UnityEngine.TextRenderingModule.
            // Resolve BodyCamera.Style's Font and FontStyle types via GUIStyle at runtime.
            var runtimeFontType = typeof(GUIStyle).GetProperty("font")?.PropertyType;
            var style = menu.GetMethods(PrivateStatic).FirstOrDefault(method =>
            {
                if (method.Name != "Style") return false;
                var args = method.GetParameters();
                return args.Length == 4 && args[0].ParameterType == typeof(float) &&
                    runtimeFontType != null && args[1].ParameterType == runtimeFontType &&
                    args[2].ParameterType.IsEnum && args[3].ParameterType == typeof(Color);
            });
            var styleField = menu.GetField("_ui", PrivateStatic);
            if (text == null || text.ReturnType != typeof(float) ||
                width == null || width.ReturnType != typeof(float) ||
                style == null || style.ReturnType != typeof(void) ||
                styleField == null || styleField.FieldType != typeof(GUIStyle)) return 0;
            lock (Gate)
            {
                if (!enabled || owner == null || !Patched.Add(assembly)) return 0;
                try
                {
                    uiStyleField = styleField;
                    owner.Patch(text, prefix: new HarmonyMethod(typeof(BodyCameraMenuHooks), nameof(BeforeText)),
                        postfix: new HarmonyMethod(typeof(BodyCameraMenuHooks), nameof(AfterText)));
                    owner.Patch(width, prefix: new HarmonyMethod(typeof(BodyCameraMenuHooks), nameof(BeforeText)),
                        postfix: new HarmonyMethod(typeof(BodyCameraMenuHooks), nameof(AfterText)));
                    owner.Patch(style, postfix: new HarmonyMethod(typeof(BodyCameraMenuHooks), nameof(AfterStyle)));
                    return 3;
                }
                catch
                {
                    owner.UnpatchSelf();
                    Patched.Remove(assembly);
                    uiStyleField = null;
                    throw;
                }
            }
        }

        // The original string is used only as a drawing argument in these two
        // exact functions. The click handlers, list keys and enum values never change.
        private static void BeforeText(ref string s)
        {
            // Every call starts fresh, even if a previous draw threw an exception.
            translatingThisLabel = false;
            if (!enabled || profiles == null || string.IsNullOrEmpty(s)) return;
            try
            {
                if (!LocaleMode.IsKoreanCulture(LocaleMode.CurrentCulture())) return;
                var translated = profiles.Translate(ProfileId, Channel, s, LocaleMode.Korean);
                if (string.Equals(translated, s, StringComparison.Ordinal))
                    translated = TranslateFooterValue(s);
                if (string.Equals(translated, s, StringComparison.Ordinal)) return;
                // If the installed OS has no Korean glyphs, preserve source.
                if (EnsureKoreanFont())
                {
                    s = translated;
                    translatingThisLabel = true;
                }
            }
            catch (Exception ex) { Warn("bodycamera-r001-translate", ex); }
        }

        // BodyCamMenu.FooterInfo composes a display-only default summary after
        // the source strings have been selected.  Exact small_ui rows for
        // "default" cannot match these complete, runtime-generated strings.
        // Recognize only FooterInfo's two source-language layouts; preserve
        // numeric ranges, keys, separators, configuration values and data types.
        private static string TranslateFooterValue(string source)
        {
            if (string.IsNullOrEmpty(source) || profiles == null) return source;
            foreach (var original in new[] { "default", "по умолчанию" })
            {
                var localized = profiles.Translate(ProfileId, Channel, original, LocaleMode.Korean);
                if (string.Equals(original, localized, StringComparison.Ordinal)) continue;
                var scalar = original + ": ";
                if (source.StartsWith(scalar, StringComparison.Ordinal))
                    return localized + ": " + TranslateFooterScalar(source.Substring(scalar.Length));
                // For float AcceptableValueRange: "min … max  ·  default value".
                var range = "  ·  " + original + " ";
                int at = source.IndexOf(range, StringComparison.Ordinal);
                if (at >= 0)
                    return source.Substring(0, at) + "  ·  " + localized + " " + source.Substring(at + range.Length);
            }
            return source;
        }

        private static string TranslateFooterScalar(string scalar)
        {
            // Enumerated defaults are display-only; never write to BoxedValue.
            // Existing ON/OFF and Weapon entries are reused without duplicates.
            var localized = profiles.Translate(ProfileId, Channel, scalar, LocaleMode.Korean);
            return string.IsNullOrEmpty(localized) ? scalar : localized;
        }

        private static void AfterText()
        {
            translatingThisLabel = false;
        }

        // BodyCamMenu.Style is called by both Text and TextW just before CalcSize;
        // a single menu-local font therefore supplies matching display/width metrics.
        private static void AfterStyle()
        {
            if (!enabled || !translatingThisLabel || koreanFont == null) return;
            try
            {
                if (!LocaleMode.IsKoreanCulture(LocaleMode.CurrentCulture())) return;
                if (uiStyleField?.GetValue(null) is GUIStyle ui) ImguiFontCompat.SetStyleFont(ui, koreanFont);
            }
            catch (Exception ex) { Warn("bodycamera-r001-font", ex); }
        }

        private static bool EnsureKoreanFont()
        {
            if (koreanFont != null) return true;
            if (fontAttempted) return false;
            fontAttempted = true;
            try
            {
                // Unity IMGUI uses its own dynamic OS fonts, not TMP fallbacks.
                var installed = ImguiFontCompat.InstalledFontNames();
                foreach (var name in new[] { "Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "Noto Sans KR", "Arial Unicode MS" })
                {
                    // Verify installed families where the platform reports them.
                    if (installed.Length > 0 && !installed.Any(f => string.Equals(f, name, StringComparison.OrdinalIgnoreCase)))
                        continue;
                    var font = ImguiFontCompat.CreateOSFont(name, 16, true);
                    if (font == null) continue;
                    koreanFont = font;
                    return true;
                }
                return false;
            }
            catch (Exception ex) { Warn("bodycamera-r001-font-load", ex); return false; }
        }

        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce(key, () =>
                "BodyCamera menu display translation skipped: " + ex.Message);
        }
    }
}
