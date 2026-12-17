using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Hawks M7 Prism Offensive 0.1.2 creates custom items with en/ch/jp
// locales only. The client parent-en lookup does not contain dynamic item
// entries; this optional server adapter handles absent kr/kr-en keys after
// the *actual* mod has registered all 14 source-version item templates.
// Never touch the original mod, gameplay, other languages, or existing KR.
[Injectable(TypePriority = OnLoadOrder.PostLoad + 160)]
public sealed class HawksM7PrismLocales(
    ISptLogger<HawksM7PrismLocales> logger,
    LocaleTable localeTable,
    TemplateTable templates,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string ModGuid = "team.aminus.m7-prism";
    private const string ModVersion = "0.1.2";
    private const string ModName = "Hawks's M7 Prism Offensive";
    private const string ProfileName = "Hawks M7 Prism Offensive.json";

    // The upstream Catalog rewires Collector.SuccessMessageText to this
    // SHA-256-derived key and appends the English gift line in every locale.
    // Only the appended text may change; the original quest dialogue remains intact.
    private const string CollectorMessageKey = "621f6a7727a465bc10e9cd9a successMessageText";
    private const string GiftSource = "Good work. You earned this. Consider it a present.";
    private const string FenceId = "579dc571d53a0658a154fbec";

    // Independently source-derived from Catalog.Id(part) and Catalog.Parts.En.
    // This fingerprint prevents a different item pack using a colliding id.
    private static readonly Dictionary<string, string> ExpectedNames = new(StringComparer.Ordinal)
    {
        ["86518a7cd34b4af42aac79c6"] = "SIG MCX-SPEAR 6.8x51 assault rifle (Prism Offensive)",
        ["2035d3e105eb81718550f58c"] = "HAAVK Industries M7 6.8x51 upper receiver (Prism Offensive)",
        ["cb32b2d3f08d747a32729eb0"] = "HAAVK Industries M7 6.8x51 20-round magazine (Prism Offensive)",
        ["c8978522fde5d8b407b42d1e"] = "HAAVK Industries M7 6.8x51 30-round magazine (Prism Offensive)",
        ["32c4f65394531f64892c5a35"] = "HAAVK Industries M7 charging handle (Prism Offensive)",
        ["8d404b7df93c884efc533c55"] = "HAAVK Industries M7 Strike stock (Prism Offensive)",
        ["4cee41f4bd9fed9b0ad24c36"] = "HAAVK Industries M7 pistol grip (Prism Offensive)",
        ["b4de0ea23239aac632fa3a97"] = "HAAVK Industries M7 long handguard (Prism Offensive)",
        ["5c66889aa3872881a7265245"] = "HAAVK Industries M7 6.8x51 13 inch barrel (Prism Offensive)",
        ["f6dd5bb04b79e881485067e6"] = "HAAVK Industries M7 6.8x51 muzzle brake (Prism Offensive)",
        ["b5a291ca29a2d6f20034673f"] = "HAAVK Industries Multi-Purpose Tactical Riser (Prism Offensive)",
        ["fec860c0205011f805b305e5"] = "HAAVK Industries CQR tactical foregrip (Prism Offensive)",
        ["63bb1a4a6002268a78f400ae"] = "MCX-SPEAR flip-up front sight (Prism Offensive)",
        ["7520013810cde69a42c6736c"] = "MCX-SPEAR flip-up rear sight (Prism Offensive)",
    };

    private sealed record Rule(string Source, string Translation, string Field);
    private sealed record GiftRule(string Source, string Translation);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            if (!installedMods.Any(mod =>
                    string.Equals(mod.ModMetadata.ModGuid, ModGuid, StringComparison.OrdinalIgnoreCase) &&
                    string.Equals(mod.ModMetadata.Version.ToString(), ModVersion, StringComparison.Ordinal)))
                return Task.CompletedTask;

            // Source-version registration must already have completed. Abort
            // rather than writing fictitious Korean locale keys.
            if (ExpectedNames.Keys.Any(id => !templates.Items.ContainsKey(new MongoId(id))))
            {
                logger.Warning("[M7 Prism Korean] Registered 0.1.2 item templates incomplete; localization skipped.");
                return Task.CompletedTask;
            }

            var assemblyRoot = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
                ?? throw new InvalidOperationException("Server addon assembly directory unavailable");
            var sptRoot = Path.GetFullPath(Path.Combine(assemblyRoot, "../../../.."));
            var profilePath = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon",
                "translations", ProfileName);
            if (!File.Exists(profilePath)) return Task.CompletedTask;
            var rules = ReadRules(profilePath);
            GiftRule? giftRule = null;
            try { giftRule = ReadGiftRule(profilePath); }
            catch (Exception ex) { logger.Warning("[M7 Prism Korean] Collector suffix skipped: " + ex.Message); }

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
                            // Another Korean provider or changed source wins.
                            if (!string.Equals(current, rule.Source, StringComparison.Ordinal) &&
                                !string.Equals(current, key, StringComparison.Ordinal))
                            {
                                protectedCount++;
                                continue;
                            }
                        }
                        var output = Format(key, rule, culture, rules);
                        if (string.Equals(current, output, StringComparison.Ordinal)) continue;
                        values[key] = output;
                        applied++;
                    }
                    // Catalog registered its transformer during TraderRegistration - 1.
                    // This later PostLoad transformer only replaces its precise
                    // gift suffix, keeping the vanilla/localized Collector message.
                    var giftUpdated = false;
                    if (giftRule != null && values.TryGetValue(CollectorMessageKey, out var currentGift))
                    {
                        var localized = TranslateGiftSuffix(currentGift, giftRule.Source, giftRule.Translation);
                        if (!string.Equals(localized, currentGift, StringComparison.Ordinal))
                        {
                            values[CollectorMessageKey] = localized;
                            giftUpdated = true;
                        }
                    }
                    if (Interlocked.Exchange(ref reported, 1) == 0)
                        logger.Info($"[M7 Prism Korean] {culture}: {applied} item fields supplied; {protectedCount} existing values preserved; Collector suffix translated: {giftUpdated} (static guard; game display unverified).");
                    return values;
                });
                registered++;
            }
            logger.Info($"[M7 Prism Korean] {rules.Count} source-audited item fields; {registered} Korean locale transformers registered.");
        }
        catch (Exception ex)
        {
            logger.Warning("[M7 Prism Korean] Optional item localization skipped: " + ex.Message);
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
            root.GetProperty("mod_name").GetString() != ModName ||
            root.GetProperty("mod_version").GetString() != ModVersion)
            throw new InvalidDataException("Unexpected M7 Prism 0.1.2 translation profile");

        var rules = new Dictionary<string, Rule>(StringComparer.Ordinal);
        foreach (var row in root.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            var key = row.GetProperty("key").GetString() ?? "";
            // The Collector key is validated independently as a text fragment,
            // not an item Name/ShortName/Description row.
            if (key == CollectorMessageKey) continue;
            var split = key.LastIndexOf(' ');
            if (split != 24 || !ExpectedNames.ContainsKey(key[..split]))
                throw new InvalidDataException("Unrecognized M7 Prism item key: " + key);
            var field = key[(split + 1)..];
            if (field is not ("Name" or "ShortName" or "Description"))
                throw new InvalidDataException("Unexpected M7 Prism item field: " + key);
            var source = row.GetProperty("source").GetString() ?? "";
            var translation = row.GetProperty("translation").GetString() ?? "";
            var display = row.TryGetProperty("display_type", out var type)
                ? type.GetString() ?? "" : "";
            var expectedDisplay = field == "Name" ? "item_name" :
                field == "Description" ? "item_description" : "";
            if (string.IsNullOrWhiteSpace(source) ||
                string.IsNullOrWhiteSpace(translation) ||
                (field == "Name" && source != ExpectedNames[key[..split]]) ||
                row.GetProperty("match_mode").GetString() != "exact" ||
                !row.TryGetProperty("seed_missing", out var seed) ||
                seed.ValueKind != JsonValueKind.True ||
                display != expectedDisplay ||
                (row.TryGetProperty("enabled", out var enabled) &&
                 enabled.ValueKind == JsonValueKind.False) ||
                !rules.TryAdd(key, new Rule(source, translation, field)))
                throw new InvalidDataException("Invalid or duplicate M7 Prism locale row: " + key);
        }
        if (rules.Count != ExpectedNames.Count * 3 ||
            ExpectedNames.Keys.Any(id => !rules.ContainsKey(id + " Name") ||
                !rules.ContainsKey(id + " ShortName") ||
                !rules.ContainsKey(id + " Description")))
            throw new InvalidDataException("Incomplete M7 Prism 0.1.2 item locale profile");
        return rules;
    }

    private static GiftRule ReadGiftRule(string path)
    {
        using var document = JsonDocument.Parse(File.ReadAllText(path));
        var channels = document.RootElement.GetProperty("channels");
        var rows = channels.GetProperty("locale").EnumerateArray()
            .Where(row => row.GetProperty("key").GetString() == CollectorMessageKey)
            .ToArray();
        if (rows.Length != 1)
            throw new InvalidDataException("Missing/duplicate M7 Collector success message row");
        var row = rows[0];
        var source = row.GetProperty("source").GetString() ?? "";
        var translation = row.GetProperty("translation").GetString() ?? "";
        if (source != GiftSource ||
            string.IsNullOrWhiteSpace(translation) ||
            row.GetProperty("match_mode").GetString() != "exact" ||
            row.GetProperty("display_type").GetString() != "default" ||
            row.TryGetProperty("seed_missing", out _) ||
            (row.TryGetProperty("enabled", out var enabled) &&
             enabled.ValueKind == JsonValueKind.False))
            throw new InvalidDataException("Unexpected M7 Collector success-message source");

        // Both paths use the same original GiftLine. Keep Fence's direct
        // mail translation consistent with the quest completion suffix.
        var mailRows = channels.GetProperty("npc_messages").EnumerateArray().ToArray();
        if (mailRows.Length != 1 ||
            mailRows[0].GetProperty("id").GetString() != "m7prism.collector.fence.gift.012" ||
            mailRows[0].GetProperty("trader_id").GetString() != FenceId ||
            mailRows[0].GetProperty("source").GetString() != source ||
            mailRows[0].GetProperty("translation").GetString() != translation ||
            mailRows[0].GetProperty("match_mode").GetString() != "exact")
            throw new InvalidDataException("M7 Fence direct-mail translation mismatch");

        return new GiftRule(source, translation);
    }

    // Only touch the exact suffix emitted by Catalog.OnLoadAsync.
    // An unrelated message, an already Korean suffix, or a changed upstream
    // sentence must never be overwritten.
    private static string TranslateGiftSuffix(string? current, string source, string translation)
    {
        if (string.IsNullOrEmpty(current)) return current ?? "";
        if (string.Equals(current, source, StringComparison.Ordinal)) return translation;
        const string separator = "\n\n";
        var suffix = separator + source;
        if (!current.EndsWith(suffix, StringComparison.Ordinal)) return current;
        return current[..^source.Length] + translation;
    }

    private static string Format(
        string key, Rule rule, string culture, IReadOnlyDictionary<string, Rule> rules)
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
                throw new InvalidDataException("Missing original item name for M7 Prism description");
            return "[" + name.Source + "]\n" + rule.Translation + "\n(" + ModName + ")";
        }
        return rule.Translation;
    }
}
