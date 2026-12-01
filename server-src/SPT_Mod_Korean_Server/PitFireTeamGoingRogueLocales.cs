using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Going Rogue 1.0.1 registers seven Knight quests, their native locale strings,
// and a cloned M32A1 through CustomQuestService/CustomItemService at
// TraderRegistration + 1. Apply only exact-English, version-checked quest/item
// fields to Korean global locales AFTER the original registrations. Knight trader
// identity/text remains owned by PitFireTeam's own native language file.
[Injectable(TypePriority = OnLoadOrder.TraderRegistration + 2)]
public sealed class PitFireTeamGoingRogueLocales(
    ISptLogger<PitFireTeamGoingRogueLocales> logger,
    LocaleTable localeTable,
    TemplateTable templates,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string AddonId = "xyz.pit.fireteam.goingrogue";
    private const string SourceVersion = "1.0.1";
    private const string ProfileName = "PIT Fireteam Going Rogue.json";
    private const string ModName = "PitFireTeam Going Rogue";
    private const string KnightFirstQuest = "6775d9957e2dbcb3bd0a02c7";
    private const int ExpectedRules = 50;
    private sealed record Rule(string Source, string Korean, string DisplayType);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            // No cross-version guessing: core PitFireTeam may be present without
            // the optional Going Rogue addon, or with a different quest catalog.
            if (!installedMods.Any(mod =>
                string.Equals(mod.ModMetadata.ModGuid, AddonId, StringComparison.OrdinalIgnoreCase) &&
                string.Equals(mod.ModMetadata.Version.ToString(), SourceVersion, StringComparison.Ordinal)))
                return Task.CompletedTask;
            if (!templates.Quests.Keys.Any(id => id.ToString() == KnightFirstQuest))
            {
                logger.Warning("[Going Rogue Korean] Knight quest definitions not registered yet; translation skipped.");
                return Task.CompletedTask;
            }

            var path = FindProfilePath();
            if (!File.Exists(path)) return Task.CompletedTask;
            var rules = ReadRules(path);
            var sourceNames = rules
                .Where(pair => pair.Key.EndsWith(" Name", StringComparison.Ordinal))
                .ToDictionary(pair => pair.Key[..^5], pair => pair.Value.Source, StringComparer.Ordinal);
            int locales = 0;
            foreach (var (culture, global) in localeTable.Global)
            {
                if (!string.Equals(culture, "kr", StringComparison.OrdinalIgnoreCase) &&
                    !string.Equals(culture, "kr-en", StringComparison.OrdinalIgnoreCase)) continue;
                var cultureName = culture;
                int first = 0;
                global.AddTransformer(values =>
                {
                    if (values is null) return values;
                    int applied = 0, protectedCount = 0;
                    foreach (var (key, rule) in rules)
                    {
                        // Never seed a missing key, and never replace a different
                        // Korean translation, foreign-language value or changed source.
                        if (!values.TryGetValue(key, out var current)) continue;
                        if (!string.Equals(current, rule.Source, StringComparison.Ordinal))
                        {
                            if (!string.Equals(current, Format(key, rule, cultureName, sourceNames), StringComparison.Ordinal))
                                protectedCount++;
                            continue;
                        }
                        values[key] = Format(key, rule, cultureName, sourceNames);
                        applied++;
                    }
                    if (Interlocked.Exchange(ref first, 1) == 0)
                        logger.Info($"[Going Rogue Korean] {cultureName}: {applied} exact-source quest/item fields; {protectedCount} different values preserved (game display unverified).");
                    return values;
                });
                locales++;
            }
            logger.Info($"[Going Rogue Korean] {rules.Count} locale rules; {locales} Korean global-locale transformers registered.");
        }
        catch (Exception ex)
        {
            // This optional translation integration must not block original
            // trader/quest/roster registration, rewards, or any other server mod.
            logger.Warning("[Going Rogue Korean] Optional locale integration skipped: " + ex.Message);
        }
        return Task.CompletedTask;
    }

    private static string FindProfilePath()
    {
        var folder = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
            ?? throw new InvalidOperationException("Missing Korean server addon assembly directory");
        var spt = Path.GetFullPath(Path.Combine(folder, "../../../.."));
        return Path.Combine(spt, "BepInEx", "plugins", "SPT_Mod_Korean_Addon", "translations", ProfileName);
    }

    private static Dictionary<string, Rule> ReadRules(string path)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var root = doc.RootElement;
        if (root.GetProperty("schema_version").GetInt32() != 1 ||
            root.GetProperty("target_spt").GetString() != "4.1.6" ||
            root.GetProperty("mod_id").GetString() != AddonId ||
            root.GetProperty("mod_name").GetString() != ModName ||
            root.GetProperty("mod_version").GetString() != SourceVersion)
            throw new InvalidDataException("Going Rogue locale profile identity/version mismatch");

        var result = new Dictionary<string, Rule>(StringComparer.Ordinal);
        foreach (var row in root.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            var key = row.GetProperty("key").GetString() ?? "";
            var source = row.GetProperty("source").GetString() ?? "";
            var korean = row.GetProperty("translation").GetString() ?? "";
            var type = row.GetProperty("display_type").GetString() ?? "";
            if (row.GetProperty("match_mode").GetString() != "exact" ||
                (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False) ||
                string.IsNullOrWhiteSpace(key) || string.IsNullOrWhiteSpace(source) || string.IsNullOrWhiteSpace(korean) ||
                type is not ("default" or "quest_title" or "quest_description" or "quest_objective" or
                    "item_name" or "item_description") ||
                !result.TryAdd(key, new Rule(source, korean, type)))
                throw new InvalidDataException("Invalid Going Rogue locale rule: " + key);
        }
        if (result.Count != ExpectedRules)
            throw new InvalidDataException($"Unexpected Going Rogue locale rule count: {result.Count}");
        return result;
    }

    private static string Format(string key, Rule rule, string culture, IReadOnlyDictionary<string, string> names)
    {
        var korean = rule.Korean;
        switch (rule.DisplayType)
        {
            case "quest_title":
                return korean.TrimEnd() + (korean.Trim() == rule.Source.Trim() ? "" : " (" + rule.Source.Trim() + ")");
            case "quest_objective":
                return korean.TrimEnd() + (korean.Trim() == rule.Source.Trim() ? "" : "\n(" + rule.Source.Trim() + ")");
            case "quest_description":
                return korean.TrimEnd() + "\n(" + ModName + ")";
            case "item_name":
                return string.Equals(culture, "kr-en", StringComparison.OrdinalIgnoreCase) && korean.Trim() != rule.Source.Trim()
                    ? korean.TrimEnd() + "\n(" + rule.Source.Trim() + ")" : korean;
            case "item_description":
                var id = key[..^" Description".Length];
                var sourceName = names.TryGetValue(id, out var name) ? "[" + name + "]\n" : "";
                return sourceName + korean.TrimEnd() + "\n(" + ModName + ")";
            default:
                return korean;
        }
    }
}
