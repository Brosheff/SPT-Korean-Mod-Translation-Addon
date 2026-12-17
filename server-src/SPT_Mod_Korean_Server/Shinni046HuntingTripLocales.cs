using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// The shipped 0.4.6 Hunting Trip objective describes M700/Shturman/headshots,
// but its actual CounterCreator condition requires 20 kills of audited Savage
// roles, at 40m+, with one of ten weapons and the specified optic. The client
// locale overlay already supports the description and the new objective; this
// source-verified server transformer covers locales merged after that hook.
// Never rewrite the quest's conditions or a different provider's Korean text.
[Injectable(TypePriority = OnLoadOrder.PostLoad + 106)]
public sealed class Shinni046HuntingTripLocales(
    ISptLogger<Shinni046HuntingTripLocales> logger,
    LocaleTable localeTable,
    TemplateTable templateTable) : IOnLoad
{
    private const string QuestId = "5d25e4ca86f77409dd5cdf2c";
    private const string TraderId = "5c0647fdd443bc2504c2d371";
    private const string DescriptionKey = QuestId + " description";
    private const string ObjectiveKey = "5fd8aa3206fb3a6b8154a2c3";
    private const string ScopeId = "5b2388675acfc4771e1be0be";
    private const string ModName = "Shinni's 1.0 QuestsBackport";
    private const string ModFolder = "ShinnisQuestsBackport";

    private sealed record Rule(string English, string Korean, string DisplayType);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            var assemblyRoot = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
                ?? throw new InvalidOperationException("Server assembly location unavailable");
            var sptRoot = Path.GetFullPath(Path.Combine(assemblyRoot, "../../../.."));
            var modRoot = Path.Combine(sptRoot, "SPT_Runtime", "user", "mods", ModFolder);
            var questRoot = Path.Combine(modRoot, "db", "CustomQuests");
            var profilePath = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon", "translations", "QuestBackport.json");
            if (!File.Exists(Path.Combine(modRoot, "ShinnisQuestsBackport.dll")) ||
                !Directory.Exists(questRoot) || !File.Exists(profilePath) ||
                !templateTable.Quests.Keys.Any(id => id.ToString() == QuestId)) return Task.CompletedTask;

            if (!TryRead046(questRoot, profilePath, out var rules))
            {
                logger.Info("[QuestBackport Korean] Hunting Trip 0.4.6 source/condition guard not satisfied; no locale changes.");
                return Task.CompletedTask;
            }

            foreach (var language in localeTable.Global)
            {
                if (language.Key != "kr" && language.Key != "kr-en") continue;
                var culture = language.Key;
                var logged = 0;
                language.Value.AddTransformer(localeData =>
                {
                    if (localeData == null) return localeData;
                    var applied = 0;
                    foreach (var (key, rule) in rules)
                    {
                        if (!localeData.TryGetValue(key, out var current) ||
                            !string.Equals(current, rule.English, StringComparison.Ordinal)) continue;
                        // LocaleDisplayRules: description gets a mod-source footer;
                        // objectives show Korean plus the exact supplied English source.
                        localeData[key] = rule.DisplayType == "quest_description"
                            ? rule.Korean.TrimEnd() + "\n(" + ModName + ")"
                            : rule.Korean.TrimEnd() + "\n(" + rule.English.Trim() + ")";
                        applied++;
                    }
                    if (Interlocked.Exchange(ref logged, 1) == 0)
                        logger.Info($"[QuestBackport Korean] Hunting Trip {culture}: {applied} guarded 0.4.6 locale fixes (in-game display not verified).");
                    return localeData;
                });
            }
        }
        catch (Exception error)
        {
            // Optional mod: leave the rest of the addon and other locale providers alone.
            logger.Warning("[QuestBackport Korean] Hunting Trip 0.4.6 fallback unavailable: " + error.Message);
        }
        return Task.CompletedTask;
    }

    private static bool TryRead046(string questRoot, string profilePath, out Dictionary<string, Rule> rules)
    {
        rules = new Dictionary<string, Rule>(StringComparer.Ordinal);
        // A different installed release must not inherit these exact conditions.
        var questCount = 0;
        foreach (var traderRoot in Directory.EnumerateDirectories(questRoot))
        {
            var questFile = Path.Combine(traderRoot, "Quests", "quests.json");
            if (!File.Exists(questFile)) continue;
            using var catalog = JsonDocument.Parse(File.ReadAllText(questFile));
            questCount += catalog.RootElement.EnumerateObject().Count();
        }
        if (questCount != 458) return false;

        var traderRootPath = Path.Combine(questRoot, TraderId);
        var questPath = Path.Combine(traderRootPath, "Quests", "quests.json");
        var enPath = Path.Combine(traderRootPath, "Locales", "en.json");
        var krPath = Path.Combine(traderRootPath, "Locales", "kr.json");
        if (!File.Exists(questPath) || !File.Exists(enPath) || !File.Exists(krPath)) return false;
        using var quests = JsonDocument.Parse(File.ReadAllText(questPath));
        if (!quests.RootElement.TryGetProperty(QuestId, out var quest) ||
            quest.GetProperty("traderId").GetString() != TraderId ||
            quest.GetProperty("QuestName").GetString() != "Hunting Trip") return false;
        var objectives = quest.GetProperty("conditions").GetProperty("AvailableForFinish");
        if (objectives.GetArrayLength() != 1) return false;
        var objective = objectives[0];
        if (objective.GetProperty("id").GetString() != ObjectiveKey ||
            objective.GetProperty("conditionType").GetString() != "CounterCreator" ||
            objective.GetProperty("value").GetInt32() != 20) return false;
        var kills = objective.GetProperty("counter").GetProperty("conditions");
        if (kills.GetArrayLength() != 1) return false;
        var condition = kills[0];
        if (condition.GetProperty("conditionType").GetString() != "Kills" ||
            condition.GetProperty("target").GetString() != "Savage" ||
            condition.GetProperty("distance").GetProperty("compareMethod").GetString() != ">=" ||
            condition.GetProperty("distance").GetProperty("value").GetInt32() != 40 ||
            condition.GetProperty("bodyPart").GetArrayLength() != 0 ||
            condition.GetProperty("weapon").GetArrayLength() != 10 ||
            condition.GetProperty("savageRole").GetArrayLength() != 13) return false;
        var optics = condition.GetProperty("weaponModsInclusive");
        if (optics.GetArrayLength() != 1 || optics[0].GetArrayLength() != 1 ||
            optics[0][0].GetString() != ScopeId) return false;

        var english = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(enPath))
            ?? throw new InvalidDataException("Shinni 0.4.6 English locale invalid");
        var nativeKorean = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(krPath))
            ?? throw new InvalidDataException("Shinni 0.4.6 Korean locale invalid");
        using var doc = JsonDocument.Parse(File.ReadAllText(profilePath));
        var profile = doc.RootElement;
        if (profile.GetProperty("mod_id").GetString() != "com.shinniuwu.questsbackport" ||
            profile.GetProperty("mod_version").GetString() != "0.4.6" ||
            profile.GetProperty("target_spt").GetString() != "4.1.6") return false;
        var wanted = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            [DescriptionKey] = "quest_description",
            [ObjectiveKey] = "quest_objective"
        };
        foreach (var row in profile.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            var key = row.GetProperty("key").GetString() ?? "";
            if (!wanted.TryGetValue(key, out var display)) continue;
            if (row.GetProperty("display_type").GetString() != display ||
                row.GetProperty("match_mode").GetString() != "exact" ||
                (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False)) return false;
            var source = row.GetProperty("source").GetString() ?? "";
            var korean = row.GetProperty("translation").GetString() ?? "";
            if (!english.TryGetValue(key, out var installedEnglish) || source != installedEnglish ||
                !nativeKorean.TryGetValue(key, out var installedKorean) || installedKorean != source ||
                string.IsNullOrWhiteSpace(korean) || !rules.TryAdd(key, new Rule(source, korean, display))) return false;
        }
        return rules.Count == 2;
    }
}
