using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Text.RegularExpressions;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Hideout Interiors 1.2.0: scoped panel, catalog, search and dynamic labels.
    // Translate only the mod's final TMP/UI notification presentation. Do not alter
    // object names, stored keys, original filter comparisons, timers, or user input.
    internal static class HideoutInteriorsUiHooks
    {
        private const string ProfileId = "jrs.hideoutinteriors";
        private const string Channel = "small_ui";
        private const string DecorNames = "decor_names";
        // Hideout Last Stand installs its own decorations into Hideout Interiors.
        // Only the final TMP name/tab is translated; keys and registered categories stay English.
        private const string SiegeProfileId = "jrs.hideoutsiege";
        private const string AssemblyName = "HideoutInteriors";
        private const string TypeName = "HideoutInteriors.Interiors";
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private sealed class LabelState
        {
            internal string Source, Applied;
            internal TMP_FontAsset OriginalFont, AppliedFont;
            internal bool IsCatalogCell;
            // R037: only a category display label; Item4 remains the English key.
            internal string CategoryKind;
            internal string LibraryPrefix;
            internal bool IsMediaHint;
        }
        private static ConditionalWeakTable<TextMeshProUGUI, LabelState> states =
            new ConditionalWeakTable<TextMeshProUGUI, LabelState>();
        private static readonly List<WeakReference> labels = new List<WeakReference>();
        private static Harmony harmony;
        private static EditableProfiles profiles;
        private static bool enabled;
        private static TMP_FontAsset[] loadedFonts;
        private static int fontCheckFrame = -1000;
        private static FieldInfo tabButtonsField;
        // R038: source-owned media UI fields, never mutate dictionary keys or media source URLs.
        private static FieldInfo mediaBarRectField, mediaPartsField, mediaAddressField, mediaLibraryContentField;
        private static readonly string[] LibraryPrefixes = {
            "<color=#ffb840>SAVED</color>  ",
            "<color=#8a877f>VIDEO</color>  ",
            "<color=#8a877f>PICTURE</color>  "
        };
        private static readonly string[] MediaAddressHints = {
            "Click here: an address or a search",
            "Click here: a link to a video, YouTube, Twitch, a stream... or words to search YouTube for (Ctrl+V pastes)",
            "Click here and paste a link to a picture (Ctrl+V), or pick one of your files from LIBRARY"
        };
        // R038: only exact upstream media bar labels, never arbitrary screen text.
        private static readonly HashSet<string> MediaFixedLabels = new HashSet<string>(StringComparer.Ordinal) {
            "LIBRARY", "PASTE", "BACK", "FORWARD", "RELOAD", "HOME", "PAUSE", "-10 s", "+10 s", "MUTE",
            "DIMMER", "BRIGHTER", "PREV", "NEXT", "SAVE", "SMALLER", "BIGGER", "OWN SHAPE", "FRAME",
            "ADD TO LIST", "ALL FILES", "EVERY 10 s", "NO LIST", "WHOLE PAGE", "FOLDER", "DONE", "USE", "WATCH",
            "PLAY", "MUTED", "SAVED", "VIDEO ONLY", "REMOVE", "VIDEO", "PICTURE", "COMPUTER", "POSTER", "TV SCREEN"
        };
        private static readonly HashSet<string> MediaPartIds = new HashSet<string>(StringComparer.Ordinal) {
            "PAUSE", "MUTE", "BRIGHTER", "SAVE", "FRAME", "EVERY", "LISTCLEAR", "PAGE"
        };
        private static readonly HashSet<string> MediaFrameNames = new HashSet<string>(StringComparer.Ordinal) {
            "OWN", "NONE", "BLACK", "WHITE", "WOOD", "DARK WOOD", "GOLD", "SILVER"
        };
        private static FieldInfo statusTextField, tipTextField, resetLabelField, decorButtonField;
        // R003: Read-only upstream collection counts distinguish a multi-item status
        // from an actual object whose displayed name happens to contain "THINGS".
        private static FieldInfo selectionField, carryingField;
        // R005: These are the audited, private UI data structures. We never rewrite
        // query, Entry.Name, classification, saved keys, or the upstream comparisons.
        private static FieldInfo queryField, tabField, catalogField, itemLayoutField;
        private static FieldInfo cellsField, hiddenCellsField, contentField, searchTextField;
        private static MethodInfo cellMethod, prettyMethod, fillTabMethod, searchLookMethod;
        private static float searchCellWidth, searchCellHeight, searchGap;
        private static PropertyInfo gridWidth;
        private static MethodInfo extraLabel, ownTabEntries, isFavourite, metaOf;
        private static FieldInfo amber, hoveredField;
        private static volatile bool siegeReady;
        private static readonly Regex LimitLabel = new Regex(
            @"\A([^\r\n]+)(\n<size=11><color=#(?:a8a49a|d0674f)>)([0-9]+) of ([1-9][0-9]*)(</color></size>)\z",
            RegexOptions.CultureInvariant);
        private static bool lastSearchKoreanMode;
        private static object tooltipAttached, tooltipFailed;
        // Exactly verified Pretty(Transform.name) display names only. Populated from the
        // mod-specific exact-rule channel, not from a word dictionary or scene scan.
        private static readonly HashSet<string> verifiedNames = new HashSet<string>(StringComparer.Ordinal);
        private static readonly HashSet<string> siegeTranslatedNames = new HashSet<string>(StringComparer.Ordinal);
        private static readonly HashSet<string> siegeDecorNames = new HashSet<string>(StringComparer.Ordinal);
        private static readonly Dictionary<string, string> uppercaseNames = new Dictionary<string, string>(StringComparer.Ordinal);

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(ProfileId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                harmony = patcher; profiles = data; LoadVerifiedNames(data); enabled = true;
                lastSearchKoreanMode = LocaleMode.IsKoreanMode();
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            int patched = 0;
            foreach (var assembly in assemblies ?? new Assembly[0]) patched += PatchAssembly(assembly);
            return patched;
        }

        internal static void Disable()
        {
            if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            enabled = false;
            foreach (var reference in labels)
            {
                var label = reference.Target as TextMeshProUGUI;
                if (label == null || !states.TryGetValue(label, out var state)) continue;
                if (string.Equals(label.text, state.Applied, StringComparison.Ordinal))
                    label.text = state.Source;
                if (state.AppliedFont != null && label.font == state.AppliedFont && state.OriginalFont != null)
                    label.font = state.OriginalFont;
            }
            labels.Clear(); states = new ConditionalWeakTable<TextMeshProUGUI, LabelState>();
            Patched.Clear(); harmony = null; profiles = null;
            tabButtonsField = statusTextField = tipTextField = resetLabelField = decorButtonField = null;
            mediaBarRectField = mediaPartsField = mediaAddressField = mediaLibraryContentField = null;
            selectionField = carryingField = null;
            queryField = tabField = catalogField = itemLayoutField = null;
            cellsField = hiddenCellsField = contentField = searchTextField = null;
            cellMethod = prettyMethod = fillTabMethod = searchLookMethod = null;
            searchCellWidth = searchCellHeight = searchGap = 0;
            gridWidth = null; extraLabel = ownTabEntries = isFavourite = metaOf = null;
            amber = hoveredField = null; siegeReady = false;
            lastSearchKoreanMode = false;
            tooltipAttached = tooltipFailed = null; loadedFonts = null; fontCheckFrame = -1000;
            verifiedNames.Clear(); siegeDecorNames.Clear(); siegeTranslatedNames.Clear(); uppercaseNames.Clear();
        }

        // Called by the addon's existing locale-change dispatch; no per-frame Canvas scan.
        internal static void RefreshLanguage()
        {
            if (!enabled) return;
            // A language switch must update the *result set* as well as its labels.
            // Rebuild through the mod's own FillTab (no direct change to query).
            bool koreanNow = LocaleMode.IsKoreanMode();
            if (koreanNow != lastSearchKoreanMode)
            {
                lastSearchKoreanMode = koreanNow;
                try
                {
                    var currentQuery = queryField?.GetValue(null) as string;
                    if (!string.IsNullOrEmpty(currentQuery) && ContainsHangul(currentQuery) &&
                        contentField?.GetValue(null) != null) fillTabMethod?.Invoke(null, null);
                    searchLookMethod?.Invoke(null, null);
                }
                catch (Exception ex) { Warn("r005-refresh", ex); }
            }
            for (var i = labels.Count - 1; i >= 0; i--)
            {
                var label = labels[i].Target as TextMeshProUGUI;
                if (label == null) { labels.RemoveAt(i); continue; }
                if (!states.TryGetValue(label, out var state)) continue;
                // A later upstream writer owns the label when its value no longer equals
                // the source or our last translation. Do not rewrite that new content.
                if (!string.Equals(label.text, state.Applied, StringComparison.Ordinal) &&
                    !string.Equals(label.text, state.Source, StringComparison.Ordinal)) continue;
                Apply(label, state, state.Source);
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex) { Warn("late-load", ex); }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            lock (Gate)
            {
                if (!enabled || Patched.Contains(assembly)) return 0;
                var owner = assembly.GetType(TypeName, false);
                if (owner == null) { Warn("owner", new TypeLoadException(TypeName)); return 0; }
                const BindingFlags flags = BindingFlags.NonPublic | BindingFlags.Static;
                var plugin = assembly.GetType("HideoutInteriors.Plugin", false);
                const BindingFlags identity = BindingFlags.Public | BindingFlags.Static;
                var id = plugin?.GetField("Id", identity);
                var version = plugin?.GetField("Version", identity);
                if (id?.IsLiteral != true || version?.IsLiteral != true ||
                    (id.GetRawConstantValue() as string) != ProfileId ||
                    (version.GetRawConstantValue() as string) != "1.2.0") return 0;
                var text = owner.GetMethod("Text", flags, null, new[] {
                    typeof(string), typeof(Transform), typeof(string), typeof(float),
                    typeof(Vector2), typeof(Vector2), typeof(TextAlignmentOptions),
                    typeof(Color), typeof(bool)}, null);
                var fillTab = owner.GetMethod("FillTab", flags, null, Type.EmptyTypes, null);
                var tabs = owner.GetField("tabButtons", flags);
                var cell = owner.GetMethod("Cell", flags, null, new[] {
                    typeof(int), typeof(int), typeof(string), typeof(Texture2D), typeof(UnityEngine.UI.RawImage).MakeByRefType(), typeof(TextMeshProUGUI).MakeByRefType()}, null);
                if (text == null || text.ReturnType != typeof(TextMeshProUGUI) ||
                    fillTab == null || fillTab.ReturnType != typeof(void) || tabs == null)
                {
                    Warn("signature", new MissingMethodException("The audited Hideout Interiors Text/FillTab signatures were not found"));
                    return 0;
                }
                // Preserve R002 even if an R003-only method is unavailable. Two
                // independent patch groups: each group rolls back on failure.
                var baseMethods = new[] { text, fillTab };
                var baseHooks = new[] { nameof(AfterText), nameof(AfterFillTab) };
                var baseInstalled = new List<MethodInfo>();
                try
                {
                    for (int i = 0; i < baseMethods.Length; i++)
                    {
                        harmony.Patch(baseMethods[i], postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), baseHooks[i]));
                        baseInstalled.Add(baseMethods[i]);
                    }
                }
                catch (Exception ex)
                {
                    foreach (var method in baseInstalled)
                        try { harmony.Unpatch(method, HarmonyPatchType.Postfix, harmony.Id); } catch { }
                    Warn("r002-base-patch", ex);
                    return 0;
                }
                tabButtonsField = tabs;
                Patched.Add(assembly);
                // Cell returns a newly created, named TextMeshProUGUI child. The
                // Postfix touches that child only; Entry.Name/Key and search stay raw.
                bool cellInstalled = false;
                if (cell != null && cell.ReturnType == typeof(RectTransform))
                {
                    try { harmony.Patch(cell, postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), nameof(AfterCell))); cellInstalled = true; }
                    catch (Exception ex) { Warn("r004-cell-patch", ex); }
                }
                else Warn("r004-cell-signature", new MissingMethodException("Cell(int,int,string,Texture2D,out RawImage,out TextMeshProUGUI)"));

                // The input string is never intercepted. SearchLook owns just the
                // exact empty search placeholder. Search result extension is attached
                // to the already-installed FillTab Postfix and requires the exact
                // upstream UI collections and Cell signature.
                var searchLook = owner.GetMethod("SearchLook", flags, null, Type.EmptyTypes, null);
                var searchText = owner.GetField("searchText", flags);
                if (searchLook != null && searchLook.ReturnType == typeof(void) &&
                    searchText?.FieldType == typeof(TextMeshProUGUI))
                {
                    try
                    {
                        harmony.Patch(searchLook, postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), nameof(AfterSearchLook)));
                        searchLookMethod = searchLook;
                        searchTextField = searchText;
                    }
                    catch (Exception ex) { Warn("r005-search-look", ex); }
                }
                else Warn("r005-search-look-signature", new MissingMethodException("SearchLook() or searchText"));
                var boundCells = owner.GetField("cells", flags);
                if (boundCells != null && typeof(IList).IsAssignableFrom(boundCells.FieldType)) cellsField = boundCells;
                if (cellInstalled) ConfigureSearch(owner, flags, cell, fillTab);
                // The mod rewrites limited cards in-place after placement/removal.
                var limits = owner.GetMethod("RefreshLimits", flags, null, Type.EmptyTypes, null);
                if (limits != null && limits.ReturnType == typeof(void))
                {
                    try { harmony.Patch(limits, postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), nameof(AfterRefreshLimits))); }
                    catch (Exception ex) { Warn("r042-limits", ex); }
                }
                metaOf = owner.GetMethod("MetaOf", flags, null, new[] { typeof(Transform), typeof(bool) }, null);
                hoveredField = owner.GetField("hovered", flags);

                // RefreshRows rewrites the panel's list-tab counts without calling FillTab.
                // This optional patch must not disable the existing R002/R005 hooks.
                var refreshRows = owner.GetMethod("RefreshRows", flags, null, Type.EmptyTypes, null);
                if (refreshRows != null && refreshRows.ReturnType == typeof(void))
                {
                    try { harmony.Patch(refreshRows, postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), nameof(AfterRefreshRows))); }
                    catch (Exception ex) { Warn("r037-refresh-rows", ex); }
                }

                // R041: Tools/Layouts/Prefabs RowItem has narrow side controls
                // (LOOK/DELETE/SAVE). The *main* row text is a user-supplied name;
                // translate only the side controls with the upstream 58px width.
                var rowCell = owner.GetMethod("RowCell", flags, null, new[] {
                    typeof(float), typeof(float), typeof(string), typeof(Action), typeof(bool),
                    typeof(float), typeof(TextAlignmentOptions) }, null);
                if (rowCell != null && rowCell.ReturnType == typeof(UnityEngine.UI.Image))
                {
                    try { harmony.Patch(rowCell, postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), nameof(AfterRowCell))); }
                    catch (Exception ex) { Warn("r041-row-cell", ex); }
                }
                else Warn("r041-row-cell-signature", new MissingMethodException("RowCell(float,float,string,Action,bool,float,TextAlignmentOptions)"));

                // R038 media UI: creation, periodic state rewrite and library entries.
                // This independent patch group cannot disable R037 catalog/search hooks.
                var buildBar = owner.GetMethods(flags).SingleOrDefault(m => m.Name == "BuildBar" &&
                    m.ReturnType == typeof(void) && m.GetParameters().Length == 1);
                var barLook = owner.GetMethod("BarLook", flags, null, Type.EmptyTypes, null);
                var openLibrary = owner.GetMethod("OpenLibrary", flags, null, Type.EmptyTypes, null);
                var mediaRect = owner.GetField("barRect", flags);
                var parts = owner.GetField("barParts", flags);
                var addressText = owner.GetField("addressText", flags);
                var libraryContent = owner.GetField("libraryContent", flags);
                if (buildBar != null && barLook?.ReturnType == typeof(void) &&
                    openLibrary?.ReturnType == typeof(void) &&
                    mediaRect?.FieldType == typeof(RectTransform) &&
                    typeof(IDictionary).IsAssignableFrom(parts?.FieldType) &&
                    addressText?.FieldType == typeof(TextMeshProUGUI) &&
                    libraryContent?.FieldType == typeof(RectTransform))
                {
                    var mediaMethods = new[] { buildBar, barLook, openLibrary };
                    var mediaHooks = new[] { nameof(AfterBuildBar), nameof(AfterBarLook), nameof(AfterOpenLibrary) };
                    var mediaInstalled = new List<MethodInfo>();
                    try
                    {
                        for (int i = 0; i < mediaMethods.Length; i++)
                        {
                            harmony.Patch(mediaMethods[i], postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), mediaHooks[i]));
                            mediaInstalled.Add(mediaMethods[i]);
                        }
                        mediaBarRectField = mediaRect; mediaPartsField = parts;
                        mediaAddressField = addressText; mediaLibraryContentField = libraryContent;
                    }
                    catch (Exception ex)
                    {
                        foreach (var method in mediaInstalled)
                            try { harmony.Unpatch(method, HarmonyPatchType.Postfix, harmony.Id); } catch { }
                        Warn("r038-media-patch", ex);
                    }
                }
                else Warn("r038-media-signature", new MissingMethodException("BuildBar/BarLook/OpenLibrary or required media display fields"));

                var status = owner.GetMethod("Status", flags, null, Type.EmptyTypes, null);
                var tip = owner.GetMethod("DecorTip", flags, null, new[] { typeof(Transform) }, null);
                var resetClicked = owner.GetMethod("ResetClicked", flags, null, Type.EmptyTypes, null);
                var decorTick = owner.GetMethod("DecorTick", flags, null, Type.EmptyTypes, null);
                var refreshHidden = owner.GetMethod("RefreshHiddenTab", flags, null, Type.EmptyTypes, null);
                var decorButton = owner.GetMethod("DecorButton", flags, null, Type.EmptyTypes, null);
                var statusField = owner.GetField("statusText", flags);
                var tipField = owner.GetField("tipText", flags);
                var resetField = owner.GetField("resetLabel", flags);
                var buttonField = owner.GetField("decorButton", flags);
                var selectedField = owner.GetField("selection", flags);
                var carriedField = owner.GetField("carrying", flags);
                var methods = new[] { status, tip, resetClicked, decorTick, refreshHidden, decorButton };
                if (methods.Any(m => m == null) ||
                    methods.Any(m => m != null && m.ReturnType != typeof(void)) ||
                    statusField?.FieldType != typeof(TextMeshProUGUI) ||
                    tipField?.FieldType != typeof(TextMeshProUGUI) ||
                    resetField?.FieldType != typeof(TextMeshProUGUI) || buttonField == null ||
                    selectedField == null || !typeof(ICollection).IsAssignableFrom(selectedField.FieldType) ||
                    carriedField == null || !typeof(ICollection).IsAssignableFrom(carriedField.FieldType))
                {
                    Warn("r003-signature", new MissingMethodException("R003 dynamic UI methods/fields were not found; R002 stays enabled"));
                    return baseInstalled.Count + (cellInstalled ? 1 : 0);
                }
                var hooks = new[] {
                    nameof(AfterStatus), nameof(AfterDecorTip), nameof(AfterResetClicked),
                    nameof(AfterDecorTick), nameof(AfterRefreshHiddenTab), nameof(AfterDecorButton) };
                var installed = new List<MethodInfo>();
                try
                {
                    for (int i = 0; i < methods.Length; i++)
                    {
                        harmony.Patch(methods[i], postfix: new HarmonyMethod(typeof(HideoutInteriorsUiHooks), hooks[i]));
                        installed.Add(methods[i]);
                    }
                    statusTextField = statusField; tipTextField = tipField;
                    resetLabelField = resetField; decorButtonField = buttonField;
                    selectionField = selectedField; carryingField = carriedField;
                    return baseInstalled.Count + installed.Count + (cellInstalled ? 1 : 0);
                }
                catch (Exception ex)
                {
                    foreach (var method in installed)
                        try { harmony.Unpatch(method, HarmonyPatchType.Postfix, harmony.Id); } catch { }
                    Warn("r003-patch", ex);
                    return baseInstalled.Count + (cellInstalled ? 1 : 0);
                }
            }
        }

        private static void Warn(string target, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-interiors-r002-" + target,
                () => "Hideout Interiors R002 display localization skipped at " + target + ": " + ex.Message);
        }

        // An exact full-name list is populated only from independently confirmed
        // scene object names. Empty channel means no names are guessed/transformed.
        private static void LoadVerifiedNames(EditableProfiles data)
        {
            verifiedNames.Clear(); siegeDecorNames.Clear(); siegeTranslatedNames.Clear(); uppercaseNames.Clear();
            foreach (var doc in data.Documents)
            {
                if (doc.channels == null ||
                    (doc.mod_id != ProfileId && doc.mod_id != SiegeProfileId) ||
                    !doc.channels.TryGetValue(DecorNames, out var rows) || rows == null) continue;
                foreach (var row in rows)
                {
                    if (!row.enabled || string.IsNullOrEmpty(row.source) ||
                        string.IsNullOrEmpty(row.translation) || row.match_mode != "exact") continue;
                    if (doc.mod_id == SiegeProfileId)
                    {
                        siegeDecorNames.Add(row.source);
                        siegeTranslatedNames.Add(row.translation);
                    }
                    else verifiedNames.Add(row.source);
                }
            }
            // Uppercase strings emitted by Status/DecorTip must resolve to one
            // unambiguous canonical name, never to a fuzzy/partial word match.
            var ambiguous = new HashSet<string>(StringComparer.Ordinal);
            foreach (var source in verifiedNames.Concat(siegeDecorNames))
            {
                string upper = source.ToUpperInvariant();
                if (uppercaseNames.TryGetValue(upper, out var previous) && previous != source)
                { uppercaseNames.Remove(upper); ambiguous.Add(upper); }
                else if (!ambiguous.Contains(upper)) uppercaseNames[upper] = source;
            }
        }

        private static bool SiegeSourceLoaded()
        {
            if (siegeReady) return true;
            foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
            {
                var plugin = assembly.GetType("HideoutSiege.Plugin", false);
                if (plugin == null) continue;
                const BindingFlags flags = BindingFlags.Public | BindingFlags.Static;
                var id = plugin.GetField("Id", flags);
                var version = plugin.GetField("Version", flags);
                if (id?.IsLiteral == true && version?.IsLiteral == true &&
                    string.Equals(id.GetRawConstantValue() as string, SiegeProfileId, StringComparison.Ordinal) &&
                    (HideoutLastStandVersionGuard.IsSupported(version.GetRawConstantValue() as string) ||
                     string.Equals(version.GetRawConstantValue() as string, "1.0.2", StringComparison.Ordinal)))
                {
                    siegeReady = true;
                    return true;
                }
            }
            return false;
        }

        private static bool IsVerifiedName(string name) => verifiedNames.Contains(name) ||
            (siegeDecorNames.Contains(name) && SiegeSourceLoaded());

        private static string ExactDisplayName(string english, bool uppercase = false)
        {
            if (!LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(english)) return english;
            string canonical = english;
            if (!IsVerifiedName(canonical) &&
                (!uppercase || !uppercaseNames.TryGetValue(english, out canonical) ||
                 !IsVerifiedName(canonical))) return english;
            if (verifiedNames.Contains(canonical)) return profiles.Translate(ProfileId, DecorNames, canonical);
            return profiles.Translate(SiegeProfileId, DecorNames, canonical);
        }

        private static string TranslateOwnOrSiege(string english)
        {
            var translated = profiles.Translate(ProfileId, Channel, english);
            if (!string.Equals(translated, english, StringComparison.Ordinal)) return translated;
            if ((string.Equals(english, "Defences", StringComparison.Ordinal) ||
                 english.StartsWith("Defences (", StringComparison.Ordinal)) && SiegeSourceLoaded())
                return profiles.Translate(SiegeProfileId, Channel, english);
            return english;
        }

        // Hideout Interiors writes a list/hidden-list cell's final label here;
        // do not patch Pretty(), BuildCatalog() or the search's query comparison.
        private static void AfterCell(RectTransform __result, string __2)
        {
            if (!enabled || __result == null || __result.name != "Cell" || string.IsNullOrEmpty(__2)) return;
            try
            {
                const string hintSuffix = "\n<size=11>click to show</size>";
                // Media cards use their own formatted label, not a catalog Entry.Name.
                // This does not touch user file names, catalog keys, or the click action.
                bool ownMediaCard = __2.StartsWith("<b>Poster</b>\n", StringComparison.Ordinal) ||
                    __2.StartsWith("<b>TV screen</b>\n", StringComparison.Ordinal) ||
                    __2.StartsWith("<b>Computer</b>\n", StringComparison.Ordinal) ||
                    __2.StartsWith("<b>Open the media folder</b>\n", StringComparison.Ordinal);
                // Normal cards are bound only AFTER FillTab associates them with
                // an Entry. A bare Cell string could also be a media filename.
                if (!ownMediaCard && !__2.EndsWith(hintSuffix, StringComparison.Ordinal)) return;
                var child = __result.Find("Name");
                var label = child != null ? child.GetComponent<TextMeshProUGUI>() : null;
                if (label == null || !string.Equals(label.text, __2, StringComparison.Ordinal)) return;
                Capture(label, __2, !ownMediaCard);
            }
            catch (Exception ex) { Warn("r004-cell", ex); }
        }

        // BuildCatalog adds " 2", " 3", ... to repeats BEFORE adding mod entries.
        // Give the complete name priority (e.g. PlayStation 4).
        private static string NumberedBase(string name)
        {
            int pos = name.LastIndexOf(' ');
            if (pos < 1 || pos == name.Length - 1 || name[pos + 1] < '1' || name[pos + 1] > '9') return null;
            for (int i = pos + 2; i < name.Length; i++)
                if (name[i] < '0' || name[i] > '9') return null;
            if (!int.TryParse(name.Substring(pos + 1), out var n) || n < 2) return null;
            string stem = name.Substring(0, pos);
            return verifiedNames.Contains(stem) ? stem : null;
        }

        private static string CatalogName(string name)
        {
            if (!LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(name)) return name;
            if (IsVerifiedName(name)) return ExactDisplayName(name);
            string stem = NumberedBase(name);
            return stem == null ? name : ExactDisplayName(stem) + name.Substring(stem.Length);
        }

        private static bool OwnsName(string key, string kind, string name)
        {
            if (string.IsNullOrEmpty(key) || string.IsNullOrEmpty(name)) return false;
            if (!key.StartsWith("mod:", StringComparison.Ordinal))
                return verifiedNames.Contains(name) || NumberedBase(name) != null;
            if (key == "mod:hideoutinteriors.lamp" || key == "mod:hideoutinteriors.spot")
                return verifiedNames.Contains(name);
            return kind == "Defences" && (siegeDecorNames.Contains(name) || siegeTranslatedNames.Contains(name)) && SiegeSourceLoaded();
        }

        private static void CaptureCatalogCells(bool limitsOnly)
        {
            if (!(cellsField?.GetValue(null) is IList list)) return;
            foreach (var tuple in list)
            {
                var entry = TuplePart(tuple, "Item2");
                if (entry == null) continue;
                var t = entry.GetType();
                var label = t.GetField("Label")?.GetValue(entry) as TextMeshProUGUI;
                if (label == null || string.IsNullOrEmpty(label.text)) continue;
                string source = label.text;
                if (limitsOnly && source.IndexOf('\n') < 0) continue;
                string name = t.GetField("Name")?.GetValue(entry) as string;
                string key = t.GetField("Key")?.GetValue(entry) as string;
                string kind = t.GetField("Kind")?.GetValue(entry) as string;
                if (source != name && (kind != "Defences" || key == null || !key.StartsWith("mod:", StringComparison.Ordinal)
                    || !source.StartsWith(name + "\n", StringComparison.Ordinal)
                    || !LimitLabel.IsMatch(source))) continue;
                if (OwnsName(key, kind, name)) Capture(label, source, true);
            }
        }

        private static void AfterRefreshLimits()
        {
            if (!enabled) return;
            try { CaptureCatalogCells(true); }
            catch (Exception ex) { Warn("r042-refresh-limits", ex); }
        }

        private static string TranslateCell(string english)
        {
            if (!LocaleMode.IsKoreanMode()) return english;
            var limit = LimitLabel.Match(english);
            if (limit.Success)
            {
                var groups = limit.Groups;
                string item = ExactDisplayName(groups[1].Value);
                if (item == groups[1].Value && !siegeTranslatedNames.Contains(item)) return english;
                return item + groups[2].Value + groups[3].Value + " / " + groups[4].Value + groups[5].Value;
            }
            const string suffix = "\n<size=11>click to show</size>";
            bool hidden = english.EndsWith(suffix, StringComparison.Ordinal);
            string name = hidden ? english.Substring(0, english.Length - suffix.Length) : english;
            if (!hidden) return CatalogName(name);
            string translated = ExactDisplayName(name);
            string hint = profiles.Translate(ProfileId, Channel, "click to show");
            return translated + "\n<size=11>" + hint + "</size>";
        }

        // The upstream Status() uses exactly the same {what} slot for Pretty(name)
        // and "count + THINGS".  Only convert the aggregate when the original
        // (read-only) carrying/selection collection proves it is a multi-item label.
        // Do not touch Transform.name, Pretty(), saved keys or any UI input fields.
        private static string TranslateAggregateStatusHead(string source, bool moving)
        {
            var field = moving ? carryingField : selectionField;
            var collection = field?.GetValue(null) as ICollection;
            if (collection == null || collection.Count == 1) return source;
            var countText = collection.Count.ToString();
            return string.Equals(source, countText + " THINGS", StringComparison.Ordinal)
                ? "물건 " + countText + "개" : source;
        }

        // Apply only to the independently verified full name inside the original
        // object's display slot. Area headers and counts are not object names.
        private static string TranslateDynamicItemName(TextMeshProUGUI label, string english, string translated)
        {
            if (!LocaleMode.IsKoreanMode()) return translated;
            bool tip = ReferenceEquals(label, tipTextField?.GetValue(null));
            bool status = ReferenceEquals(label, statusTextField?.GetValue(null));
            if (!tip && !status) return translated;
            const string start = "<b>";
            const string end = "</b>";
            if (!english.StartsWith(start, StringComparison.Ordinal)) return translated;
            int close = english.IndexOf(end, start.Length, StringComparison.Ordinal);
            if (close < 0) return translated;
            string originalHead = english.Substring(start.Length, close - start.Length);
            string tail = english.Substring(close + end.Length);
            // An item itself may be named "MOVING TABLE"; only the upstream
            // carrying branch has the matching "belongs to" status suffix.
            bool moving = status && originalHead.StartsWith("MOVING ", StringComparison.Ordinal) &&
                          tail.StartsWith(" · belongs to ", StringComparison.Ordinal);
            bool aggregateContext = moving || (status && (
                tail.StartsWith(" · turning about ", StringComparison.Ordinal) ||
                tail.StartsWith(" · at ", StringComparison.Ordinal) ||
                tail.StartsWith(" · along ", StringComparison.Ordinal)));
            // Area icon header is followed by a newline, not an object slot.
            bool objectHead = moving || tail.StartsWith(" · ", StringComparison.Ordinal);
            // NameOf can supply an F2 user label equal to a stock object name.
            // Moving and axis descriptions use Pretty directly.
            if (objectHead && !aggregateContext && uppercaseNames.ContainsKey(originalHead))
            {
                var selection = selectionField?.GetValue(null) as IList;
                var thing = !tip && selection != null && selection.Count == 1
                    ? selection[0] as Transform : hoveredField?.GetValue(null) as Transform;
                if (thing == null || metaOf == null) return translated;
                var meta = metaOf.Invoke(null, new object[] { thing, false });
                if (!string.IsNullOrEmpty(meta?.GetType().GetField("Label")?.GetValue(meta) as string))
                    return translated;
            }
            if (objectHead)
            {
                string objectName = moving ? originalHead.Substring("MOVING ".Length) : originalHead;
                // This branch has an upstream "count + THINGS" supplier only on
                // Status()'s moving and axis paths.  A single item can genuinely be
                // named "3 THINGS"; its name must remain untouched.
                string korean = aggregateContext ? TranslateAggregateStatusHead(objectName, moving) : objectName;
                if (string.Equals(korean, objectName, StringComparison.Ordinal))
                    korean = ExactDisplayName(objectName, true);
                if (!string.Equals(objectName, korean, StringComparison.Ordinal))
                {
                    string slot = moving ? start + objectName + " 이동 중" : start + objectName + end;
                    string replacement = moving ? start + korean + " 이동 중" : start + korean + end;
                    if (translated.StartsWith(slot, StringComparison.Ordinal))
                        translated = replacement + translated.Substring(slot.Length);
                }
            }
            // One selected item in the area-icon assignment sentence is an
            // independent name slot. Do not translate the area name / target.
            const string clickStart = "\nClick: the ";
            const string clickEnd = " belongs to ";
            if (status)
            {
                int from = english.IndexOf(clickStart, StringComparison.Ordinal);
                if (from >= 0)
                {
                    from += clickStart.Length;
                    int to = english.IndexOf(clickEnd, from, StringComparison.Ordinal);
                    if (to > from)
                    {
                        string item = english.Substring(from, to - from);
                        string korean = ExactDisplayName(item);
                        string target = "클릭: 이제 " + item + "의 소속 구역";
                        if (korean != item && translated.Contains(target))
                            translated = translated.Replace(target, "클릭: 이제 " + korean + "의 소속 구역");
                    }
                }
            }
            return translated;
        }

        // R038: initial labels that Text("Kind") does not send to AfterText.
        private static bool MediaLabelOwned(TextMeshProUGUI label)
        {
            if (label == null) return false;
            var bar = mediaBarRectField?.GetValue(null) as RectTransform;
            var library = mediaLibraryContentField?.GetValue(null) as RectTransform;
            return (bar != null && label.transform.IsChildOf(bar)) ||
                   (library != null && label.transform.IsChildOf(library));
        }

        private static void AfterBuildBar()
        {
            if (!enabled) return;
            try
            {
                var bar = mediaBarRectField?.GetValue(null) as RectTransform;
                var kind = bar?.Find("Kind")?.GetComponent<TextMeshProUGUI>();
                if (kind == null) return;
                string english = kind.text;
                if (english.StartsWith("<b>", StringComparison.Ordinal) && english.EndsWith("</b>", StringComparison.Ordinal))
                    english = english.Substring(3, english.Length - 7);
                if ((english == "COMPUTER" || english == "POSTER" || english == "TV SCREEN") &&
                    profiles.CanTranslate(ProfileId, Channel, english)) Capture(kind, kind.text);
            }
            catch (Exception ex) { Warn("r038-build-bar", ex); }
        }

        // Upstream BarLook()/Part() writes to the *same* TMP labels every few frames.
        // Translate only audited barParts values after the original update.
        private static void AfterBarLook()
        {
            if (!enabled) return;
            try
            {
                var parts = mediaPartsField?.GetValue(null) as IDictionary;
                if (parts != null)
                {
                    foreach (DictionaryEntry entry in parts)
                    {
                        string id = entry.Key as string;
                        if (id == null || !MediaPartIds.Contains(id)) continue;
                        var label = TuplePart(entry.Value, "Item2") as TextMeshProUGUI;
                        if (label == null || !MediaLabelOwned(label)) continue;
                        string source = label.text;
                        if (states.TryGetValue(label, out var previous) &&
                            string.Equals(source, previous.Applied, StringComparison.Ordinal) &&
                            !string.Equals(previous.Applied, previous.Source, StringComparison.Ordinal)) continue;
                        if (!source.StartsWith("<b>", StringComparison.Ordinal) ||
                            !source.EndsWith("</b>", StringComparison.Ordinal)) continue;
                        string raw = source.Substring(3, source.Length - 7);
                        if (!IsAuditedMediaState(id, raw) || !profiles.CanTranslate(ProfileId, Channel, raw)) continue;
                        Capture(label, source);
                    }
                }
                var hintLabel = mediaAddressField?.GetValue(null) as TextMeshProUGUI;
                if (hintLabel == null) return;
                string text = hintLabel.text;
                const string open = "<color=#8a877f>";
                const string close = "</color>";
                if (!text.StartsWith(open, StringComparison.Ordinal) || !text.EndsWith(close, StringComparison.Ordinal)) return;
                string inner = text.Substring(open.Length, text.Length - open.Length - close.Length);
                if (!MediaAddressHints.Contains(inner) || !profiles.CanTranslate(ProfileId, Channel, inner)) return;
                Capture(hintLabel, text, mediaHint: true);
            }
            catch (Exception ex) { Warn("r038-bar-look", ex); }
        }

        private static bool IsAuditedMediaState(string id, string source)
        {
            switch (id)
            {
                case "PAUSE": return source == "PAUSE" || source == "PLAY";
                case "MUTE": return source == "MUTE" || source == "MUTED";
                case "SAVE": return source == "SAVE" || source == "SAVED";
                case "PAGE": return source == "VIDEO ONLY" || source == "WHOLE PAGE";
                case "BRIGHTER": return Regex.IsMatch(source, @"\ABRIGHTER [0-9]+%\z", RegexOptions.CultureInvariant);
                case "FRAME": return source.StartsWith("FRAME: ", StringComparison.Ordinal) &&
                    MediaFrameNames.Contains(source.Substring("FRAME: ".Length));
                case "EVERY": return Regex.IsMatch(source, @"\AEVERY [0-9]+ (min|s)\z", RegexOptions.CultureInvariant);
                case "LISTCLEAR": return source == "NO LIST" ||
                    Regex.IsMatch(source, @"\ALIST OF [0-9]+: CLEAR\z", RegexOptions.CultureInvariant);
                default: return false;
            }
        }

        // Keep user-defined library entry names/URLs byte-for-byte; translate only
        // the known colored SAVED/VIDEO/PICTURE prefix and the fixed REMOVE control.
        private static void AfterOpenLibrary()
        {
            if (!enabled) return;
            try
            {
                var content = mediaLibraryContentField?.GetValue(null) as RectTransform;
                if (content == null) return;
                var none = content.Find("None")?.GetComponent<TextMeshProUGUI>();
                if (none != null && profiles.CanTranslate(ProfileId, Channel, none.text)) Capture(none, none.text);
                for (int i = 0; i < content.childCount; i++)
                {
                    var row = content.GetChild(i);
                    if (row.name != "Row") continue;
                    var name = row.Find("Name")?.GetComponent<TextMeshProUGUI>();
                    if (name != null)
                    {
                        foreach (var prefix in LibraryPrefixes)
                        {
                            if (!name.text.StartsWith(prefix, StringComparison.Ordinal)) continue;
                            string sourceWord = prefix.Contains("SAVED") ? "SAVED" :
                                                prefix.Contains("VIDEO") ? "VIDEO" : "PICTURE";
                            if (profiles.CanTranslate(ProfileId, Channel, sourceWord))
                                Capture(name, name.text, libraryPrefix: prefix);
                            break;
                        }
                    }
                    var remove = row.Find("Remove/Label")?.GetComponent<TextMeshProUGUI>();
                    if (remove != null && remove.text == "REMOVE" && profiles.CanTranslate(ProfileId, Channel, "REMOVE"))
                        Capture(remove, remove.text);
                }
            }
            catch (Exception ex) { Warn("r038-library", ex); }
        }

        // RowItem names may be entered by the player (layouts, prefabs, groups).
        // Only the fixed side control has the original 58px width; never translate
        // the main row label or use a segment rule against a saved name.
        private static void AfterRowCell(UnityEngine.UI.Image __result, float __1, string __2)
        {
            if (!enabled || __result == null || Mathf.Abs(__1 - 58f) > .01f ||
                (__2 != "LOOK" && __2 != "DELETE" && __2 != "SAVE")) return;
            try
            {
                var label = __result.GetComponentInChildren<TextMeshProUGUI>();
                if (label != null && string.Equals(label.text, __2, StringComparison.Ordinal) &&
                    profiles.CanTranslate(ProfileId, Channel, __2)) Capture(label, __2);
            }
            catch (Exception ex) { Warn("r041-side-control", ex); }
        }

        private static void AfterText(TextMeshProUGUI __result, string __0, string __2, bool __8)
        {
            if (!enabled || __result == null || string.IsNullOrEmpty(__2)) return;
            // R041: ToolRows/PlacedRows/LayoutRows/PrefabRows create headers, captions,
            // notes and empty-state labels through Text(), not the existing Status hook.
            // Never translate the input field (Text) or arbitrary named catalog rows (Name).
            bool rowDisplay = __0 == "Header" || __0 == "Note" || __0 == "Caption" || __0 == "None" ||
                (__0 == "View" && __2 == "VIEW" && __8);
            bool boldToolButton = __0 == "Label" && !__8 &&
                __2.StartsWith("<b>", StringComparison.Ordinal) &&
                __2.EndsWith("</b>", StringComparison.Ordinal) &&
                __result.transform.parent != null &&
                string.Equals(__result.transform.parent.name, "Row " + __2, StringComparison.Ordinal);
            // Both RowButtons and RowItem call RowCell; only RowButtons supplies
            // the <b>...</b> wrapper. A plain RowCell is a saved/user-defined
            // row name or a side control handled by AfterRowCell above. Never run
            // generic segment translation against it (e.g. 'Poster' in filename).
            bool plainRowCell = __0 == "Label" && !boldToolButton &&
                __result.transform.parent != null &&
                string.Equals(__result.transform.parent.name, "Row " + __2, StringComparison.Ordinal);
            if (plainRowCell) return;
            if (!rowDisplay && !boldToolButton && __0 != "Title" && __0 != "Info" && __0 != "Label") return;
            try
            {
                if (boldToolButton)
                {
                    // Only RowButtons wraps the static option in <b>...</b> before
                    // RowCell creates a "Row <b>...</b>" parent. RowItem uses plain
                    // filenames and remains untouched even if a user calls a file SAVE.
                    string englishButton = __2.Substring(3, __2.Length - 7);
                    if (profiles.CanTranslate(ProfileId, Channel, englishButton)) Capture(__result, __2);
                    return;
                }
                if (rowDisplay)
                {
                    // Only known source-owned row strings; no user text, URL or
                    // user-supplied file/prefab name is rewritten.
                    if (profiles.CanTranslate(ProfileId, Channel, __2))
                        Capture(__result, __8 ? "<b>" + __2 + "</b>" : __2);
                    return;
                }
                // These labels can have the same spelling on unrelated mod screens.
                // R038 bar-specific rules run only under the original media bar/library.
                if (MediaFixedLabels.Contains(__2) && !MediaLabelOwned(__result))
                {
                    // Existing R037 labels (e.g. DONE) retain their previous behavior.
                    if (__2 != "DONE" && __2 != "DIMMER" && __2 != "BRIGHTER") return;
                }
                if (!profiles.CanTranslate(ProfileId, Channel, __2)) return;
                Capture(__result, __8 ? "<b>" + __2 + "</b>" : __2);
            }
            catch (Exception ex) { Warn("Text", ex); }
        }

        // Match the exact game-produced empty placeholder, not arbitrary user text.
        private static void AfterSearchLook()
        {
            if (!enabled || searchTextField == null) return;
            try
            {
                var label = searchTextField.GetValue(null) as TextMeshProUGUI;
                const string searchHint = "<color=#8a877f>Search...</color>";
                const string mediaHint = "<color=#8a877f>Search your files...</color>";
                if (label == null) return;
                if (LocaleMode.IsKoreanMode() &&
                    (string.Equals(label.text, searchHint, StringComparison.Ordinal) ||
                     string.Equals(label.text, mediaHint, StringComparison.Ordinal)) &&
                    profiles.CanTranslate(ProfileId, Channel,
                        string.Equals(label.text, searchHint, StringComparison.Ordinal)
                            ? "Search..." : "Search your files..."))
                {
                    // Only the upstream empty-search hint is translated; never the typed query.
                    Capture(label, label.text);
                }
                else if (LocaleMode.IsKoreanMode() && ContainsHangul(label.text))
                {
                    // Preserve the input and caret supplied by upstream Typing().
                    // Only its rendered glyph font may need replacing.
                    if (!states.TryGetValue(label, out var state))
                    {
                        state = new LabelState();
                        states.Add(label, state);
                        labels.Add(new WeakReference(label));
                    }
                    state.Source = state.Applied = label.text;
                    ApplyFont(label, state, label.text);
                }
                else if (states.TryGetValue(label, out var previous))
                {
                    // After a Hangul query, upstream may write an ASCII query or
                    // an empty active field. Restore only the font WE installed;
                    // otherwise it leaks into later English searches and modes.
                    if (previous.AppliedFont != null && label.font == previous.AppliedFont &&
                        previous.OriginalFont != null)
                        label.font = previous.OriginalFont;
                    previous.OriginalFont = previous.AppliedFont = null;
                    previous.Source = previous.Applied = label.text;
                }
            }
            catch (Exception ex) { Warn("r005-search-look", ex); }
        }

        private static bool ContainsHangul(string value)
        {
            foreach (char c in value)
                if ((c >= '\uac00' && c <= '\ud7a3') || (c >= '\u3130' && c <= '\u318f') ||
                    (c >= '\u1100' && c <= '\u11ff')) return true;
            return false;
        }

        // Validate every reflected member before enabling the optional search path.
        // Failure never disables the existing R002/R003/R004 display hooks.
        private static void ConfigureSearch(Type owner, BindingFlags flags, MethodInfo cell, MethodInfo fillTab)
        {
            try
            {
                var query = owner.GetField("query", flags);
                var tab = owner.GetField("tab", flags);
                var catalog = owner.GetField("catalog", flags);
                var layout = owner.GetField("itemLayout", flags);
                var cells = owner.GetField("cells", flags);
                var hidden = owner.GetField("hiddenCells", flags);
                var content = owner.GetField("content", flags);
                var pretty = owner.GetMethod("Pretty", flags, null, new[] { typeof(string) }, null);
                var width = owner.GetProperty("GridWidth", flags);
                var entryType = owner.GetNestedType("Entry", BindingFlags.NonPublic);
                if (entryType == null) throw new MissingMemberException("Entry");
                var format = owner.GetMethod("ExtraLabel", flags, null, new[] { entryType }, null);
                var own = owner.GetMethod("OwnTabEntries", flags, null, new[] { typeof(string) }, null);
                var fav = owner.GetMethod("IsFavourite", flags, null, new[] { typeof(string) }, null);
                var colour = owner.GetField("Amber", flags);
                var cellWidth = owner.GetField("CellWidth", flags);
                var cellHeight = owner.GetField("CellHeight", flags);
                var gap = owner.GetField("Gap", flags);
                if (query?.FieldType != typeof(string) || tab?.FieldType != typeof(string) ||
                    catalog == null || layout == null || cells == null || hidden == null ||
                    content?.FieldType != typeof(RectTransform) ||
                    pretty == null || pretty.ReturnType != typeof(string) ||
                    !typeof(IList).IsAssignableFrom(cells.FieldType) ||
                    !typeof(IList).IsAssignableFrom(hidden.FieldType) ||
                    !typeof(IDictionary).IsAssignableFrom(layout.FieldType) ||
                    width?.PropertyType != typeof(float) || format?.ReturnType != typeof(string) ||
                    own == null || !typeof(IEnumerable).IsAssignableFrom(own.ReturnType) ||
                    fav?.ReturnType != typeof(bool) || colour?.FieldType != typeof(Color) ||
                    cellWidth == null || cellHeight == null || gap == null ||
                    !cellWidth.IsLiteral || !cellHeight.IsLiteral || !gap.IsLiteral)
                {
                    Warn("r005-search-signature", new MissingMemberException("Search backing members changed"));
                    return;
                }
                queryField = query; tabField = tab; catalogField = catalog; itemLayoutField = layout;
                cellsField = cells; hiddenCellsField = hidden; contentField = content;
                prettyMethod = pretty; cellMethod = cell; fillTabMethod = fillTab;
                gridWidth = width; extraLabel = format; ownTabEntries = own; isFavourite = fav; amber = colour;
                searchCellWidth = (float)cellWidth.GetRawConstantValue();
                searchCellHeight = (float)cellHeight.GetRawConstantValue();
                searchGap = (float)gap.GetRawConstantValue();
            }
            catch (Exception ex) { Warn("r005-search-config", ex); }
        }

        private static object TuplePart(object tuple, string field)
        {
            return tuple?.GetType().GetField(field)?.GetValue(tuple);
        }

        private static object MakeTuple(IList list, object first, object second)
        {
            return Activator.CreateInstance(list.GetType().GetGenericArguments()[0], first, second);
        }

        // Return to the mod's own renderer and preserve every original English
        // match. Only rows with independently verified, exact Korean display names
        // can be ADDED. The original IndexOf comparisons stay in place.
        private static void AppendKoreanSearchMatches()
        {
            if (!enabled || !LocaleMode.IsKoreanMode() || verifiedNames.Count == 0 ||
                queryField == null || cellMethod == null) return;
            string search = queryField.GetValue(null) as string;
            if (string.IsNullOrEmpty(search) || !ContainsHangul(search)) return;
            var view = contentField.GetValue(null) as RectTransform;
            if (view == null) return;
            string activeTab = tabField.GetValue(null) as string;
            bool hidden = string.Equals(activeTab, "Hidden", StringComparison.Ordinal);
            var list = (hidden ? hiddenCellsField : cellsField).GetValue(null) as IList;
            if (list == null) return;
            var saved = new List<object>();
            foreach (var tuple in list) saved.Add(tuple);
            var originalSize = view.sizeDelta;
            var originalPosition = view.anchoredPosition;
            var originalCardPositions = new Dictionary<RectTransform, Vector2>();
            foreach (var tuple in saved)
            {
                var rect = TuplePart(tuple, "Item1") as RectTransform;
                if (rect != null) originalCardPositions[rect] = rect.anchoredPosition;
            }
            var newRects = new List<RectTransform>();
            var changedEntries = new List<Tuple<object, FieldInfo, object, FieldInfo, object, FieldInfo, object>>();
            float width = (float)gridWidth.GetValue(null, null);
            int columns = Mathf.Max(1, Mathf.FloorToInt((width + searchGap) / (searchCellWidth + searchGap)));
            try
            {
                if (hidden)
                {
                    var layout = itemLayoutField.GetValue(null) as IDictionary;
                    if (layout == null) return;
                    var included = new Dictionary<string, object>(StringComparer.Ordinal);
                    foreach (var tuple in saved)
                    {
                        var key = TuplePart(tuple, "Item2") as string;
                        if (key != null) included[key] = tuple;
                    }
                    foreach (DictionaryEntry pair in layout)
                    {
                        var key = pair.Key as string;
                        var hiddenField = pair.Value?.GetType().GetField("Hidden");
                        if (key == null || hiddenField == null || !(bool)hiddenField.GetValue(pair.Value)) continue;
                        int slash = key.LastIndexOf('/');
                        var name = prettyMethod.Invoke(null, new object[] { key.Substring(slash + 1) }) as string;
                        if (string.IsNullOrEmpty(name) || !verifiedNames.Contains(name)) continue;
                        string translated = ExactDisplayName(name);
                        if (string.Equals(name, translated, StringComparison.Ordinal) ||
                            translated.IndexOf(search, StringComparison.OrdinalIgnoreCase) < 0 || included.ContainsKey(key)) continue;
                        var args = new object[] { list.Count, columns, name + "\n<size=11>click to show</size>", null, null, null };
                        var rect = cellMethod.Invoke(null, args) as RectTransform;
                        if (rect == null) throw new InvalidOperationException("Hideout Cell returned null");
                        newRects.Add(rect);
                        var tuple = MakeTuple(list, rect, key);
                        list.Add(tuple); included[key] = tuple;
                    }
                    if (newRects.Count == 0) return;
                    list.Clear();
                    foreach (DictionaryEntry pair in layout)
                        if (pair.Key is string key && included.TryGetValue(key, out var tuple)) list.Add(tuple);
                }
                else
                {
                    if (activeTab == "Media" || activeTab == "Tools" || activeTab == "Placed" ||
                        activeTab == "Prefabs" || activeTab == "Layouts") return;
                    var own = ownTabEntries.Invoke(null, new object[] { activeTab }) as IEnumerable;
                    var catalog = own ?? (catalogField.GetValue(null) as IEnumerable);
                    if (catalog == null) return;
                    var included = new Dictionary<object, object>();
                    foreach (var tuple in saved)
                    {
                        var entry = TuplePart(tuple, "Item2");
                        if (entry != null) included[entry] = tuple;
                    }
                    var ordered = new List<object>();
                    foreach (var entry in catalog)
                    {
                        if (entry == null) continue;
                        var t = entry.GetType();
                        var nameField = t.GetField("Name");
                        var kindField = t.GetField("Kind");
                        var sourceField = t.GetField("Source");
                        var cardField = t.GetField("Cell");
                        var imageField = t.GetField("Image");
                        var labelField = t.GetField("Label");
                        if (nameField == null || kindField == null || sourceField == null ||
                            cardField == null || imageField == null || labelField == null) throw new MissingFieldException("Entry display fields changed");
                        var name = nameField.GetValue(entry) as string;
                        var kind = kindField.GetValue(entry) as string;
                        var key = t.GetField("Key")?.GetValue(entry) as string;
                        if (own == null && !string.Equals(activeTab, "All", StringComparison.Ordinal) &&
                            !string.Equals(activeTab, kind, StringComparison.Ordinal)) continue;
                        if ((sourceField.GetValue(entry) as Transform) == null) continue;
                        if (!included.ContainsKey(entry) && OwnsName(key, kind, name))
                        {
                            string translated = CatalogName(name);
                            if (!string.Equals(translated, name, StringComparison.Ordinal) &&
                                translated.IndexOf(search, StringComparison.OrdinalIgnoreCase) >= 0)
                            {
                                var picture = t.GetField("Picture")?.GetValue(entry);
                                var caption = extraLabel.Invoke(null, new[] { entry }) as string;
                                if (string.IsNullOrEmpty(caption)) continue;
                                var args = new object[] { list.Count, columns, caption, picture, null, null };
                                var rect = cellMethod.Invoke(null, args) as RectTransform;
                                if (rect == null) throw new InvalidOperationException("Hideout Cell returned null");
                                newRects.Add(rect);
                                var tuple = MakeTuple(list, rect, entry);
                                list.Add(tuple); included[entry] = tuple;
                                changedEntries.Add(Tuple.Create(entry, cardField, cardField.GetValue(entry),
                                    imageField, imageField.GetValue(entry), labelField, labelField.GetValue(entry)));
                                cardField.SetValue(entry, rect);
                                imageField.SetValue(entry, args[4]);
                                labelField.SetValue(entry, args[5]);
                                if (args[5] is TextMeshProUGUI cardLabel &&
                                    (bool)isFavourite.Invoke(null, new object[] { key }))
                                    cardLabel.color = (Color)amber.GetValue(null);
                            }
                        }
                        if (included.TryGetValue(entry, out var existing)) ordered.Add(existing);
                    }
                    if (newRects.Count == 0) return;
                    list.Clear();
                    foreach (var tuple in ordered) list.Add(tuple);
                }
                for (int n = 0; n < list.Count; n++)
                {
                    var rect = TuplePart(list[n], "Item1") as RectTransform;
                    if (rect == null) continue;
                    rect.anchoredPosition = new Vector2((n % columns) * (searchCellWidth + searchGap),
                        -(n / columns) * (searchCellHeight + searchGap));
                }
                int rows = (list.Count + columns - 1) / columns;
                view.sizeDelta = new Vector2(0, rows * (searchCellHeight + searchGap));
                view.anchoredPosition = Vector2.zero;
                // FillTab creates the empty-state message before this postfix.
                if (saved.Count == 0 && (activeTab == "Favourites" || activeTab == "Recent"))
                {
                    for (int i = view.childCount - 1; i >= 0; i--)
                    {
                        var child = view.GetChild(i);
                        if (child.name == "None" && child.GetComponent<TextMeshProUGUI>() != null)
                        { child.gameObject.SetActive(false); break; }
                    }
                }
            }
            catch (Exception ex)
            {
                // A failed optional search extension must not invalidate the original
                // search results or leave an added, untracked card clickable.
                list.Clear();
                foreach (var tuple in saved) list.Add(tuple);
                foreach (var original in changedEntries)
                {
                    original.Item2.SetValue(original.Item1, original.Item3);
                    original.Item4.SetValue(original.Item1, original.Item5);
                    original.Item6.SetValue(original.Item1, original.Item7);
                }
                foreach (var rect in newRects)
                    if (rect != null) UnityEngine.Object.Destroy(rect.gameObject);
                foreach (var oldCard in originalCardPositions)
                    if (oldCard.Key != null) oldCard.Key.anchoredPosition = oldCard.Value;
                view.sizeDelta = originalSize;
                view.anchoredPosition = originalPosition;
                Warn("r005-append", ex);
            }
        }

        // CategoryLabel() rewrites each label as "kind <color=#8a877f>N</color>".
        // Preserve the original numeric suffix and metadata. No modification of
        // tab, Item4, source filters or click delegates.
        private static void CaptureCategoryLabel(TextMeshProUGUI label, string kind)
        {
            if (label == null || string.IsNullOrEmpty(kind)) return;
            var source = label.text;
            const string countOpen = " <color=#8a877f>";
            bool isPlain = string.Equals(source, kind, StringComparison.Ordinal);
            bool hasCount = source != null &&
                source.StartsWith(kind + countOpen, StringComparison.Ordinal) &&
                source.EndsWith("</color>", StringComparison.Ordinal) &&
                source.Length > kind.Length + countOpen.Length + 8;
            // CategoryLabel supplies only a non-negative decimal count. Ignore
            // lookalike labels from other mods rather than translating their prefix.
            if (hasCount)
            {
                string count = source.Substring(kind.Length + countOpen.Length,
                    source.Length - kind.Length - countOpen.Length - "</color>".Length);
                if (!int.TryParse(count, out var number) || number < 0) hasCount = false;
            }
            if (!isPlain && !hasCount) return;
            if (!profiles.CanTranslate(ProfileId, Channel, kind) &&
                !(string.Equals(kind, "Defences", StringComparison.Ordinal) && SiegeSourceLoaded())) return;
            Capture(label, source, categoryKind: kind);
        }

        private static void CaptureTabButtons(bool hiddenOnly = false, bool ownOnly = false)
        {
            if (!enabled || tabButtonsField == null) return;
            var buttons = tabButtonsField.GetValue(null) as IEnumerable;
            if (buttons == null) return;
            foreach (var tuple in buttons)
            {
                if (tuple == null) continue;
                var type = tuple.GetType();
                var label = type.GetField("Item2")?.GetValue(tuple) as TextMeshProUGUI;
                var kind = type.GetField("Item4")?.GetValue(tuple) as string;
                if (hiddenOnly && kind != "Hidden") continue;
                if (ownOnly && kind != "Favourites" && kind != "Recent" &&
                    kind != "Prefabs" && kind != "Placed" && kind != "Layouts" && kind != "Tools") continue;
                CaptureCategoryLabel(label, kind);
            }
        }

        private static void AfterFillTab()
        {
            if (!enabled || tabButtonsField == null) return;
            // A fresh tab can replace hundreds of TMP objects in one search.
            if (labels.Count > 1024) labels.RemoveAll(reference => (reference.Target as TextMeshProUGUI) == null);
            try { CaptureTabButtons(); }
            catch (Exception ex) { Warn("tabs", ex); }
            // The original English results/keys are unchanged; Korean-only names
            // are appended by the existing separately verified search code.
            try { AppendKoreanSearchMatches(); }
            catch (Exception ex) { Warn("r042-search", ex); }
            try { CaptureCatalogCells(false); }
            catch (Exception ex) { Warn("r042-catalog", ex); }
        }

        private static void AfterRefreshRows()
        {
            if (!enabled || tabButtonsField == null) return;
            try { CaptureTabButtons(ownOnly: true); }
            catch (Exception ex) { Warn("r037-refresh-rows", ex); }
        }

        // Status/tooltip are rewritten by their upstream methods on different branches.
        // Postfix sees the final text, including live coordinates and original item names.
        // These values are captures in anchored JSON templates, never mutated in the game.
        private static void AfterStatus()
        {
            if (!enabled) return;
            try { CaptureDynamic(statusTextField?.GetValue(null) as TextMeshProUGUI); }
            catch (Exception ex) { Warn("status", ex); }
        }

        private static void AfterDecorTip()
        {
            if (!enabled) return;
            try { CaptureDynamic(tipTextField?.GetValue(null) as TextMeshProUGUI); }
            catch (Exception ex) { Warn("tip", ex); }
        }

        private static void CaptureDynamic(TextMeshProUGUI label)
        {
            if (label == null || string.IsNullOrEmpty(label.text)) return;
            // An unmodified label is a candidate source. A label still holding our own
            // translation (e.g. Status' six-frame early return) must not be recaptured.
            if (states.TryGetValue(label, out var previous) &&
                string.Equals(label.text, previous.Applied, StringComparison.Ordinal) &&
                !string.Equals(previous.Applied, previous.Source, StringComparison.Ordinal)) return;
            var value = label.text;
            if (!profiles.CanTranslate(ProfileId, Channel, value)) return;
            Capture(label, value);
        }

        private static void AfterResetClicked() { CaptureResetLabel(); }
        private static void AfterDecorTick() { CaptureResetLabel(); }

        private static void CaptureResetLabel()
        {
            if (!enabled) return;
            try
            {
                var label = resetLabelField?.GetValue(null) as TextMeshProUGUI;
                if (label == null) return;
                // Direct upstream writes, including the timeout restoring RESET ALL.
                if (label.text == "<b>CLICK AGAIN</b>" || label.text == "<b>RESET ALL</b>")
                    Capture(label, label.text);
            }
            catch (Exception ex) { Warn("reset", ex); }
        }

        private static void AfterRefreshHiddenTab()
        {
            // When Hidden is selected, FillTab's Postfix already handles it.
            // Otherwise RefreshHiddenTab writes this label directly.
            try { CaptureTabButtons(hiddenOnly: true); }
            catch (Exception ex) { Warn("hidden-tab", ex); }
        }

        // The top-level overview button does not use the mod's Text() helper.
        // Its tooltip is supplied as Func<string> callbacks. Replace just those
        // callbacks after original creation; preserve button identity and click action.
        private static void AfterDecorButton()
        {
            if (!enabled || decorButtonField == null) return;
            try
            {
                var button = decorButtonField.GetValue(null);
                if (button == null || ReferenceEquals(button, tooltipAttached) || ReferenceEquals(button, tooltipFailed)) return;
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                var method = button.GetType().GetMethods(flags).FirstOrDefault(m =>
                {
                    if (m.Name != "SetTooltipMessages") return false;
                    var pars = m.GetParameters();
                    return pars.Length >= 2 && pars[0].ParameterType == typeof(Func<string>) &&
                           pars[1].ParameterType == typeof(Func<string>) &&
                           pars.Skip(2).All(x => x.IsOptional);
                });
                if (method == null) { tooltipFailed = button; Warn("tooltip-signature", new MissingMethodException("SetTooltipMessages(Func<string>, Func<string>)")); return; }
                Func<string> text = () => enabled && profiles != null
                    ? profiles.Translate(ProfileId, Channel, "Decorate the hideout") : "Decorate the hideout";
                var pars2 = method.GetParameters();
                var args = new object[pars2.Length];
                args[0] = text; args[1] = text;
                for (int i = 2; i < args.Length; i++) args[i] = Type.Missing;
                method.Invoke(button, args);
                tooltipAttached = button;
            }
            catch (Exception ex) { tooltipFailed = decorButtonField.GetValue(null); Warn("tooltip", ex); }
        }

        private static void Capture(TextMeshProUGUI label, string original, bool isCatalogCell = false, string categoryKind = null,
            string libraryPrefix = null, bool mediaHint = false)
        {
            if (label == null || string.IsNullOrEmpty(original)) return;
            if (!states.TryGetValue(label, out var state))
            {
                state = new LabelState(); states.Add(label, state); labels.Add(new WeakReference(label));
            }
            state.Source = original;
            state.IsCatalogCell = isCatalogCell;
            state.CategoryKind = categoryKind;
            state.LibraryPrefix = libraryPrefix;
            state.IsMediaHint = mediaHint;
            Apply(label, state, original);
        }

        private static void Apply(TextMeshProUGUI label, LabelState state, string english)
        {
            if (label == null || state == null) return;
            var bold = english.Length >= 7 && english.StartsWith("<b>", StringComparison.Ordinal) &&
                       english.EndsWith("</b>", StringComparison.Ordinal);
            var raw = bold ? english.Substring(3, english.Length - 7) : english;
            string translated;
            try
            {
                const string searchPlaceholder = "<color=#8a877f>Search...</color>";
                const string mediaPlaceholder = "<color=#8a877f>Search your files...</color>";
                if (state.IsCatalogCell)
                    translated = TranslateCell(english);
                else if (!string.IsNullOrEmpty(state.LibraryPrefix))
                {
                    var prefix = state.LibraryPrefix;
                    string sourceWord = prefix.Contains("SAVED") ? "SAVED" :
                                        prefix.Contains("VIDEO") ? "VIDEO" : "PICTURE";
                    // Do not translate the user's saved bookmark or media filename.
                    string translatedWord = profiles.Translate(ProfileId, Channel, sourceWord);
                    translated = english.StartsWith(prefix, StringComparison.Ordinal)
                        ? prefix.Replace(sourceWord, translatedWord) + english.Substring(prefix.Length) : english;
                }
                else if (state.IsMediaHint)
                {
                    const string begin = "<color=#8a877f>";
                    const string end = "</color>";
                    string hint = english.Substring(begin.Length, english.Length - begin.Length - end.Length);
                    translated = begin + profiles.Translate(ProfileId, Channel, hint) + end;
                }
                else if (!string.IsNullOrEmpty(state.CategoryKind))
                {
                    // Translate only the original kind, retain color tags and count verbatim.
                    string kind = state.CategoryKind;
                    translated = english.StartsWith(kind, StringComparison.Ordinal)
                        ? TranslateOwnOrSiege(kind) + english.Substring(kind.Length)
                        : english;
                }
                else if (string.Equals(english, searchPlaceholder, StringComparison.Ordinal) ||
                         string.Equals(english, mediaPlaceholder, StringComparison.Ordinal))
                {
                    string hint = string.Equals(english, searchPlaceholder, StringComparison.Ordinal)
                        ? "Search..." : "Search your files...";
                    translated = "<color=#8a877f>" + profiles.Translate(ProfileId, Channel, hint) + "</color>";
                }
                else translated = TranslateOwnOrSiege(raw);
                if (!state.IsCatalogCell) translated = TranslateDynamicItemName(label, english, translated);
            }
            catch (Exception ex) { Warn("translation", ex); translated = english; }
            var chosen = state.IsCatalogCell ? translated : bold ? "<b>" + translated + "</b>" : translated;
            state.Applied = chosen;
            if (!string.Equals(label.text, chosen, StringComparison.Ordinal)) label.text = chosen;
            if (LocaleMode.IsKoreanMode())
            {
                try { ApplyFont(label, state, translated); }
                catch (Exception ex) { Warn("font", ex); }
            }
            else if (state.AppliedFont != null && label.font == state.AppliedFont && state.OriginalFont != null)
            {
                label.font = state.OriginalFont;
                state.OriginalFont = null; state.AppliedFont = null;
            }
        }

        private static bool SupportsHangul(TMP_FontAsset font, string text)
        {
            if (font == null) return false;
            foreach (var c in text)
            {
                if (!((c >= '\uac00' && c <= '\ud7a3') || (c >= '\u3130' && c <= '\u318f') ||
                      (c >= '\u1100' && c <= '\u11ff'))) continue;
                if (!font.HasCharacter(c)) return false;
            }
            return true;
        }

        private static void ApplyFont(TextMeshProUGUI label, LabelState state, string text)
        {
            if (SupportsHangul(label.font, text)) return;
            if (loadedFonts == null || Time.frameCount - fontCheckFrame >= 300)
            {
                loadedFonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();
                fontCheckFrame = Time.frameCount;
            }
            foreach (var font in loadedFonts ?? new TMP_FontAsset[0])
            {
                if (font == null || !SupportsHangul(font, text)) continue;
                if (state.OriginalFont == null) state.OriginalFont = label.font;
                if (font != label.font) { label.font = font; state.AppliedFont = font; }
                return;
            }
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-interiors-r002-font",
                () => "Hideout Interiors UI: a font containing the required Hangul glyphs was not found; Korean text may not render.");
        }
    }
}
