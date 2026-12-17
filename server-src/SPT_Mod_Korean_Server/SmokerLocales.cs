using System.Reflection;
using System.Text.Json;
using System.Text.RegularExpressions;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Smoker 1.0.6 registers EN-only new brands at Preload+80100 and appends
// CONFIG-DEPENDENT English effect notes in *every* locale transformer.
// Ordinary exact locale rows cannot match the dynamically appended descriptions.
// This late, optional adapter translates only that source-validated appendage;
// it neither alters the Smoker mod nor changes the item's gameplay or save IDs.
[Injectable(TypePriority = OnLoadOrder.Preload + 80102)]
public sealed class SmokerLocales(
    ISptLogger<SmokerLocales> logger,
    LocaleTable localeTable,
    TemplateTable templateTable,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string Guid = "com.mybutthasarash.smoker";
    private const string Version = "1.0.6";
    private const string Credit = "\n(Smoker)";
    private const string LighterLine = "Needs a lighter in your gear.";
    private static readonly HashSet<string> NewPacks = new(StringComparer.OrdinalIgnoreCase)
    {
        "6b10c8a307694cabf3d31063", "6b13b6a19812521f657de2c7",
        "6b0f635b2099cc9289415178", "6b12d538b037dcf27055b2b5",
        "6b17585703a82f7619562ebf", "6b0c9d445af6a930b6d70082",
        "6b1746ea649dcaa5af12118b", "6b1752f9eb77c0e85054eb5d",
        "6b13b82b48d2c8b059769aa2", "6b17526d3b0ebb2890cba558",
        "6b1751b130cf023877ebb434"
    };
    // Smoker's four vanilla variants can also receive a suffix. The original
    // vanilla item name/description must never be replaced by this adapter.
    private static readonly HashSet<string> VanillaPacks = new(StringComparer.OrdinalIgnoreCase)
    {
        "573475fb24597737fb1379e1", "573476d324597737da2adc13",
        "573476f124597737e04bf328", "5734770f24597738025ee254"
    };
    private static readonly Regex DrainPattern = new(
        @"\AEnergy drains (?<percent>\d+(?:\.\d{1,2})?)% slower for (?<duration>\d+(?:\.\d{1,2})? (?:s|min)) (?:(?:starting (?<delay>\d+(?:\.\d{1,2})? (?:s|min)) after)|after) lighting a cigarette\.\z",
        RegexOptions.CultureInvariant, TimeSpan.FromMilliseconds(100));

    private sealed record Rule(string EnglishName, string EnglishDescription, string KoreanDescription);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            if (!installedMods.Any(mod =>
                    string.Equals(mod.ModMetadata.ModGuid, Guid, StringComparison.OrdinalIgnoreCase) &&
                    string.Equals(mod.ModMetadata.Version.ToString(), Version, StringComparison.Ordinal)))
                return Task.CompletedTask;

            var serverAssembly = Assembly.GetExecutingAssembly().Location;
            if (string.IsNullOrEmpty(serverAssembly)) return Task.CompletedTask;
            var root = Path.GetFullPath(Path.Combine(Path.GetDirectoryName(serverAssembly)!, "../../../.."));
            var profileFile = Path.Combine(root, "BepInEx", "plugins", "SPT_Mod_Korean_Addon", "translations", "Smoker.json");
            if (!File.Exists(profileFile)) return Task.CompletedTask;
            var rules = ReadRules(profileFile);
            if (rules.Count != NewPacks.Count)
            {
                logger.Warning("[Smoker Korean] Incomplete 1.0.6 locale profile; dynamic description adapter skipped.");
                return Task.CompletedTask;
            }

            var registered = 0;
            foreach (var (culture, language) in localeTable.Global)
            {
                if (!IsKorean(culture)) continue;
                var reported = 0;
                language.AddTransformer(values =>
                {
                    if (values == null) return values;
                    var changed = 0;
                    foreach (var (id, rule) in rules)
                    {
                        if (!templateTable.Items.ContainsKey(new MongoId(id))) continue;
                        var key = id + " Description";
                        if (!values.TryGetValue(key, out var current) || string.IsNullOrEmpty(current)) continue;
                        if (!TrySplitEnglishSuffix(current, out var baseText, out var translatedSuffix)) continue;
                        var replacement = TranslateNewPack(baseText, rule, translatedSuffix);
                        if (!string.Equals(current, replacement, StringComparison.Ordinal))
                        {
                            values[key] = replacement;
                            changed++;
                        }
                    }
                    foreach (var id in VanillaPacks)
                    {
                        if (!templateTable.Items.ContainsKey(new MongoId(id))) continue;
                        var key = id + " Description";
                        if (!values.TryGetValue(key, out var current) || string.IsNullOrEmpty(current)) continue;
                        if (!TrySplitEnglishSuffix(current, out var baseText, out var translatedSuffix)) continue;
                        var replacement = string.IsNullOrEmpty(baseText)
                            ? translatedSuffix : baseText + "\n\n" + translatedSuffix;
                        if (!string.Equals(current, replacement, StringComparison.Ordinal))
                        {
                            values[key] = replacement;
                            changed++;
                        }
                    }
                    if (Interlocked.Exchange(ref reported, 1) == 0)
                        logger.Info($"[Smoker Korean] {culture}: {changed} validated English effect descriptions translated (in-game display unverified).");
                    return values;
                });
                registered++;
            }
            logger.Info($"[Smoker Korean] {registered} Korean locale transformer(s) registered for Smoker {Version}.");
        }
        catch (Exception ex)
        {
            // Optional language support must never disrupt the smoking mod.
            logger.Warning("[Smoker Korean] Optional description adapter skipped: " + ex.Message);
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string value) =>
        value.Equals("kr", StringComparison.OrdinalIgnoreCase) ||
        value.Equals("kr-en", StringComparison.OrdinalIgnoreCase);

    private static Dictionary<string, Rule> ReadRules(string path)
    {
        using var json = JsonDocument.Parse(File.ReadAllText(path));
        var root = json.RootElement;
        if (root.GetProperty("mod_id").GetString() != Guid ||
            root.GetProperty("mod_version").GetString() != Version)
            throw new InvalidDataException("Unexpected Smoker locale profile identity/version");
        var rows = new Dictionary<string, Dictionary<string, (string Source, string Translation)>>(StringComparer.OrdinalIgnoreCase);
        foreach (var row in root.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            var key = row.GetProperty("key").GetString() ?? "";
            var pos = key.LastIndexOf(' ');
            if (pos <= 0) throw new InvalidDataException("Invalid Smoker item locale key");
            var id = key[..pos];
            var field = key[(pos + 1)..];
            if (!NewPacks.Contains(id) || (field != "Name" && field != "ShortName" && field != "Description"))
                throw new InvalidDataException("Unexpected Smoker item locale key");
            if (!rows.TryGetValue(id, out var fields))
                rows[id] = fields = new(StringComparer.Ordinal);
            if (!fields.TryAdd(field, (row.GetProperty("source").GetString() ?? "", row.GetProperty("translation").GetString() ?? "")))
                throw new InvalidDataException("Duplicate Smoker item locale key");
        }
        var result = new Dictionary<string, Rule>(StringComparer.OrdinalIgnoreCase);
        foreach (var (id, fields) in rows)
        {
            if (fields.Count != 3 || !fields.TryGetValue("Name", out var name) ||
                !fields.TryGetValue("Description", out var description) ||
                string.IsNullOrWhiteSpace(name.Source) ||
                string.IsNullOrWhiteSpace(description.Source) ||
                string.IsNullOrWhiteSpace(description.Translation))
                throw new InvalidDataException("Incomplete Smoker item locale group");
            result.Add(id, new Rule(name.Source, description.Source, description.Translation));
        }
        return result;
    }

    private static string TranslateNewPack(string baseText, Rule rule, string suffix)
    {
        // The English source or an otherwise empty Korean entry identifies
        // Smoker's own EN-only item. Construct the normal mandatory item format.
        if (string.IsNullOrEmpty(baseText) ||
            string.Equals(baseText, rule.EnglishDescription, StringComparison.Ordinal))
            return "[" + rule.EnglishName + "]\n" + rule.KoreanDescription + "\n\n" + suffix + Credit;

        // A different localization provider may already have translated the
        // base description. Preserve it and change only Smoker's English note.
        // Move our own credit back to the end if it is already present.
        if (baseText.EndsWith(Credit, StringComparison.Ordinal))
            return baseText[..^Credit.Length] + "\n\n" + suffix + Credit;
        return baseText + "\n\n" + suffix;
    }

    private static bool TrySplitEnglishSuffix(string current, out string baseText, out string translated)
    {
        baseText = current;
        translated = "";
        if (current.Length > 65536) return false;
        // The source uses exactly two LF characters between the original
        // description and the appendage, and LF between its optional two lines.
        foreach (var marker in new[] { "\n\n" + LighterLine, "\n\nEnergy drains " })
        {
            var index = current.LastIndexOf(marker, StringComparison.Ordinal);
            if (index < 0) continue;
            var suffix = current[(index + 2)..];
            if (!TryTranslateLines(suffix, out translated)) continue;
            baseText = current[..index];
            return true;
        }
        if (TryTranslateLines(current, out translated))
        {
            baseText = "";
            return true;
        }
        return false;
    }

    private static bool TryTranslateLines(string input, out string translated)
    {
        translated = "";
        var lines = input.Split('\n');
        if (lines.Length is < 1 or > 2) return false;
        var output = new List<string>(2);
        var sawDrain = false;
        foreach (var line in lines)
        {
            if (line == LighterLine)
            {
                if (output.Count != 0) return false; // lighter is always first
                output.Add("소지품에 라이터가 있어야 합니다.");
                continue;
            }
            var match = DrainPattern.Match(line);
            if (!match.Success || sawDrain)
                return false;
            sawDrain = true;
            var percent = match.Groups["percent"].Value;
            var duration = LocalTime(match.Groups["duration"].Value);
            var delay = match.Groups["delay"].Success ? LocalTime(match.Groups["delay"].Value) : null;
            output.Add(delay == null
                ? $"담배에 불을 붙인 뒤 {duration} 동안 에너지 소모량이 {percent}% 감소합니다."
                : $"담배에 불을 붙이고 {delay}가 지난 뒤부터 {duration} 동안 에너지 소모량이 {percent}% 감소합니다.");
        }
        translated = string.Join("\n", output);
        return translated.Length > 0;
    }

    private static string LocalTime(string source) => source.EndsWith(" min", StringComparison.Ordinal)
        ? source[..^4] + "분" : source[..^2] + "초";
}
