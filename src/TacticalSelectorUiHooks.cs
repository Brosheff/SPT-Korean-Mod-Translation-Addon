using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BepInEx;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Pappy TacticalSelector 1.2.1. Intercept only the display text passed
    // to Ui.Text; do not alter device IDs, weapon names, click events, mode
    // selection or the game's input translator. Dynamic item names are already
    // localized by the game and are deliberately left unchanged.
    internal static class TacticalSelectorUiHooks
    {
        private const string AssemblyName = "Pappy.TacticalSelector";
        private const string PluginType = "TacticalSelector.Plugin";
        private const string UiType = "TacticalSelector.Ui";
        private const string Guid = "com.pappysmokepole.tacticalselector";
        private const string Version = "1.2.1";
        private const string Channel = "small_ui";
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly Dictionary<GUIStyle, GUIStyle> StyledFonts = new Dictionary<GUIStyle, GUIStyle>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static object koreanFont;
        private static bool fontChecked;
        private static bool enabled;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null) throw new ArgumentNullException(nameof(harmony));
            if (data == null || !data.HasRules(Guid, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                owner = harmony;
                profiles = data;
                enabled = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            int result = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) result += TryPatch(assembly);
            return result;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                Patched.Clear();
                StyledFonts.Clear();
                if (koreanFont is UnityEngine.Object asset)
                {
                    try { UnityEngine.Object.Destroy(asset); }
                    catch { /* Unity teardown can already be in progress. */ }
                }
                koreanFont = null;
                fontChecked = false;
                owner = null;
                profiles = null;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("load", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            var plugin = assembly.GetType(PluginType, false);
            var ui = assembly.GetType(UiType, false);
            if (plugin == null || ui == null) return 0;
            var attrs = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attrs.Length != 1 || !(attrs[0] is BepInPlugin meta) ||
                !string.Equals(meta.GUID, Guid, StringComparison.Ordinal) ||
                !string.Equals(meta.Version.ToString(), Version, StringComparison.Ordinal)) return 0;
            var drawText = ui.GetMethod("Text", BindingFlags.Static | BindingFlags.NonPublic, null,
                new[] { typeof(Rect), typeof(string), typeof(GUIStyle), typeof(Color), typeof(float), typeof(bool) }, null);
            if (drawText == null || drawText.ReturnType != typeof(void)) return 0;
            lock (Gate)
            {
                if (!enabled || owner == null || !Patched.Add(assembly)) return 0;
                try { owner.Patch(drawText, prefix: new HarmonyMethod(typeof(TacticalSelectorUiHooks), nameof(BeforeText))); }
                catch
                {
                    owner.UnpatchSelf();
                    Patched.Remove(assembly);
                    throw;
                }
            }
            return 1;
        }

        private static void BeforeText(ref string text, ref GUIStyle st)
        {
            if (!enabled || profiles == null || string.IsNullOrEmpty(text) ||
                !LocaleMode.IsKoreanMode()) return;
            try
            {
                if (!profiles.CanTranslate(Guid, Channel, text)) return;
                var translated = profiles.Translate(Guid, Channel, text, LocaleMode.Korean);
                if (string.Equals(translated, text, StringComparison.Ordinal)) return;
                if (!PrepareKoreanStyle(st, out var replacement)) return;
                text = translated;
                st = replacement;
            }
            catch (Exception ex) { Warn("text", ex); }
        }

        // The source Ui uses Bender, whose Latin-only atlas may render Korean
        // as squares. Clone only its own GUIStyle for Korean labels and keep
        // all English and other UI styles as the original mod supplies them.
        private static bool PrepareKoreanStyle(GUIStyle original, out GUIStyle result)
        {
            result = original;
            if (original == null) return false;
            if (ImguiFontCompat.HasKoreanGlyphs(ImguiFontCompat.GetStyleFont(original))) return true;
            if (!fontChecked)
            {
                fontChecked = true;
                var names = new List<string> { "Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "Noto Sans KR", "NanumGothic" };
                foreach (var name in ImguiFontCompat.InstalledFontNames())
                    if (name.IndexOf("Gothic", StringComparison.OrdinalIgnoreCase) >= 0 ||
                        name.IndexOf("Korean", StringComparison.OrdinalIgnoreCase) >= 0 ||
                        name.IndexOf("Hangul", StringComparison.OrdinalIgnoreCase) >= 0)
                        names.Add(name);
                foreach (var name in names.Distinct(StringComparer.OrdinalIgnoreCase))
                {
                    koreanFont = ImguiFontCompat.CreateOSFont(name, 18, persist: true);
                    if (koreanFont != null) break;
                }
                if (koreanFont == null)
                    SPT.EditableTranslations.MinimalLog.WarnOnce("tactical-selector-font", () =>
                        "TacticalSelector: no Korean-capable IMGUI font; original English label retained.");
            }
            if (koreanFont == null) return false;
            if (!StyledFonts.TryGetValue(original, out var styled))
            {
                styled = new GUIStyle(original);
                ImguiFontCompat.SetStyleFont(styled, koreanFont);
                StyledFonts.Add(original, styled);
            }
            result = styled;
            return true;
        }

        private static void Warn(string stage, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("tactical-selector-" + stage, () =>
                "TacticalSelector UI translation skipped (" + stage + "): " + ex.Message);
        }
    }
}
