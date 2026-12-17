using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Optional, display-only language adapter for Tarkova-Cola 4.0.2. The original
// Server/Locales.cs attaches its transformers at PostLoad+50. Register ours
// afterwards, without modifying any source mod, item template, quest or save.
// R014 covers generated item/achievement rows; R015 covers quests and mail.
[Injectable(TypePriority = OnLoadOrder.PostLoad + 51)]
public sealed class TarkovaColaServerLocales(
    ISptLogger<TarkovaColaServerLocales> logger,
    LocaleTable localeTable,
    IReadOnlyList<SptMod> installedMods) : IOnLoad
{
    private const string ModGuid = "com.tarkovacola.server";
    private const string ModVersion = "4.0.2";
    private const int ExpectedCount = 482;
    private sealed record Rule(string Source, string Korean);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            if (!installedMods.Any(mod =>
                    string.Equals(mod.ModMetadata.ModGuid, ModGuid, StringComparison.OrdinalIgnoreCase) &&
                    string.Equals(mod.ModMetadata.Version.ToString(), ModVersion, StringComparison.Ordinal)))
                return Task.CompletedTask;

            var assemblyDir = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
            if (string.IsNullOrEmpty(assemblyDir)) return Task.CompletedTask;
            var sptRoot = Path.GetFullPath(Path.Combine(assemblyDir, "../../../.."));
            var file = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon",
                "native-locales", "tarkovacola", "server", "kr.json");
            if (!File.Exists(file)) return Task.CompletedTask;
            var rules = ReadRules(file);
            if (rules.Count != ExpectedCount)
                throw new InvalidDataException($"Expected {ExpectedCount} source-verified strings, found {rules.Count}.");

            var registered = 0;
            foreach (var (culture, locale) in localeTable.Global)
            {
                if (!IsKorean(culture)) continue;
                var logged = 0;
                locale.AddTransformer(table =>
                {
                    if (table == null) return table;
                    var changed = 0;
                    var preserved = 0;
                    foreach (var (key, rule) in rules)
                    {
                        // Optional items/weapons are not always registered. Do
                        // not create keys that did not exist in the original mod.
                        if (!table.TryGetValue(key, out var current))
                        {
                            preserved++;
                            continue;
                        }
                        // Preserve an existing Korean native/community translation,
                        // changed upstream strings, and other translators' edits.
                        if (!string.Equals(current, rule.Source, StringComparison.Ordinal))
                        {
                            preserved++;
                            continue;
                        }
                        if (!string.Equals(current, rule.Korean, StringComparison.Ordinal))
                        {
                            table[key] = rule.Korean;
                            changed++;
                        }
                    }
                    if (Interlocked.Exchange(ref logged, 1) == 0)
                        logger.Info($"[Tarkova-Cola Korean] {culture}: {changed} server locale displays translated; " +
                            $"{preserved} missing/already-localized/source-mismatched rows preserved (static source match; in-game unverified).");
                    return table;
                });
                registered++;
            }
            logger.Info($"[Tarkova-Cola Korean] {rules.Count} original guarded locale rows, " +
                $"{registered} Korean transformer(s) registered for {ModVersion}.");
        }
        catch (Exception ex)
        {
            // Never disable the source mod or unrelated locale translators.
            logger.Warning("[Tarkova-Cola Korean] Optional server adapter skipped: " + ex.Message);
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string culture) =>
        culture.Equals("kr", StringComparison.OrdinalIgnoreCase) ||
        culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase);

    private static Dictionary<string, Rule> ReadRules(string path)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var root = doc.RootElement;
        var source = root.GetProperty("sources");
        var translation = root.GetProperty("texts");
        if (source.ValueKind != JsonValueKind.Object || translation.ValueKind != JsonValueKind.Object ||
            source.EnumerateObject().Count() != ExpectedCount ||
            translation.EnumerateObject().Count() != ExpectedCount)
            throw new InvalidDataException("Incomplete server locale source/translation dictionaries.");

        var result = new Dictionary<string, Rule>(StringComparer.Ordinal);
        foreach (var property in source.EnumerateObject())
        {
            var key = property.Name;
            var pos = key.IndexOf(' ');
            if (pos != 24 || !key.StartsWith("6a1c", StringComparison.Ordinal) ||
                !key[..pos].All(Uri.IsHexDigit) ||
                key[(pos + 1)..] is not ("Name" or "ShortName" or "Description" or "name" or "description") ||
                property.Value.ValueKind != JsonValueKind.String ||
                !translation.TryGetProperty(key, out var translated) ||
                translated.ValueKind != JsonValueKind.String)
                throw new InvalidDataException("Unexpected locale row: " + key);
            var sourceText = property.Value.GetString();
            var koreanText = translated.GetString();
            if (string.IsNullOrWhiteSpace(sourceText) || string.IsNullOrWhiteSpace(koreanText) ||
                !result.TryAdd(key, new Rule(sourceText, koreanText)))
                throw new InvalidDataException("Missing/duplicate locale row: " + key);
        }
        return result;
    }
}
