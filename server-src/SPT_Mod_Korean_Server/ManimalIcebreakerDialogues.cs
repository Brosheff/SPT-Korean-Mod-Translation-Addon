using System.Collections;
using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Manimal Icebreaker 1.2.5 registers WTT dialogue objects at Preload + 11.
// The global locale overlay does not write the dialogue Localization dictionary.
// Inject after the original quest/dialogue and fare-kit registration, without
// changing dialogue actions, branches, text in other languages, or the mod DLL.
[Injectable(TypePriority = OnLoadOrder.Preload + 90003)]
public sealed class ManimalIcebreakerDialogues(
    ISptLogger<ManimalIcebreakerDialogues> logger,
    TemplateTable templateTable) : IOnLoad
{
    private const string ProfileFile = "MANIMAL'S ICEBREAKER BACKPORT.json";
    private const string ProfileModId = "Icebreaker";
    private const string ProfileVersion = "1.2.5";

    // Each subtitle ID is obtained from the original 1.2.5 dialogue's Lines
    // (AnimationData.subtitles.id), not guessed from its text or trader ID.
    // R004 covers two complete trees; R005 extends this contract to all five trees.
    private static readonly Dictionary<string, string[]> TreeSubtitles = new(StringComparer.Ordinal)
    {
        ["fa9b9765e76fe0c7269d123c"] = new[]
        {
            "00f4d6c0be366bfe684ba29c",
            "60fe158c6da93b653b15a977",
            "4c38c7f9c1959adc297266fe",
            "90318986e439526e74fd0e79",
            "e3f85d6111df366a44496f62",
            "aa8e7bcf69f70c30c6de7b15",
            "f87646615d4a351a4aef16e9",
            "046f12e733f76be697e7c89a",
            "3412d56a3e5846906f819270",
            "901ce9b5e467a0480936add3",
            "400abf3af5a8809b46e0babd",
            "1b27f7a686bcd3bf2f3fa007",
            "4af2f451a3f0783914b8b5e5",
            "c2e020d8b3f3f392e12da082",
            "bb22517a912ae59f4ead36f5",
            "d38bb3c6540eb72a18e1d045",
            "e5f984c6725c393bf4868270",
            "d0ed247b38b92491ffb3195b",
            "4c2cfe72d8690dc98019e480",
            "d8ab5e718729cf02222241ff",
            "62701f99681e0f87f8da2c43",
            "dd40a658b3eab7f5d655664d",
            "8a9105ccb8cab1f5f6181d66",
            "18f1bbf30296f08b96bc5a8f",
            "2a2f0e419718941062603e36",
            "3a430cf76e3022b87f86b4c5",
            "cb2de2be793c74f89599d5c6",
            "ae1e11f2a20a9d3a08f9b20c",
            "913a4481850f52917aa3697b",
        },
        ["d4ddb69e240fc2d64ec38fc0"] = new[]
        {
            "a41f9b86201dd52f244d72e4",
            "ca74addc73896b98dd3bc547",
            "455a62e8fac83e882e9a120e",
            "2a140af5cd2f70ea78a58fce",
            "f28b6edea7c204770b5656c2",
            "f8b7a5ee175790a5a65e9aba",
            "19bfdadfdf8e4777db7a4fcc",
            "9e52ccadbdccc7953658b1b2",
            "262eb1a40835df2487c9537d",
            "766e2561d8263f85e2143554",
            "79a3e9bc403151fb8c726146",
            "f5e3f60b6b57a9ea7ac15a00",
            "c0131602379e485fd9381c7a",
            "dbe0813dd108b09abe59cf8e",
            "bfe294c1a68d37e8f7f9a6f4",
            "887498f86c2a8375dbc07406",
            "72d4c21fa6a1f6c0687e40d3",
            "00b996ec3406e285a100ffde",
            "6931762844407b69803fd1d2",
            "0684e3edf924ea3656654dce",
            "d8858d7a6d88bcfaa8726583",
            "f4bddcebb848d668bb984980",
            "1949efb2f9d7e3c3f9929c24",
            "8373ef8beead45b863ed9b3e",
            "addf64347ee5c9e5306592bd",
            "6bc455c297f2a5b4981790e1",
            "e3f240925e2cb6716066ea66",
            "0682e136a59e0ec6dad0527f",
            "6cd54f4932b23510e1b51d96",
            "199b4227df7dd6aa46d59373",
        },
        ["8427ba9995a69100d384c6cc"] = new[]
        {
            "1551e64cf5031a1fe926d9bf",
            "183d6d862adea67db133924f",
            "94b57bbc925722b7c2886b59",
            "de7063df520ec89d94fc173e",
            "129f38bc307f7db2d4cdf07a",
            "7d2d192c97b962fbbfdd2a93",
            "9fdb17e7301b983e1f1707fc",
            "8a11d734fda11bc2243a1af6",
            "59d6f137f563b21824e1f04c",
            "93ad360d476960f713d872fc",
            "802e411b820b7bb17e42fa5e",
            "5bb554672d6fde718c72a3c0",
            "4da7d0b0b869436de69546d7",
            "04b1edf1504d462203b2642b",
            "2bf0a22fd1aafe664ba5386d",
            "04bd9f816b7285b53fa78f51",
            "4f92b33a8cab329eab1f91e1",
        },
        ["be30d49e50a4e57e33389dd5"] = new[]
        {
            "56aafc8e6a57788cbf0378e0",
            "900cecbdbadf0c939cc86c12",
            "2ee7c8c77259377ba8049036",
            "2481312032632af6dec646ee",
            "fbf9c92d01cfd65c42030736",
            "7274025d32056349f368025f",
            "fe725b51ff57a0abbd8f94c6",
            "70414f8cb7e4f79d79c9afdb",
            "4af2cfd1bd200ed73263ae8c",
            "9ecf62f1ebdf7518a0f73b42",
            "a8812a75b0a971ca261d9346",
            "901cf19b317d8718f7e9dff8",
            "551eeee80eee1fddddbdc110",
            "e01f7a0d458db903ef405247",
            "88d8c08fcb8bda3c365f5a04",
            "8a754375ffafb5bb75d5d991",
        },
        ["b41c8c4e87753b77b08a26c6"] = new[]
        {
            "8e4e10a6c18d4c390c0a29dd",
            "6e825f2498c5ad44a9ca6a94",
            "94746837a85f80fdba38268e",
            "a891ed97a9e16462852c3db4",
            "b9a1786e47ebac11eb5690c0",
            "b650a9af55982ba8388503dd",
            "59a4b5677a658fbaa88a1140",
            "19558361325fc436c5464b21",
            "c8fd653a3169a8d1a9dac372",
            "f6dfb5a58b27f64e50d9b21c",
            "3cde7199a9fd62014c93088a",
            "d400bfcb7b5e26ab3df346b3",
            "b4bcfd7231ad05a39c75e781",
            "78c40e44ae074dac12e7695a",
            "30f0c73136883a00f5783400",
            "57eb3c167642e8459fe40ece",
            "346d9b7486b08f6c3dce0cc8",
            "5a18a909bb0c4029d7afc66e",
            "ad772bba7a93ff3766e6ddc4",
            "d22e0435ff1975a7958c404b",
            "cffef4041c32303b4f23fdff",
        },
    };

    private sealed record Rule(string Source, string Translation);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            var assemblyRoot = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
            if (string.IsNullOrWhiteSpace(assemblyRoot))
                throw new InvalidOperationException("Server assembly location unavailable");
            var sptRoot = Path.GetFullPath(Path.Combine(assemblyRoot, "../../../.."));
            var path = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon", "translations", ProfileFile);
            if (!File.Exists(path)) return Task.CompletedTask;

            var rules = ReadRules(path);
            if (rules.Count != TreeSubtitles.Sum(pair => pair.Value.Length))
                throw new InvalidDataException("Icebreaker R005 dialogue profile incomplete");
            var matched = 0;
            var changed = 0;
            foreach (var dialogue in templateTable.Dialogue.Elements)
            {
                var dialogueId = dialogue.Id.ToString();
                if (!TreeSubtitles.TryGetValue(dialogueId, out var ids)) continue;
                matched++;
                var property = dialogue.GetType().GetProperty("Localization", BindingFlags.Public | BindingFlags.Instance);
                if (property?.GetValue(dialogue) is not IDictionary languages ||
                    languages["en"] is not IDictionary english || languages.IsReadOnly || languages.IsFixedSize)
                {
                    logger.Warning("[Icebreaker Korean] Unsupported dialogue localization model: " + dialogueId);
                    continue;
                }

                // All source checks must succeed before changing any language.
                // If another Icebreaker version reused the same tree ID with
                // different text, preserve the entire dialogue as it was.
                var originalMatches = true;
                foreach (var key in ids)
                {
                    if (!rules.TryGetValue(key, out var rule) ||
                        english[key] is not string current ||
                        !string.Equals(current, rule.Source, StringComparison.Ordinal))
                    {
                        originalMatches = false;
                        break;
                    }
                }
                if (!originalMatches)
                {
                    logger.Warning("[Icebreaker Korean] Source mismatch; dialogue left unchanged: " + dialogueId);
                    continue;
                }

                // Stage both cultures first. If the expected dictionary schema
                // cannot be cloned, do not leave behind a partially translated tree.
                if (!TryPrepare(languages, english, ids, rules, "kr", out var korean, out var krCount) ||
                    !TryPrepare(languages, english, ids, rules, "kr-en", out var koreanEnglish, out var krEnCount))
                {
                    logger.Warning("[Icebreaker Korean] Cannot prepare locale dictionaries: " + dialogueId);
                    continue;
                }

                // WTT uses a mutable Localization dictionary. Do not mutate the
                // existing per-language dictionaries before this point.
                var hadKr = languages.Contains("kr");
                var hadKrEn = languages.Contains("kr-en");
                var oldKr = hadKr ? languages["kr"] : null;
                var oldKrEn = hadKrEn ? languages["kr-en"] : null;
                try
                {
                    languages["kr"] = korean!;
                    languages["kr-en"] = koreanEnglish!;
                }
                catch (Exception e)
                {
                    // Best-effort rollback if an unexpected mutable dictionary
                    // accepts the first culture but refuses the second.
                    try
                    {
                        if (hadKr) languages["kr"] = oldKr;
                        else languages.Remove("kr");
                        if (hadKrEn) languages["kr-en"] = oldKrEn;
                        else languages.Remove("kr-en");
                    }
                    catch (Exception rollbackError)
                    {
                        logger.Warning("[Icebreaker Korean] Culture rollback failed for " + dialogueId + ": " + rollbackError.Message);
                    }
                    logger.Warning("[Icebreaker Korean] Culture assignment refused for " + dialogueId + ": " + e.Message);
                    continue;
                }
                changed++;
                logger.Info($"[Icebreaker Korean] Dialogue {dialogueId}: {ids.Length} source-verified subtitles, kr={krCount}, kr-en={krEnCount} added/replaced English fallback (other Korean preserved).");
            }
            if (matched != TreeSubtitles.Count || changed != TreeSubtitles.Count)
                logger.Warning($"[Icebreaker Korean] R005 dialogue coverage incomplete: found {matched}/{TreeSubtitles.Count}, extended {changed}/{TreeSubtitles.Count}; check 1.2.5/WTT registration.");
        }
        catch (Exception e)
        {
            // This optional translation feature must never stop server startup.
            logger.Warning("[Icebreaker Korean] Optional dialogue localization skipped: " + e.Message);
        }
        return Task.CompletedTask;
    }

    private static Dictionary<string, Rule> ReadRules(string profilePath)
    {
        using var document = JsonDocument.Parse(File.ReadAllText(profilePath));
        var root = document.RootElement;
        if (root.GetProperty("schema_version").GetInt32() != 1 ||
            root.GetProperty("target_spt").GetString() != "4.1.6" ||
            root.GetProperty("mod_id").GetString() != ProfileModId ||
            root.GetProperty("mod_version").GetString() != ProfileVersion)
            throw new InvalidDataException("Unexpected Icebreaker translation profile");

        var allowed = new HashSet<string>(TreeSubtitles.Values.SelectMany(ids => ids), StringComparer.Ordinal);
        var rules = new Dictionary<string, Rule>(StringComparer.Ordinal);
        foreach (var row in root.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            if (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False)
                continue;
            var key = row.GetProperty("key").GetString();
            if (key == null || !allowed.Contains(key)) continue;
            var source = row.GetProperty("source").GetString();
            var translation = row.GetProperty("translation").GetString();
            if (string.IsNullOrEmpty(source) || string.IsNullOrWhiteSpace(translation) ||
                !rules.TryAdd(key, new Rule(source, translation)))
                throw new InvalidDataException("Invalid/duplicate Icebreaker subtitle: " + key);
        }
        return rules;
    }

    private static bool TryPrepare(IDictionary languages, IDictionary english,
        IReadOnlyList<string> ids, IReadOnlyDictionary<string, Rule> rules,
        string culture, out IDictionary? prepared, out int updated)
    {
        prepared = null;
        updated = 0;
        var previous = languages[culture] as IDictionary;
        var baseline = previous ?? english;
        try
        {
            prepared = Activator.CreateInstance(baseline.GetType()) as IDictionary;
            if (prepared == null || prepared.IsReadOnly || prepared.IsFixedSize)
                return false;
            foreach (DictionaryEntry entry in baseline)
                prepared[entry.Key] = entry.Value;
            foreach (var key in ids)
            {
                var rule = rules[key];
                if (prepared.Contains(key) &&
                    !string.Equals(prepared[key] as string, rule.Source, StringComparison.Ordinal))
                    continue; // existing Korean or non-string data belongs to another translator
                prepared[key] = rule.Translation;
                updated++;
            }
            return true;
        }
        catch
        {
            prepared = null;
            updated = 0;
            return false;
        }
    }
}
