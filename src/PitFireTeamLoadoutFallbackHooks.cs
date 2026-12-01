using System;
using System.Linq;
using System.Reflection;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // PitFireTeam 1.1.3 passes already-localized placeholder text followed by
    // one of three hard-coded English diagnostics to its loadout fallback TMP.
    // Change only that display-only body; never modify item IDs or save state.
    internal static class PitFireTeamLoadoutFallbackHooks
    {
        private const string AssemblyName = "pitFireTeam";
        private const string Owner = "pitTeam.Patches.OtherPlayerProfileScreenPatch";
        private const string ProfileId = "pitfireteam.trader.locale";
        private const string Channel = "small_ui";
        private const string PlayerPanel = "pitFireTeam_PlayerStashFallback";
        private const string TeammatePanel = "pitFireTeam_BotInventoryFallback";
        private static readonly string[] Reasons =
        {
            "missing profile equipment, stash, or inventory controller",
            "ItemUiContext.Instance is null",
            "failed to create local editor inventory"
        };
        private static EditableProfiles profiles;

        internal static int Enable(Harmony harmony, Assembly[] assemblies, EditableProfiles data)
        {
            if (harmony == null || assemblies == null || data == null ||
                !data.HasRules(ProfileId, Channel)) return 0;

            var assembly = assemblies.FirstOrDefault(item => item != null &&
                string.Equals(item.GetName().Name, AssemblyName, StringComparison.Ordinal));
            var owner = assembly?.GetType(Owner, false);
            var method = owner?.GetMethod("CreateLoadoutEditorFallbackText",
                BindingFlags.Static | BindingFlags.NonPublic,
                null, new[] { typeof(Transform), typeof(string), typeof(string) }, null);
            if (method == null || !method.IsStatic || method.ReturnType != typeof(void)) return 0;

            harmony.Patch(method, prefix: new HarmonyMethod(
                typeof(PitFireTeamLoadoutFallbackHooks), nameof(BeforeFallback)));
            profiles = data;
            return 1;
        }

        internal static void Disable()
        {
            profiles = null;
        }

        private static void BeforeFallback(string __1, ref string __2)
        {
            var data = profiles;
            if (data == null || string.IsNullOrEmpty(__2) ||
                (!string.Equals(__1, PlayerPanel, StringComparison.Ordinal) &&
                 !string.Equals(__1, TeammatePanel, StringComparison.Ordinal))) return;

            try
            {
                var culture = LocaleMode.Refresh();
                if (!LocaleMode.IsKoreanCulture(culture)) return;

                foreach (var source in Reasons)
                {
                    if (!__2.EndsWith(source, StringComparison.Ordinal)) continue;
                    // The original already formats the selected localization's
                    // body with {0}. Preserve every preceding byte and replace
                    // only the confirmed diagnostic suffix.
                    var localized = data.Translate(ProfileId, Channel, source, culture);
                    if (string.Equals(localized, source, StringComparison.Ordinal) ||
                        string.IsNullOrEmpty(localized)) return;
                    __2 = __2.Substring(0, __2.Length - source.Length) + localized;
                    return;
                }
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("pit-loadout-fallback", () =>
                    "PitFireTeam loadout fallback translation skipped: " + ex.Message);
            }
        }
    }
}
