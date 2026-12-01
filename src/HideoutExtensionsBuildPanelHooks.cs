using System;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Hideout Extensions 1.1.0 — overview construction panel ONLY (HE-01/02/03).
    // Its server SpotInfo/lock state, original Panel.Refresh, buttons and click handlers stay untouched.
    // The upstream constructor writes CLOSE once; Refresh writes body/BUILD after each 0.5s tick.
    internal static class HideoutExtensionsBuildPanelHooks
    {
        private const string AssemblyName = "HideoutExtensions";
        private const string PanelTypeName = "HideoutExtensions.OverviewIcons+Panel";
        private const string ProfileId = "jrs.hideoutextensions";
        private const string Channel = "small_ui";
        private const BindingFlags InstanceFields = BindingFlags.Instance | BindingFlags.NonPublic;
        private const string TitleStart = "<b><size=120%>";
        private const string TitleEnd = "</size></b>";
        private const string DescriptionStart = "<color=#a8a69a>";
        private const string LockedStart = "<color=#c9705f>";
        private const string ColorEnd = "</color>";
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly List<WeakReference> LiveLabels = new List<WeakReference>();
        private static ConditionalWeakTable<TextMeshProUGUI, LabelState> labelStates =
            new ConditionalWeakTable<TextMeshProUGUI, LabelState>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static FieldInfo panelRectField, bodyField, buildLabelField;
        private static bool enabled, listening;
        private static TMP_FontAsset[] availableFonts;
        private static int lastFontScanFrame = -300;

        private enum LabelKind { Body, Build, Close }

        private sealed class LabelState
        {
            internal LabelKind Kind;
            internal string Source, Applied;
            internal TMP_FontAsset OriginalFont, AppliedFont;
            internal Material OriginalMaterial;
        }

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(ProfileId, Channel))
            {
                Warn("profile", "Expected Hideout Extensions small_ui profile is missing; panel hook not installed.");
                return 0;
            }
            lock (Gate)
            {
                if (enabled) return 0;
                owner = harmony;
                profiles = data;
                enabled = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
                listening = true;
            }
            int installed = 0;
            foreach (var assembly in assemblies ?? new Assembly[0])
                installed += PatchAssembly(assembly);
            if (installed == 0) Warn("not-found", "Construction panel hook is pending HideoutExtensions assembly load (or its audited signature does not match).");
            return installed;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                enabled = false;
                if (listening) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                listening = false;
                // Do not overwrite labels changed since our last write.
                foreach (var weak in LiveLabels)
                {
                    var label = weak.Target as TextMeshProUGUI;
                    if (label == null || !labelStates.TryGetValue(label, out var state)) continue;
                    if (string.Equals(label.text, state.Applied, StringComparison.Ordinal)) label.text = state.Source;
                    RestoreFont(label, state);
                }
                LiveLabels.Clear();
                labelStates = new ConditionalWeakTable<TextMeshProUGUI, LabelState>();
                Patched.Clear();
                panelRectField = bodyField = buildLabelField = null;
                owner = null;
                profiles = null;
                availableFonts = null;
                lastFontScanFrame = -300;
            }
        }

        internal static void RefreshLanguage()
        {
            if (!enabled) return;
            // No global TMP search. Only living labels made by the identified Panel are tracked.
            for (int i = LiveLabels.Count - 1; i >= 0; i--)
            {
                var label = LiveLabels[i].Target as TextMeshProUGUI;
                if (label == null) { LiveLabels.RemoveAt(i); continue; }
                if (!labelStates.TryGetValue(label, out var state)) continue;
                if (!string.Equals(label.text, state.Applied, StringComparison.Ordinal) &&
                    !string.Equals(label.text, state.Source, StringComparison.Ordinal)) continue;
                try { Apply(label, state.Source, state.Kind); }
                catch (Exception ex) { Warn("refresh", ex.Message); }
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs e)
        {
            try { PatchAssembly(e.LoadedAssembly); }
            catch (Exception ex) { Warn("assembly-load", ex.Message); }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            lock (Gate)
            {
                if (!enabled || Patched.Contains(assembly)) return 0;
                var panel = assembly.GetType(PanelTypeName, false);
                if (panel == null) { Warn("type", PanelTypeName + " was not found."); return 0; }
                var constructor = panel.GetConstructor(InstanceFields | BindingFlags.Public, null, Type.EmptyTypes, null);
                var refresh = panel.GetMethod("Refresh", InstanceFields | BindingFlags.Public, null, Type.EmptyTypes, null);
                var rect = panel.GetField("rect", InstanceFields);
                var body = panel.GetField("body", InstanceFields);
                var build = panel.GetField("buildLabel", InstanceFields);
                if (constructor == null || refresh == null || refresh.ReturnType != typeof(void) ||
                    rect?.FieldType != typeof(RectTransform) ||
                    body?.FieldType != typeof(TextMeshProUGUI) || build?.FieldType != typeof(TextMeshProUGUI))
                {
                    Warn("signature", "Hideout Extensions 1.1.0 Panel constructor/Refresh/label fields do not match.");
                    return 0;
                }
                // These are one atomic display family. On failure do not mark as patched.
                bool constructorInstalled = false;
                try
                {
                    owner.Patch(constructor, postfix: new HarmonyMethod(typeof(HideoutExtensionsBuildPanelHooks), nameof(AfterConstructor)));
                    constructorInstalled = true;
                    owner.Patch(refresh, postfix: new HarmonyMethod(typeof(HideoutExtensionsBuildPanelHooks), nameof(AfterRefresh)));
                    panelRectField = rect;
                    bodyField = body;
                    buildLabelField = build;
                    Patched.Add(assembly);
                    return 2;
                }
                catch (Exception ex)
                {
                    if (constructorInstalled) try { owner.Unpatch(constructor, HarmonyPatchType.Postfix, owner.Id); } catch { }
                    Warn("install", ex.Message);
                    return 0;
                }
            }
        }

        private static void AfterConstructor(object __instance)
        {
            try { ApplyClose(__instance); }
            catch (Exception ex) { Warn("close-constructor", ex.Message); }
        }

        private static void AfterRefresh(object __instance)
        {
            if (!enabled || __instance == null) return;
            // Isolate each label: a missing font or one unexpected line cannot suppress BUILD/CLOSE.
            try
            {
                var body = bodyField?.GetValue(__instance) as TextMeshProUGUI;
                if (body != null) Apply(body, body.text, LabelKind.Body);
            }
            catch (Exception ex) { Warn("body", ex.Message); }
            try
            {
                var build = buildLabelField?.GetValue(__instance) as TextMeshProUGUI;
                if (build != null) Apply(build, build.text, LabelKind.Build);
            }
            catch (Exception ex) { Warn("build", ex.Message); }
            try { ApplyClose(__instance); }
            catch (Exception ex) { Warn("close-refresh", ex.Message); }
            try { ResizeForBody(__instance); }
            catch (Exception ex) { Warn("layout", ex.Message); }
        }

        private static void ApplyClose(object panel)
        {
            var root = panelRectField?.GetValue(panel) as RectTransform;
            var closeTransform = root == null ? null : root.Find("Close/Label");
            var close = closeTransform == null ? null : closeTransform.GetComponent<TextMeshProUGUI>();
            if (close == null) { Warn("close-label", "Panel.Close/Label is unavailable."); return; }
            if (labelStates.TryGetValue(close, out var existing) &&
                (string.Equals(close.text, existing.Applied, StringComparison.Ordinal) ||
                 string.Equals(close.text, existing.Source, StringComparison.Ordinal)))
                Apply(close, existing.Source, LabelKind.Close);
            else Apply(close, close.text, LabelKind.Close);
        }

        private static void Apply(TextMeshProUGUI label, string source, LabelKind kind)
        {
            if (label == null || source == null || profiles == null) return;
            string translated = kind == LabelKind.Body ? TranslateBody(source) : profiles.Translate(ProfileId, Channel, source);
            if (!labelStates.TryGetValue(label, out var state))
            {
                state = new LabelState();
                labelStates.Add(label, state);
                LiveLabels.Add(new WeakReference(label));
            }
            state.Kind = kind;
            state.Source = source;
            state.Applied = translated ?? source;
            if (!string.Equals(label.text, state.Applied, StringComparison.Ordinal)) label.text = state.Applied;
            if (LocaleMode.IsKoreanMode()) EnsureFont(label, state);
            else RestoreFont(label, state);
        }

        private static string TranslateBody(string source)
        {
            if (!LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(source)) return source;
            var lines = source.Split('\n');
            bool changed = false;
            for (int i = 0; i < lines.Length; ++i)
            {
                string line = lines[i];
                string result = line;
                if (line.StartsWith(TitleStart, StringComparison.Ordinal) && line.EndsWith(TitleEnd, StringComparison.Ordinal))
                    result = TranslateWrapped(line, TitleStart, TitleEnd);
                else if (line.StartsWith(DescriptionStart, StringComparison.Ordinal) && line.EndsWith(ColorEnd, StringComparison.Ordinal))
                    result = TranslateWrapped(line, DescriptionStart, ColorEnd);
                else if (line.StartsWith(LockedStart + "Locked: ", StringComparison.Ordinal) && line.EndsWith(ColorEnd, StringComparison.Ordinal))
                    result = TranslateWrapped(line, LockedStart, ColorEnd);
                else if (line.StartsWith("Build time: ", StringComparison.Ordinal) ||
                         line == "Being built" || line.StartsWith("Being built: ", StringComparison.Ordinal))
                    result = profiles.Translate(ProfileId, Channel, line);
                // Item name/quantity/color lines and unknown future upstream lines stay byte-for-byte unchanged.
                if (!string.Equals(line, result, StringComparison.Ordinal)) { lines[i] = result; changed = true; }
            }
            return changed ? string.Join("\n", lines) : source;
        }

        private static string TranslateWrapped(string line, string prefix, string suffix)
        {
            var raw = line.Substring(prefix.Length, line.Length - prefix.Length - suffix.Length);
            var localized = profiles.Translate(ProfileId, Channel, raw);
            return string.Equals(raw, localized, StringComparison.Ordinal) ? line : prefix + localized + suffix;
        }

        private static void ResizeForBody(object panel)
        {
            var rect = panelRectField?.GetValue(panel) as RectTransform;
            var body = bodyField?.GetValue(panel) as TextMeshProUGUI;
            if (rect == null || body == null || !rect.gameObject.activeInHierarchy) return;
            // Upstream keeps the panel at 300px while its material rows can grow indefinitely.
            // Preserve the original 58px bottom (buttons) and 14px top margins.
            float textWidth = Mathf.Max(1f, rect.rect.width - 32f);
            float preferred = body.GetPreferredValues(body.text, textWidth, Mathf.Infinity).y;
            if (float.IsNaN(preferred) || float.IsInfinity(preferred)) return;
            float desired = Mathf.Max(300f, Mathf.Ceil(preferred + 58f + 14f + 12f));
            if (Mathf.Abs(rect.sizeDelta.y - desired) > 1f)
                rect.sizeDelta = new Vector2(rect.sizeDelta.x, desired);
            // This is an overlay in screen coordinates; keep buttons and title on-screen when possible.
            if (Screen.width > 0 && Screen.height > 0)
            {
                var position = rect.position;
                float width = rect.rect.width;
                if (Screen.width > width + 16f)
                    position.x = Mathf.Clamp(position.x, 8f, Screen.width - width - 8f);
                if (Screen.height > desired + 16f)
                    position.y = Mathf.Clamp(position.y, desired * .5f + 8f, Screen.height - desired * .5f - 8f);
                rect.position = position;
            }
        }

        private static bool ContainsHangul(string text)
        {
            if (text == null) return false;
            foreach (char c in text)
                if (c >= '\uac00' && c <= '\ud7a3' || c >= '\u3130' && c <= '\u318f' || c >= '\u1100' && c <= '\u11ff') return true;
            return false;
        }

        private static bool SupportsHangul(TMP_FontAsset font, string text)
        {
            if (font == null || font.material == null) return false;
            bool inTag = false;
            foreach (char c in text)
            {
                if (c == '<') { inTag = true; continue; }
                if (inTag) { if (c == '>') inTag = false; continue; }
                if ((c >= '\uac00' && c <= '\ud7a3' || c >= '\u3130' && c <= '\u318f' || c >= '\u1100' && c <= '\u11ff') && !font.HasCharacter(c))
                    return false;
            }
            return true;
        }

        private static void EnsureFont(TextMeshProUGUI label, LabelState state)
        {
            if (!ContainsHangul(label.text) || SupportsHangul(label.font, label.text)) return;
            if (availableFonts == null || Time.frameCount - lastFontScanFrame >= 300)
            {
                availableFonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
                lastFontScanFrame = Time.frameCount;
            }
            foreach (var font in availableFonts ?? new TMP_FontAsset[0])
            {
                if (font == null || !SupportsHangul(font, label.text)) continue;
                if (state.OriginalFont == null) { state.OriginalFont = label.font; state.OriginalMaterial = label.fontSharedMaterial; }
                label.font = font;
                state.AppliedFont = font;
                return;
            }
            Warn("font", "No loaded TMP font has the required Korean glyphs for the construction panel.");
        }

        private static void RestoreFont(TextMeshProUGUI label, LabelState state)
        {
            if (state.AppliedFont != null && label.font == state.AppliedFont && state.OriginalFont != null)
            {
                label.font = state.OriginalFont;
                if (state.OriginalMaterial != null) label.fontSharedMaterial = state.OriginalMaterial;
            }
            state.OriginalFont = state.AppliedFont = null;
            state.OriginalMaterial = null;
        }

        private static void Warn(string reason, string message)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-extensions-panel:" + reason,
                () => "Hideout Extensions panel: " + message);
        }
    }
}
