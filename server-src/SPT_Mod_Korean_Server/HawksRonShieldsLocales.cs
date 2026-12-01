using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Ready or Not Shields 0.5.0 registers its four new items and en/ch/jp LocaleDetails
// at Preload+1. Korean is not supplied by the original mod. This optional,
// source-guarded transformer runs after item registration and leaves the mod,
// item templates, preset names, other translations and gameplay unchanged.
[Injectable(TypePriority = OnLoadOrder.Preload + 90004)]
public sealed class HawksRonShieldsLocales(
    ISptLogger<HawksRonShieldsLocales> logger,
    LocaleTable localeTable,
    TemplateTable templates,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string ModGuid = "com.hawks.ronshields";
    private const string ModVersion = "0.5.0";
    private const string ModName = "Ready or Not Shields";
    private const string ProfileName = "Ready or Not Shields.json";
    private const string MainDescription = "When equipped, the NIJ Level IV-rated shield will block or deflect most projectiles that encounter it. The shield is therefore best used by the pointman of a team, who can form a mobile wall of cover.";

    private static readonly Dictionary<string, string> ExpectedNames = new(StringComparer.Ordinal)
    {
        ["692340510000000000000001"] = "Ballistic shield",
        ["692340510000000000000002"] = "HRT ballistic shield",
        ["692340510000000000000011"] = "Shield body",
        ["692340510000000000000012"] = "Shield viewport"
    };

    private sealed record Rule(string Source, string Translation, string Field);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            if (!installedMods.Any(mod =>
                    string.Equals(mod.ModMetadata.ModGuid, ModGuid, StringComparison.OrdinalIgnoreCase) &&
                    string.Equals(mod.ModMetadata.Version.ToString(), ModVersion, StringComparison.Ordinal)))
                return Task.CompletedTask;

            var assemblyRoot = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
                ?? throw new InvalidOperationException("Server addon assembly directory unavailable");
            var sptRoot = Path.GetFullPath(Path.Combine(assemblyRoot, "../../../.."));
            var profilePath = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon",
                "translations", ProfileName);
            if (!File.Exists(profilePath)) return Task.CompletedTask;
            var rules = ReadRules(profilePath);

            // Check the upstream-registered templates. No source mod means no
            // new Korean keys, even if the addon profile is installed.
            var present = new HashSet<string>(ExpectedNames.Keys.Where(id =>
                templates.Items.ContainsKey(new MongoId(id))), StringComparer.Ordinal);
            if (present.Count != ExpectedNames.Count)
            {
                logger.Warning("[RoN Shields Korean] The expected 0.5.0 item templates are incomplete; localization skipped.");
                return Task.CompletedTask;
            }

            var registered = 0;
            foreach (var (culture, locale) in localeTable.Global)
            {
                if (!IsKorean(culture)) continue;
                var reported = 0;
                locale.AddTransformer(values =>
                {
                    if (values == null) return values;
                    var applied = 0;
                    var protectedCount = 0;
                    foreach (var (key, rule) in rules)
                    {
                        if (values.TryGetValue(key, out var current))
                        {
                            // Existing translated Korean (or altered upstream
                            // English) always wins over this optional adapter.
                            if (!string.Equals(current, rule.Source, StringComparison.Ordinal) &&
                                !string.Equals(current, key, StringComparison.Ordinal))
                            {
                                protectedCount++;
                                continue;
                            }
                        }
                        var display = Format(key, rule, culture, rules);
                        if (string.Equals(current, display, StringComparison.Ordinal)) continue;
                        values[key] = display;
                        applied++;
                    }
                    if (Interlocked.Exchange(ref reported, 1) == 0)
                        logger.Info($"[RoN Shields Korean] {culture}: {applied} guarded item fields translated; {protectedCount} existing or mismatched values preserved (in-game unverified).");
                    return values;
                });
                registered++;
            }
            logger.Info($"[RoN Shields Korean] {rules.Count} verified item fields, {registered} Korean transformer(s) registered.");
        }
        catch (Exception ex)
        {
            // Failure of optional Korean strings must not affect shield logic.
            logger.Warning("[RoN Shields Korean] Optional locale transformer skipped: " + ex.Message);
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string culture) =>
        culture.Equals("kr", StringComparison.OrdinalIgnoreCase) ||
        culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase);

    private static Dictionary<string, Rule> ReadRules(string path)
    {
        using var document = JsonDocument.Parse(File.ReadAllText(path));
        var root = document.RootElement;
        if (root.GetProperty("schema_version").GetInt32() != 1 ||
            root.GetProperty("target_spt").GetString() != "4.1.6" ||
            root.GetProperty("mod_id").GetString() != ModGuid ||
            root.GetProperty("mod_version").GetString() != ModVersion ||
            root.GetProperty("mod_name").GetString() != ModName)
            throw new InvalidDataException("Unexpected RoN Shields 0.5.0 locale profile");

        var rows = new Dictionary<string, Rule>(StringComparer.Ordinal);
        foreach (var row in root.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            var key = row.GetProperty("key").GetString() ?? "";
            var separator = key.LastIndexOf(' ');
            if (separator != 24 || !ExpectedNames.TryGetValue(key[..separator], out var name))
                throw new InvalidDataException("Unrecognized RoN Shields locale key: " + key);
            var field = key[(separator + 1)..];
            if (field is not ("Name" or "ShortName" or "Description"))
                throw new InvalidDataException("Unrecognized RoN Shields locale field: " + key);
            var shield = key[..separator] is "692340510000000000000001" or "692340510000000000000002";
            var expectedSource = field == "Description" && shield ? MainDescription : name;
            var source = row.GetProperty("source").GetString() ?? "";
            var translation = row.GetProperty("translation").GetString() ?? "";
            var display = row.GetProperty("display_type").GetString() ?? "";
            if (!string.Equals(source, expectedSource, StringComparison.Ordinal) ||
                string.IsNullOrWhiteSpace(translation) ||
                row.GetProperty("match_mode").GetString() != "exact" ||
                display != (field == "Name" ? "item_name" : field == "Description" ? "item_description" : "default") ||
                (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False) ||
                (row.TryGetProperty("seed_missing", out var seed) && seed.ValueKind == JsonValueKind.True) ||
                !rows.TryAdd(key, new Rule(source, translation, field)))
                throw new InvalidDataException("Invalid/duplicate RoN Shields row: " + key);
        }
        if (rows.Count != ExpectedNames.Count * 3)
            throw new InvalidDataException($"Incomplete RoN Shields item locale profile: {rows.Count}");
        return rows;
    }

    private static string Format(string key, Rule rule, string culture, IReadOnlyDictionary<string, Rule> rules)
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
                throw new InvalidDataException("Missing source name for RoN Shields description");
            return "[" + name.Source + "]\n" + rule.Translation + "\n(" + ModName + ")";
        }
        return rule.Translation;
    }
}
