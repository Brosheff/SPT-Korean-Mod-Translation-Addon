using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Hideout Extensions 1.1.0: interaction entries, mover hint, overview icon countdown.
    // Only the mod's exact source methods are patched. No interactive Action, area pose,
    // save key, server rule, or object's Name/Id is changed.
    internal static class HideoutExtensionsInteractionMoverHooks
    {
        private const string AssemblyName = "HideoutExtensions";
        private const string ModId = "jrs.hideoutextensions";
        private const string Channel = "small_ui";
        private const BindingFlags Flags = BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static bool enabled, listening;
        private static FieldInfo hintField, iconsField;
        private static WeakReference hintLabel;
        private static string hintSource, hintApplied;
        private static TMP_FontAsset originalHintFont, appliedHintFont;
        private static Material originalHintMaterial;
        private static TMP_FontAsset[] fonts;
        // Overview countdown labels use the game's icon font; it is not guaranteed
        // to contain Hangul. Track only labels created by Hideout Extensions.
        private sealed class IconLabelState
        {
            internal string Source, Applied;
            internal TMP_FontAsset OriginalFont, AppliedFont;
            internal Material OriginalMaterial;
        }
        private static ConditionalWeakTable<TextMeshProUGUI, IconLabelState> iconStates =
            new ConditionalWeakTable<TextMeshProUGUI, IconLabelState>();
        private static readonly List<WeakReference> trackedIconLabels = new List<WeakReference>();

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(ModId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                owner = patcher;
                profiles = data;
                enabled = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
                listening = true;
            }
            int count = 0;
            foreach (Assembly assembly in assemblies ?? Enumerable.Empty<Assembly>()) count += PatchAssembly(assembly);
            if (count == 0) Warn("not-found", "interaction/mover methods are pending or do not match the 1.1.0 source signature.");
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                enabled = false;
                if (listening) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                listening = false;
                RestoreHint();
                RestoreOverviewLabels();
                iconStates = new ConditionalWeakTable<TextMeshProUGUI, IconLabelState>();
                trackedIconLabels.Clear();
                hintLabel = null;
                hintSource = hintApplied = null;
                hintField = iconsField = null;
                fonts = null;
                profiles = null;
                owner = null;
                Patched.Clear();
            }
        }

        internal static void RefreshLanguage()
        {
            if (!enabled) return;
            RefreshOverviewLabels();
            try
            {
                var label = hintLabel?.Target as TextMeshProUGUI;
                if (label == null || string.IsNullOrEmpty(hintSource)) return;
                if (label.text != hintApplied && label.text != hintSource) return;
                ApplyHint(label, hintSource);
            }
            catch (Exception ex) { Warn("refresh", ex.Message); }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex) { Warn("assembly", ex.Message); }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null || assembly.GetName().Name != AssemblyName) return 0;
            lock (Gate)
            {
                if (!enabled || Patched.Contains(assembly)) return 0;
                Type interaction = assembly.GetType("HideoutExtensions.Interaction", false);
                Type mover = assembly.GetType("HideoutExtensions.AreaMover", false);
                Type overview = assembly.GetType("HideoutExtensions.OverviewIcons", false);
                var methodFor = interaction?.GetMethods(Flags).SingleOrDefault(m => m.Name == "For" &&
                    m.IsStatic && m.GetParameters().Length == 2 && m.ReturnType.Name == "AvailableInteractionState");
                var methodBlock = mover?.GetMethods(Flags).SingleOrDefault(m => m.Name == "Block" &&
                    m.IsStatic && m.ReturnType == typeof(void) && m.GetParameters().Length == 2 &&
                    m.GetParameters()[1].ParameterType == typeof(string));
                var methodTick = overview?.GetMethods(Flags).SingleOrDefault(m => m.Name == "Tick" &&
                    m.IsStatic && m.ReturnType == typeof(void) && m.GetParameters().Length == 2);
                var hint = mover?.GetField("hint", Flags);
                var icons = overview?.GetField("icons", Flags);
                if (methodFor == null || methodBlock == null || methodTick == null ||
                    hint?.FieldType != typeof(TextMeshProUGUI) || icons == null)
                {
                    Warn("signature", "Interaction.For, AreaMover.Block/hint or OverviewIcons.Tick/icons did not match the original source.");
                    return 0;
                }
                var installed = new List<MethodBase>();
                try
                {
                    owner.Patch(methodFor, postfix: new HarmonyMethod(typeof(HideoutExtensionsInteractionMoverHooks), nameof(AfterInteraction)));
                    installed.Add(methodFor);
                    owner.Patch(methodBlock, postfix: new HarmonyMethod(typeof(HideoutExtensionsInteractionMoverHooks), nameof(AfterBlock)));
                    installed.Add(methodBlock);
                    owner.Patch(methodTick, postfix: new HarmonyMethod(typeof(HideoutExtensionsInteractionMoverHooks), nameof(AfterOverviewTick)));
                    installed.Add(methodTick);
                    hintField = hint;
                    iconsField = icons;
                    Patched.Add(assembly);
                    return installed.Count;
                }
                catch (Exception ex)
                {
                    foreach (MethodBase method in installed)
                        try { owner.Unpatch(method, HarmonyPatchType.Postfix, owner.Id); }
                        catch { }
                    Warn("install", ex.Message);
                    return 0;
                }
            }
        }

        private static void AfterInteraction(object __result)
        {
            if (!enabled || __result == null || !LocaleMode.IsKoreanMode()) return;
            try
            {
                Type type = __result.GetType();
                object actions = type.GetField("Actions", Flags)?.GetValue(__result) ??
                                 type.GetProperty("Actions", Flags)?.GetValue(__result, null);
                if (!(actions is IList list)) { Warn("actions", "AvailableInteractionState.Actions is not an IList."); return; }
                for (int i = 0; i < list.Count; i++)
                {
                    object entry = list[i];
                    if (entry == null) continue;
                    Type entryType = entry.GetType();
                    FieldInfo field = entryType.GetField("Name", Flags);
                    PropertyInfo property = field == null ? entryType.GetProperty("Name", Flags) : null;
                    string source = field != null ? field.GetValue(entry) as string : property?.GetValue(entry, null) as string;
                    if (string.IsNullOrEmpty(source)) continue;
                    string translated = profiles.Translate(ModId, Channel, source);
                    if (translated == source) continue;
                    if (field != null) field.SetValue(entry, translated);
                    else if (property != null && property.CanWrite) property.SetValue(entry, translated, null);
                    else continue;
                    // If InteractionAction is a value type, the modified boxed copy must be put back.
                    if (entryType.IsValueType) list[i] = entry;
                }
            }
            catch (Exception ex) { Warn("interaction", ex.Message); }
        }

        private static void AfterBlock()
        {
            if (!enabled) return;
            try
            {
                var label = hintField?.GetValue(null) as TextMeshProUGUI;
                if (label != null) ApplyHint(label, label.text);
            }
            catch (Exception ex) { Warn("mover-hint", ex.Message); }
        }

        private static void ApplyHint(TextMeshProUGUI label, string source)
        {
            if (label == null || source == null || profiles == null) return;
            if (hintLabel == null || hintLabel.Target != (object)label)
            {
                RestoreHint();
                hintLabel = new WeakReference(label);
                originalHintFont = label.font;
                originalHintMaterial = label.fontSharedMaterial;
                appliedHintFont = null;
            }
            hintSource = source;
            hintApplied = profiles.Translate(ModId, Channel, source);
            if (label.text != hintApplied) label.text = hintApplied;
            if (LocaleMode.IsKoreanMode()) EnsureHintFont(label);
            else RestoreHintFont(label);
        }

        private static void RestoreHint()
        {
            var label = hintLabel?.Target as TextMeshProUGUI;
            if (label == null) return;
            if (label.text == hintApplied) label.text = hintSource;
            RestoreHintFont(label);
        }

        private static void RestoreHintFont(TextMeshProUGUI label)
        {
            if (label != null && appliedHintFont != null && label.font == appliedHintFont && originalHintFont != null)
            {
                label.font = originalHintFont;
                if (originalHintMaterial != null) label.fontSharedMaterial = originalHintMaterial;
            }
            appliedHintFont = null;
        }

        private static void EnsureHintFont(TextMeshProUGUI label)
        {
            if (label == null || !NeedsHangulFont(label.font, label.text)) return;
            if (fonts == null) fonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
            foreach (var font in fonts ?? new TMP_FontAsset[0])
            {
                if (font == null || font.material == null || NeedsHangulFont(font, label.text)) continue;
                label.font = font;
                appliedHintFont = font;
                return;
            }
            Warn("font", "No loaded font can render the Korean mover hint.");
        }

        private static bool NeedsHangulFont(TMP_FontAsset font, string text)
        {
            bool inTag = false;
            foreach (char c in text ?? string.Empty)
            {
                if (c == '<') { inTag = true; continue; }
                if (inTag) { if (c == '>') inTag = false; continue; }
                if ((c >= '\uac00' && c <= '\ud7a3') && (font == null || !font.HasCharacter(c))) return true;
            }
            return false;
        }

        private static void AfterOverviewTick()
        {
            if (!enabled) return;
            try
            {
                object icons = iconsField?.GetValue(null);
                if (!(icons is IDictionary dictionary)) return;
                bool korean = LocaleMode.IsKoreanMode();
                foreach (DictionaryEntry pair in dictionary)
                {
                    object icon = pair.Value;
                    if (icon == null) continue;
                    var label = icon.GetType().GetField("Label", Flags)?.GetValue(icon) as TextMeshProUGUI;
                    if (label == null) continue;
                    if (!korean || string.IsNullOrEmpty(label.text))
                    {
                        RestoreIconLabel(label);
                        continue;
                    }
                    ApplyIconLabel(label, label.text);
                }
            }
            catch (Exception ex) { Warn("overview-time", ex.Message); }
        }

        private static void ApplyIconLabel(TextMeshProUGUI label, string text)
        {
            if (label == null || profiles == null) return;
            if (iconStates.TryGetValue(label, out var existing) &&
                string.Equals(text, existing.Applied, StringComparison.Ordinal) &&
                !string.Equals(text, existing.Source, StringComparison.Ordinal)) return;

            string translated = profiles.Translate(ModId, Channel, text);
            if (translated == text)
            {
                RestoreIconFont(label);
                return;
            }
            if (!iconStates.TryGetValue(label, out var state))
            {
                state = new IconLabelState { OriginalFont = label.font, OriginalMaterial = label.fontSharedMaterial };
                iconStates.Add(label, state);
                trackedIconLabels.Add(new WeakReference(label));
            }
            state.Source = text;
            state.Applied = translated;
            label.text = translated;
            if (!NeedsHangulFont(label.font, translated)) return;
            if (fonts == null) fonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
            foreach (var font in fonts ?? new TMP_FontAsset[0])
            {
                if (font == null || font.material == null || NeedsHangulFont(font, translated)) continue;
                label.font = font;
                state.AppliedFont = font;
                return;
            }
            Warn("overview-font", "No loaded font can render the Korean overview countdown.");
        }

        private static void RestoreIconFont(TextMeshProUGUI label)
        {
            if (label == null || !iconStates.TryGetValue(label, out var state)) return;
            if (state.AppliedFont != null && label.font == state.AppliedFont && state.OriginalFont != null)
            {
                label.font = state.OriginalFont;
                if (state.OriginalMaterial != null) label.fontSharedMaterial = state.OriginalMaterial;
            }
            state.AppliedFont = null;
        }

        private static void RestoreIconLabel(TextMeshProUGUI label)
        {
            if (label == null || !iconStates.TryGetValue(label, out var state)) return;
            if (string.Equals(label.text, state.Applied, StringComparison.Ordinal)) label.text = state.Source;
            RestoreIconFont(label);
        }

        private static void RefreshOverviewLabels()
        {
            for (int i = trackedIconLabels.Count - 1; i >= 0; i--)
            {
                var label = trackedIconLabels[i].Target as TextMeshProUGUI;
                if (label == null) { trackedIconLabels.RemoveAt(i); continue; }
                if (!iconStates.TryGetValue(label, out var state)) continue;
                try
                {
                    if (!LocaleMode.IsKoreanMode()) RestoreIconLabel(label);
                    else if (string.Equals(label.text, state.Source, StringComparison.Ordinal))
                        ApplyIconLabel(label, state.Source);
                }
                catch (Exception ex) { Warn("overview-refresh", ex.Message); }
            }
        }

        private static void RestoreOverviewLabels()
        {
            foreach (var weak in trackedIconLabels)
            {
                var label = weak.Target as TextMeshProUGUI;
                if (label != null) RestoreIconLabel(label);
            }
        }

        private static void Warn(string key, string message) =>
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-extensions-extra:" + key,
                () => "Hideout Extensions interaction/mover: " + message);
    }
}
