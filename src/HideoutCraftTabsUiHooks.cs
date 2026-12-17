using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using HarmonyLib;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SPT.ModKoreanAddon
{
    // Hideout Craft Tabs 0.4.19. Keep persistent names, row GameObject names,
    // search input, filtering states and input listeners untouched.
    internal static class HideoutCraftTabsUiHooks
    {
        private const string AssemblyName = "HideoutCraftTabs";
        private const string SettingsType = "HideoutCraftTabs.CraftSettings";
        private const string ProfileId = "com.moxxaart.hideoutcrafttabs";
        private const string Channel = "small_ui";
        private static readonly BindingFlags AllStatic = BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
        private static readonly BindingFlags AllInstance = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;

        // These 14 keys are safe at CraftSettings.Text's return boundary.
        private static readonly Dictionary<string, string> SafeDisplayKeys =
            new Dictionary<string, string>(StringComparer.Ordinal)
            {
                ["search"] = "Search",
                ["search_scope"] = "Search in",
                ["search_by_result"] = "Name",
                ["search_by_components"] = "Components",
                ["search_by_both"] = "Full",
                ["all"] = "All",
                ["unassigned"] = "Unassigned",
                ["tab_name"] = "Tab name",
                ["remove_recipe"] = "Remove from tab",
                ["paused"] = "Paused",
                ["recipe_duration"] = "Craft time",
                ["color_opacity"] = "Opacity",
                ["color_cancel"] = "Cancel",
                ["color_apply"] = "Apply",
            };

        // Used only after the destination widget has been created.
        // "new_tab" must NEVER be changed at CraftSettings.Text: its result is saved.
        private static readonly Dictionary<string, string> LabelOnlyKeys =
            new Dictionary<string, string>(StringComparer.Ordinal)
            {
                ["favorites"] = "Favorites",
                ["available"] = "Available",
                ["new_tab"] = "New tab",
            };

        private sealed class LiveLabel
        {
            internal WeakReference<Component> Target;
            internal string Key;
            internal string Prefix;
            internal string LastValue;
        }

        private sealed class GeneratedTab
        {
            internal WeakReference<object> Tab;
        }

        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly List<LiveLabel> Labels = new List<LiveLabel>();
        private static readonly List<GeneratedTab> NewlyCreatedTabs = new List<GeneratedTab>();
        private static readonly List<WeakReference<Component>> LiveTabBars =
            new List<WeakReference<Component>>();
        private static Harmony harmony;
        private static EditableProfiles profiles;
        private static MethodInfo nativeText;
        private static FieldInfo currentPopup;
        private static FieldInfo stationTabs;
        private static FieldInfo barSlots;
        private static FieldInfo barVisible;
        private static PropertyInfo tabName;
        private static MethodInfo setTabLabel;
        private static bool enabled;

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null) throw new ArgumentNullException(nameof(patcher));
            if (data == null) throw new ArgumentNullException(nameof(data));
            if (!data.HasRules(ProfileId, Channel)) return 0;

            lock (Gate)
            {
                if (enabled) return 0;
                harmony = patcher;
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
                harmony = null;
                profiles = null;
                nativeText = null;
                currentPopup = null;
                stationTabs = null;
                barSlots = null;
                barVisible = null;
                tabName = null;
                setTabLabel = null;
                Patched.Clear();
                Labels.Clear();
                NewlyCreatedTabs.Clear();
                LiveTabBars.Clear();
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("assembly", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null ||
                !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal))
                return 0;

            lock (Gate)
            {
                if (!enabled || Patched.Contains(assembly)) return 0;
                var settings = assembly.GetType(SettingsType, false);
                var lookup = settings?.GetMethod("Text", AllStatic, null, new[] { typeof(string) }, null);
                if (lookup == null || lookup.ReturnType != typeof(string)) return 0;

                var grid = assembly.GetType("HideoutCraftTabs.CraftGrid", false);
                var search = assembly.GetType("HideoutCraftTabs.CraftSearch", false);
                var bar = assembly.GetType("HideoutCraftTabs.CraftTabBar", false);
                var store = assembly.GetType("HideoutCraftTabs.CraftTabStore", false);
                var tab = assembly.GetType("HideoutCraftTabs.CraftTab", false);
                var popup = assembly.GetType("HideoutCraftTabs.CraftPopup", false);
                if (grid == null || search == null || bar == null || store == null ||
                    tab == null || popup == null) return 0;

                // Cache native reflection endpoints before installing any hooks.
                nativeText = lookup;
                currentPopup = popup.GetField("_open", AllStatic);
                stationTabs = store.GetField("_stations", AllInstance);
                barSlots = bar.GetField("_slots", AllInstance);
                barVisible = bar.GetField("_visible", AllInstance);
                tabName = tab.GetProperty("Name", AllInstance);
                // Use the original width-aware caption writer so a narrow
                // fixed-width tab remains truncated exactly like upstream.
                setTabLabel = bar.GetMethod("SetTabLabel", AllStatic, null,
                    new[] { typeof(Button), typeof(string), typeof(float) }, null);
                if (setTabLabel == null || setTabLabel.ReturnType != typeof(void))
                    return 0;

                // Fail closed rather than installing a half-valid UI callback graph.
                var targets = new[]
                {
                    new PatchTarget(lookup, nameof(AfterText)),
                    new PatchTarget(grid.GetMethod("BuildPanel", AllInstance, null,
                        new[] { typeof(RectTransform) }, null), nameof(AfterBuildPanel)),
                    new PatchTarget(search.GetMethod("Build", AllInstance), nameof(AfterSearchBuild)),
                    new PatchTarget(search.GetMethod("OpenMenu", AllInstance), nameof(AfterSearchMenu)),
                    new PatchTarget(bar.GetMethod("OpenListMenu", AllInstance), nameof(AfterListMenu)),
                    new PatchTarget(bar.GetMethod("ShowRecipeMenu", AllInstance, null,
                        new[] { typeof(string), typeof(Vector2) }, null), nameof(AfterRecipeMenu)),
                    new PatchTarget(bar.GetMethod("Edit", AllInstance), nameof(AfterEditTab)),
                    new PatchTarget(store.GetMethod("ForStation", AllInstance, null,
                        new[] { typeof(string), typeof(string) }, null),
                        nameof(AfterForStation), nameof(BeforeForStation)),
                    new PatchTarget(bar.GetMethod("Refresh", AllInstance), nameof(AfterTabRefresh)),
                    new PatchTarget(bar.GetMethod("FullCaption", AllInstance, null,
                        new[] { typeof(int) }, null), nameof(AfterFullCaption)),
                };

                if (targets.Any(t => t.Original == null ||
                    typeof(HideoutCraftTabsUiHooks).GetMethod(t.PostfixName, AllStatic) == null ||
                    (t.PrefixName != null &&
                     typeof(HideoutCraftTabsUiHooks).GetMethod(t.PrefixName, AllStatic) == null)))
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-craft-tabs-signature", () =>
                        "Hideout Craft Tabs 0.4.19 method signature changed; optional UI hooks skipped.");
                    return 0;
                }

                // Installing several independent callbacks is a single logical operation.
                // If the Nth Harmony.Patch fails (including a partially applied Nth patch),
                // remove only this optional mod's owner patches and permit a clean retry.
                var attempted = new List<MethodInfo>();
                try
                {
                    foreach (var target in targets)
                    {
                        var postfix = typeof(HideoutCraftTabsUiHooks).GetMethod(target.PostfixName, AllStatic);
                        var prefix = target.PrefixName == null ? null :
                            typeof(HideoutCraftTabsUiHooks).GetMethod(target.PrefixName, AllStatic);
                        attempted.Add(target.Original);
                        harmony.Patch(target.Original,
                            prefix: prefix == null ? null : new HarmonyMethod(prefix),
                            postfix: new HarmonyMethod(postfix));
                    }

                    Patched.Add(assembly);
                    return attempted.Count;
                }
                catch
                {
                    // This Harmony instance belongs exclusively to Hideout Craft Tabs.
                    // Do not remove other add-on or upstream Harmony owners.
                    foreach (var method in attempted)
                    {
                        try { harmony.Unpatch(method, HarmonyPatchType.All, harmony.Id); }
                        catch (Exception rollbackError) { Warn("patch-rollback", rollbackError); }
                    }
                    throw;
                }
            }
        }

        private sealed class PatchTarget
        {
            internal readonly MethodInfo Original;
            internal readonly string PostfixName;
            internal readonly string PrefixName;
            internal PatchTarget(MethodInfo original, string postfix, string prefix = null)
            {
                Original = original;
                PostfixName = postfix;
                PrefixName = prefix;
            }
        }

        private static void Warn(string subject, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-craft-tabs-" + subject,
                () => "Hideout Craft Tabs optional display localisation skipped (" + subject +
                      "): " + ex.Message);
        }

        // Positional argument __0 is the locale KEY, not an item name or user input.
        // Never translate the three keys used to name GameObjects/persistent tabs here.
        private static void AfterText(string __0, ref string __result)
        {
            if (!enabled || !LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(__0) ||
                !SafeDisplayKeys.TryGetValue(__0, out var english) ||
                !string.Equals(__result, english, StringComparison.Ordinal)) return;

            try
            {
                var translated = profiles?.Translate(ProfileId, Channel, english, LocaleMode.CurrentCulture());
                if (!string.IsNullOrEmpty(translated) &&
                    !string.Equals(translated, english, StringComparison.Ordinal))
                    __result = translated;
            }
            catch (Exception ex) { Warn("ui-text", ex); }
        }

        // Main panel: target only the two TextMeshPro labels; row names are left English.
        private static void AfterBuildPanel(object __instance)
        {
            try
            {
                var component = __instance as Component;
                if (component == null) return;
                // The first two direct Toggle children are Favorites and Available
                // in the 0.4.19 BuildPanel source. Their GameObject names can be
                // Russian, so never rely on a translated object name as an ID.
                int count = 0;
                foreach (var child in component.GetComponentsInChildren<Transform>(true))
                {
                    if (child.parent == null || child.parent.name != "Recipe grid contents" ||
                        child.GetComponent<Toggle>() == null) continue;
                    count++;
                    if (count == 1) TrackFirst<TMP_Text>(child, "favorites");
                    else if (count == 2) TrackFirst<TMP_Text>(child, "available");
                }
            }
            catch (Exception ex) { Warn("toggle-labels", ex); }
        }

        private static void AfterSearchBuild(object __instance)
        {
            try
            {
                var component = __instance as Component;
                if (component == null) return;
                var host = component.transform.Find("Search text");
                if (host == null) return;
                foreach (var label in host.GetComponentsInChildren<TMP_Text>(true))
                    Track(label, "search");
            }
            catch (Exception ex) { Warn("search-prompt", ex); }
        }

        private static void AfterSearchMenu()
        {
            try
            {
                var popup = ActivePopup();
                if (popup == null) return;
                TrackNamed<TMP_Text>(popup, "Search scope", "search_scope");
                TrackNamed<TMP_Text>(popup, "search_by_result", "search_by_result", true);
                TrackNamed<TMP_Text>(popup, "search_by_components", "search_by_components", true);
                TrackNamed<TMP_Text>(popup, "search_by_both", "search_by_both", true);
            }
            catch (Exception ex) { Warn("search-menu", ex); }
        }

        private static void AfterListMenu()
        {
            try
            {
                var popup = ActivePopup();
                if (popup == null) return;
                TrackNamed<Text>(popup, "all", "all");
                TrackNamed<Text>(popup, "unassigned", "unassigned");
            }
            catch (Exception ex) { Warn("tab-list", ex); }
        }

        private static void AfterRecipeMenu(bool __result)
        {
            if (!__result) return;
            try
            {
                var popup = ActivePopup();
                if (popup != null) TrackNamed<Text>(popup, "Remove recipe", "remove_recipe");
            }
            catch (Exception ex) { Warn("recipe-popup", ex); }
        }

        private static void AfterEditTab()
        {
            try
            {
                var popup = ActivePopup();
                if (popup != null) TrackNamed<Text>(popup, "Placeholder", "tab_name");
            }
            catch (Exception ex) { Warn("tab-editor", ex); }
        }

        // Prefix finds whether this station did not exist before ForStation().
        // Only such newly generated in-memory tab instances can be distinguished
        // from user-renamed or restored "New tab" names. Never change CraftTab.Name.
        private static void BeforeForStation(object __instance, string station, out bool __state)
        {
            __state = false;
            try
            {
                var entries = stationTabs?.GetValue(__instance) as IDictionary;
                __state = entries != null && !entries.Contains(station);
            }
            catch (Exception ex) { Warn("initial-tab-detect", ex); }
        }

        private static void AfterForStation(bool __state, object __result)
        {
            if (!__state || !enabled) return;
            try
            {
                var tabs = __result as IList;
                if (tabs == null || tabs.Count != 1 || tabs[0] == null) return;
                var actualName = tabName?.GetValue(tabs[0], null) as string;
                if (actualName != LabelOnlyKeys["new_tab"]) return;
                lock (Gate)
                    NewlyCreatedTabs.Add(new GeneratedTab { Tab = new WeakReference<object>(tabs[0]) });
            }
            catch (Exception ex) { Warn("initial-tab-track", ex); }
        }

        private static void AfterTabRefresh(object __instance)
        {
            try { ApplyGeneratedTabLabels(__instance, remember: true); }
            catch (Exception ex) { Warn("new-tab-caption", ex); }
        }

        private static void ApplyGeneratedTabLabels(object instance, bool remember)
        {
            if (!enabled || setTabLabel == null) return;
            var bar = instance as Component;
            if (bar == null) return;
            if (remember)
            {
                lock (Gate)
                {
                    for (int i = LiveTabBars.Count - 1; i >= 0; i--)
                    {
                        if (!LiveTabBars[i].TryGetTarget(out var existing) || existing == null)
                            LiveTabBars.RemoveAt(i);
                        else if (ReferenceEquals(existing, bar))
                            remember = false;
                    }
                    if (remember) LiveTabBars.Add(new WeakReference<Component>(bar));
                }
            }

            var buttons = barSlots?.GetValue(instance) as Array;
            var visible = barVisible?.GetValue(instance) as Array;
            if (buttons == null || visible == null) return;
            for (int i = 0; i < Math.Min(buttons.Length, visible.Length); i++)
            {
                var tab = visible.GetValue(i);
                var button = buttons.GetValue(i) as Button;
                if (tab == null || button == null || !IsGeneratedDefault(tab)) continue;
                // Even "New tab" can already be "New…" after the upstream
                // SetTabLabel truncation. An exact-label guard would miss it.
                var width = button.GetComponent<LayoutElement>()?.preferredWidth ?? 0f;
                if (width <= 12f) continue;
                setTabLabel.Invoke(null, new object[]
                    { button, DisplayFor("new_tab"), width });
            }
        }

        private static void AfterFullCaption(object __instance, int __0, ref string __result)
        {
            if (!string.Equals(__result, LabelOnlyKeys["new_tab"], StringComparison.Ordinal)) return;
            try
            {
                var visible = barVisible?.GetValue(__instance) as Array;
                if (visible == null || __0 < 0 || __0 >= visible.Length ||
                    !IsGeneratedDefault(visible.GetValue(__0))) return;
                __result = DisplayFor("new_tab");
            }
            catch (Exception ex) { Warn("new-tab-tooltip", ex); }
        }

        private static bool IsGeneratedDefault(object tab)
        {
            if (tab == null) return false;
            var stillDefault = string.Equals(tabName?.GetValue(tab, null) as string,
                LabelOnlyKeys["new_tab"], StringComparison.Ordinal);
            lock (Gate)
            {
                for (int i = NewlyCreatedTabs.Count - 1; i >= 0; i--)
                {
                    if (!NewlyCreatedTabs[i].Tab.TryGetTarget(out var created))
                    {
                        NewlyCreatedTabs.RemoveAt(i);
                        continue;
                    }
                    if (!ReferenceEquals(created, tab)) continue;
                    if (stillDefault) return true;
                    // A user has renamed this tab. Do not treat a later manually
                    // chosen "New tab" title as an autogenerated default.
                    NewlyCreatedTabs.RemoveAt(i);
                    return false;
                }
            }
            return false;
        }

        private static Component ActivePopup() =>
            currentPopup?.GetValue(null) as Component;

        private static void TrackNamed<T>(Component root, string row, string key,
            bool hasSelectionPrefix = false) where T : Component
        {
            foreach (var child in root.GetComponentsInChildren<Transform>(true))
            {
                if (child.name != row) continue;
                var label = child.GetComponentInChildren<T>(true);
                if (label == null) continue;
                if (hasSelectionPrefix)
                {
                    var current = ReadLabel(label);
                    var prefix = current.StartsWith("✓  ", StringComparison.Ordinal) ? "✓  " :
                        current.StartsWith("    ", StringComparison.Ordinal) ? "    " : null;
                    if (prefix == null) continue;
                    Track(label, key, prefix);
                }
                else Track(label, key);
            }
        }

        private static void TrackFirst<T>(Transform row, string key) where T : Component =>
            Track(row.GetComponentInChildren<T>(true), key);

        private static string ReadLabel(Component component)
        {
            if (component is TMP_Text tmp) return tmp.text;
            if (component is Text ui) return ui.text;
            return string.Empty;
        }

        private static void WriteLabel(Component component, string value)
        {
            if (component is TMP_Text tmp) tmp.text = value;
            else if (component is Text ui) ui.text = value;
        }

        private static void Track(Component component, string key, string prefix = "")
        {
            if (!enabled || component == null ||
                (!SafeDisplayKeys.ContainsKey(key) && !LabelOnlyKeys.ContainsKey(key))) return;
            lock (Gate)
            {
                for (int i = Labels.Count - 1; i >= 0; i--)
                {
                    if (!Labels[i].Target.TryGetTarget(out var existing) || existing == null)
                    {
                        Labels.RemoveAt(i);
                        continue;
                    }
                    if (ReferenceEquals(existing, component))
                    {
                        if (Labels[i].Key == key && Labels[i].Prefix == prefix)
                            Apply(Labels[i]);
                        return;
                    }
                }
                var label = new LiveLabel
                {
                    Target = new WeakReference<Component>(component),
                    Key = key,
                    Prefix = prefix,
                    LastValue = ReadLabel(component),
                };
                if (!IsRecognized(label.LastValue, key, prefix)) return;
                Labels.Add(label);
                Apply(label);
            }
        }

        private static bool IsRecognized(string current, string key, string prefix)
        {
            var source = SourceFor(key);
            if (current == prefix + source) return true;
            var translated = KoreanFor(key);
            if (!string.IsNullOrEmpty(translated) && current == prefix + translated) return true;
            // Non-Korean native locale is permitted only when it matches this exact key.
            var actual = NativeFor(key);
            return current == prefix + actual;
        }

        private static string SourceFor(string key) =>
            SafeDisplayKeys.TryGetValue(key, out var english) ? english :
            LabelOnlyKeys.TryGetValue(key, out english) ? english : string.Empty;

        private static string KoreanFor(string key)
        {
            var source = SourceFor(key);
            if (string.IsNullOrEmpty(source)) return source;
            return profiles?.Translate(ProfileId, Channel, source, "kr");
        }

        private static string NativeFor(string key)
        {
            try
            {
                var value = nativeText?.Invoke(null, new object[] { key }) as string;
                return string.IsNullOrEmpty(value) ? SourceFor(key) : value;
            }
            catch (Exception ex)
            {
                Warn("native-lookup", ex);
                return SourceFor(key);
            }
        }

        private static string DisplayFor(string key)
        {
            var native = NativeFor(key);
            var source = SourceFor(key);
            if (!LocaleMode.IsKoreanMode() ||
                !string.Equals(native, source, StringComparison.Ordinal)) return native;
            var translated = profiles?.Translate(ProfileId, Channel, source, LocaleMode.CurrentCulture());
            return !string.IsNullOrEmpty(translated) ? translated : native;
        }

        private static void Apply(LiveLabel label)
        {
            if (!label.Target.TryGetTarget(out var target) || target == null) return;
            var current = ReadLabel(target);
            if (current != label.LastValue && !IsRecognized(current, label.Key, label.Prefix))
                return; // Upstream has repurposed this component.
            var next = label.Prefix + DisplayFor(label.Key);
            if (current != next) WriteLabel(target, next);
            label.LastValue = next;
        }

        internal static void RefreshLanguage()
        {
            if (!enabled) return;
            try
            {
                lock (Gate)
                {
                    for (int i = Labels.Count - 1; i >= 0; i--)
                    {
                        if (!Labels[i].Target.TryGetTarget(out var label) || label == null)
                        {
                            Labels.RemoveAt(i);
                            continue;
                        }
                        Apply(Labels[i]);
                    }
                    for (int i = LiveTabBars.Count - 1; i >= 0; i--)
                    {
                        if (!LiveTabBars[i].TryGetTarget(out var bar) || bar == null)
                        {
                            LiveTabBars.RemoveAt(i);
                            continue;
                        }
                        ApplyGeneratedTabLabels(bar, remember: false);
                    }
                }
            }
            catch (Exception ex) { Warn("language-refresh", ex); }
        }
    }
}
