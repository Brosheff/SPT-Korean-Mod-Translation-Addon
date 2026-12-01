using System;
using System.Text;
using System.Text.RegularExpressions;

namespace SPT.ModKoreanAddon
{
    // Gambler Trader's DescEvaluation replaces per-line {odds} tokens before locale registration.
    // Only accept descriptions whose OTHER English text and odds-line labels are unchanged.
    // Copy the current odds values as-is into the Korean display body; do not alter game odds.
    internal static class GamblerTraderOddsLocale
    {
        private static readonly Regex OddsLine = new Regex(
            @"\A(?<label>.+? - )(?<value>[+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)(?<unit>%?)\z",
            RegexOptions.CultureInvariant);

        internal static bool TryRender(string incomingEnglish, string expectedEnglish,
            string koreanDefault, out string korean)
        {
            korean = null;
            if (incomingEnglish == null || expectedEnglish == null || koreanDefault == null) return false;
            var sourceLines = expectedEnglish.Split(new[] { "\r\n", "\n" }, StringSplitOptions.None);
            var liveLines = incomingEnglish.Split(new[] { "\r\n", "\n" }, StringSplitOptions.None);
            var targetLines = koreanDefault.Split(new[] { "\r\n", "\n" }, StringSplitOptions.None);
            if (sourceLines.Length != liveLines.Length || sourceLines.Length != targetLines.Length) return false;

            var result = new StringBuilder();
            var oddsRows = 0;
            for (var i = 0; i < sourceLines.Length; ++i)
            {
                var source = OddsLine.Match(sourceLines[i]);
                if (!source.Success)
                {
                    // A modified title, outcome label, or note is NOT an odds-only change.
                    if (!string.Equals(sourceLines[i], liveLines[i], StringComparison.Ordinal)) return false;
                    if (i > 0) result.Append('\n');
                    result.Append(targetLines[i]);
                    continue;
                }
                var live = OddsLine.Match(liveLines[i]);
                var translated = OddsLine.Match(targetLines[i]);
                if (!live.Success || !translated.Success ||
                    !string.Equals(source.Groups["label"].Value, live.Groups["label"].Value,
                        StringComparison.Ordinal) ||
                    // Original Assault Rifle Weapon Mystery Box has one odds row without %.
                    // Only its numeric value can change; retain the original suffix in all cases.
                    !string.Equals(source.Groups["unit"].Value, live.Groups["unit"].Value,
                        StringComparison.Ordinal) ||
                    !string.Equals(source.Groups["unit"].Value, translated.Groups["unit"].Value,
                        StringComparison.Ordinal)) return false;
                if (i > 0) result.Append('\n');
                result.Append(translated.Groups["label"].Value)
                      .Append(live.Groups["value"].Value).Append(live.Groups["unit"].Value);
                ++oddsRows;
            }
            if (oddsRows == 0) return false;
            korean = result.ToString();
            return true;
        }
    }
}
