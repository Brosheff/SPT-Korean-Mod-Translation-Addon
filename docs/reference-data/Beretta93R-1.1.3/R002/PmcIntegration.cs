using System.Text.Json.Serialization;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Enums;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace Beretta93R;

public sealed record PmcIntegrationDefinition
{
    [JsonPropertyName("roles")]
    public required HashSet<string> Roles { get; init; }

    [JsonPropertyName("weaponId")]
    public required MongoId WeaponId { get; init; }

    [JsonPropertyName("weaponSlot")]
    public required string WeaponSlot { get; init; }

    [JsonPropertyName("weaponWeight")]
    public required double WeaponWeight { get; init; }
}

public static class PmcIntegration
{
    private static readonly MongoId AmmoBaseClassId = "5485a8684bdc2da71d8b4567";
    private static readonly HashSet<string> ExpectedRoles = ["usec", "bear"];
    private static readonly HashSet<MongoId> ExpectedMagazines =
    [
        "5cadc2e0ae9215051e1c21e7",
        "676176b762e0497044079f49"
    ];

    public static void Register(
        BotTable botTable,
        Dictionary<MongoId, TemplateItem> templates,
        PmcIntegrationDefinition definition,
        Action<string>? warn = null)
    {
        if (!definition.Roles.SetEquals(ExpectedRoles))
        {
            throw new InvalidDataException("93R PMC integration must target exactly USEC and BEAR.");
        }
        if (definition.WeaponId != Beretta93RMod.WeaponId)
        {
            throw new InvalidDataException($"Unexpected PMC weapon ID {definition.WeaponId}.");
        }
        if (definition.WeaponWeight != 5)
        {
            throw new InvalidDataException($"Unexpected PMC weapon weight {definition.WeaponWeight}; expected 5.");
        }
        if (!Enum.TryParse<EquipmentSlots>(definition.WeaponSlot, out var equipmentSlot)
            || equipmentSlot != EquipmentSlots.Holster)
        {
            throw new InvalidDataException($"PMC equipment slot {definition.WeaponSlot} is not Holster.");
        }

        if (!templates.TryGetValue(definition.WeaponId, out var weapon))
        {
            throw new InvalidDataException($"PMC weapon {definition.WeaponId} is unavailable.");
        }
        var directMods = CopyDirectSlotFilters(weapon, templates);
        ValidateRuntimeAmmunitionAndMagazines(weapon, templates, warn);

        var botTypes = botTable.Types;
        foreach (var role in definition.Roles)
        {
            if (!botTypes.TryGetValue(role, out var bot) || bot is null)
            {
                throw new InvalidDataException($"Required PMC role {role} is unavailable.");
            }
            if (!bot.BotInventory.Equipment.TryGetValue(equipmentSlot, out var holsterPool))
            {
                throw new InvalidDataException($"PMC role {role} has no Holster equipment pool.");
            }

            AddWeaponWeight(role, holsterPool, definition, warn);
            MergeDirectModPool(role, bot, definition.WeaponId, directMods, templates, warn);
        }
    }

    private static Dictionary<string, HashSet<MongoId>?> CopyDirectSlotFilters(
        TemplateItem weapon,
        Dictionary<MongoId, TemplateItem> templates)
    {
        var result = new Dictionary<string, HashSet<MongoId>?>();
        foreach (var slot in weapon.Properties?.Slots ?? [])
        {
            var slotName = slot.Name
                ?? throw new InvalidDataException("93R contains an unnamed direct slot.");
            var filter = slot.Properties?.Filters?.FirstOrDefault()?.Filter
                ?? throw new InvalidDataException($"93R slot {slotName} has no primary filter.");
            foreach (var templateId in filter)
            {
                if (!templates.ContainsKey(templateId))
                {
                    throw new InvalidDataException(
                        $"93R direct slot {slotName} references unavailable template {templateId}.");
                }
            }
            if (!result.TryAdd(slotName, [.. filter]))
            {
                throw new InvalidDataException($"93R contains duplicate direct slot {slotName}.");
            }
        }

        var required = weapon.Properties?.Slots?
            .Where(slot => slot.Required is true)
            .Select(slot => slot.Name ?? throw new InvalidDataException("93R has an unnamed required slot."))
            .ToHashSet() ?? [];
        required.Add("mod_magazine");
        if (!required.IsSubsetOf(result.Keys) || required.Any(name => result[name]?.Count is not > 0))
        {
            throw new InvalidDataException("93R cannot satisfy every required PMC generation slot.");
        }
        return result;
    }

    internal static void ValidateRuntimeAmmunitionAndMagazines(
        TemplateItem weapon,
        Dictionary<MongoId, TemplateItem> templates,
        Action<string>? warn = null)
    {
        warn ??= _ => { };
        var defaultAmmo = weapon.Properties?.DefAmmo;
        var chamber = weapon.Properties?.Chambers?.FirstOrDefault()?.Properties?.Filters?.FirstOrDefault()?.Filter;
        if (chamber is null || chamber.Count == 0)
        {
            throw new InvalidDataException("93R chamber has no usable ammunition filter.");
        }

        var magazineFilter = weapon.Properties?.Slots?
            .FirstOrDefault(slot => slot.Name == "mod_magazine")?
            .Properties?.Filters?.FirstOrDefault()?.Filter;
        if (magazineFilter is null || magazineFilter.Count == 0)
        {
            throw new InvalidDataException("93R magazine slot has no usable magazine filter.");
        }

        var usableMagazines = new HashSet<MongoId>();
        var usableAmmo = new HashSet<MongoId>();
        foreach (var magazineId in magazineFilter)
        {
            if (!templates.TryGetValue(magazineId, out var magazine))
            {
                if (!ExpectedMagazines.Contains(magazineId))
                    warn($"Ignoring optional runtime magazine {magazineId}: template is unavailable.");
                continue;
            }
            var cartridges = GetMagazineCartridgeFilter(magazine);
            if (cartridges is null || cartridges.Count == 0)
            {
                if (!ExpectedMagazines.Contains(magazineId))
                    warn($"Ignoring optional runtime magazine {magazineId}: no usable ammunition filter.");
                continue;
            }
            var compatibleAmmo = templates
                .Where(entry =>
                    entry.Value.Type == "Item"
                    && IsDescendantOrSelf(entry.Key, AmmoBaseClassId, templates)
                    && FilterAcceptsTemplate(chamber, entry.Key, templates)
                    && FilterAcceptsTemplate(cartridges, entry.Key, templates))
                .Select(entry => entry.Key)
                .ToArray();
            if (compatibleAmmo.Length == 0)
            {
                if (!ExpectedMagazines.Contains(magazineId))
                    warn($"Ignoring optional runtime magazine {magazineId}: no ammunition compatible with the 93R chamber.");
                continue;
            }
            usableMagazines.Add(magazineId);
            usableAmmo.UnionWith(compatibleAmmo);
        }

        if (usableMagazines.Count == 0)
        {
            throw new InvalidDataException(
                "93R has no complete usable magazine/ammunition/chamber path in the current runtime database.");
        }

        foreach (var magazineId in ExpectedMagazines.Where(id => !usableMagazines.Contains(id)))
        {
            warn($"Authoritative 93R magazine {magazineId} is not usable in the current runtime database; continuing because another compatible magazine/ammo path exists.");
        }

        if (defaultAmmo is not { } inherited
            || !templates.ContainsKey(inherited)
            || !FilterAcceptsTemplate(chamber, inherited, templates)
            || !usableAmmo.Contains(inherited))
        {
            warn($"Default 93R cartridge {defaultAmmo?.ToString() ?? "<missing>"} is not usable; continuing because compatible runtime ammunition remains available.");
        }
    }

    private static HashSet<MongoId>? GetMagazineCartridgeFilter(TemplateItem magazine) =>
        magazine.Properties?.Cartridges?.FirstOrDefault()?.Properties?.Filters?.FirstOrDefault()?.Filter;

    private static bool FilterAcceptsTemplate(
        HashSet<MongoId> filter,
        MongoId templateId,
        Dictionary<MongoId, TemplateItem> templates) =>
        filter.Any(filterId => IsDescendantOrSelf(templateId, filterId, templates));

    private static bool IsDescendantOrSelf(
        MongoId templateId,
        MongoId ancestorId,
        Dictionary<MongoId, TemplateItem> templates)
    {
        var current = templateId;
        var visited = new HashSet<MongoId>();
        while (visited.Add(current))
        {
            if (current == ancestorId)
            {
                return true;
            }
            if (!templates.TryGetValue(current, out var template))
            {
                return false;
            }
            current = template.Parent;
        }
        return false;
    }

    private static void AddWeaponWeight(
        string role,
        Dictionary<MongoId, double> holsterPool,
        PmcIntegrationDefinition definition,
        Action<string>? warn)
    {
        if (holsterPool.TryGetValue(definition.WeaponId, out var existing))
        {
            if (existing != definition.WeaponWeight)
            {
                warn?.Invoke(
                    $"PMC role {role} already has 93R Holster weight {existing}; leaving the runtime value unchanged.");
            }
            return;
        }
        holsterPool.Add(definition.WeaponId, definition.WeaponWeight);
    }

    private static void MergeDirectModPool(
        string role,
        BotType bot,
        MongoId weaponId,
        Dictionary<string, HashSet<MongoId>?> expected,
        Dictionary<MongoId, TemplateItem> templates,
        Action<string>? warn)
    {
        if (!bot.BotInventory.Mods.TryGetValue(weaponId, out var current) || current is null)
        {
            current = [];
            bot.BotInventory.Mods[weaponId] = current;
        }
        foreach (var (slotName, additions) in expected)
        {
            if (!current.TryGetValue(slotName, out var pool) || pool is null)
            {
                pool = [];
                current[slotName] = pool;
            }
            foreach (var existing in pool)
            {
                if (!templates.ContainsKey(existing))
                {
                    warn?.Invoke(
                        $"PMC role {role} 93R mod pool {slotName} references unavailable template {existing}; leaving the runtime entry unchanged.");
                }
            }
            pool.UnionWith(additions ?? []);
        }
    }
}
