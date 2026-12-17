using System;

namespace SPT.ModKoreanAddon
{
    // MSGA 1.21.0 constructs these five user-facing notices in
    // ForceMalfunctionPatch.Toggle/Postfix/Discard. Parse the original notice
    // shape, not a substring of the weapon name or of a different plugin's text.
    // Internal enum values, firearm state and the mod's original logging stay intact.
    internal static class MsgaMalfunctionDisplay
    {
        private const string Profile = "source3.make_shotguns_great_again";

        private static readonly string[] States =
        {
            "Misfire", "Jam", "HardSlide", "SoftSlide", "Feed"
        };

        // The existing notification template and its later segment rules may
        // interpret text inside a weapon name as a delimiter or a reason.
        // Mask ONLY the weapon display argument for every verified "Can't force"
        // notice, then restore the original name unchanged.
        private const string WeaponPlaceholder = "\uE000MSGA_WEAPON\uE001";

        internal static string TranslateNotice(string source, EditableProfiles profiles, string culture)
        {
            if (string.IsNullOrEmpty(source) || profiles == null ||
                !LocaleMode.IsKoreanCulture(culture)) return source;

            var localizedArguments = TranslateArguments(source, profiles, culture);
            foreach (var state in States)
            {
                var cant = "Can't force " + state + " on ";
                if (!source.StartsWith(cant, StringComparison.Ordinal)) continue;

                var rest = source.Substring(cant.Length);
                var separator = rest.LastIndexOf(": ", StringComparison.Ordinal);
                if (separator < 1 || separator + 2 >= rest.Length) break;
                var weaponName = rest.Substring(0, separator);
                if (source.Contains(WeaponPlaceholder)) break;

                var stateName = profiles.Translate(Profile, "notification_terms", state, culture);
                var masked = "Can't force " + stateName + " on " + WeaponPlaceholder + ": " +
                             rest.Substring(separator + 2);
                var translated = profiles.Translate(Profile, "notifications", masked, culture);
                return translated.Replace(WeaponPlaceholder, weaponName);
            }

            return profiles.Translate(Profile, "notifications", localizedArguments, culture);
        }

        internal static string TranslateArguments(string source, EditableProfiles profiles, string culture)
        {
            if (string.IsNullOrEmpty(source) || profiles == null ||
                !LocaleMode.IsKoreanCulture(culture) || !profiles.HasRules(Profile, "notification_terms"))
                return source;

            foreach (var state in States)
            {
                var localizedState = profiles.Translate(Profile, "notification_terms", state, culture);
                if (string.IsNullOrEmpty(localizedState) ||
                    string.Equals(localizedState, state, StringComparison.Ordinal))
                    continue;

                var next = "Next shot: " + state;
                if (string.Equals(source, next, StringComparison.Ordinal))
                    return "Next shot: " + localizedState;

                var cancelled = "Forced malfunction cancelled: " + state;
                if (string.Equals(source, cancelled, StringComparison.Ordinal))
                    return "Forced malfunction cancelled: " + localizedState;

                var cant = "Can't force " + state + " on ";
                if (source.StartsWith(cant, StringComparison.Ordinal))
                {
                    var rest = source.Substring(cant.Length);
                    var separator = rest.LastIndexOf(": ", StringComparison.Ordinal);
                    // Weapon name and reason must both be present. Only the enum slot changes.
                    if (separator > 0 && separator + 2 < rest.Length)
                        return "Can't force " + localizedState + " on " + rest;
                }

                var skipped = "Forced " + state + " skipped: ";
                if (source.StartsWith(skipped, StringComparison.Ordinal) && source.Length > skipped.Length)
                    return "Forced " + localizedState + " skipped: " + source.Substring(skipped.Length);

                var discarded = "Forced " + state + " discarded: ";
                if (source.StartsWith(discarded, StringComparison.Ordinal) && source.Length > discarded.Length)
                {
                    var reason = source.Substring(discarded.Length);
                    var localizedReason = profiles.Translate(Profile, "notification_terms", reason, culture);
                    return "Forced " + localizedState + " discarded: " + localizedReason;
                }
            }

            return source;
        }
    }
}
