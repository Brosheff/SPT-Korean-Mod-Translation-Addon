using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// The 1.0.0 Barrett MRAD and MP7 Extended Mag server mods provide EN-only
// item details. The client parent-English table is not a reliable source for
// dynamically registered items. Supply missing KR/kr-en item locales ONLY
// for exact installed versions and registered original templates.
// This adapter does not modify source mods, item templates, or game logic.
[Injectable(TypePriority = OnLoadOrder.PostLoad + 161)]
public sealed class BarrettMp7ItemLocales(
    ISptLogger<BarrettMp7ItemLocales> logger,
    LocaleTable localeTable,
    TemplateTable templates,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private sealed record ItemRule(string Source, string Translation, string Field);
    private sealed record Target(
        string Guid, string Version, string Name, string Filename,
        IReadOnlyDictionary<string, string> ExpectedNames);

    private static readonly Target[] Targets =
    [
        new("com.eco.mrad", "1.0.0", "Barrett MRAD", "Barrett MRAD.json",
            new Dictionary<string, string>(StringComparer.Ordinal)
            {
                ["6b1fb2cdcf731bc9ea939d4a"] = "Barrett MRAD .338 LM bolt-action sniper rifle",
                ["6b1fb348cf731bc9ea939d4c"] = "Barrett MRAD .338 LM bolt assembly",
                ["6b1fb361cf731bc9ea939d4e"] = "Barrett MRAD buttstock",
                ["6b1fcc38cf731bc9ea939d50"] = "Barrett MRAD 7-round magazine",
                ["6b1fcc38cf731bc9ea939d52"] = "Barrett MRAD 10-round magazine",
                ["6b1fcc5acf731bc9ea939d54"] = "Barrett MRAD 20 inch barrel",
                ["6b1fcc5acf731bc9ea939d56"] = "Barrett MRAD .338 LM 27 inch barrel",
                ["6b1fcce1cf731bc9ea939d58"] = "Barrett MRAD upper receiver",
                ["6b1fcd87cf731bc9ea939d5a"] = "Barrett MRAD .338 LM muzzle brake",
                ["6b1fcda8cf731bc9ea939d5c"] = "Barrett MRAD .338 LM Flash Hider",
            }),
        new("com.20fpsguy.mp7extendedmag", "1.0.0", "MP7 Extended Mag", "MP7 Extended Mag.json",
            new Dictionary<string, string>(StringComparer.Ordinal)
            {
                ["bb16a44aa61800ad2a1186fd"] = "HK MP7 4.6x30 60-round magazine",
            }),
    ];

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        foreach (var target in Targets)
        {
            try
            {
                if (!installedMods.Any(mod =>
                        string.Equals(mod.ModMetadata.ModGuid, target.Guid, StringComparison.OrdinalIgnoreCase) &&
                        string.Equals(mod.ModMetadata.Version.ToString(), target.Version, StringComparison.Ordinal)))
                    continue;
                // Both original loaders run before PostLoad, but a partial or
                // failed registration must not create phantom KR item names.
                if (target.ExpectedNames.Keys.Any(id => !templates.Items.ContainsKey(new MongoId(id))))
                {
                    logger.Warning("[Optional item Korean] " + target.Name + ": registered item templates incomplete; skipping.");
                    continue;
                }

                var assemblyRoot = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
                    ?? throw new InvalidOperationException("Server addon assembly directory unavailable");
                var sptRoot = Path.GetFullPath(Path.Combine(assemblyRoot, "../../../.."));
                var profilePath = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon",
                    "translations", target.Filename);
                if (!File.Exists(profilePath)) continue;
                var rules = ReadRules(profilePath, target);
                foreach (var (culture, locale) in localeTable.Global)
                {
                    if (!IsKorean(culture)) continue;
                    var reported = 0;
                    locale.AddTransformer(values =>
                    {
                        if (values == null) return values;
                        var supplied = 0;
                        var preserved = 0;
                        foreach (var (key, rule) in rules)
                        {
                            if (values.TryGetValue(key, out var current) &&
                                !string.Equals(current, rule.Source, StringComparison.Ordinal) &&
                                !string.Equals(current, key, StringComparison.Ordinal))
                            {
                                // Keep already localized keys, changed upstream
                                // text and other mods' output unchanged.
                                preserved++;
                                continue;
                            }
                            var output = Format(key, rule, culture, rules, target.Name);
                            if (string.Equals(current, output, StringComparison.Ordinal)) continue;
                            values[key] = output;
                            supplied++;
                        }
                        if (Interlocked.Exchange(ref reported, 1) == 0)
                            logger.Info($"[Optional item Korean] {target.Name}/{culture}: {supplied} fields supplied, {preserved} existing fields preserved (static guard; game display unverified).");
                        return values;
                    });
                }
                logger.Info($"[Optional item Korean] {target.Name}: {rules.Count} source-audited item fields registered for kr/kr-en if present.");
            }
            catch (Exception ex)
            {
                logger.Warning("[Optional item Korean] " + target.Name + " localization skipped: " + ex.Message);
            }
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string culture) =>
        culture.Equals("kr", StringComparison.OrdinalIgnoreCase) ||
        culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase);

    private static Dictionary<string, ItemRule> ReadRules(string path, Target target)
    {
        using var document = JsonDocument.Parse(File.ReadAllText(path));
        var root = document.RootElement;
        if (root.GetProperty("schema_version").GetInt32() != 1 ||
            root.GetProperty("target_spt").GetString() != "4.1.6" ||
            root.GetProperty("mod_id").GetString() != target.Guid ||
            root.GetProperty("mod_name").GetString() != target.Name ||
            root.GetProperty("mod_version").GetString() != target.Version)
            throw new InvalidDataException("Unexpected optional item localization profile: " + target.Name);

        var rules = new Dictionary<string, ItemRule>(StringComparer.Ordinal);
        foreach (var row in root.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            var key = row.GetProperty("key").GetString() ?? "";
            var split = key.LastIndexOf(' ');
            if (split != 24 || !target.ExpectedNames.ContainsKey(key[..split]))
                throw new InvalidDataException("Unrecognized item key: " + key);
            var field = key[(split + 1)..];
            if (field is not ("Name" or "ShortName" or "Description"))
                throw new InvalidDataException("Unexpected item field: " + key);
            var source = row.GetProperty("source").GetString() ?? "";
            var translation = row.GetProperty("translation").GetString() ?? "";
            var display = row.TryGetProperty("display_type", out var type) ? type.GetString() ?? "" : "";
            var expectedDisplay = field == "Name" ? "item_name" :
                field == "Description" ? "item_description" : "";
            if (string.IsNullOrWhiteSpace(source) || string.IsNullOrWhiteSpace(translation) ||
                (field == "Name" && source != target.ExpectedNames[key[..split]]) ||
                row.GetProperty("match_mode").GetString() != "exact" ||
                !row.TryGetProperty("seed_missing", out var seed) || seed.ValueKind != JsonValueKind.True ||
                display != expectedDisplay ||
                (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False) ||
                !rules.TryAdd(key, new ItemRule(source, translation, field)))
                throw new InvalidDataException("Invalid or duplicate item locale row: " + key);
        }
        if (rules.Count != target.ExpectedNames.Count * 3 ||
            target.ExpectedNames.Keys.Any(id => !rules.ContainsKey(id + " Name") ||
                !rules.ContainsKey(id + " ShortName") || !rules.ContainsKey(id + " Description")))
            throw new InvalidDataException("Incomplete optional item locale profile: " + target.Name);
        return rules;
    }

    private static string Format(
        string key, ItemRule rule, string culture,
        IReadOnlyDictionary<string, ItemRule> rules, string modName)
    {
        if (rule.Field == "Name")
        {
            if (culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase) &&
                !string.Equals(rule.Source, rule.Translation, StringComparison.Ordinal))
                return rule.Translation + "\n(" + rule.Source + ")";
            return rule.Translation;
        }
        if (rule.Field == "Description")
        {
            var nameKey = key[..^" Description".Length] + " Name";
            if (!rules.TryGetValue(nameKey, out var name))
                throw new InvalidDataException("Missing item name for description: " + key);
            return "[" + name.Source + "]\n" + rule.Translation + "\n(" + modName + ")";
        }
        return rule.Translation;
    }
}
