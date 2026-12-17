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
    // Better Tactical Devices Handling 1.2.0: translate only confirmed
    // wheel title/footer, helmet header and inspect-panel labels.
    // Device actions, click handlers, identifiers and server state are untouched.
    internal static class BetterTacticalDevicesHandlingUiHooks
    {
        private const string AssemblyName = "BetterTacticalDevicesHandling.Client";
        private const string PluginTypeName = "BetterTacticalDevicesHandling.Client.Plugin";
        private const string PluginGuid = "com.dmnv.bettertacticaldeviceshandling";
        private const string PluginVersion = "1.2.0";
        private const string WheelTileTypeName = "BetterTacticalDevicesHandling.Client.Wheel.WheelTile";
        private const string InspectPanelTypeName = "BetterTacticalDevicesHandling.Client.Inspect.InspectPanel";
        private const string ProfileId = "Better Tactical Devices Handling";
        private const string Channel = "small_ui";
        private const string LockedHint = "Take the weapon in hands to switch";
        private const string HelmetLockedHint = "Put the helmet on to switch";
        private const string HelmetHeader = "HELMET";
        private const string HeaderObjectName = "Header";
        private const string Separator = " · ";
        private const BindingFlags InstanceFlags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance;
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly List<WeakReference> TrackedLabels = new List<WeakReference>();
        private static ConditionalWeakTable<TMP_Text, LabelState> states = new ConditionalWeakTable<TMP_Text, LabelState>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static FieldInfo titleField;
        private static FieldInfo footerField;
        private static FieldInfo chipsField;
        private static FieldInfo chipLabelField;
        private static TMP_FontAsset preferredKoreanFont;
        private static bool enabled;

        private sealed class LabelState
        {
            internal string Original;
            internal string Applied;
            internal TMP_FontAsset OriginalFont;
            internal Material OriginalMaterial;
            internal TMP_FontAsset AppliedFont;
            internal Material AppliedMaterial;
            internal bool FontChanged;
        }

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

            int patched = 0;
            foreach (var assembly in assemblies ?? Array.Empty<Assembly>()) patched += TryPatch(assembly);
            return patched;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                foreach (var reference in TrackedLabels)
                {
                    try
                    {
                        var label = reference.Target as TMP_Text;
                        if (label != null && states.TryGetValue(label, out var state))
                        {
                            if (string.Equals(label.text, state.Applied, StringComparison.Ordinal)) label.text = state.Original;
                            RestoreFont(label, state);
                        }
                    }
                    catch { /* The game may have destroyed the UI. */ }
                }
                TrackedLabels.Clear();
                states = new ConditionalWeakTable<TMP_Text, LabelState>();
                Patched.Clear();
                titleField = null;
                footerField = null;
                chipsField = null;
                chipLabelField = null;
                preferredKoreanFont = null;
                profiles = null;
                owner = null;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("btdh-r002-late", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            var plugin = assembly.GetType(PluginTypeName, false);
            var wheelTile = assembly.GetType(WheelTileTypeName, false);
            var panel = assembly.GetType(InspectPanelTypeName, false);
            var chip = panel?.GetNestedType("Chip", BindingFlags.NonPublic);
            if (plugin == null || wheelTile == null || panel == null || chip == null) return 0;
            var attrs = plugin.GetCustomAttributes(typeof(BepInPlugin), false);
            if (attrs.Length != 1 || !(attrs[0] is BepInPlugin meta) ||
                !string.Equals(meta.GUID, PluginGuid, StringComparison.Ordinal) ||
                !string.Equals(meta.Version.ToString(), PluginVersion, StringComparison.Ordinal)) return 0;

            var wheelRefresh = wheelTile.GetMethod("Refresh", InstanceFlags, null, Type.EmptyTypes, null);
            var createHeader = wheelTile.GetMethod("CreateHeader", BindingFlags.Public | BindingFlags.Static,
                null, new[] { typeof(RectTransform), typeof(TMP_FontAsset), typeof(Vector2), typeof(string) }, null);
            var panelRebuild = panel.GetMethod("Rebuild", InstanceFlags, null, Type.EmptyTypes, null);
            var panelRefresh = panel.GetMethod("RefreshChips", InstanceFlags, null, Type.EmptyTypes, null);
            var title = wheelTile.GetField("_title", InstanceFlags);
            var footer = wheelTile.GetField("_footer", InstanceFlags);
            var chips = panel.GetField("_chips", InstanceFlags);
            var label = chip.GetField("Label", InstanceFlags);
            if (wheelRefresh == null || wheelRefresh.IsStatic || wheelRefresh.ReturnType != typeof(void) ||
                createHeader == null || !createHeader.IsStatic || createHeader.ReturnType != typeof(void) ||
                panelRebuild == null || panelRebuild.IsStatic || panelRebuild.ReturnType != typeof(void) ||
                panelRefresh == null || panelRefresh.IsStatic || panelRefresh.ReturnType != typeof(void) ||
                title == null || !typeof(TMP_Text).IsAssignableFrom(title.FieldType) ||
                footer == null || !typeof(TMP_Text).IsAssignableFrom(footer.FieldType) ||
                chips == null || !typeof(IEnumerable).IsAssignableFrom(chips.FieldType) ||
                label == null || !typeof(TMP_Text).IsAssignableFrom(label.FieldType)) return 0;

            lock (Gate)
            {
                if (!enabled || owner == null || !Patched.Add(assembly)) return 0;
                try
                {
                    titleField = title;
                    footerField = footer;
                    chipsField = chips;
                    chipLabelField = label;
                    owner.Patch(wheelRefresh, postfix: new HarmonyMethod(typeof(BetterTacticalDevicesHandlingUiHooks), nameof(AfterWheelRefresh)));
                    owner.Patch(createHeader, postfix: new HarmonyMethod(typeof(BetterTacticalDevicesHandlingUiHooks), nameof(AfterCreateHeader)));
                    owner.Patch(panelRebuild, postfix: new HarmonyMethod(typeof(BetterTacticalDevicesHandlingUiHooks), nameof(AfterPanelRebuild)));
                    owner.Patch(panelRefresh, postfix: new HarmonyMethod(typeof(BetterTacticalDevicesHandlingUiHooks), nameof(AfterChipRefresh)));
                }
                catch
                {
                    owner.UnpatchSelf();
                    Patched.Remove(assembly);
                    titleField = null;
                    footerField = null;
                    chipsField = null;
                    chipLabelField = null;
                    throw;
                }
            }
            return 4;
        }

        private static void AfterWheelRefresh(object __instance)
        {
            if (!enabled || profiles == null || __instance == null) return;
            try
            {
                ApplyOriginal(titleField?.GetValue(__instance) as TMP_Text, false);
                ApplyOriginal(footerField?.GetValue(__instance) as TMP_Text, true);
            }
            catch (Exception ex) { Warn("btdh-r002-wheel", ex); }
        }

        // The original static CreateHeader creates one immediate child named
        // "Header" and assigns its TMP text. Never translate other UI objects
        // under the parent canvas or alter the caller's label argument.
        private static void AfterCreateHeader(RectTransform __0, string __3)
        {
            if (!enabled || profiles == null || __0 == null ||
                !string.Equals(__3, HelmetHeader, StringComparison.Ordinal)) return;
            try
            {
                int count = __0.childCount;
                if (count == 0) return;
                Transform child = __0.GetChild(count - 1);
                if (child == null || !string.Equals(child.name, HeaderObjectName, StringComparison.Ordinal)) return;
                var label = child.GetComponent<TextMeshProUGUI>();
                if (label != null && string.Equals(label.text, HelmetHeader, StringComparison.Ordinal))
                    ApplyOriginal(label, false);
            }
            catch (Exception ex) { Warn("btdh-r005-helmet-header", ex); }
        }

        private static void AfterChipRefresh(object __instance)
        {
            if (!enabled || profiles == null || __instance == null) return;
            try
            {
                var chips = chipsField?.GetValue(__instance) as IEnumerable;
                if (chips == null) return;
                foreach (var chip in chips)
                    if (chip != null) ApplyOriginal(chipLabelField?.GetValue(chip) as TMP_Text, false);
            }
            catch (Exception ex) { Warn("btdh-r002-chips", ex); }
        }

        private static void AfterPanelRebuild(Component __instance)
        {
            if (!enabled || profiles == null || __instance == null) return;
            try
            {
                // The locked hint is created by Rebuild, after the individual
                // chips. Only this exact label inside this panel is changed.
                foreach (var label in __instance.GetComponentsInChildren<TMP_Text>(true))
                    if (label != null &&
                        (string.Equals(label.text, LockedHint, StringComparison.Ordinal) ||
                         string.Equals(label.text, HelmetLockedHint, StringComparison.Ordinal)))
                        ApplyOriginal(label, false);
            }
            catch (Exception ex) { Warn("btdh-r002-rebuild", ex); }
        }

        private static void ApplyOriginal(TMP_Text label, bool footer)
        {
            if (label == null || string.IsNullOrEmpty(label.text)) return;
            var source = label.text; // Upstream overwrites on every Refresh/Rebuild.
            var korean = TranslateDisplay(source, footer);
            if (string.Equals(korean, source, StringComparison.Ordinal)) return;
            if (!states.TryGetValue(label, out var state))
            {
                state = states.GetValue(label, _ => new LabelState());
                TrackedLabels.Add(new WeakReference(label));
                if (TrackedLabels.Count > 256) TrackedLabels.RemoveAll(r => !r.IsAlive || r.Target == null);
            }
            state.Original = source;
            Apply(label, state, korean, LocaleMode.IsKoreanMode());
        }

        // Footer may contain an arbitrary localized EFT item name. Translate only
        // the mod-owned trailing ON/OFF token, never the device name or separator.
        private static string TranslateDisplay(string source, bool footer)
        {
            if (profiles == null || string.IsNullOrEmpty(source)) return source;
            if (footer)
            {
                int index = source.LastIndexOf(Separator, StringComparison.Ordinal);
                if (index >= 0)
                {
                    var suffix = source.Substring(index + Separator.Length);
                    if (suffix == "ON" || suffix == "OFF")
                    {
                        var translated = profiles.Translate(ProfileId, Channel, suffix, LocaleMode.Korean);
                        return source.Substring(0, index + Separator.Length) + translated;
                    }
                    return source; // Variant number/fraction remains untouched.
                }
                if (!source.StartsWith("NEXT: MODE ", StringComparison.Ordinal)) return source;
            }
            return profiles.Translate(ProfileId, Channel, source, LocaleMode.Korean);
        }

        private static void Apply(TMP_Text label, LabelState state, string korean, bool useKorean)
        {
            var text = useKorean ? korean : state.Original;
            if (useKorean && !EnsureFont(label, state, text)) text = state.Original;
            if (!useKorean || string.Equals(text, state.Original, StringComparison.Ordinal)) RestoreFont(label, state);
            if (!string.Equals(label.text, text, StringComparison.Ordinal)) label.text = text;
            state.Applied = text;
        }

        internal static void RefreshLanguage()
        {
            if (!enabled || profiles == null) return;
            try
            {
                bool useKorean = LocaleMode.IsKoreanMode();
                for (int i = TrackedLabels.Count - 1; i >= 0; i--)
                {
                    var label = TrackedLabels[i].Target as TMP_Text;
                    if (label == null) { TrackedLabels.RemoveAt(i); continue; }
                    if (!states.TryGetValue(label, out var state)) continue;
                    if (!string.Equals(label.text, state.Applied, StringComparison.Ordinal) &&
                        !string.Equals(label.text, state.Original, StringComparison.Ordinal)) continue;
                    bool footer = !string.IsNullOrEmpty(state.Original) &&
                        (state.Original.Contains(Separator) || state.Original.StartsWith("NEXT: MODE ", StringComparison.Ordinal));
                    Apply(label, state, TranslateDisplay(state.Original, footer), useKorean);
                }
            }
            catch (Exception ex) { Warn("btdh-r002-language", ex); }
        }

        private static bool HasAllGlyphs(TMP_FontAsset font, string text)
        {
            if (font == null || font.material == null || string.IsNullOrEmpty(text)) return false;
            foreach (char character in text)
                if (!char.IsWhiteSpace(character) && !char.IsControl(character) && !font.HasCharacter(character)) return false;
            return true;
        }

        private static bool EnsureFont(TMP_Text label, LabelState state, string text)
        {
            if (HasAllGlyphs(label.font, text) &&
                label.fontSharedMaterial != null && label.font.material != null &&
                (label.font.material.mainTexture == null ||
                 label.fontSharedMaterial.mainTexture == label.font.material.mainTexture)) return true;
            TMP_FontAsset found = HasAllGlyphs(preferredKoreanFont, text) ? preferredKoreanFont : null;
            if (found == null)
                foreach (var font in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
                    if (HasAllGlyphs(font, text)) { found = font; break; }
            if (found == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("btdh-r002-font", () =>
                    "Better Tactical Devices Handling: Korean TMP glyphs unavailable; English label preserved.");
                return false;
            }
            preferredKoreanFont = found;
            if (!state.FontChanged)
            {
                state.OriginalFont = label.font;
                state.OriginalMaterial = label.fontSharedMaterial;
                state.FontChanged = true;
            }
            label.font = found;
            label.fontSharedMaterial = found.material;
            state.AppliedFont = found;
            state.AppliedMaterial = found.material;
            label.SetVerticesDirty();
            return true;
        }

        private static void RestoreFont(TMP_Text label, LabelState state)
        {
            if (!state.FontChanged) return;
            if (label.font == state.AppliedFont && label.fontSharedMaterial == state.AppliedMaterial)
            {
                if (state.OriginalFont != null) label.font = state.OriginalFont;
                if (state.OriginalMaterial != null) label.fontSharedMaterial = state.OriginalMaterial;
                label.SetVerticesDirty();
            }
            state.FontChanged = false;
            state.OriginalFont = null;
            state.OriginalMaterial = null;
            state.AppliedFont = null;
            state.AppliedMaterial = null;
        }

        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce(key, () =>
                "Better Tactical Devices Handling UI translation skipped: " + ex.Message);
        }
    }
}
