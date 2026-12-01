using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace Beretta93R;

public static class QuestIntegration
{
    internal static readonly MongoId GunsmithPartOneId = new("59c50c8886f7745fed3193bf");
    internal static readonly MongoId AuroraSuppressorId = new("668c70739e6e327a4e279e7b");
    internal static readonly MongoId GunsmithPartOneAssemblyConditionId = new("59674d5586f77596b62554e7");
    private const string AuroraPrefab = "assets/weapons/93raffica/mod_silencer_gemtech_aurora_2_9mm.bundle";
    private static readonly MongoId SuppressorParentId = new("550aa4cd4bdc2dd8348b456c");

    public static void Register(TemplateTable templateTable)
    {
        var templates = templateTable.Items;
        if (!templates.TryGetValue(AuroraSuppressorId, out var suppressor)
            || suppressor.Parent != SuppressorParentId
            || suppressor.Properties?.Prefab?.Path != AuroraPrefab)
        {
            throw new InvalidDataException(
                $"Required Gemtech Aurora-II custom template {AuroraSuppressorId} is missing or conflicting.");
        }

        var quests = templateTable.Quests;
        if (!quests.TryGetValue(GunsmithPartOneId, out var quest))
        {
            throw new InvalidDataException($"Required Gunsmith quest {GunsmithPartOneId} is unavailable.");
        }

        var finishConditions = quest.Conditions?.AvailableForFinish
            ?? throw new InvalidDataException(
                $"Gunsmith quest {GunsmithPartOneId} has no AvailableForFinish conditions.");
        var counterConditions = finishConditions
            .Where(condition => condition.Counter is not null)
            .SelectMany(condition => condition.Counter!.Conditions ?? [])
            .ToList();
        var matches = counterConditions
            .Where(condition => condition.Id == GunsmithPartOneAssemblyConditionId)
            .ToList();
        if (matches.Count != 1)
        {
            var observed = string.Join(", ", counterConditions
                .Select(condition =>
                    $"{condition.Id?.ToString() ?? "<no-id>"}:{condition.ConditionType ?? "<no-type>"}:mods={condition.WeaponModsInclusive is not null}"));
            throw new InvalidDataException(
                $"Gunsmith quest {GunsmithPartOneId} has {matches.Count} nested conditions with required ID {GunsmithPartOneAssemblyConditionId}; observed [{observed}].");
        }

        var target = matches[0];
        var existing = target.WeaponModsInclusive
            ?? throw new InvalidDataException(
                $"Gunsmith quest {GunsmithPartOneId} condition {GunsmithPartOneAssemblyConditionId} "
                + $"({target.ConditionType ?? "<no-type>"}) has no weaponModsInclusive collection.");
        var occurrences = existing.Sum(group => group.Count(id => id == AuroraSuppressorId.ToString()));
        if (occurrences == 1)
        {
            return;
        }
        if (occurrences > 1)
        {
            throw new InvalidDataException(
                $"Gunsmith quest {GunsmithPartOneId} already contains duplicate Aurora-II entries.");
        }

        // WeaponModsInclusive is declared as IEnumerable<List<string>> and may be
        // backed by a fixed-size collection. Copy-on-write preserves every group.
        target.WeaponModsInclusive =
        [
            .. existing.Select(group => new List<string>(group)),
            [AuroraSuppressorId.ToString()]
        ];
    }
}
