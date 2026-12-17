using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Legs 3.0.1 registers trader text on every locale and loads English-only
// WTT CommonLib item/quest strings at TraderRegistration. The parent client
// en dictionary need not contain those dynamically added keys. After the
// originating mod has registered its templates, translate *only* the audited
// source-value pairs in kr / kr-en. Do not change quest logic or rewards.
[Injectable(TypePriority = OnLoadOrder.TraderRegistration + 1)]
public sealed class LegsTheTraderLocales(
    ISptLogger<LegsTheTraderLocales> logger,
    LocaleTable localeTable,
    TemplateTable templates,
    TradersTable tradersTable,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string ModGuid = "com.house16.legs";
    private const string ModVersion = "3.0.1";
    private const string ModName = "Legs The Trader";
    private const string ProfileName = "Legs The Trader.json";
    private const string TraderId = "6748edbcb936f1098d4303e4";
    private sealed record Rule(string Source, string Translation, string DisplayType);

    // IDs independently extracted from the original 3.0.1 source, never from
    // a generated locale row. An incomplete upstream registration is NOT an
    // invitation to synthesize items/quests or bypass another mod's values.
    private static readonly HashSet<string> ItemIds = new(StringComparer.Ordinal)
    {
        "6765d79148caecc924f38301",
        "679d31ae779c471efb063dba",
        "679de71c3b47fe7f7537f7ff",
        "67e343112c5ed0143e3c74eb",
        "694335c757b4898c5ea65ce0",
        "6943620e3db1f3f9f5893884",
        "694365bdf3fb0496b90091f5",
        "69436a98627437674fea7173",
        "69485dd1d0f1bdfb9a031113",
        "69adbb3795ba8ac7c3814893",
        "69adbff30148982604391644",
        "69adc1296e219c567098c450",
        "69aee2f2a14a92e1ce7f8176",
        "69aee31070b65513cd5325a2",
        "69aee319e0208aa69fae51d0",
        "69aee32208d51ae544512183",
        "69aee32cfb18ae06de5ba7ff",
        "69aee35754f2cdb75b365aec",
        "69aee35ebcf6a0662846e1f3",
        "69aee367532796ab9d09a515",
        "69aee706f98823d5d9e77510",
        "69aee71dc974ebdbb08bb852",
        "69aee72cdb7a6bfc0f33df13",
        "69aee736a0c4af2d48adaf61",
        "69aef128af73d73b4e0ce546",
        "69afb77d9bd526e56c0c34d7",
        "69b2ed5bb047b24ba00cede2",
        "69b2ee46777f25ea2d45101a",
        "69b2ee4c3280c9b6e2789ff0",
        "69b2eeb01faf8bca7b634497",
        "69b2eec179172349e4fbfee1",
        "69b2f21c043c2dd95a6a1e34",
        "69c36c0a382b750bcdc01658",
    };

    private static readonly HashSet<string> QuestIds = new(StringComparer.Ordinal)
    {
        "6748e2752d7d27e8ae8a2835",
        "6748e308545e854bf440430a",
        "6748e4099cc895476789af9d",
        "6748e43a78404d245ab7890d",
        "6748e4de7fd8c00be6d01f60",
        "6748e51ee59e81a06d7ce8f5",
        "6748e5a6640d73144a146840",
        "6748e5c71faa1a042ede7d7f",
        "6748e688989e6e1fc75b2358",
        "6748e6fe981371e7990fa7e9",
        "6748e71f86fcde52d4f4b975",
        "6748e76bb7d0b1d564dec453",
        "6748e81a750b046074c19db2",
        "6748e84fe433578fa9141589",
        "6748e86e821649b1b21185fc",
        "6748e89231391d3e98740c4c",
        "6748e8ca5974253b756ff1cd",
        "6748e8e54424d92460db6840",
        "6748e8f52e5d55a4e3e16a04",
        "6748e9cb3e2497f94dec4bb0",
        "6748ea73925107f0a73d4d3e",
        "6748eab7780a792f2819e296",
        "6748eaec93f81646f610f3ea",
        "6748ec06294fab1ac1855a4e",
        "6749209005d6bef210e9c408",
        "6749694a6f049d5d0320be24",
        "67496f900bc4133ae1e2a8c3",
        "674ab41f4744cd43c90350d3",
        "67d51ed5df0ad2d00ed7f5a9",
        "69afab13bad5a63af39930a8",
    };

    private static readonly HashSet<string> ObjectiveIds = new(StringComparer.Ordinal)
    {
        "6748f0e9cc47abadc14da6d7",
        "6748f3ef4ad18386fc7e4454",
        "6748f3ff7865e5842925387d",
        "6748f668d8d6d3647eae9c7e",
        "674901d43ff0312883cf5f21",
        "674901e604b7e2e9fe67411b",
        "674901f13456afba3c2e10a1",
        "674901fe0894c4450c3350c1",
        "674902b263d422ae62b5c50b",
        "674903393eca038ab46b3a6d",
        "674907936bb104ed09f214e2",
        "674908cd1a7e37831e2a0eef",
        "6749092552684959ab9a7f49",
        "674909e1c7ba178e7a06d644",
        "67490a46d1e14b5337f895eb",
        "67490b8dfbcb49576320627c",
        "67490d1ddf1f210e8cc80f80",
        "67490f0e9055f651ab1a7f26",
        "6749111ed2a07554ab825ad4",
        "67491161596286bac868158e",
        "674911a7e7fa2956cf933c0b",
        "674911d28942a60c9472e642",
        "6749129835bdc34fe736ebb9",
        "674912ffc6e92a5e3296cb27",
        "674913ebd31302d105562f00",
        "674915444cf73d8b41eb6dcf",
        "67491587dbbebe2a7e605749",
        "674915d217e70a3ab3614b32",
        "6749161d9ef49a6e5d797d22",
        "67491687750b8881d9e97d4e",
        "67492090b66561726ed70d00",
        "6749694a11a104b398fbeaab",
        "67496f90959249f1aadd0189",
        "674ab494c52916828d216beb",
        "67d51ee076dcf114ef12c369",
        "67d51ee56ea77836df072097",
        "67d5207106eb5d14cb0522b2",
        "69431a6e8ad919f4f85f31f5",
        "69afab23b168dd68a7a93e49",
        "69afab2734c55262a2e3eb0b",
    };

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            if (!installedMods.Any(mod =>
                    string.Equals(mod.ModMetadata.ModGuid, ModGuid, StringComparison.OrdinalIgnoreCase) &&
                    string.Equals(mod.ModMetadata.Version.ToString(), ModVersion, StringComparison.Ordinal)))
                return Task.CompletedTask;

            // The WTT quest/item service and the original trader helper execute
            // at TraderRegistration. Guard all three source registrations.
            if (!tradersTable.TryGetValue(TraderId, out _) ||
                ItemIds.Any(id => !templates.Items.ContainsKey(new MongoId(id))) ||
                QuestIds.Any(id => !templates.Quests.ContainsKey(id)))
            {
                logger.Warning("[Legs Korean] Legs 3.0.1 trader/items/quests are not fully registered; locale adapter skipped.");
                return Task.CompletedTask;
            }

            var folder = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
                ?? throw new InvalidOperationException("Missing server addon assembly location");
            var sptRoot = Path.GetFullPath(Path.Combine(folder, "../../../.."));
            var profile = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon",
                "translations", ProfileName);
            if (!File.Exists(profile))
            {
                logger.Warning("[Legs Korean] Source-audited 3.0.1 translation profile not found; skipping.");
                return Task.CompletedTask;
            }
            var rules = ReadRules(profile);
            var count = 0;
            foreach (var (culture, language) in localeTable.Global)
            {
                if (!IsKorean(culture)) continue;
                var selectedCulture = culture;
                var reported = 0;
                language.AddTransformer(values =>
                {
                    if (values == null) return values;
                    var applied = 0;
                    var protectedValues = 0;
                    foreach (var (key, rule) in rules)
                    {
                        if (values.TryGetValue(key, out var current) &&
                            !string.Equals(current, rule.Source, StringComparison.Ordinal) &&
                            !string.Equals(current, key, StringComparison.Ordinal))
                        {
                            // Protect an existing Korean translation, a revised
                            // upstream sentence, and another mod's locale data.
                            protectedValues++;
                            continue;
                        }
                        var rendered = Format(key, rule, selectedCulture, rules);
                        if (string.Equals(current, rendered, StringComparison.Ordinal)) continue;
                        values[key] = rendered;
                        applied++;
                    }
                    if (Interlocked.Exchange(ref reported, 1) == 0)
                        logger.Info($"[Legs Korean] {selectedCulture}: {applied}/234 keys supplied, {protectedValues} non-source values preserved (in-game rendering unverified).");
                    return values;
                });
                count++;
            }
            logger.Info($"[Legs Korean] 234 source-verified 3.0.1 rules; {count} Korean server locale transformers registered.");
        }
        catch (Exception ex)
        {
            logger.Warning("[Legs Korean] Optional server locale adapter skipped; other mods unchanged: " + ex.Message);
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string culture) =>
        culture.Equals("kr", StringComparison.OrdinalIgnoreCase) ||
        culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase);

    private static Dictionary<string, Rule> ReadRules(string path)
    {
        using var document = JsonDocument.Parse(File.ReadAllText(path));
        var profile = document.RootElement;
        if (profile.GetProperty("schema_version").GetInt32() != 1 ||
            profile.GetProperty("target_spt").GetString() != "4.1.6" ||
            profile.GetProperty("mod_id").GetString() != ModGuid ||
            profile.GetProperty("mod_version").GetString() != ModVersion ||
            profile.GetProperty("mod_name").GetString() != ModName)
            throw new InvalidDataException("Unrecognized Legs 3.0.1 translation profile");
        var rows = profile.GetProperty("channels").GetProperty("locale").EnumerateArray();
        var result = new Dictionary<string, Rule>(StringComparer.Ordinal);
        var mode = "exact";
        var items = 0;
        var quests = 0;
        var trader = 0;
        foreach (var row in rows)
        {
            if (row.TryGetProperty("match_mode", out var modeNode))
                mode = modeNode.GetString() ?? "";
            if (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False)
                throw new InvalidDataException("Disabled Legs locale row in the audited 234-row profile");
            var key = row.GetProperty("key").GetString() ?? "";
            var source = row.GetProperty("source").GetString() ?? "";
            var translation = row.GetProperty("translation").GetString() ?? "";
            var specifiedDisplay = row.TryGetProperty("display_type", out var type)
                ? type.GetString() : null;
            if (string.IsNullOrWhiteSpace(key) || string.IsNullOrWhiteSpace(source) ||
                string.IsNullOrWhiteSpace(translation) || !result.TryAdd(key, new Rule(source, translation, "")))
                throw new InvalidDataException("Empty or duplicate Legs source rule: " + key);

            string display;
            if (key.StartsWith(TraderId + " ", StringComparison.Ordinal) &&
                (key[(TraderId.Length + 1)..] is "FullName" or "FirstName" or "Nickname" or "Location" or "Description"))
            {
                trader++;
                display = "default";
                if (mode != "exact") throw new InvalidDataException("Invalid trader rule mode: " + key);
            }
            else
            {
                var space = key.LastIndexOf(' ');
                var id = space == 24 ? key[..space] : "";
                var suffix = space == 24 ? key[(space + 1)..] : "";
                if (ItemIds.Contains(id) && (suffix is "Name" or "ShortName" or "Description"))
                {
                    items++;
                    display = suffix == "Name" ? "item_name" :
                        suffix == "Description" ? "item_description" : "default";
                    if (mode != "item_decorated") throw new InvalidDataException("Invalid item rule mode: " + key);
                }
                else if (ObjectiveIds.Contains(key))
                {
                    quests++;
                    display = "quest_objective";
                    if (mode != "exact") throw new InvalidDataException("Invalid quest objective mode: " + key);
                }
                else if (QuestIds.Contains(id) && (suffix is "name" or "description" or "successMessageText"))
                {
                    quests++;
                    display = suffix == "name" ? "quest_title" :
                        suffix == "description" ? "quest_description" : "default";
                    if (mode != "exact") throw new InvalidDataException("Invalid quest rule mode: " + key);
                }
                else throw new InvalidDataException("Unexpected Legs locale key: " + key);
            }
            if (specifiedDisplay != null && !string.Equals(specifiedDisplay, display, StringComparison.Ordinal))
                throw new InvalidDataException("Invalid display type for Legs key: " + key);
            result[key] = new Rule(source, translation, display);
        }
        if (trader != 5 || items != 99 || quests != 130 || result.Count != 234)
            throw new InvalidDataException($"Incomplete Legs translation profile: trader={trader}, item={items}, quest={quests}");
        return result;
    }

    // Keep identical auto-formatting policy to the existing client
    // LocaleDisplayRules.Select (no hand-written credits or bilingual text).
    private static string Format(string key, Rule rule, string culture,
        IReadOnlyDictionary<string, Rule> rules)
    {
        var korean = rule.Translation;
        var source = rule.Source;
        switch (rule.DisplayType)
        {
            case "item_name":
                return culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase) &&
                    !string.Equals(source.Trim(), korean.Trim(), StringComparison.Ordinal)
                    ? korean.TrimEnd() + "\n(" + source.Trim() + ")" : korean;
            case "item_description":
            {
                var nameKey = key[..^" Description".Length] + " Name";
                var name = rules[nameKey].Source;
                return "[" + name.Trim() + "]\n" + korean.TrimEnd() + "\n(" + ModName + ")";
            }
            case "quest_title":
                return string.Equals(korean.Trim(), source.Trim(), StringComparison.Ordinal)
                    ? korean : korean.TrimEnd() + " (" + source.Trim() + ")";
            case "quest_objective":
                return string.Equals(korean.Trim(), source.Trim(), StringComparison.Ordinal)
                    ? korean : korean.TrimEnd() + "\n(" + source.Trim() + ")";
            case "quest_description":
                return korean.TrimEnd() + "\n(" + ModName + ")";
            default:
                return korean; // trader info and source-verified quest success message
        }
    }
}
