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
    // Hideout Extensions 1.3.0: only the shooting-range control's two world-space TMP labels.
    // RangeControl.Selected, target movement, interaction actions, and saved IDs remain untouched.
    internal static class HideoutExtensionsRangeSignHooks
    {
        private const string AssemblyName = "HideoutExtensions";
        private const string ModId = "jrs.hideoutextensions";
        private const string Channel = "small_ui";
        private const BindingFlags Flags = BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly List<WeakReference> Tracked = new List<WeakReference>();
        private static ConditionalWeakTable<TextMeshPro, LabelState> states = new ConditionalWeakTable<TextMeshPro, LabelState>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static FieldInfo chosenField;
        private static bool enabled, listening;
        private static TMP_FontAsset[] availableFonts;

        private sealed class LabelState
        {
            internal string Source, Applied;
            internal TMP_FontAsset OriginalFont, AppliedFont;
            internal Material OriginalMaterial;
        }

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(ModId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                enabled = true;
                owner = patcher;
                profiles = data;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
                listening = true;
            }
            int installed = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) installed += PatchAssembly(assembly);
            if (installed == 0) Warn("pending", "RangeControl.Panel/Select are unavailable or have changed signature.");
            return installed;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                enabled = false;
                if (listening) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                listening = false;
                foreach (var weak in Tracked)
                {
                    var label = weak.Target as TextMeshPro;
                    if (label != null && states.TryGetValue(label, out var state)) Restore(label, state);
                }
                Tracked.Clear();
                states = new ConditionalWeakTable<TextMeshPro, LabelState>();
                Patched.Clear();
                chosenField = null;
                owner = null;
                profiles = null;
                availableFonts = null;
            }
        }

        internal static void RefreshLanguage()
        {
            if (!enabled) return;
            for (int i = Tracked.Count - 1; i >= 0; --i)
            {
                var label = Tracked[i].Target as TextMeshPro;
                if (label == null) { Tracked.RemoveAt(i); continue; }
                if (!states.TryGetValue(label, out var state)) continue;
                // Never overwrite a label that the source mod has changed to an unknown value.
                if (label.text == state.Applied || label.text == state.Source)
                    Apply(label, state.Source);
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex) { Warn("assembly-load", ex.Message); }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null || assembly.GetName().Name != AssemblyName) return 0;
            lock (Gate)
            {
                if (!enabled || Patched.Contains(assembly)) return 0;
                var range = assembly.GetType("HideoutExtensions.RangeControl", false);
                if (range == null) { Warn("type", "RangeControl was not found."); return 0; }
                var panel = range.GetMethods(Flags).SingleOrDefault(m => m.Name == "Panel" && m.IsStatic &&
                    m.ReturnType == typeof(void) && m.GetParameters().Length == 3 &&
                    m.GetParameters()[0].ParameterType == typeof(Transform) &&
                    m.GetParameters()[1].ParameterType.FullName == "HideoutExtensions.Site" &&
                    m.GetParameters()[2].ParameterType.FullName == "HideoutExtensions.RangeMarksInfo");
                var select = range.GetMethods(Flags).SingleOrDefault(m => m.Name == "Select" && m.IsStatic &&
                    m.ReturnType == typeof(void) && m.GetParameters().Length == 1 &&
                    m.GetParameters()[0].ParameterType == typeof(int));
                var chosen = range.GetField("chosen", Flags);
                if (panel == null || select == null || chosen == null || chosen.FieldType != typeof(TextMeshPro) || !chosen.IsStatic)
                { Warn("signature", "RangeControl 1.3.0 Panel/Select/chosen do not match."); return 0; }
                bool panelInstalled = false;
                try
                {
                    owner.Patch(panel, postfix: new HarmonyMethod(typeof(HideoutExtensionsRangeSignHooks), nameof(AfterPanel)));
                    panelInstalled = true;
                    owner.Patch(select, postfix: new HarmonyMethod(typeof(HideoutExtensionsRangeSignHooks), nameof(AfterSelect)));
                    chosenField = chosen;
                    Patched.Add(assembly);
                    return 2;
                }
                catch (Exception ex)
                {
                    if (panelInstalled) try { owner.Unpatch(panel, HarmonyPatchType.Postfix, owner.Id); } catch { }
                    Warn("patch", ex.Message);
                    return 0;
                }
            }
        }

        private static void AfterPanel(Transform __0)
        {
            if (!enabled || __0 == null) return;
            try
            {
                var chosen = chosenField?.GetValue(null) as TextMeshPro;
                if (chosen == null || !chosen.transform.IsChildOf(__0)) return;
                // The range's own sign holder is the *direct parent* of its chosen label.
                // Do not scan unrelated hideout TMP labels, area names or floor markings.
                var holder = chosen.transform.parent;
                if (holder == null || holder.name != "Extension range control") return;
                foreach (var label in holder.GetComponentsInChildren<TextMeshPro>(true))
                {
                    if (label == null) continue;
                    if (label == chosen || label.text == "TARGET DISTANCE") Apply(label, label.text);
                }
            }
            catch (Exception ex) { Warn("panel", ex.Message); }
        }

        private static void AfterSelect()
        {
            if (!enabled) return;
            try
            {
                var chosen = chosenField?.GetValue(null) as TextMeshPro;
                if (chosen != null && states.TryGetValue(chosen, out _))
                    Apply(chosen, chosen.text); // Original Select() has just written the English choice.
            }
            catch (Exception ex) { Warn("select", ex.Message); }
        }

        private static void Apply(TextMeshPro label, string source)
        {
            if (label == null || source == null || profiles == null) return;
            if (!states.TryGetValue(label, out var state))
            {
                state = new LabelState { OriginalFont = label.font, OriginalMaterial = label.fontSharedMaterial };
                states.Add(label, state);
                Tracked.Add(new WeakReference(label));
            }
            // Keep only the two identified sign fields, never the source's target-distance choice.
            state.Source = source;
            state.Applied = LocaleMode.IsKoreanMode() ? profiles.Translate(ModId, Channel, source) : source;
            if (label.text != state.Applied) label.text = state.Applied;
            if (LocaleMode.IsKoreanMode()) EnsureFont(label, state);
            else RestoreFont(label, state);
        }

        private static void Restore(TextMeshPro label, LabelState state)
        {
            if (label.text == state.Applied) label.text = state.Source;
            RestoreFont(label, state);
        }

        private static void RestoreFont(TextMeshPro label, LabelState state)
        {
            if (state.AppliedFont != null && label.font == state.AppliedFont && state.OriginalFont != null)
            {
                label.font = state.OriginalFont;
                if (state.OriginalMaterial != null) label.fontSharedMaterial = state.OriginalMaterial;
            }
            state.AppliedFont = null;
        }

        private static void EnsureFont(TextMeshPro label, LabelState state)
        {
            if (!NeedsHangulFont(label.font, label.text)) return;
            if (availableFonts == null) availableFonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
            foreach (var font in availableFonts ?? new TMP_FontAsset[0])
            {
                if (font == null || font.material == null || NeedsHangulFont(font, label.text)) continue;
                label.font = font;
                state.AppliedFont = font;
                return;
            }
            Warn("font", "No loaded font can render the Korean range sign.");
        }

        private static bool NeedsHangulFont(TMP_FontAsset font, string text)
        {
            foreach (char c in text ?? string.Empty)
                if (c >= '\uac00' && c <= '\ud7a3' && (font == null || !font.HasCharacter(c))) return true;
            return false;
        }

        private static void Warn(string key, string message) =>
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-extensions-range-sign:" + key,
                () => "Hideout Extensions shooting range sign: " + message);
    }
}
