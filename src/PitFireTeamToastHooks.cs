using System;
using System.Globalization;
using System.Linq;
using System.Reflection;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    // PitFireTeam 1.1.3 creates this particular invite rejection in the CLIENT,
    // without routing it through the server message translator or native locale map.
    // Only the display argument of its own ShowToast(string) is changed. Other toasts,
    // group membership decisions, player identities and input actions are untouched.
    internal static class PitFireTeamToastHooks
    {
        private const string AssemblyName = "pitFireTeam";
        private const string Owner = "pitTeam.Modules.AddTeammateCreationFlow";
        private const string ProfileId = "pitfireteam.trader.locale";
        private const string Channel = "small_ui";
        private const string SourceTemplate = "Cannot add {0} to the raid group without a proper kit.";
        private const string Prefix = "Cannot add ";
        private const string Suffix = " to the raid group without a proper kit.";
        private static EditableProfiles profiles;

        internal static int Enable(Harmony harmony, Assembly[] assemblies, EditableProfiles data)
        {
            if (harmony == null || assemblies == null || data == null ||
                !data.HasRules(ProfileId, Channel)) return 0;
            var assembly = assemblies.FirstOrDefault(item => item != null &&
                string.Equals(item.GetName().Name, AssemblyName, StringComparison.Ordinal));
            var owner = assembly?.GetType(Owner, false);
            var method = owner?.GetMethod("ShowToast",
                BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic,
                null, new[] { typeof(string) }, null);
            if (method == null || !method.IsStatic || method.ReturnType != typeof(void)) return 0;
            harmony.Patch(method, prefix: new HarmonyMethod(typeof(PitFireTeamToastHooks), nameof(BeforeShowToast)));
            profiles = data;
            return 1;
        }

        internal static void Disable()
        {
            profiles = null;
        }

        private static void BeforeShowToast(ref string __0)
        {
            var data = profiles;
            if (data == null || string.IsNullOrEmpty(__0) ||
                !__0.StartsWith(Prefix, StringComparison.Ordinal) ||
                !__0.EndsWith(Suffix, StringComparison.Ordinal) ||
                __0.Length <= Prefix.Length + Suffix.Length) return;

            // The source builds this string from entry.Nickname before calling ShowToast.
            // Rebuild only the confirmed exact-English shape, never tokenize player names
            // or translate any other messages sent through the same notification helper.
            var name = __0.Substring(Prefix.Length, __0.Length - Prefix.Length - Suffix.Length);
            if (string.IsNullOrWhiteSpace(name)) return;
            try
            {
                var culture = LocaleMode.Refresh();
                if (!LocaleMode.IsKoreanCulture(culture)) return;
                var localized = data.Translate(ProfileId, Channel, SourceTemplate, culture);
                if (string.Equals(localized, SourceTemplate, StringComparison.Ordinal)) return;
                __0 = string.Format(CultureInfo.InvariantCulture, localized, name);
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("pit-fireteam-invite-toast", () =>
                    "PitFireTeam invite rejection translation skipped: " + ex.Message);
            }
        }
    }
}
