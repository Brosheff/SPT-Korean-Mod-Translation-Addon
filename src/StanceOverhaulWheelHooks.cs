using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using BepInEx;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Stance Overhaul 0.1.1 owns the radial HUD. Translate only its final
    // TextMeshPro labels after ApplyLayout; never change Slice.Label, the
    // stance enum, toggle delegates, selection angles or input handling.
    internal static class StanceOverhaulWheelHooks
    {
        private const string AssemblyName = "spt-stance-overhaul";
        private const string PluginTypeName = "StanceOverhaul.Plugin";
        private const string PluginGuid = "com.fontaine.spt-stance-overhaul";
        private const string PluginVersion = "0.1.1";
        private const string WheelTypeName = "StanceOverhaul.SubSystem.StanceInput.StanceSelectionWheel";
        private const string ProfileId = "com.fontaine.spt-stance-overhaul";
        private const string Channel = "small_ui";
        private const BindingFlags InstanceFlags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;

        private sealed class WheelState
        {
            internal string LastCulture;
        }

        private sealed class FontState
        {
            internal TMP_FontAsset Original;
            internal Material OriginalMaterial;
            internal TMP_FontAsset Applied;
            internal Material AppliedMaterial;
            internal bool Changed;
        }

        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly List<WeakReference> Wheels = new List<WeakReference>();
        private static ConditionalWeakTable<object, WheelState> states = new ConditionalWeakTable<object, WheelState>();
        private static ConditionalWeakTable<TMP_Text, FontState> fonts = new ConditionalWeakTable<TMP_Text, FontState>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static FieldInfo slicesField;
        private static FieldInfo labelField;
        private static FieldInfo textField;
        private static TMP_FontAsset preferredKoreanFont;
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
            foreach (var assembly in assemblies ?? Array.Empty<Assembly>())
                count += TryPatch(assembly);
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                foreach (var reference in Wheels)
                {
                    try
                    {
                        if (reference.Target != null) RestoreWheel(reference.Target);
                    }
                    catch { /* A raid may already have destroyed its TMP labels. */ }
                }
                Wheels.Clear();
                states = new ConditionalWeakTable<object, WheelState>();
                fonts = new ConditionalWeakTable<TMP_Text, FontState>();
                preferredKoreanFont = null;
                Patched.Clear();
                slicesField = null;
                labelField = null;
                textField = null;
                owner = null;
                profiles = null;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("stance-wheel-r005-load", () =>
                    "Stance Overhaul wheel translation skipped: " + ex.Message);
            }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null ||
                !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;

            var plugin = assembly.GetType(PluginTypeName, false);
            var wheel = assembly.GetType(WheelTypeName, false);
            var slice = wheel?.GetNestedType("Slice", BindingFlags.NonPublic);
            if (plugin == null || wheel == null || slice == null) return 0;
            var attrs = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attrs.Length != 1 || !(attrs[0] is BepInPlugin metadata) ||
                !string.Equals(metadata.GUID, PluginGuid, StringComparison.Ordinal) ||
                !string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)) return 0;

            var layout = wheel.GetMethod("ApplyLayout", InstanceFlags, null, Type.EmptyTypes, null);
            var visuals = wheel.GetMethod("UpdateVisuals", InstanceFlags, null, Type.EmptyTypes, null);
            var slices = wheel.GetField("_slices", InstanceFlags);
            var label = slice.GetField("Label", InstanceFlags);
            var text = slice.GetField("Text", InstanceFlags);
            if (layout == null || layout.IsStatic || layout.ReturnType != typeof(bool) ||
                visuals == null || visuals.IsStatic || visuals.ReturnType != typeof(void) ||
                slices == null || slices.FieldType != slice.MakeArrayType() ||
                label == null || label.FieldType != typeof(string) ||
                text == null || !typeof(TMP_Text).IsAssignableFrom(text.FieldType)) return 0;

            lock (Gate)
            {
                if (!enabled || owner == null || !Patched.Add(assembly)) return 0;
                try
                {
                    slicesField = slices;
                    labelField = label;
                    textField = text;
                    owner.Patch(layout, postfix: new HarmonyMethod(typeof(StanceOverhaulWheelHooks), nameof(AfterLayout)));
                    owner.Patch(visuals, postfix: new HarmonyMethod(typeof(StanceOverhaulWheelHooks), nameof(AfterVisuals)));
                }
                catch
                {
                    // This owner is dedicated to the wheel. Never leave only
                    // one of the two optional postfixes installed.
                    owner.UnpatchSelf();
                    Patched.Remove(assembly);
                    slicesField = null;
                    labelField = null;
                    textField = null;
                    throw;
                }
            }
            return 2;
        }

        private static void AfterLayout(object __instance, bool __result)
        {
            if (!__result || !enabled || profiles == null || __instance == null) return;
            try
            {
                var culture = LocaleMode.Refresh();
                ApplyLabels(__instance, culture, false);
                states.GetValue(__instance, _ => new WheelState()).LastCulture = culture;
                // Weakly remember a wheel for safe English/font restoration on unload.
                bool present = false;
                foreach (var reference in Wheels)
                    if (ReferenceEquals(reference.Target, __instance)) { present = true; break; }
                if (!present) Wheels.Add(new WeakReference(__instance));
                Wheels.RemoveAll(reference => !reference.IsAlive);
            }
            catch (Exception ex) { Warn("stance-wheel-r005-layout", ex); }
        }

        private static void AfterVisuals(object __instance)
        {
            if (!enabled || profiles == null || __instance == null) return;
            try
            {
                var culture = LocaleMode.CurrentCulture();
                var state = states.GetValue(__instance, _ => new WheelState());
                // UpdateVisuals is called every frame while open; only reapply
                // when the selected UI language actually changes.
                if (string.Equals(state.LastCulture, culture, StringComparison.OrdinalIgnoreCase)) return;
                ApplyLabels(__instance, culture, false);
                state.LastCulture = culture;
            }
            catch (Exception ex) { Warn("stance-wheel-r005-refresh", ex); }
        }

        private static void ApplyLabels(object wheel, string culture, bool forceEnglish)
        {
            if (!(slicesField?.GetValue(wheel) is IEnumerable slices)) return;
            bool korean = !forceEnglish && LocaleMode.IsKoreanCulture(culture);
            foreach (var slice in slices)
            {
                if (slice == null) continue;
                string source = labelField?.GetValue(slice) as string;
                var target = textField?.GetValue(slice) as TMP_Text;
                if (target == null || !IsWheelSource(source)) continue;

                // The original, unmodified Slice.Label is our only source.
                // Reject any label a different plugin changed to an unknown text.
                string translated = profiles?.Translate(ProfileId, Channel, source, LocaleMode.Korean);
                if (string.IsNullOrEmpty(translated) || string.Equals(source, translated, StringComparison.Ordinal)) continue;
                if (!string.Equals(target.text, source, StringComparison.Ordinal) &&
                    !string.Equals(target.text, translated, StringComparison.Ordinal)) continue;

                string result = korean ? translated : source;
                if (korean && !EnsureFont(target, translated))
                    result = source; // Avoid blank squares when no Hangul font is available.
                else if (!korean)
                    RestoreFont(target);
                if (!string.Equals(target.text, result, StringComparison.Ordinal)) target.text = result;
            }
        }

        private static bool IsWheelSource(string source)
        {
            switch (source)
            {
                case "HIGH READY": case "HIGH\nREADY":
                case "LOW READY": case "LOW\nREADY":
                case "ACTIVE AIM": case "ACTIVE\nAIM":
                case "SHORT STOCK": case "SHORT\nSTOCK":
                case "LEFT SHOULDER": case "LEFT\nSHOULDER":
                case "PATROL": return true;
                default: return false;
            }
        }

        private static bool HasGlyphs(TMP_FontAsset font, string value)
        {
            if (font == null || font.material == null) return false;
            foreach (var ch in value)
                if (!char.IsWhiteSpace(ch) && !char.IsControl(ch) && !font.HasCharacter(ch)) return false;
            return true;
        }

        private static bool EnsureFont(TMP_Text label, string value)
        {
            if (HasGlyphs(label.font, value)) return true;
            TMP_FontAsset font = HasGlyphs(preferredKoreanFont, value) ? preferredKoreanFont : null;
            if (font == null)
                foreach (var candidate in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
                    if (HasGlyphs(candidate, value)) { font = candidate; break; }
            if (font == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("stance-wheel-r005-font", () =>
                    "Stance Overhaul wheel: no loaded TMP font covers the Korean stance label; original text retained.");
                return false;
            }
            preferredKoreanFont = font;
            var state = fonts.GetValue(label, _ => new FontState());
            if (!state.Changed)
            {
                state.Original = label.font;
                state.OriginalMaterial = label.fontSharedMaterial;
                state.Changed = true;
            }
            label.font = font;
            label.fontSharedMaterial = font.material;
            state.Applied = font;
            state.AppliedMaterial = font.material;
            label.SetVerticesDirty();
            return true;
        }

        private static void RestoreFont(TMP_Text label)
        {
            if (!fonts.TryGetValue(label, out var state) || !state.Changed) return;
            if (label.font == state.Applied && label.fontSharedMaterial == state.AppliedMaterial)
            {
                label.font = state.Original;
                label.fontSharedMaterial = state.OriginalMaterial;
                label.SetVerticesDirty();
            }
            state.Changed = false;
            state.Original = null;
            state.OriginalMaterial = null;
            state.Applied = null;
            state.AppliedMaterial = null;
        }

        private static void RestoreWheel(object wheel)
        {
            if (profiles == null) return;
            ApplyLabels(wheel, null, true);
        }

        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce(key, () =>
                "Stance Overhaul wheel label translation skipped: " + ex.Message);
        }
    }
}
