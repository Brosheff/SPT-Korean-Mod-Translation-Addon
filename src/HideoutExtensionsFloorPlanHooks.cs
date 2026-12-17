using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Hideout Extensions 1.5.0: floor-plan editor's displayed TMP labels only.
    // Do not translate GameObject names, saved wall/door IDs, selection, or button callbacks.
    internal static class HideoutExtensionsFloorPlanHooks
    {
        private const string AssemblyName = "HideoutExtensions";
        private const string TypeName = "HideoutExtensions.FloorPlanEditor";
        private const string ProfileId = "jrs.hideoutextensions";
        private const string Channel = "small_ui";
        private const BindingFlags Flags = BindingFlags.Static | BindingFlags.NonPublic;
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly List<WeakReference> Tracked = new List<WeakReference>();
        private static ConditionalWeakTable<TextMeshProUGUI, LabelState> states =
            new ConditionalWeakTable<TextMeshProUGUI, LabelState>();
        private static Harmony harmony;
        private static EditableProfiles profiles;
        private static FieldInfo panelField, hintField, overviewButtonField;
        private static MethodInfo tooltipSetter;
        private static WeakReference changedOverviewButton;
        private const string OverviewTooltip = "Floor plan: walls, doors and arches";
        private static bool enabled;
        private static TMP_FontAsset[] fonts;
        private static int lastFontScan = -1000;

        private sealed class LabelState
        {
            internal string Source, Applied;
            internal TMP_FontAsset OriginalFont, AppliedFont;
            internal Material OriginalMaterial;
        }

        internal static int Enable(Harmony owner, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (owner == null || data == null || !data.HasRules(ProfileId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                harmony = owner; profiles = data; enabled = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            int total = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) total += PatchAssembly(assembly);
            return total;
        }

        internal static void Disable()
        {
            if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            enabled = false;
            foreach (var weak in Tracked)
            {
                var label = weak.Target as TextMeshProUGUI;
                if (label == null || !states.TryGetValue(label, out var state)) continue;
                if (string.Equals(label.text, state.Applied, StringComparison.Ordinal)) label.text = state.Source;
                RestoreFont(label, state);
            }
            // Undo only the tooltip callback replacement owned by this hook.
            var overviewButton = changedOverviewButton?.Target;
            if (overviewButton != null && tooltipSetter != null)
            {
                try
                {
                    Func<string> original = () => OverviewTooltip;
                    SetTooltip(overviewButton, original);
                }
                catch (Exception ex) { Warn("tooltip-restore", ex); }
            }
            changedOverviewButton = null; tooltipSetter = null; overviewButtonField = null;
            Tracked.Clear();
            states = new ConditionalWeakTable<TextMeshProUGUI, LabelState>();
            Patched.Clear();
            harmony = null; profiles = null; panelField = hintField = null; fonts = null; lastFontScan = -1000;
        }

        internal static void RefreshLanguage()
        {
            if (!enabled) return;
            for (int n = Tracked.Count - 1; n >= 0; n--)
            {
                var label = Tracked[n].Target as TextMeshProUGUI;
                if (label == null) { Tracked.RemoveAt(n); continue; }
                if (!states.TryGetValue(label, out var state)) continue;
                if (label.text != state.Applied && label.text != state.Source) continue;
                try { Apply(label, state.Source); }
                catch (Exception ex) { Warn("refresh", ex); }
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex) { Warn("load", ex); }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null || assembly.GetName().Name != AssemblyName) return 0;
            lock (Gate)
            {
                if (!enabled || Patched.Contains(assembly)) return 0;
                var target = assembly.GetType(TypeName, false);
                var makeUi = target?.GetMethod("MakeUi", Flags, null, Type.EmptyTypes, null);
                var hint = target?.GetMethod("Hint", Flags, null, Type.EmptyTypes, null);
                var panel = target?.GetField("panel", Flags);
                var entry = target?.GetMethod("Entry", Flags, null, new[] { typeof(bool) }, null);
                var overviewButton = target?.GetField("button", Flags);
                var label = target?.GetField("hint", Flags);
                if (makeUi == null || makeUi.ReturnType != typeof(void) ||
                    hint == null || hint.ReturnType != typeof(void) ||
                    panel?.FieldType != typeof(RectTransform) ||
                    label?.FieldType != typeof(TextMeshProUGUI))
                {
                    Warn("signature", new MissingMemberException("FloorPlanEditor.MakeUi/Hint/panel/hint changed"));
                    return 0;
                }
                var installed = new List<MethodInfo>();
                try
                {
                    harmony.Patch(makeUi, postfix: new HarmonyMethod(typeof(HideoutExtensionsFloorPlanHooks), nameof(AfterMakeUi)));
                    installed.Add(makeUi);
                    harmony.Patch(hint, postfix: new HarmonyMethod(typeof(HideoutExtensionsFloorPlanHooks), nameof(AfterHint)));
                    installed.Add(hint);
                    panelField = panel; hintField = label;
                    // The overview button's tooltip uses a separate callback, not a TMP panel label.
                    // Keep this optional so a missing UI callback never disables MakeUi/Hint.
                    if (entry != null && entry.ReturnType == typeof(void) && overviewButton != null)
                    {
                        var setTooltip = overviewButton.FieldType.GetMethods(
                            BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)
                            .FirstOrDefault(m =>
                            {
                                if (m.Name != "SetTooltipMessages") return false;
                                var pars = m.GetParameters();
                                return pars.Length >= 2 && pars[0].ParameterType == typeof(Func<string>) &&
                                    pars[1].ParameterType == typeof(Func<string>) &&
                                    pars.Skip(2).All(p => p.IsOptional);
                            });
                        if (setTooltip != null)
                        {
                            try
                            {
                                harmony.Patch(entry, postfix: new HarmonyMethod(typeof(HideoutExtensionsFloorPlanHooks), nameof(AfterEntry)));
                                installed.Add(entry); overviewButtonField = overviewButton; tooltipSetter = setTooltip;
                            }
                            catch (Exception ex) { Warn("overview-tooltip", ex); }
                        }
                    }
                    Patched.Add(assembly);
                    return installed.Count;
                }
                catch (Exception ex)
                {
                    foreach (var method in installed)
                        try { harmony.Unpatch(method, HarmonyPatchType.Postfix, harmony.Id); } catch { }
                    Warn("patch", ex);
                    return 0;
                }
            }
        }

        // The source has already attached its Button.onClick listeners before this postfix.
        // Only existing TextMeshProUGUI.text is changed; neither RectTransform names nor actions change.
        private static void AfterMakeUi()
        {
            if (!enabled) return;
            try
            {
                var panel = panelField?.GetValue(null) as RectTransform;
                if (panel == null) return;
                foreach (var label in panel.GetComponentsInChildren<TextMeshProUGUI>(true))
                    if (label != null) Apply(label, label.text);
            }
            catch (Exception ex) { Warn("panel", ex); }
        }

        // Hint() overwrites the complete status text on every state change. Translate the final text
        // after it is written, preserving its rich text tags and dynamic numerical values.
        private static void AfterHint()
        {
            if (!enabled) return;
            try
            {
                var label = hintField?.GetValue(null) as TextMeshProUGUI;
                if (label != null) Apply(label, label.text);
            }
            catch (Exception ex) { Warn("hint", ex); }
        }

        private static void SetTooltip(object button, Func<string> caption)
        {
            var pars = tooltipSetter.GetParameters();
            var args = new object[pars.Length];
            args[0] = caption; args[1] = caption;
            for (int i = 2; i < args.Length; i++) args[i] = Type.Missing;
            tooltipSetter.Invoke(button, args);
        }

        // Entry() creates a separate overview ComplementaryButton, whose tooltip is not TMP text.
        // The original has two callbacks both returning this same exact English text.
        // Keep the callbacks dynamic so Korean/English switching does not change button behaviour.
        private static void AfterEntry()
        {
            if (!enabled || overviewButtonField == null || tooltipSetter == null) return;
            try
            {
                var button = overviewButtonField.GetValue(null);
                if (button == null || ReferenceEquals(changedOverviewButton?.Target, button)) return;
                Func<string> caption = () => enabled && LocaleMode.IsKoreanMode() && profiles != null
                    ? profiles.Translate(ProfileId, Channel, OverviewTooltip) : OverviewTooltip;
                SetTooltip(button, caption);
                changedOverviewButton = new WeakReference(button);
            }
            catch (Exception ex) { Warn("overview-tooltip", ex); }
        }

        private static void Apply(TextMeshProUGUI label, string source)
        {
            if (label == null || string.IsNullOrEmpty(source)) return;
            if (!states.TryGetValue(label, out var state))
            {
                state = new LabelState();
                states.Add(label, state);
                Tracked.Add(new WeakReference(label));
            }
            state.Source = source;
            state.Applied = LocaleMode.IsKoreanMode() ? profiles.Translate(ProfileId, Channel, source) : source;
            if (label.text != state.Applied) label.text = state.Applied;
            if (LocaleMode.IsKoreanMode()) EnsureFont(label, state);
            else RestoreFont(label, state);
        }

        private static bool SupportsHangul(TMP_FontAsset font, string text)
        {
            if (font == null || font.material == null) return false;
            bool inTag = false;
            foreach (char c in text)
            {
                if (c == '<') { inTag = true; continue; }
                if (inTag) { if (c == '>') inTag = false; continue; }
                if ((c >= '\uac00' && c <= '\ud7a3' || c >= '\u3130' && c <= '\u318f' ||
                     c >= '\u1100' && c <= '\u11ff') && !font.HasCharacter(c)) return false;
            }
            return true;
        }

        private static void EnsureFont(TextMeshProUGUI label, LabelState state)
        {
            if (SupportsHangul(label.font, label.text) || !label.text.Any(c => c >= '\uac00' && c <= '\ud7a3')) return;
            if (fonts == null || Time.frameCount - lastFontScan >= 300)
            {
                fonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>(); lastFontScan = Time.frameCount;
            }
            foreach (var font in fonts ?? new TMP_FontAsset[0])
            {
                if (!SupportsHangul(font, label.text)) continue;
                if (state.OriginalFont == null)
                {
                    state.OriginalFont = label.font;
                    state.OriginalMaterial = label.fontSharedMaterial;
                }
                label.font = font; state.AppliedFont = font;
                return;
            }
            Warn("font", new InvalidOperationException("No loaded TMP font supports the floor-plan label"));
        }

        private static void RestoreFont(TextMeshProUGUI label, LabelState state)
        {
            if (state.AppliedFont != null && label.font == state.AppliedFont && state.OriginalFont != null)
            {
                label.font = state.OriginalFont;
                if (state.OriginalMaterial != null) label.fontSharedMaterial = state.OriginalMaterial;
            }
            state.OriginalFont = state.AppliedFont = null; state.OriginalMaterial = null;
        }

        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("he-floor-plan:" + key,
                () => "Hideout Extensions floor-plan display translation skipped: " + ex.Message);
        }
    }
}
