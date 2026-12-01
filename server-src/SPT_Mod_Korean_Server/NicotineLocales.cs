using System.Reflection;
using System.Text.Json;
using System.Text.RegularExpressions;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Nicotine 0.1.2 appends a CONFIG-DEPENDENT English description to existing
// cigarette item descriptions in every language (Preload+80100). Its generated
// suffix is not an entire locale source value, so it must not be inserted as a
// fake exact-source `locale` row. Translate only that verified suffix, after
// its transformer, without changing the original item or earlier translations.
[Injectable(TypePriority = OnLoadOrder.Preload + 80101)]
public sealed class NicotineLocales(
    ISptLogger<NicotineLocales> logger,
    LocaleTable localeTable,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string ModGuid = "com.nicotine.server";
    private const string ModVersion = "0.1.2";
    private const string Prefix = "Smokable: ";
    private const string Separation = "\n\n";
    private const string Credit = "\n(Nicotine)";
    private const string Lighter = "Needs a lighter or matches in your gear.";
    private const string Relief = "Takes the edge off: ends hand tremor and tunnel vision, and shortens concussion, stuns and the side effects of stimulants and alcohol. Positive effects you already have last longer. Chain smoking works less.";
    private const string Habit = "Habit-forming: the more you smoke, the sooner you crave the next one. Go without and the restlessness, shakes and headaches set in, and they get worse. Smoking ends them; quitting takes a while.";
    private const string Num = @"[+-]?\d+(?:\.\d{1,2})?";
    private const string TimePattern = @"[+-]?\d+(?:\.\d{1,2})? (?:s|min)";

    private static readonly string[] DefaultPacks =
    [
        "573475fb24597737fb1379e1", "573476d324597737da2adc13",
        "573476f124597737e04bf328", "5734770f24597738025ee254"
    ];

    private static readonly Dictionary<string, string> SkillNames = new(StringComparer.Ordinal)
    {
        ["Stress Resistance"] = "스트레스 저항력",
        ["Attention"] = "주의력",
        ["Perception"] = "지각력",
        ["Endurance"] = "지구력"
    };

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            // Keep this adapter inert without the EXACT upstream release.
            if (!installedMods.Any(mod =>
                string.Equals(mod.ModMetadata.ModGuid, ModGuid, StringComparison.OrdinalIgnoreCase) &&
                string.Equals(mod.ModMetadata.Version.ToString(), ModVersion, StringComparison.Ordinal)))
                return Task.CompletedTask;

            var original = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(assembly =>
                !assembly.IsDynamic && assembly.GetType("Nicotine.Server.NicotineDatabase", false) != null);
            if (original == null || string.IsNullOrEmpty(original.Location))
            {
                logger.Warning("[Nicotine Korean] Nicotine 0.1.2 server assembly unavailable; descriptions left intact.");
                return Task.CompletedTask;
            }

            if (!TryReadPacks(Path.Combine(Path.GetDirectoryName(original.Location)!, "config.json"),
                    out var ids, out var active) || !active || ids.Count == 0)
                return Task.CompletedTask;

            var registered = 0;
            foreach (var (culture, locale) in localeTable.Global)
            {
                if (!IsKorean(culture)) continue;
                var logged = 0;
                var warned = 0;
                locale.AddTransformer(values =>
                {
                    if (values == null) return values;
                    var translated = 0;
                    foreach (var id in ids)
                    {
                        var key = id + " Description";
                        if (!values.TryGetValue(key, out var existing) || existing == null) continue;
                        try
                        {
                            if (!TryTranslateDescription(existing, out var korean) ||
                                string.Equals(existing, korean, StringComparison.Ordinal))
                                continue;
                            values[key] = korean;
                            translated++;
                        }
                        catch (Exception ex)
                        {
                            if (Interlocked.Exchange(ref warned, 1) == 0)
                                logger.Warning("[Nicotine Korean] Unrecognized description kept unchanged: " + ex.GetType().Name);
                        }
                    }
                    if (Interlocked.Exchange(ref logged, 1) == 0)
                        logger.Info($"[Nicotine Korean] {culture}: {translated} source-validated appended descriptions translated (game display unverified).");
                    return values;
                });
                registered++;
            }
            logger.Info($"[Nicotine Korean] {ids.Count} configured pack ID(s); {registered} Korean locale transformer(s) registered.");
        }
        catch (Exception ex)
        {
            // This adapter is optional: an unexpected server environment must
            // not interrupt Nicotine's own gameplay or the other add-on hooks.
            logger.Warning("[Nicotine Korean] Optional description translation skipped: " + ex.Message);
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string culture) =>
        culture.Equals("kr", StringComparison.OrdinalIgnoreCase) ||
        culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase);

    private static bool TryGet(JsonElement obj, string key, out JsonElement result)
    {
        if (obj.ValueKind == JsonValueKind.Object)
            foreach (var property in obj.EnumerateObject())
                if (property.Name.Equals(key, StringComparison.OrdinalIgnoreCase))
                {
                    result = property.Value;
                    return true;
                }
        result = default;
        return false;
    }

    private static bool TryReadPacks(string path, out HashSet<string> ids, out bool active)
    {
        ids = new HashSet<string>(StringComparer.Ordinal);
        active = false;
        if (!File.Exists(path)) return false;
        using var doc = JsonDocument.Parse(File.ReadAllText(path), new JsonDocumentOptions
        {
            AllowTrailingCommas = true,
            CommentHandling = JsonCommentHandling.Skip
        });
        var root = doc.RootElement;
        if (root.ValueKind != JsonValueKind.Object) return false;
        if (TryGet(root, "enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False)
            return true;
        if (TryGet(root, "packs", out var packs) && packs.ValueKind != JsonValueKind.Object)
            return false;
        if (!TryGet(root, "packs", out packs))
        {
            foreach (var id in DefaultPacks) ids.Add(id);
            active = true;
            return true;
        }
        if (TryGet(packs, "describe", out var describe) && describe.ValueKind == JsonValueKind.False)
            return true;
        if (TryGet(packs, "ids", out var found))
        {
            if (found.ValueKind != JsonValueKind.Array) return false;
            foreach (var item in found.EnumerateArray())
            {
                if (item.ValueKind != JsonValueKind.String) return false;
                var id = item.GetString();
                if (id == null || id.Length != 24 || !id.All(Uri.IsHexDigit)) return false;
                ids.Add(id);
            }
        }
        else
        {
            foreach (var id in DefaultPacks) ids.Add(id);
        }
        active = true;
        return true;
    }

    // Bound the input and match the upstream description's exact sentence
    // order. An unfamiliar upstream release or a third-party suffix is kept.
    private static bool TryTranslateDescription(string current, out string result)
    {
        result = current;
        if (current.Length > 65536) return false;
        var index = current.LastIndexOf(Separation + Prefix, StringComparison.Ordinal);
        string originalBase;
        string englishSuffix;
        if (index >= 0)
        {
            originalBase = current[..index];
            englishSuffix = current[(index + Separation.Length)..];
        }
        else if (current.StartsWith(Prefix, StringComparison.Ordinal))
        {
            originalBase = "";
            englishSuffix = current;
        }
        else return false;

        if (englishSuffix.Length > 8192 || !TryTranslateDetails(englishSuffix, out var localized))
            return false;
        localized += Credit;

        // If the upstream transform was re-applied on previously localized
        // data, discard only our own identical previous appended paragraph.
        // Never de-duplicate a generic sentence from another mod's description.
        if (string.Equals(originalBase, localized, StringComparison.Ordinal))
            originalBase = "";
        else if (originalBase.EndsWith(Separation + localized, StringComparison.Ordinal))
            originalBase = originalBase[..^(Separation.Length + localized.Length)];
        result = string.IsNullOrEmpty(originalBase) ? localized : originalBase + Separation + localized;
        return true;
    }

    private static Match Match(string source, string expression) =>
        Regex.Match(source, "\\A" + expression + "\\z", RegexOptions.CultureInvariant, TimeSpan.FromMilliseconds(100));

    private static bool TryTranslateDetails(string english, out string korean)
    {
        korean = "";
        var lines = english.Split('\n');
        if (lines.Length < 4 || lines.Length > 16) return false;
        var output = new List<string>();
        var first = Match(lines[0], @"Smokable: (?<count>\d+) cigarettes per pack, one per use \((?<seconds>" + Num + @") s\)\. The stats listed are for one cigarette\.");
        if (!first.Success) return false;
        output.Add($"흡연 가능: 한 팩에 담배 {first.Groups["count"].Value}개비가 들어 있으며, 한 번에 한 개비를 피웁니다({first.Groups["seconds"].Value}초). 아래 효과는 담배 한 개비 기준입니다.");
        var i = 1;
        if (i < lines.Length && lines[i] == Lighter)
        {
            output.Add("장비에 라이터나 성냥이 있어야 합니다.");
            i++;
        }
        if (i >= lines.Length) return false;
        var stats = Match(lines[i++], @"Per cigarette: (?<energy>" + Num + @") energy, (?<hydration>" + Num + @") hydration(?<pain>, (?<seconds>" + Num + @") s of pain relief)?\.");
        if (!stats.Success) return false;
        var statLine = $"담배 한 개비당: 에너지 {stats.Groups["energy"].Value}, 수분 {stats.Groups["hydration"].Value}";
        if (stats.Groups["pain"].Success)
            statLine += $", {stats.Groups["seconds"].Value}초 동안 통증 완화";
        output.Add(statLine + ".");
        if (i >= lines.Length || lines[i++] != Relief) return false;
        output.Add("금단과 불편감을 완화합니다. 손 떨림과 터널 시야를 해소하고 뇌진탕, 기절 및 자극제·알코올의 부작용 지속시간을 줄입니다. 이미 적용된 긍정적 효과는 더 오래 지속됩니다. 연달아 피우면 효과가 감소합니다.");

        var hasBuff = false;
        if (i < lines.Length && lines[i].StartsWith("Nicotine rush for ", StringComparison.Ordinal))
        {
            if (!TryTranslateBuffLine(lines[i++], @"Nicotine rush for (?<time>" + TimePattern + @"): (?<buffs>.+)\.",
                    "니코틴 효과", out var translated)) return false;
            output.Add(translated);
            hasBuff = true;
        }
        if (i < lines.Length && lines[i].StartsWith("Then a ", StringComparison.Ordinal))
        {
            if (!TryTranslateBuffLine(lines[i++], @"Then a (?<time>" + TimePattern + @") comedown: (?<buffs>.+)\.",
                    "이후 부작용", out var translated)) return false;
            output.Add(translated);
            hasBuff = true;
        }
        if (hasBuff)
        {
            if (i >= lines.Length) return false;
            var repeat = Match(lines[i++], @"One rush at a time: smoking again within (?<time>" + TimePattern + @") only takes the edge off\.");
            if (!repeat.Success) return false;
            output.Add($"니코틴 효과는 중복되지 않습니다. {TranslateTime(repeat.Groups["time"].Value)} 이내에 다시 피우면 불편감 완화 효과만 적용됩니다.");
        }
        // The original emits One rush even when no supported effects can be
        // described; do not fabricate buff contents from an empty source.
        else if (i < lines.Length && lines[i].StartsWith("One rush at a time:", StringComparison.Ordinal))
            return false;

        if (i != lines.Length - 1 || lines[i] != Habit) return false;
        output.Add("습관성과 의존성이 있습니다. 많이 피울수록 다음 담배를 더 빨리 찾게 됩니다. 피우지 않으면 불안감, 손 떨림, 두통이 나타나고 점점 심해집니다. 흡연하면 금단 증상이 멎지만, 끊고 회복하는 데에는 시간이 걸립니다.");
        korean = string.Join("\n", output);
        return true;
    }

    private static string TranslateTime(string source) =>
        source.EndsWith(" min", StringComparison.Ordinal)
            ? source[..^4] + "분"
            : source.EndsWith(" s", StringComparison.Ordinal)
                ? source[..^2] + "초" : source;

    private static bool TryTranslateBuffLine(string source, string pattern, string label, out string translation)
    {
        translation = "";
        var match = Match(source, pattern);
        if (!match.Success) return false;
        var buffs = match.Groups["buffs"].Value.Split(", ", StringSplitOptions.None);
        if (buffs.Length is < 1 or > 32) return false;
        var translated = new List<string>();
        foreach (var buff in buffs)
        {
            if (!TryTranslateBuff(buff, out var text)) return false;
            translated.Add(text);
        }
        translation = $"{label}({TranslateTime(match.Groups["time"].Value)}): {string.Join(", ", translated)}.";
        return true;
    }

    private static bool TryTranslateBuff(string source, out string korean)
    {
        korean = "";
        var heal = Match(source, @"heals (?<value>" + Num + @") HP over (?<time>" + TimePattern + @")");
        if (heal.Success)
        {
            korean = $"{TranslateTime(heal.Groups["time"].Value)} 동안 HP {heal.Groups["value"].Value} 회복";
            return true;
        }
        var hp = Match(source, @"(?<value>" + Num + @") HP over (?<time>" + TimePattern + @")");
        if (hp.Success)
        {
            korean = $"{TranslateTime(hp.Groups["time"].Value)} 동안 HP {hp.Groups["value"].Value}";
            return true;
        }
        var basic = Match(source, @"(?<value>" + Num + @") (?<type>energy|hydration|max stamina|stamina recovery)");
        if (basic.Success)
        {
            var stat = basic.Groups["type"].Value switch
            {
                "energy" => "에너지", "hydration" => "수분",
                "max stamina" => "최대 스태미나", "stamina recovery" => "스태미나 회복",
                _ => ""
            };
            korean = stat + " " + basic.Groups["value"].Value;
            return true;
        }
        var skill = Match(source, @"(?<value>" + Num + @") (?<skill>[A-Za-z][A-Za-z ]*)");
        if (skill.Success && SkillNames.TryGetValue(skill.Groups["skill"].Value, out var localizedSkill))
        {
            korean = localizedSkill + " " + skill.Groups["value"].Value;
            return true;
        }
        return false; // Unrecognized custom buff: protect the entire source suffix.
    }
}
