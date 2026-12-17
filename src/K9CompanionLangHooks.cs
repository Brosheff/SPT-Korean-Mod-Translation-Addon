using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using BepInEx.Configuration;
using HarmonyLib;
using SPT.EditableTranslations;
using UnityEngine;
using TMPro;

namespace SPT.ModKoreanAddon
{
    // K9 Companion 1.5.3: translate only the result of its OWN language lookup.
    // The source mod owns the UI, formatting, cached screen state and player choices.
    // Never edit the mod's lang folder, override ConfigEntry values, or re-enable 1.1.0 IL patches.
    internal static class K9CompanionLangHooks
    {
        private const string AssemblyName = "K9Companion";
        private const string ProfileId = "jrs.k9companion";
        private const string ExpectedVersion = "1.5.3";
        private const string PackRulePrefix = "k9-150-r002-";
        private const string Raid150RulePrefix = "k9-150-r003-";
        private const string PackTermPrefix = "k9-150-r002-term-";
        private const string NewRulePrefix = "k9-132-r002-";
        private const string RaidRulePrefix = "k9-132-r003-";
        private const string FinalRulePrefix = "k9-132-r005-";
        private const int DogOrderFirst = 7300;
        private const int DogOrderCount = 16;
        // Source-audited 1.3.2 kennel composites: the upstream Lang.T receives
        // interpolated names, remaining time and lock messages in one string.
        // These preexisting expressions are limited to their original K9 rules;
        // never enable all 1.1.0 regexes on the new language system.
        // Verbatim 1.1.0 rules whose English input is explicitly present and
        // meaning-checked in the 1.3.2 R002 DOG/kennel source catalogue.
        private static readonly HashSet<string> VerifiedLegacyExactIds = new HashSet<string>(StringComparer.Ordinal)
        {
            "ANY ENEMY", "ARMOUR LOCKER", "BED",
            "Both bowls are full.", "Comes with you.", "DEFENDS YOU",
            "FEED DOG", "FILL BOWLS", "Fleece-lined bed",
            "Full speed", "GIVE WATER", "Goes for every enemy it detects, and whoever shoots at you.",
            "HEAL DOG", "Jacket presets", "Kennel",
            "Kennel care is for out of raids.", "Makeshift Kennel", "NEEDS DROP",
            "NOT BUILT", "No K9 veterinary kit in your stash, lockers or gear (Dr. Yang sells them).", "No armour",
            "No dog food or meat in your stash, lockers or gear.", "No dog food or meat to fill the bowl with.", "No dog yet",
            "No drinking water in your stash, lockers or gear.", "No jacket this raid.", "No water to fill the bowl with.",
            "None on a Scav raid", "ON ORDER", "OPEN JACKET",
            "One thing at a time.", "Only follows you: it can't attack or be hurt, and enemies ignore it.", "PREMIUM STORAGE",
            "Plain bed", "RECOVERY", "RENAME",
            "REPAIR", "Runs straight at them.", "SMELLS LOOT WITHIN",
            "Stays home this raid.", "TRAIN DOG", "TRAINING",
            "Tactical K9 Facility", "The dog isn't wearing an armoured jacket.", "The dog's gear isn't set up yet: restart the SPT server (the K9 Companion server mod sets it up).",
            "The jacket is in full repair.", "Thermal bedding", "UPGRADE BED",
            "VET STATION", "WHEN TO ATTACK", "Warns you about enemies, and attacks when you order Over There.",
            "Working Dog Station", "You don't have a dog yet. Dr. Yang's questline (Trust Is Earned) brings you one.", "click to wear  ·  shift-click to save the jacket on the dog",
            "fully upgraded", "in the raid with you", "out of raids only",
            "you have no dog yet", "k9-screen-101", "k9-screen-103",
            "k9-screen-105", "k9-screen-106", "k9-screen-107",
            "k9-screen-108", "k9-screen-109", "k9-screen-110",
            "k9-screen-111", "k9-screen-112", "k9-screen-114",
            "k9-screen-115", "k9-screen-116", "k9-screen-117",
            "k9-screen-156", "k9-screen-kits-50", "k9-screen-built"
        };
        // Additional exact English inputs verified in 1.3.2 raid, commands and camera.
        // These 1.1.0 rows were preserved in R002 but not activated there.
        private static readonly HashSet<string> VerifiedRaidLegacyExactIds = new HashSet<string>(StringComparer.Ordinal)
        {
            "No dog.",
            "Survival needs are off.",
            "Your dog isn't with you.",
            "Cancel",
            "Choose a name (up to 16 characters).",
            "DOG",
            "Feed dog",
            "Follow me.",
            "Food and water are available at the hideout bed.",
            "Give water",
            "Give water to dog",
            "K9 Kennel upgrades",
            "Lie down.",
            "Move closer to pet your dog.",
            "Move closer to rename your dog.",
            "Move closer to the dishes.",
            "Open the kennel from its paw icon on the hideout overview.",
            "Please enter a name.",
            "Save",
            "Stay.",
            "NO SIGNAL",
            "Stays home: "
        };
        // These are the command captions in K9Companion.DogMenu.Labels, not game-wide gestures.
        // These 1.3.2 templates accept arbitrarily long values (e.g.
        // "Take {0}" consumes "Take Rex's gear"); they can mis-translate new
        // 1.5.3 composed messages before the precise R003 rules can match.
        // Keep their JSON history, but do not install these unsafe broad rules.
        private static readonly HashSet<string> ObsoleteBroadRaidTemplateIds = new HashSet<string>(StringComparer.Ordinal)
        {
            "k9-132-r003-068", "k9-132-r003-078", "k9-132-r003-082",
            "k9-132-r003-145", "k9-132-r003-169"
        };
        private static readonly HashSet<string> DogMenuLabels = new HashSet<string>(StringComparer.Ordinal)
        {
            "Over there (attack)", "Come here", "Sit", "Lie down", "Open jacket", "Feed",
            "Give water", "Go to bed", "Stay", "Follow", "Search (removed)",
            "Fetch (removed)", "When to attack", "Approach", "Bring to me"
        };
        private static readonly HashSet<string> VerifiedLegacyComposites = new HashSet<string>(StringComparer.Ordinal)
        {
            "k9-screen-142", "k9-screen-143", "k9-screen-144", "k9-screen-145",
            "k9-screen-146", "k9-screen-147", "k9-screen-148", "k9-screen-149",
            "k9-screen-150", "k9-screen-151", "k9-screen-152", "k9-screen-153"
        };
        private const BindingFlags StaticFlags = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        private static readonly object Gate = new object();
        private static Harmony harmony;
        private static TextRules clientText;
        private static FieldInfo languageEntry;
        private static bool active;
        private static bool patched;
        private static bool dogGroupPatched;
        private static bool bindNamePatched;
        private static FieldInfo dogGroupsField;
        private static FieldInfo dogHudValueField;
        private static FieldInfo dogApproachLineField;
        private static FieldInfo dogShownTabField;
        private static FieldInfo dogCamLabelField;
        private static TextRules packTerms;
        [ThreadStatic] private static string packRowShown;
        [ThreadStatic] private static string packRowFallbackBreed;
        private static MethodInfo nativeLangMethod;
        private static string lastDogTabCaption;
        private static string lastDogCamCaption;
        private static string lastDogHudDown;
        private static string lastDogHudKilled;

        internal static int Enable(Harmony owner, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (owner == null || data == null) return 0;
            var doc = data.Documents.SingleOrDefault(d => d.mod_id == ProfileId);
            if (doc == null || !doc.channels.TryGetValue("small_ui", out var rows)) return 0;
            // Isolate supported 1.5.3 from unchecked 1.1.0 regex/segment translations.
            // Reuse original exact entries, source-audited kennel composites, and
            // new 1.3.2 rules. Only the K9-owned Lang.T result is transformed.
            var selected = rows.Where(r => r.enabled && !string.IsNullOrEmpty(r.translation) &&
                !ObsoleteBroadRaidTemplateIds.Contains(r.id) &&
                (r.id != null && (r.id.StartsWith(PackRulePrefix, StringComparison.Ordinal) ||
                                  r.id.StartsWith(Raid150RulePrefix, StringComparison.Ordinal) ||
                                  r.id.StartsWith(NewRulePrefix, StringComparison.Ordinal) ||
                                  r.id.StartsWith(RaidRulePrefix, StringComparison.Ordinal) ||
                                  r.id.StartsWith(FinalRulePrefix, StringComparison.Ordinal)) ||
                 (VerifiedLegacyExactIds.Contains(r.id) || VerifiedRaidLegacyExactIds.Contains(r.id)) &&
                 string.Equals(r.match_mode, "exact", StringComparison.Ordinal) ||
                 VerifiedLegacyComposites.Contains(r.id) ||
                 string.Equals(r.match_mode, "segment", StringComparison.Ordinal) &&
                 r.source == "ready to deploy")).ToArray();
            if (!selected.Any(r => r.id != null && r.id.StartsWith(PackRulePrefix, StringComparison.Ordinal))) return 0;
            var terms = selected.Where(r => r.id != null &&
                r.id.StartsWith(PackTermPrefix, StringComparison.Ordinal)).ToArray();
            var display = selected.Where(r => r.id == null ||
                !r.id.StartsWith(PackTermPrefix, StringComparison.Ordinal)).ToArray();
            if (terms.Length == 0) return 0;
            lock (Gate)
            {
                if (active) return 0;
                // The term dictionary is used only by source-audited DOGS shapes.
                // A user-chosen dog name must never be translated just because it
                // coincides with an English breed/colour name.
                clientText = new TextRules(display);
                packTerms = new TextRules(terms);
                harmony = owner;
                active = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            int total = 0;
            foreach (var a in assemblies ?? Enumerable.Empty<Assembly>()) total += TryPatch(a);
            return total;
        }

        internal static void RetryPending()
        {
            if (!active || patched) return;
            foreach (var a in AppDomain.CurrentDomain.GetAssemblies())
                if (TryPatch(a) > 0) break;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (active) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                active = false;
                patched = false;
                harmony = null;
                clientText = null;
                packTerms = null;
                packRowShown = null;
                packRowFallbackBreed = null;
                languageEntry = null;
                dogGroupsField = null;
                dogHudValueField = null;
                dogApproachLineField = null;
                dogShownTabField = null;
                dogCamLabelField = null;
                nativeLangMethod = null;
                lastDogTabCaption = null;
                lastDogCamCaption = null;
                lastDogHudDown = null;
                lastDogHudKilled = null;
                dogGroupPatched = false;
                bindNamePatched = false;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs e)
        {
            try { TryPatch(e.LoadedAssembly); }
            catch (Exception ex) { Warn("late", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName,
                    StringComparison.OrdinalIgnoreCase)) return 0;
            var plugin = assembly.GetType("K9Companion.Plugin", false);
            var id = plugin?.GetField("Id", StaticFlags);
            var version = plugin?.GetField("Version", StaticFlags);
            if (id == null || !id.IsLiteral || id.FieldType != typeof(string) ||
                version == null || !version.IsLiteral || version.FieldType != typeof(string) ||
                !string.Equals(id.GetRawConstantValue() as string, ProfileId, StringComparison.Ordinal) ||
                !string.Equals(version.GetRawConstantValue() as string, ExpectedVersion, StringComparison.Ordinal)) return 0;

            var lang = assembly.GetType("K9Companion.Lang", false);
            var method = lang?.GetMethod("T", StaticFlags, null, new[] { typeof(string) }, null);
            var entry = plugin.GetField("Language", StaticFlags);
            if (method == null || !method.IsStatic || method.ReturnType != typeof(string) ||
                entry == null || !entry.IsStatic ||
                !typeof(ConfigEntry<string>).IsAssignableFrom(entry.FieldType))
            {
                Warn("signature", new MissingMethodException("K9 Companion 1.5.3 Lang.T/Plugin.Language signature changed"));
                return 0;
            }
            lock (Gate)
            {
                if (!active || patched || harmony == null) return 0;
                try
                {
                    harmony.Patch(method,
                        postfix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterTranslate)));
                    languageEntry = entry;
                    patched = true;
                    dogShownTabField = assembly.GetType("K9Companion.DogTab", false)?.GetField("shownTab", StaticFlags);
                    nativeLangMethod = method;
                    int packRowHooks = TryPatchPackRow(assembly);
                    // R003: original K9 1.5.3 source-audited raid UI only. Each
                    // optional hook checks its own method signature and fails closed.
                    int directUiHooks = TryPatchApproachLine(assembly);
                    int raidHooks = TryPatchDogMenu(assembly)
                        + TryPatchDogHud(assembly)
                        + TryPatchDogRename(assembly)
                        + TryPatchDogCam(assembly)
                        + TryPatchDogInteraction(assembly)
                        + TryPatchKennelTooltip(assembly)
                        + TryPatchKennelPlacementReason(assembly)
                        + TryPatchKennelMovableName(assembly)
                        + TryPatchInteriorsArea(assembly);
                    return 1 + packRowHooks + directUiHooks + raidHooks;
                }
                catch (Exception ex) { Warn("patch", ex); return 0; }
            }
        }

        // K9 1.5.3 DogScreen.RefreshBehaviour rewrites approachLine on every
        // Refresh() tick without Lang.T. Translate only this K9-owned, final TMP
        // label after the original has updated the behaviour buttons and state.
        // Do not patch DogScreen.Text or the original setting/click callbacks.
        private static int TryPatchApproachLine(Assembly assembly)
        {
            try
            {
                var screen = assembly.GetType("K9Companion.DogScreen", false);
                var refresh = screen?.GetMethod("RefreshBehaviour",
                    BindingFlags.Instance | BindingFlags.NonPublic, null, Type.EmptyTypes, null);
                var labelField = screen?.GetField("approachLine",
                    BindingFlags.Instance | BindingFlags.NonPublic);
                if (refresh == null || refresh.ReturnType != typeof(void) ||
                    labelField == null || labelField.FieldType != typeof(TextMeshProUGUI)) return 0;
                harmony.Patch(refresh, postfix: new HarmonyMethod(
                    typeof(K9CompanionLangHooks), nameof(AfterRefreshBehaviour)));
                dogApproachLineField = labelField;
                return 1;
            }
            catch (Exception ex) { Warn("approach-install", ex); return 0; }
        }

        private static void AfterRefreshBehaviour(object __instance)
        {
            if (!UseKoreanDisplay() || __instance == null || dogApproachLineField == null) return;
            try
            {
                var label = dogApproachLineField.GetValue(__instance) as TextMeshProUGUI;
                if (label == null) return;
                string english = label.text;
                if (!IsK9ApproachDescription(english)) return;
                string translated = clientText.Translate(english, LocaleMode.CurrentCulture());
                if (!string.Equals(translated, english, StringComparison.Ordinal)) label.text = translated;
            }
            catch (Exception ex) { Warn("approach-refresh", ex); }
        }

        // The only three approach descriptions assigned by the 1.5.3 source.
        // The auto range is a displayed rounded number, never a config value to edit.
        private static bool IsK9ApproachDescription(string english)
        {
            if (english == "Works its way in out of sight, then rushes the last few metres." ||
                english == "Runs straight at them.") return true;
            const string prefix = "Straight at anything within ";
            const string suffix = " m, and works its way in to anything further off.";
            if (string.IsNullOrEmpty(english) ||
                !english.StartsWith(prefix, StringComparison.Ordinal) ||
                !english.EndsWith(suffix, StringComparison.Ordinal)) return false;
            string distance = english.Substring(prefix.Length,
                english.Length - prefix.Length - suffix.Length);
            return distance.Length > 0 && distance.All(c => c >= '0' && c <= '9');
        }

        // DogInteraction.Actions is K9's own Harmony prefix for player interaction.
        // It has already built a K9-only AvailableInteractionState when it returns
        // false. Translate action.Name only; never touch callbacks, disabled state,
        // selected ID or stored dog names. Vanilla/other-mod interactions return true.
        private static int TryPatchDogInteraction(Assembly assembly)
        {
            try
            {
                var owner = assembly.GetType("K9Companion.DogInteraction", false);
                var method = owner?.GetMethod("Actions", StaticFlags);
                var parameters = method?.GetParameters();
                if (method == null || !method.IsStatic || method.ReturnType != typeof(bool) ||
                    parameters == null || parameters.Length != 3 ||
                    parameters[0].ParameterType.Name != "GamePlayerOwner" ||
                    parameters[1].ParameterType.Name != "IInteractive" ||
                    !parameters[2].ParameterType.IsByRef ||
                    parameters[2].ParameterType.GetElementType()?.Name != "AvailableInteractionState") return 0;
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterDogInteraction)));
                return 1;
            }
            catch (Exception ex) { Warn("raid-interactions", ex); return 0; }
        }

        private static void AfterDogInteraction(bool __result, object[] __args)
        {
            if (!active || __result || !UseKoreanDisplay() || __args == null || __args.Length != 3) return;
            try
            {
                object state = __args[2];
                if (state == null) return;
                var type = state.GetType();
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                object actions = type.GetProperty("Actions", flags)?.GetValue(state, null)
                    ?? type.GetField("Actions", flags)?.GetValue(state);
                if (!(actions is IEnumerable list)) return;
                string culture = LocaleMode.CurrentCulture();
                foreach (object action in list)
                {
                    if (action == null) continue;
                    var actionType = action.GetType();
                    var nameProperty = actionType.GetProperty("Name", flags);
                    var nameField = actionType.GetField("Name", flags);
                    string original = nameProperty?.GetValue(action, null) as string
                        ?? nameField?.GetValue(action) as string;
                    string translated = TranslateDogInteractionLabel(original, culture);
                    if (translated == null || translated == original) continue;
                    if (nameProperty != null && nameProperty.CanWrite) nameProperty.SetValue(action, translated, null);
                    else if (nameField != null && !nameField.IsInitOnly) nameField.SetValue(action, translated);
                }
            }
            catch (Exception ex) { Warn("raid-interaction-label", ex); }
        }

        private static string TranslateDogInteractionLabel(string english, string culture)
        {
            if (string.IsNullOrEmpty(english)) return english;
            // Original literals from K9Companion/Companion.Orders.cs:Actions/Kennel.
            // Prioritize precise dynamic patterns over the older generic 'Take {0}'.
            const string takeStart = "Take ", takeEnd = "'s gear";
            if (english.StartsWith(takeStart, StringComparison.Ordinal) &&
                english.EndsWith(takeEnd, StringComparison.Ordinal) &&
                english.Length > takeStart.Length + takeEnd.Length)
                return english.Substring(takeStart.Length, english.Length - takeStart.Length - takeEnd.Length) + "의 장비 회수";
            if (english.StartsWith("Revive ", StringComparison.Ordinal) && english.Length > 7)
            {
                string tail = english.Substring(7);
                int reason = tail.IndexOf(": ", StringComparison.Ordinal);
                if (reason < 0) return tail + " 소생";
                return tail.Substring(0, reason) + " 소생: " + clientText.Translate(tail.Substring(reason + 2), culture);
            }
            if (english.StartsWith("Pet ", StringComparison.Ordinal) && english.Length > 4)
                return english.Substring(4) + " 쓰다듬기";
            if (english == "The food bowl is full") return "먹이 그릇이 가득 찼습니다";
            if (english == "The water bowl is full") return "물그릇이 가득 찼습니다";
            foreach (string kind in new[] { "food", "water" })
            {
                string prefix = "Fill the " + kind + " bowl (";
                if (english.StartsWith(prefix, StringComparison.Ordinal) &&
                    english.EndsWith("%)", StringComparison.Ordinal) &&
                    int.TryParse(english.Substring(prefix.Length, english.Length - prefix.Length - 2), out _))
                    return (kind == "food" ? "먹이 그릇" : "물그릇") + " 채우기 (" +
                        english.Substring(prefix.Length);
            }
            // The native interaction action is called "Open " + JacketWord(item).
            // Only these three jacket terms occur in the source 1.5.3 comment.
            foreach (var term in new[] { "chest rig", "pocket vest", "camera vest" })
                if (english == "Open " + term)
                    return (term == "chest rig" ? "가슴 장비" :
                        term == "pocket vest" ? "수납 조끼" : "카메라 조끼") + " 열기";
            // K9's own existing exact/templated UI rows cover Feed, Give water,
            // disabled reasons and Kennel upgrades.
            string result = clientText.Translate(english, culture);
            if (result != english) return result;
            foreach (string prefix in new[] { "Feed: ", "Give water: " })
                if (english.StartsWith(prefix, StringComparison.Ordinal))
                    return clientText.Translate(prefix.Substring(0, prefix.Length - 2), culture) + ": " +
                           clientText.Translate(english.Substring(prefix.Length), culture);
            return english;
        }

        // Hideout Extensions' unmovable reason is a DISPLAY TOOLTIP, not an ID.
        // Intercept only the K9-owned forwarding method; never patch its API.
        private static int TryPatchKennelTooltip(Assembly assembly)
        {
            try
            {
                var type = assembly.GetType("K9Companion.HideoutExtensionsLink", false);
                var method = type?.GetMethod("Refuse", StaticFlags);
                var args = method?.GetParameters();
                if (method == null || !method.IsStatic || method.ReturnType != typeof(void) ||
                    args == null || args.Length != 2 || args[0].ParameterType != typeof(GameObject) ||
                    args[1].ParameterType != typeof(string)) return 0;
                harmony.Patch(method, prefix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(BeforeKennelTooltip)));
                return 1;
            }
            catch (Exception ex) { Warn("kennel-tooltip", ex); return 0; }
        }

        private static void BeforeKennelTooltip(ref string __1)
        {
            if (!UseKoreanDisplay() || string.IsNullOrEmpty(__1)) return;
            try { __1 = clientText.Translate(__1, LocaleMode.CurrentCulture()); }
            catch (Exception ex) { Warn("kennel-tooltip-label", ex); }
        }

        // Hideout Extensions invokes MovableThing.Check directly, bypassing
        // K9's Lang.T and HideoutExtensionsLink.Refuse. Translate only the
        // string returned by the K9-owned placement validator; do not change
        // the placement position, validity decision, or callback parameters.
        private static int TryPatchKennelPlacementReason(Assembly assembly)
        {
            try
            {
                var type = assembly.GetType("K9Companion.Companion", false);
                var method = type?.GetMethod("KennelCheck",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic,
                    null, new[] { typeof(Vector3), typeof(Quaternion) }, null);
                if (method == null || method.ReturnType != typeof(string)) return 0;
                harmony.Patch(method, postfix: new HarmonyMethod(
                    typeof(K9CompanionLangHooks), nameof(AfterKennelPlacementReason)));
                return 1;
            }
            catch (Exception ex) { Warn("kennel-placement-reason", ex); return 0; }
        }

        private static void AfterKennelPlacementReason(ref string __result)
        {
            if (!UseKoreanDisplay() || clientText == null || string.IsNullOrEmpty(__result)) return;
            try { __result = clientText.Translate(__result, LocaleMode.CurrentCulture()); }
            catch (Exception ex) { Warn("kennel-placement-label", ex); }
        }

        // The display Name on K9's Hideout Extensions MovableThing is assigned
        // from the single literal in HideoutExtensionsLink.Offer. Unlike its
        // Root/Icon/Check/Placed fields, this string is not an identifier.
        // Inject a translation call only at that K9-owned literal, leaving the
        // external Hideout Extensions API and other mods' movable items alone.
        private static int TryPatchKennelMovableName(Assembly assembly)
        {
            try
            {
                var type = assembly.GetType("K9Companion.HideoutExtensionsLink", false);
                var method = type?.GetMethod("Offer", StaticFlags);
                var parameters = method?.GetParameters();
                if (method == null || method.ReturnType != typeof(void) ||
                    parameters == null || parameters.Length != 3 ||
                    parameters[0].ParameterType != typeof(GameObject) ||
                    parameters[1].ParameterType != typeof(Transform) ||
                    parameters[2].ParameterType.FullName != "K9Companion.Companion") return 0;
                harmony.Patch(method, transpiler: new HarmonyMethod(
                    typeof(K9CompanionLangHooks), nameof(TranslateKennelOfferName)));
                return 1;
            }
            catch (Exception ex) { Warn("kennel-placement-name", ex); return 0; }
        }

        private static IEnumerable<CodeInstruction> TranslateKennelOfferName(IEnumerable<CodeInstruction> source)
        {
            foreach (var instruction in source)
            {
                yield return instruction;
                if (instruction.opcode == OpCodes.Ldstr &&
                    string.Equals(instruction.operand as string, "K9 Kennel", StringComparison.Ordinal))
                    yield return new CodeInstruction(OpCodes.Call, AccessTools.Method(
                        typeof(K9CompanionLangHooks), nameof(KennelOfferDisplayName)));
            }
        }

        private static string KennelOfferDisplayName(string english)
        {
            if (!UseKoreanDisplay() || clientText == null) return english;
            try { return clientText.Translate(english, LocaleMode.CurrentCulture()); }
            catch (Exception ex) { Warn("kennel-offer-label", ex); return english; }
        }

        // InteriorsLink.Add(key,displayName,root): key remains unchanged and
        // user-given names are retained. The external plugin consumes only name.
        private static int TryPatchInteriorsArea(Assembly assembly)
        {
            try
            {
                var type = assembly.GetType("K9Companion.InteriorsLink", false);
                var method = type?.GetMethod("Add", StaticFlags);
                var args = method?.GetParameters();
                if (method == null || !method.IsStatic || method.ReturnType != typeof(void) ||
                    args == null || args.Length != 3 || args[0].ParameterType != typeof(string) ||
                    args[1].ParameterType != typeof(string) || args[2].ParameterType != typeof(Transform)) return 0;
                harmony.Patch(method, prefix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(BeforeInteriorsArea)));
                return 1;
            }
            catch (Exception ex) { Warn("kennel-interiors", ex); return 0; }
        }

        private static void BeforeInteriorsArea(string __0, ref string __1)
        {
            if (!UseKoreanDisplay() || __0 == null || !__0.StartsWith("k9.kennel.", StringComparison.Ordinal) ||
                string.IsNullOrEmpty(__1) || !__1.EndsWith("'s kennel", StringComparison.Ordinal)) return;
            string dogName = __1.Substring(0, __1.Length - "'s kennel".Length);
            __1 = (dogName == "the dog" ? "반려견" : dogName) + "의 견사";
        }

        // PackRow writes a display name from PackDog.Shown. On an unnamed dog,
        // it is a breed fallback; when Name is set, it is user-owned data even
        // if it happens to be "Beagle". Keep the synchronous rendering scope
        // until the original PackRow returns or throws.
        private static int TryPatchPackRow(Assembly assembly)
        {
            try
            {
                var screen = assembly.GetType("K9Companion.DogScreen", false);
                var row = screen?.GetMethod("PackRow", BindingFlags.Instance | BindingFlags.NonPublic);
                var parameters = row?.GetParameters();
                if (row == null || row.ReturnType != typeof(void) || parameters == null ||
                    parameters.Length != 3 || parameters[0].ParameterType.FullName != "K9Companion.PackDog" ||
                    parameters[1].ParameterType != typeof(float) || parameters[2].ParameterType != typeof(float)) return 0;
                harmony.Patch(row,
                    prefix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(BeforePackRow)),
                    finalizer: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterPackRow)));
                return 1;
            }
            catch (Exception ex) { Warn("pack-row", ex); return 0; }
        }

        private static void BeforePackRow(object __0)
        {
            packRowShown = null;
            packRowFallbackBreed = null;
            if (!active || __0 == null) return;
            try
            {
                var type = __0.GetType();
                var name = type.GetField("Name", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)?.GetValue(__0) as string;
                var shown = type.GetProperty("Shown", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)?.GetValue(__0, null) as string;
                var breed = type.GetProperty("Breed", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)?.GetValue(__0, null);
                var breedName = breed?.GetType().GetField("Name", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance)?.GetValue(breed) as string;
                packRowShown = shown;
                if (string.IsNullOrEmpty(name) && string.Equals(shown, breedName, StringComparison.Ordinal))
                    packRowFallbackBreed = breedName;
            }
            catch (Exception ex) { Warn("pack-row-name", ex); }
        }

        private static void AfterPackRow()
        {
            packRowShown = null;
            packRowFallbackBreed = null;
        }

        private static int TryPatchDogMenu(Assembly assembly)
        {
            int count = 0;
            try
            {
                var menu = assembly.GetType("K9Companion.DogMenu", false);
                var addGroup = menu?.GetMethod("AddGroup", StaticFlags);
                var groups = menu?.GetField("Groups", StaticFlags);
                if (addGroup != null && addGroup.IsStatic && addGroup.ReturnType == typeof(void) &&
                    addGroup.GetParameters().Length == 1 && groups != null && groups.IsStatic)
                {
                    harmony.Patch(addGroup, postfix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterAddDogGroup)));
                    dogGroupsField = groups;
                    dogGroupPatched = true;
                    count++;
                }
                // GetCommandName normally returns K9's own "Dog: <label>" string for
                // 7300..7315. Restrict both the bound ID and exact original prefix.
                var binds = AccessTools.TypeByName("EFT.UI.Gestures.GestureCommands");
                var bind = binds?.GetMethod("GetCommandName", StaticFlags | BindingFlags.Instance,
                    null, new[] { typeof(int) }, null);
                if (bind != null && bind.ReturnType == typeof(string))
                {
                    harmony.Patch(bind, postfix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterDogBindName)));
                    bindNamePatched = true;
                    count++;
                }
            }
            catch (Exception ex) { Warn("raid-menu", ex); }
            return count;
        }

        // K9's health overlay assigns DOWN/KILLED without calling Lang.T.
        // Postfix changes only that overlay's final value text; health state and
        // its displayed timer, percentages, colours and internal cache are untouched.
        private static int TryPatchDogHud(Assembly assembly)
        {
            try
            {
                var hud = assembly.GetType("K9Companion.DogHud", false);
                var tick = hud?.GetMethod("LateUpdate", BindingFlags.Instance | BindingFlags.NonPublic);
                var field = hud?.GetField("valueLabel", BindingFlags.Instance | BindingFlags.NonPublic);
                if (tick == null || tick.ReturnType != typeof(void) || tick.GetParameters().Length != 0 || field == null) return 0;
                harmony.Patch(tick, postfix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterDogHudUpdate)));
                dogHudValueField = field;
                return 1;
            }
            catch (Exception ex) { Warn("raid-hud", ex); return 0; }
        }

        private static void AfterDogHudUpdate(object __instance)
        {
            if (!active || dogHudValueField == null || clientText == null) return;
            try
            {
                var label = dogHudValueField.GetValue(__instance) as TMP_Text;
                if (label == null || string.IsNullOrEmpty(label.text)) return;
                var raw = label.text;
                var culture = LocaleMode.CurrentCulture();
                bool korean = UseKoreanDisplay();
                const string down = "DOWN";
                const string killed = "KILLED";
                string wantedDown = korean ? clientText.Translate(down, culture) : down;
                string wantedKilled = korean ? clientText.Translate(killed, culture) : killed;
                // K9's original health state is not touched. Detect only its
                // already-known status label prefixes (including kr-en mode),
                // preserving any original remaining-time suffix verbatim.
                string[] downSources = { down, lastDogHudDown, "쓰러짐" };
                foreach (var prefix in downSources)
                {
                    if (string.IsNullOrEmpty(prefix)) continue;
                    if (raw == prefix || raw.StartsWith(prefix + "  ", StringComparison.Ordinal))
                    {
                        label.text = wantedDown + raw.Substring(prefix.Length);
                        lastDogHudDown = wantedDown;
                        return;
                    }
                }
                string[] killedSources = { killed, lastDogHudKilled, "사망" };
                foreach (var prefix in killedSources)
                {
                    if (string.IsNullOrEmpty(prefix)) continue;
                    if (raw == prefix)
                    {
                        label.text = wantedKilled;
                        lastDogHudKilled = wantedKilled;
                        return;
                    }
                }
            }
            catch (Exception ex) { Warn("raid-hud-value", ex); }
        }

        private static readonly HashSet<string> RenameVisibleLiterals = new HashSet<string>(StringComparer.Ordinal)
        {
            "Name your dog", "Choose a name (up to 16 characters).", "Save", "Cancel",
            "Please enter a name.", "Could not save the name. Please try again."
        };

        // RenameDialog uses GUI.ModalWindow/Label/Button directly; its captions
        // bypass K9.Lang.T. The transpiler wraps only these exact display
        // literals, retaining input control names, Save/Cancel branches and data.
        private static int TryPatchDogRename(Assembly assembly)
        {
            try
            {
                var dialog = assembly.GetType("K9Companion.RenameDialog", false);
                if (dialog == null) return 0;
                var onGui = dialog.GetMethod("OnGUI", BindingFlags.Instance | BindingFlags.NonPublic);
                var draw = dialog.GetMethod("Draw", BindingFlags.Instance | BindingFlags.NonPublic);
                if (onGui == null || draw == null || onGui.ReturnType != typeof(void) ||
                    draw.ReturnType != typeof(void) || onGui.GetParameters().Length != 0 ||
                    draw.GetParameters().Length != 1 || draw.GetParameters()[0].ParameterType != typeof(int)) return 0;
                var patch = new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(TranslateRenameLiterals));
                harmony.Patch(onGui, transpiler: patch);
                harmony.Patch(draw, transpiler: patch);
                return 2;
            }
            catch (Exception ex) { Warn("raid-rename", ex); return 0; }
        }

        private static IEnumerable<CodeInstruction> TranslateRenameLiterals(IEnumerable<CodeInstruction> instructions)
        {
            var translator = AccessTools.Method(typeof(K9CompanionLangHooks), nameof(TranslateRenameLiteral));
            foreach (var instruction in instructions)
            {
                yield return instruction;
                if (instruction.opcode == OpCodes.Ldstr && instruction.operand is string literal &&
                    RenameVisibleLiterals.Contains(literal))
                    yield return new CodeInstruction(OpCodes.Call, translator);
            }
        }

        private static string TranslateRenameLiteral(string english)
        {
            try { return UseKoreanDisplay() ? clientText.Translate(english, LocaleMode.CurrentCulture()) : english; }
            catch (Exception ex) { Warn("raid-rename-text", ex); return english; }
        }

        // DisplayHooks calls this only after identifying K9's own assembly on
        // the notification call stack. Never override a user's non-Korean K9 choice.
        internal static bool AllowsKoreanNotice() => patched && languageEntry != null && UseKoreanDisplay();

        // The DOG inventory tab persists across open/close; upstream writes its
        // caption only on initial creation. Restore/update just that caption,
        // not its identifying GameObject.name or tab event handlers.
        private static void RefreshDogTabLabel()
        {
            if (dogShownTabField == null) return;
            var tab = dogShownTabField.GetValue(null) as Component;
            if (tab == null) return;
            var native = nativeLangMethod?.Invoke(null, new object[] { "DOG" }) as string ?? "DOG";
            var desired = UseKoreanDisplay() ? clientText.Translate("DOG", LocaleMode.CurrentCulture()) : native;
            foreach (var label in tab.GetComponentsInChildren<TMP_Text>(true))
                if (label != null && (label.text == "DOG" || label.text == "반려견" ||
                    label.text == native || label.text == lastDogTabCaption))
                    label.text = desired;
            lastDogTabCaption = desired;
        }

        // The original camera feed composes the recording indicator without
        // Lang.T. Update its label after upstream has finished the frame; retain
        // the blinking dot, camera name, dog name, distance and render schedule.
        private static int TryPatchDogCam(Assembly assembly)
        {
            try
            {
                var type = assembly.GetType("K9Companion.DogCam", false);
                var update = type?.GetMethod("LateUpdate", BindingFlags.Instance | BindingFlags.NonPublic);
                var label = type?.GetField("label", BindingFlags.Instance | BindingFlags.NonPublic);
                if (update == null || update.ReturnType != typeof(void) || update.GetParameters().Length != 0 || label == null)
                    return 0;
                harmony.Patch(update, postfix: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterDogCamUpdate)));
                dogCamLabelField = label;
                return 1;
            }
            catch (Exception ex) { Warn("raid-cam", ex); return 0; }
        }

        private static void AfterDogCamUpdate(object __instance)
        {
            if (!active || dogCamLabelField == null || clientText == null) return;
            try
            {
                var label = dogCamLabelField.GetValue(__instance) as TMP_Text;
                if (label == null || string.IsNullOrEmpty(label.text)) return;
                const string english = "REC  K9 CAM  ";
                // The original text also holds a blinking indicator, dog name,
                // and distance; replace ONLY the exact camera caption segment.
                string desired = UseKoreanDisplay()
                    ? clientText.Translate("REC  K9 CAM", LocaleMode.CurrentCulture()) + "  "
                    : english;
                string existing = label.text;
                if (existing.Contains(english))
                    label.text = existing.Replace(english, desired);
                else if (!string.IsNullOrEmpty(lastDogCamCaption) && existing.Contains(lastDogCamCaption))
                    label.text = existing.Replace(lastDogCamCaption, desired);
                lastDogCamCaption = desired;
            }
            catch (Exception ex) { Warn("raid-cam-label", ex); }
        }

        private static bool UseKoreanDisplay()
        {
            if (!active || clientText == null || !LocaleMode.IsKoreanMode()) return false;
            var choice = (languageEntry?.GetValue(null) as ConfigEntry<string>)?.Value?.Trim();
            return string.IsNullOrEmpty(choice) ||
                   string.Equals(choice, "auto", StringComparison.OrdinalIgnoreCase) ||
                   string.Equals(choice, "kr", StringComparison.OrdinalIgnoreCase) ||
                   string.Equals(choice, "kr-en", StringComparison.OrdinalIgnoreCase);
        }

        // K9Companion.DogMenu.AddGroup(GesturesMenu) creates the category with
        // CreatePhraseGroup("DOG", ...). This category text bypasses Lang.T.
        // Its groups map belongs to K9, so no other menu/category is modified.
        private static void AfterAddDogGroup()
        {
            if (!active || !dogGroupPatched) return;
            try { RefreshDogGroupLabels(); }
            catch (Exception ex) { Warn("raid-group", ex); }
        }

        // Run during the existing 30-frame language poll: an already open menu
        // must be restored when leaving Korean, without rebuilding its buttons.
        internal static void RefreshDogGroupLabels()
        {
            if (!active) return;
            try { RefreshDogTabLabel(); }
            catch (Exception ex) { Warn("raid-tab-refresh", ex); }
            if (!dogGroupPatched || dogGroupsField == null) return;
            try
            {
                var groups = dogGroupsField.GetValue(null) as IDictionary;
                if (groups == null) return;
                bool korean = UseKoreanDisplay();
                string wanted = korean ? clientText.Translate("DOG", LocaleMode.CurrentCulture()) : "DOG";
                foreach (DictionaryEntry entry in groups)
                {
                    var root = entry.Value as RectTransform;
                    if (root == null) continue;
                    foreach (var label in root.GetComponentsInChildren<TMP_Text>(true))
                        if (label != null && (label.text == "DOG" || label.text == "반려견"))
                            label.text = wanted;
                    // The EFT gesture prefab may use the older Unity UI label
                    // rather than TextMeshPro. Cover both without changing commands.
                    foreach (var label in root.GetComponentsInChildren<UnityEngine.UI.Text>(true))
                        if (label != null && (label.text == "DOG" || label.text == "반려견"))
                            label.text = wanted;
                }
            }
            catch (Exception ex) { Warn("raid-group-refresh", ex); }
        }

        private static void AfterDogBindName(int __0, ref string __result)
        {
            if (!bindNamePatched || __0 < DogOrderFirst || __0 >= DogOrderFirst + DogOrderCount ||
                string.IsNullOrEmpty(__result) || !__result.StartsWith("Dog: ", StringComparison.Ordinal)) return;
            try
            {
                if (!UseKoreanDisplay()) return;
                var label = __result.Substring("Dog: ".Length);
                if (!DogMenuLabels.Contains(label)) return;
                var culture = LocaleMode.CurrentCulture();
                __result = clientText.Translate("DOG", culture) + ": " + clientText.Translate(label, culture);
            }
            catch (Exception ex) { Warn("raid-binds", ex); }
        }

        // Postfix deliberately never changes input text, key lookup, underlying native file,
        // or K9's own cache. Both Korean Patch Fix modes display Korean UI without
        // auto-appending English; explicit non-Korean K9 language selections win.
        private static void AfterTranslate(string __0, ref string __result)
        {
            if (!active || clientText == null || string.IsNullOrEmpty(__0) ||
                !LocaleMode.IsKoreanMode() ||
                !string.Equals(__0, __result, StringComparison.Ordinal)) return;
            try
            {
                if (!UseKoreanDisplay()) return;
                var culture = LocaleMode.CurrentCulture();
                if (packRowShown != null && string.Equals(__0, packRowShown.ToUpperInvariant(), StringComparison.Ordinal))
                {
                    // Preserve explicit user-chosen names; translate only native breed fallback.
                    __result = packRowFallbackBreed != null && packTerms != null
                        ? packTerms.Translate(packRowFallbackBreed.ToUpperInvariant(), culture) : __0;
                    return;
                }
                // K9 1.5.3 DogScreen.Refresh and RefreshKennel compose an
                // already complete TMP line before calling Lang.T. The generic
                // template rules translate only the outer sentence, leaving the
                // state/lock reason English. Translate only these two audited
                // forms, without touching stored dog names or UI callbacks.
                if (TryTranslateDogStatusLine(__0, culture, out var statusLine))
                {
                    __result = statusLine;
                    return;
                }
                if (TryTranslateKennelNextLine(__0, culture, out var kennelLine))
                {
                    __result = kennelLine;
                    return;
                }
                // The lobby, dog command Y-menu and approach-mode captions build
                // nested strings before passing them to Lang.T. The upstream
                // language loader resolves their pieces recursively; our addon
                // must preserve that limited behaviour without changing K9's
                // input, menu command IDs, or underlying config values.
                string translated = clientText.Translate(__0, culture);
                foreach (var prefix in new[] { "Stays home: ", "Attack: ", "Approach: " })
                {
                    if (!__0.StartsWith(prefix, StringComparison.Ordinal) || __0.Length <= prefix.Length) continue;
                    string originalPart = __0.Substring(prefix.Length);
                    bool appendedPeriod = prefix == "Stays home: " && originalPart.EndsWith(".", StringComparison.Ordinal);
                    string plain = appendedPeriod ? originalPart.Substring(0, originalPart.Length - 1) : originalPart;
                    string inner = clientText.Translate(plain, culture);
                    if (!string.Equals(inner, plain, StringComparison.Ordinal))
                    {
                        string replacement = inner + (appendedPeriod ? "." : "");
                        translated = translated.Replace(originalPart, replacement);
                    }
                    break;
                }
                // DOGS rows and adoption cards are composed after the native lookup.
                // Interpret only the exact, source-audited 1.5.3 shapes, never the
                // dog's stored name, breed ID, coat ID, UI object or callback.
                if (TryTranslatePackDisplay(__0, culture, out var packDisplay))
                    translated = packDisplay;
                if (!string.IsNullOrEmpty(translated)) __result = translated;
            }
            catch (Exception ex) { Warn("display", ex); }
        }

        // Only DogScreen.Refresh builds the K9 dog header with these exact
        // separators and one of K9.Condition's fixed status words. Other Lang.T
        // callers, including dog names and item names, are left untouched.
        private static bool TryTranslateDogStatusLine(string english, string culture, out string translated)
        {
            translated = null;
            const string separator = "  ·  ";
            if (!english.StartsWith("K9 dog" + separator, StringComparison.Ordinal)) return false;
            string[] parts = english.Split(new[] { separator }, StringSplitOptions.None);
            if ((parts.Length != 2 && parts.Length != 3) || parts[0] != "K9 dog") return false;
            string state = UnwrapK9Colour(parts[1]);
            if (state != "No dog yet" && state != "Dead" &&
                state != "Unknown" && state != "Critical" &&
                state != "Badly injured" && state != "Injured" &&
                state != "Hungry" && state != "Thirsty" && state != "Healthy") return false;
            string heading = clientText.Translate(parts[0], culture);
            string status = TranslateK9ColourPart(parts[1], culture);
            if (parts.Length == 2)
            {
                translated = heading + separator + status;
                return true;
            }
            // Where is K9.NotDeployable(), which can include a player-chosen
            // name and an injury percentage. It must stay one full input to
            // the existing exact/template rule, not be translated word-by-word.
            string where = TranslateK9ColourPart(parts[2], culture);
            translated = heading + separator + status + separator + where;
            return true;
        }

        // Only DogScreen.RefreshKennel generates "Next: <level>  ·  <reason>".
        // Exact known level names guard against accidentally rewriting any
        // other mod's, or even another K9 consumer's, general "Next:" text.
        private static bool TryTranslateKennelNextLine(string english, string culture, out string translated)
        {
            translated = null;
            const string prefix = "Next: ", separator = "  ·  ";
            if (!english.StartsWith(prefix, StringComparison.Ordinal)) return false;
            string[] parts = english.Substring(prefix.Length).Split(new[] { separator }, StringSplitOptions.None);
            if (parts.Length != 2 || (parts[0] != "Makeshift Kennel" &&
                parts[0] != "Working Dog Station" && parts[0] != "Tactical K9 Facility")) return false;
            // The first part uses the old, source-verified Next: <level> rule;
            // the second is exactly KennelUi.Locked or the Rest Space hint.
            // Applying an outer generic template first loses the inner match.
            string first = clientText.Translate(prefix + parts[0], culture);
            string reason = clientText.Translate(parts[1], culture);
            translated = first + separator + reason;
            return true;
        }

        private static string UnwrapK9Colour(string text)
        {
            const string end = "</color>";
            if (!text.StartsWith("<color=", StringComparison.Ordinal) ||
                !text.EndsWith(end, StringComparison.Ordinal)) return text;
            int tagEnd = text.IndexOf('>');
            return tagEnd < 0 ? text : text.Substring(tagEnd + 1,
                text.Length - tagEnd - 1 - end.Length);
        }

        private static string TranslateK9ColourPart(string text, string culture)
        {
            const string end = "</color>";
            if (!text.StartsWith("<color=", StringComparison.Ordinal) ||
                !text.EndsWith(end, StringComparison.Ordinal)) return clientText.Translate(text, culture);
            int tagEnd = text.IndexOf('>');
            if (tagEnd < 0) return text;
            string open = text.Substring(0, tagEnd + 1);
            string inner = text.Substring(tagEnd + 1, text.Length - tagEnd - 1 - end.Length);
            return open + clientText.Translate(inner, culture) + end;
        }

        // K9 1.5.3 DOGS panel: labels assembled in DogScreen.Pack.cs bypass
        // native Lang's standalone English dictionary. All branches are scoped
        // to K9.Lang.T and a source-specific, unambiguous display shape.
        private static bool TryTranslatePackDisplay(string english, string culture, out string translated)
        {
            translated = null;
            if (string.IsNullOrEmpty(english) || clientText == null || packTerms == null) return false;

            const string coatStart = "  <size=70%><color=#9a9a94>";
            const string coatEnd = "</color></size>";
            int titleAt = english.IndexOf(coatStart, StringComparison.Ordinal);
            if (titleAt > 0 && english.EndsWith(coatEnd, StringComparison.Ordinal))
            {
                string name = english.Substring(0, titleAt);
                string breed = english.Substring(titleAt + coatStart.Length,
                    english.Length - titleAt - coatStart.Length - coatEnd.Length);
                string breedKo = packTerms.Translate(breed, culture);
                if (!string.Equals(breedKo, breed, StringComparison.Ordinal))
                {
                    translated = name + coatStart + breedKo + coatEnd;
                    return true;
                }
            }

            // 1.5.3 adoption-card label: never modify the source breed, coat IDs,
            // inventory card, or the button's original action.
            const string adoptHead = "ADOPT ", adoptMid = "  <size=75%>", adoptTail = "</size>";
            int adoptAt = english.IndexOf(adoptMid, StringComparison.Ordinal);
            if (english.StartsWith(adoptHead, StringComparison.Ordinal) &&
                adoptAt > adoptHead.Length && english.EndsWith(adoptTail, StringComparison.Ordinal))
            {
                string breed = english.Substring(adoptHead.Length, adoptAt - adoptHead.Length);
                string coat = english.Substring(adoptAt + adoptMid.Length,
                    english.Length - adoptAt - adoptMid.Length - adoptTail.Length);
                string breedKo = packTerms.Translate(breed, culture);
                string coatKo = packTerms.Translate(coat, culture);
                if (breedKo != breed && coatKo != coat)
                {
                    translated = breedKo + " 입양" + adoptMid + coatKo + adoptTail;
                    return true;
                }
            }

            // Breeds already owned: the breed is repeated on both sides of the
            // English sentence. Checking equality prevents user names from being
            // interpreted as a breed name.
            const string ownedMid = "): you have a ", ownedTail = " already";
            int leftAt = english.IndexOf(" (", StringComparison.Ordinal);
            int ownedAt = english.IndexOf(ownedMid, StringComparison.Ordinal);
            if (leftAt > 0 && ownedAt > leftAt && english.EndsWith(ownedTail, StringComparison.Ordinal))
            {
                string breed = english.Substring(0, leftAt);
                string coat = english.Substring(leftAt + 2, ownedAt - leftAt - 2);
                string second = english.Substring(ownedAt + ownedMid.Length,
                    english.Length - ownedAt - ownedMid.Length - ownedTail.Length);
                if (string.Equals(breed, second, StringComparison.Ordinal))
                {
                    string breedKo = packTerms.Translate(breed, culture);
                    string coatKo = packTerms.Translate(coat, culture);
                    if (breedKo != breed && coatKo != coat)
                    {
                        translated = breedKo + " (" + coatKo + "): 이미 키우고 있는 품종입니다";
                        return true;
                    }
                }
            }

            // PackRow assembles status, growth, kennel, health, and optional coat.
            // This is a display-only value from DogScreen.Text, never pack state.
            string[] parts = english.Split(new[] { "  ·  " }, StringSplitOptions.None);
            if ((parts.Length == 4 || parts.Length == 5) &&
                (parts[0] == "comes on raids" || parts[0] == "at its kennel") &&
                parts[3].StartsWith("health ", StringComparison.Ordinal) &&
                parts[3].EndsWith("%", StringComparison.Ordinal))
            {
                string kennel = parts[2];
                const string building = " (building)";
                bool isBuilding = kennel.EndsWith(building, StringComparison.Ordinal);
                if (isBuilding) kennel = kennel.Substring(0, kennel.Length - building.Length);
                string translatedKennel = clientText.Translate(kennel, culture);
                if (isBuilding) translatedKennel += " (" + clientText.Translate("building", culture) + ")";
                parts[0] = clientText.Translate(parts[0], culture);
                parts[1] = clientText.Translate(parts[1], culture);
                parts[2] = translatedKennel;
                parts[3] = clientText.Translate(parts[3], culture);
                if (parts.Length == 5) parts[4] = packTerms.Translate(parts[4], culture);
                translated = string.Join("  ·  ", parts);
                return true;
            }
            return false;
        }

        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("K9Lang153:" + key,
                () => "K9 Companion 1.5.3 language translation skipped: " + ex.Message);
        }
    }
}
