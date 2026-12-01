using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Hoxton 0.3.1 supplies en/ch/jp via Global.AddTransformer but no Korean
// locale. Run after its Preload+1 item/customization registration. This is a
// translation-only extension; the original mod and its gameplay stay untouched.
[Injectable(TypePriority = OnLoadOrder.Preload + 90003)]
public sealed class HoxtonLocales(
    ISptLogger<HoxtonLocales> logger,
    LocaleTable localeTable,
    TemplateTable templates,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string ModGuid = "team.aminus.hoxton";
    private const string ModVersion = "0.3.1";
    private const string ModName = "Hoxton the British Gentleman";
    private const string ProfileName = "Hoxton the British Gentleman.json";
    private const string MaskId = "686a04000000000000000001";

    private static readonly HashSet<string> AuditedIds = new(StringComparer.Ordinal)
    {
        MaskId,
        "686a04000000000000000101", // head
        "686a04000000000000000102", // voice
        "686a04000000000000000201", // upper part
        "686a04000000000000000202", // gloves
        "686a04000000000000000203", // lower part
        "686a04000000000000000204", // upper suite
        "686a04000000000000000205"  // lower suite
    };

    private sealed record Rule(string Source, string Translation, string DisplayType);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            // Do not create ghost Korean strings on installations without this
            // exact source-verified Hoxton release.
            if (!installedMods.Any(mod =>
                string.Equals(mod.ModMetadata.ModGuid, ModGuid, StringComparison.OrdinalIgnoreCase) &&
                string.Equals(mod.ModMetadata.Version.ToString(), ModVersion, StringComparison.Ordinal)))
                return Task.CompletedTask;

            var root = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
                ?? throw new InvalidOperationException("Server addon assembly directory unavailable");
            var profilePath = Path.Combine(Path.GetFullPath(Path.Combine(root, "../../../..")),
                "BepInEx", "plugins", "SPT_Mod_Korean_Addon", "translations", ProfileName);
            if (!File.Exists(profilePath)) return Task.CompletedTask;
            var rules = ReadRules(profilePath);

            var registered = 0;
            foreach (var (culture, locale) in localeTable.Global)
            {
                if (!IsKorean(culture)) continue;
                var reported = 0;
                locale.AddTransformer(data =>
                {
                    if (data is null) return data;
                    var applied = 0;
                    var preserved = 0;
                    foreach (var (key, rule) in rules)
                    {
                        if (!PresentHoxtonEntity(key, templates)) continue;
                        if (data.TryGetValue(key, out var current))
                        {
                            // Preserve another translator's Korean (or any
                            // changed upstream English); never overwrite it.
                            if (!string.Equals(current, rule.Source, StringComparison.Ordinal) &&
                                !string.Equals(current, key, StringComparison.Ordinal))
                            {
                                preserved++;
                                continue;
                            }
                        }
                        var display = Format(key, rule, culture, rules);
                        if (string.Equals(current, display, StringComparison.Ordinal)) continue;
                        data[key] = display;
                        applied++;
                    }
                    if (Interlocked.Exchange(ref reported, 1) == 0)
                        logger.Info($"[Hoxton Korean] {culture}: {applied} locale fields, {preserved} preexisting values retained (game output unverified).");
                    return data;
                });
                registered++;
            }
            logger.Info($"[Hoxton Korean] {rules.Count} verified Hoxton locale keys; {registered} Korean locale transformer(s) registered.");
            if (registered == 0)
                logger.Warning("[Hoxton Korean] kr/kr-en server locale missing; item display remains unverified.");
        }
        catch (Exception ex)
        {
            logger.Warning("[Hoxton Korean] Optional source-verified locale registration skipped: " + ex.Message);
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string culture) =>
        string.Equals(culture, "kr", StringComparison.OrdinalIgnoreCase) ||
        string.Equals(culture, "kr-en", StringComparison.OrdinalIgnoreCase);

    private static bool PresentHoxtonEntity(string key, TemplateTable templates)
    {
        var split = key.LastIndexOf(' ');
        if (split != 24) return false;
        var id = key[..split];
        var field = key[(split + 1)..];
        if (!AuditedIds.Contains(id) || field is not ("Name" or "ShortName" or "Description"))
            return false;
        var mongoId = new MongoId(id);
        return id == MaskId ? templates.Items.ContainsKey(mongoId) : templates.Customization.ContainsKey(mongoId);
    }

    private static Dictionary<string, Rule> ReadRules(string path)
    {
        using var document = JsonDocument.Parse(File.ReadAllText(path));
        var root = document.RootElement;
        if (root.GetProperty("schema_version").GetInt32() != 1 ||
            root.GetProperty("target_spt").GetString() != "4.1.6" ||
            root.GetProperty("mod_id").GetString() != ModGuid ||
            root.GetProperty("mod_version").GetString() != ModVersion ||
            root.GetProperty("mod_name").GetString() != ModName)
            throw new InvalidDataException("Unexpected Hoxton localization profile");

        var rules = new Dictionary<string, Rule>(StringComparer.Ordinal);
        foreach (var row in root.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            if (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False)
                throw new InvalidDataException("Disabled Hoxton locale row");
            var key = row.GetProperty("key").GetString() ?? "";
            var source = row.GetProperty("source").GetString() ?? "";
            var translation = row.GetProperty("translation").GetString() ?? "";
            var display = row.GetProperty("display_type").GetString() ?? "";
            if (!AuditedKey(key) || string.IsNullOrWhiteSpace(source) ||
                string.IsNullOrWhiteSpace(translation) ||
                row.GetProperty("match_mode").GetString() != "exact" ||
                (row.TryGetProperty("seed_missing", out var seed) && seed.ValueKind == JsonValueKind.True) ||
                (key.StartsWith(MaskId + " ", StringComparison.Ordinal)
                    ? display != (key.EndsWith(" Name", StringComparison.Ordinal) ? "item_name" :
                        key.EndsWith(" Description", StringComparison.Ordinal) ? "item_description" : "default")
                    : display != "default") ||
                !rules.TryAdd(key, new Rule(source, translation, display)))
                throw new InvalidDataException("Invalid/duplicate Hoxton locale rule: " + key);
        }
        if (rules.Count != AuditedIds.Count * 3)
            throw new InvalidDataException("Incomplete Hoxton locale profile");
        return rules;
    }

    private static bool AuditedKey(string key)
    {
        var split = key.LastIndexOf(' ');
        return split == 24 && AuditedIds.Contains(key[..split]) &&
            (key[(split + 1)..] is "Name" or "ShortName" or "Description");
    }

    private static string Format(string key, Rule rule, string culture,
        IReadOnlyDictionary<string, Rule> rules)
    {
        if (rule.DisplayType == "item_name")
        {
            if (culture == "kr-en" && !string.Equals(rule.Source, rule.Translation, StringComparison.Ordinal))
                return rule.Translation + "\n(" + rule.Source + ")";
            return rule.Translation;
        }
        if (rule.DisplayType == "item_description")
        {
            var nameKey = key[..^" Description".Length] + " Name";
            if (!rules.TryGetValue(nameKey, out var name))
                throw new InvalidDataException("Missing verified Hoxton mask name");
            return "[" + name.Source + "]\n" + rule.Translation + "\n(" + ModName + ")";
        }
        return rule.Translation;
    }
}
