using System.Reflection;
using System.Text.Json.Nodes;
using Microsoft.Extensions.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Spt.Tables;
using SPTarkov.Server.Core.Utils;
using WTTServerCommonLib;

namespace Beretta93R;

[Injectable(TypePriority = OnLoadOrder.Preload + 1)]
public sealed class Beretta93RPreload(
    WTTServerCommonLib.WTTServerCommonLib wttCommon,
    TemplateTable templateTable) : IOnLoad
{
    public async Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        var assembly = Assembly.GetExecutingAssembly();
        var modDirectory = System.IO.Path.GetDirectoryName(assembly.Location)
            ?? throw new InvalidDataException("Unable to determine the Beretta93R assembly directory.");
        var definitions = System.IO.Path.Join(modDirectory, "db", "CustomItems", "templates.json");
        if (!File.Exists(definitions))
        {
            throw new FileNotFoundException("Required Beretta93R item definitions were not found.", definitions);
        }

        var items = templateTable.Items;
        Beretta93RMod.ValidateBaseTemplates(items);
        var existing = Beretta93RMod.CustomIds.Where(items.ContainsKey).ToArray();
        if (existing.Length == 0)
        {
            await wttCommon.CustomItemServiceExtended.CreateCustomItems(assembly);
        }
        else if (existing.Length != Beretta93RMod.CustomIds.Length)
        {
            throw new InvalidDataException(
                $"Beretta93R registration is partial; existing custom IDs: {string.Join(", ", existing)}");
        }

        Beretta93RMod.ValidateRegisteredItems(items);
        Beretta93RMod.CaptureRuntimeBaseline(items);
    }
}

[Injectable(TypePriority = OnLoadOrder.Preload + 2)]
public sealed class Beretta93RPresetRegistration(
    TemplateTable templateTable,
    GlobalTable globalTable,
    JsonUtil jsonUtil) : IOnLoad
{
    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        Beretta93RMod.ValidateRegisteredItems(templateTable.Items);
        var assembly = Assembly.GetExecutingAssembly();
        var modDirectory = System.IO.Path.GetDirectoryName(assembly.Location)
            ?? throw new InvalidDataException("Unable to determine the Beretta93R assembly directory.");
        var presetsPath = System.IO.Path.Join(modDirectory, "db", "presets.json");
        if (!File.Exists(presetsPath))
        {
            throw new FileNotFoundException("Required Beretta93R presets were not found.", presetsPath);
        }

        var presets = jsonUtil.DeserializeFromFile<Dictionary<MongoId, Preset>>(presetsPath)
            ?? throw new InvalidDataException("Beretta93R presets could not be deserialized.");
        Beretta93RMod.RegisterPresets(globalTable, templateTable.Items, presets, jsonUtil);
        return Task.CompletedTask;
    }
}

[Injectable(TypePriority = OnLoadOrder.PostLoad + 2)]
public sealed class Beretta93RMod(
    TemplateTable templateTable,
    GlobalTable globalTable,
    LocaleTable localeTable,
    TradersTable tradersTable,
    BotTable botTable,
    JsonUtil jsonUtil,
    ILogger<Beretta93RMod> logger) : IOnLoad
{
    internal const string WeaponId = "668c6ff6f33192aa270aa53a";
    internal const string M9A3Id = "5cadc190ae921500103bb3b6";
    internal const string M9A3Magazine17Id = "5cadc2e0ae9215051e1c21e7";
    internal const string M9A3Magazine30Id = "676176b762e0497044079f49";
    internal const string Auto9PresetId = "65f6ebe432bcdc33bef6bc13";
    internal const string StockPresetId = "65f6ebf8be47381f6d559201";
    internal const string SmM9PlateId = "3293f0a8287d4ab48682b517";
    internal const string Sm220PlateId = "727645411b11fbde71515ecb";
    internal const string P226MasteryName = "P226";

    internal static readonly MongoId[] CustomIds =
    [
        WeaponId,
        "668c706391e184086915a3a8",
        "668c7069fa214d459bee8869",
        "668c706c034a4d14febd9b06",
        "668c706e27e7d83ef30208c7",
        "668c70713d2a4b2cb6b1aae4",
        "668c70739e6e327a4e279e7b",
        "668c70752db121f327e3856c",
        SmM9PlateId,
        Sm220PlateId
    ];

    private static readonly Dictionary<MongoId, (MongoId Parent, string Prefab)> ExpectedIdentity = new()
    {
        [WeaponId] = ("5447b5cf4bdc2d65278b4567", "assets/weapons/93raffica/weapon_beretta_93r_container.bundle"),
        ["668c706391e184086915a3a8"] = ("55818af64bdc2d5b648b4570", "assets/weapons/93raffica/mod_foregrip_angled_beretta_93r.bundle"),
        ["668c7069fa214d459bee8869"] = ("55818a304bdc2db5418b457d", "assets/weapons/93raffica/mod_receiver_slide_beretta_93r.bundle"),
        ["668c706c034a4d14febd9b06"] = ("55818a304bdc2db5418b457d", "assets/weapons/93raffica/mod_receiver_slide_sightless_beretta_93r.bundle"),
        ["668c706e27e7d83ef30208c7"] = ("55818ac54bdc2d5b648b456e", "assets/weapons/93raffica/mod_rear_sight_beretta_93r.bundle"),
        ["668c70713d2a4b2cb6b1aae4"] = ("550aa4bf4bdc2dd6348b456b", "assets/weapons/93raffica/mod_barrel_ext_beretta_93r.bundle"),
        ["668c70739e6e327a4e279e7b"] = ("550aa4cd4bdc2dd8348b456c", "assets/weapons/93raffica/mod_silencer_gemtech_aurora_2_9mm.bundle"),
        ["668c70752db121f327e3856c"] = ("55818a594bdc2db9688b456a", "assets/weapons/93raffica/mod_stock_metal_fold_beretta_93r.bundle"),
        [SmM9PlateId] = ("55818ac54bdc2d5b648b456e", "assets/weapons/93raffica/mod_mount_beretta_93r_sm_m9.bundle"),
        [Sm220PlateId] = ("55818ac54bdc2d5b648b456e", "assets/weapons/93raffica/mod_mount_beretta_93r_sm_220_239.bundle")
    };

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        var assembly = Assembly.GetExecutingAssembly();
        var modDirectory = System.IO.Path.GetDirectoryName(assembly.Location)
            ?? throw new InvalidDataException("Unable to determine the Beretta93R assembly directory.");
        var items = templateTable.Items;
        // Preload owns item creation. PostLoad verifies actual database state
        // before performing any dependent integration.
        ValidateRuntimeRegisteredItems(items,
            message => logger.LogWarning("{Message}", message));
        cancellationToken.ThrowIfCancellationRequested();

        RegisterPresetLocale(localeTable);
        RegisterMastery(globalTable);
        cancellationToken.ThrowIfCancellationRequested();

        var traderPath = System.IO.Path.Join(modDirectory, "db", "trader.json");
        if (!File.Exists(traderPath))
        {
            throw new FileNotFoundException("Required Beretta93R trader data was not found.", traderPath);
        }
        var traderData = jsonUtil.DeserializeFromFile<TraderIntegrationData>(traderPath)
            ?? throw new InvalidDataException("Beretta93R trader data could not be deserialized.");
        TraderIntegration.Register(tradersTable, items, traderData, jsonUtil);
        QuestIntegration.Register(templateTable);
        cancellationToken.ThrowIfCancellationRequested();

        var pmcPath = System.IO.Path.Join(modDirectory, "db", "pmc_integration.json");
        if (!File.Exists(pmcPath))
        {
            throw new FileNotFoundException("Required Beretta93R PMC integration data was not found.", pmcPath);
        }
        var pmcData = jsonUtil.DeserializeFromFile<PmcIntegrationDefinition>(pmcPath)
            ?? throw new InvalidDataException("Beretta93R PMC integration data could not be deserialized.");
        PmcIntegration.Register(botTable, items, pmcData,
            message => Console.WriteLine($"[Beretta93R] WARNING: {message}"));
        return Task.CompletedTask;
    }

    internal static void ValidateBaseTemplates(Dictionary<MongoId, TemplateItem> items)
    {
        foreach (var id in new MongoId[] { M9A3Id, M9A3Magazine17Id, M9A3Magazine30Id })
        {
            if (!items.ContainsKey(id))
            {
                throw new InvalidDataException($"Required SPT 4.1.6 base template {id} is missing.");
            }
        }
    }

    internal static void ValidateRegisteredItems(Dictionary<MongoId, TemplateItem> items)
    {
        foreach (var id in CustomIds)
        {
            if (!items.TryGetValue(id, out var item))
            {
                throw new InvalidDataException($"Beretta93R custom template {id} was not registered.");
            }

            if (item.Id != id)
            {
                throw new InvalidDataException($"Beretta93R custom template key {id} conflicts with item ID {item.Id}.");
            }

            var expected = ExpectedIdentity[id];
            if (item.Parent != expected.Parent || item.Properties?.Prefab?.Path != expected.Prefab)
            {
                throw new InvalidDataException(
                    $"Beretta93R custom template {id} conflicts with the expected parent or prefab.");
            }
        }

        var weapon = items[WeaponId];
        if (weapon.Properties?.Weight != 0.576
            || weapon.Properties.BFirerate != 1100
            || weapon.Properties.RecoilForceBack != 187
            || weapon.Properties.RecoilForceUp != 246
            || weapon.Properties.CenterOfImpact != 0.043)
        {
            throw new InvalidDataException("Beretta93R weapon ID exists with conflicting core gameplay properties.");
        }

        var receiver = FindSlot(weapon, "mod_reciever");
        if (receiver?.Required != true)
        {
            throw new InvalidDataException("Beretta93R required slot mod_reciever is missing or optional.");
        }

        ValidateFilter(receiver, "668c7069fa214d459bee8869", "668c706c034a4d14febd9b06");
        ValidateFilter(FindSlot(weapon, "mod_magazine"), M9A3Magazine17Id, M9A3Magazine30Id);
    }

    internal static void ValidateRuntimeRegisteredItems(
        Dictionary<MongoId, TemplateItem> items,
        Action<string>? warn = null)
    {
        warn ??= _ => { };
        foreach (var id in CustomIds)
        {
            if (!items.TryGetValue(id, out var item))
            {
                throw new InvalidDataException($"Beretta93R custom template {id} was not registered.");
            }
            if (item.Id != id)
            {
                throw new InvalidDataException($"Beretta93R custom template key {id} conflicts with item ID {item.Id}.");
            }

            var expected = ExpectedIdentity[id];
            if (item.Parent != expected.Parent)
            {
                throw new InvalidDataException(
                    $"Beretta93R custom template {id} has unusable owned parent identity {item.Parent}; expected {expected.Parent}.");
            }
            if (string.IsNullOrWhiteSpace(item.Properties?.Prefab?.Path)
                || item.Properties.Prefab.Path != expected.Prefab)
            {
                throw new InvalidDataException(
                    $"Beretta93R custom template {id} has unusable prefab identity {item.Properties?.Prefab?.Path ?? "<missing>"}; expected {expected.Prefab}.");
            }
        }

        var weapon = items[WeaponId];
        ReportGameplayDrift(weapon, warn);

        var fireModes = ReadEnumerableProperty(weapon.Properties, "WeapFireType");
        var validFireModes = fireModes
            .Where(mode => mode is "single" or "burst" or "fullauto" or "doubleaction")
            .ToArray();
        if (validFireModes.Length == 0)
        {
            throw new InvalidDataException("Beretta93R has no valid firing mode in the runtime database.");
        }
        var expectedFireModes = new[] { "single", "burst" };
        var removed = expectedFireModes.Except(fireModes, StringComparer.OrdinalIgnoreCase).ToArray();
        var added = fireModes.Except(expectedFireModes, StringComparer.OrdinalIgnoreCase).ToArray();
        if (removed.Length > 0)
            warn($"WARNING [STRUCTURAL] Runtime fire modes removed=[{string.Join(", ", removed)}]; continuing because valid mode(s) remain=[{string.Join(", ", validFireModes)}].");
        if (added.Length > 0)
            warn($"WARNING [ADDITIVE_EXTENSION] Runtime fire modes added=[{string.Join(", ", added)}].");

        var receiver = FindSlot(weapon, "mod_reciever");
        var receiverFilter = receiver?.Properties?.Filters?.FirstOrDefault()?.Filter;
        if (receiver is null || receiver.Required != true || receiverFilter is null
            || !receiverFilter.Any(id => id == "668c7069fa214d459bee8869" || id == "668c706c034a4d14febd9b06"))
        {
            throw new InvalidDataException("Beretta93R has no usable required receiver/slide path.");
        }
        ReportFilterDrift("Slots.mod_reciever.Filter", receiverFilter,
            ["668c7069fa214d459bee8869", "668c706c034a4d14febd9b06"], warn);

        var magazine = FindSlot(weapon, "mod_magazine");
        var magazineFilter = magazine?.Properties?.Filters?.FirstOrDefault()?.Filter;
        if (magazineFilter is not null)
            ReportFilterDrift("Slots.mod_magazine.Filter", magazineFilter,
                [M9A3Magazine17Id, M9A3Magazine30Id], warn);
        PmcIntegration.ValidateRuntimeAmmunitionAndMagazines(weapon, items, warn);
    }

    private static readonly (string Name, object Expected)[] SourceGameplayProperties =
    [
        ("Weight", 0.576d),
        ("BFirerate", 1100d),
        ("RecoilForceBack", 187d),
        ("RecoilForceUp", 246d),
        ("CenterOfImpact", 0.043d),
        ("RecoilCamera", 0.0134d),
        ("RecolDispersion", 6d),
        ("RecoilReturnPathDampingHandRotation", 0.37d),
        ("RecoilDampingHandRotation", 0.71d),
        ("RecoilStableIndexShot", 7d),
        ("HeatFactorByShot", 3.125d)
    ];

    private static readonly string[] MutableGameplayPropertyNames =
    [
        "Weight", "BFirerate", "SingleFireRate", "RecoilForceBack", "RecoilForceUp",
        "RecoilCamera", "Recoil", "RecoilAngle", "CenterOfImpact", "Accuracy",
        "Ergonomics", "Velocity", "Durability", "MaxDurability", "HeatFactor",
        "HeatFactorGun", "HeatFactorByShot", "HeatMin", "CoolFactor", "CoolFactorGun",
        "CoolFactorGunMods", "DurabilityBurnModificator", "DurabilityBurnRatio",
        "MalfunctionChance", "BaseMalfunctionChance", "WeaponErgonomicPenalty",
        "DoubleActionAccuracyPenalty", "DoubleActionAccuracyPenaltyMult",
        "RecolDispersion", "RecoilReturnPathDampingHandRotation",
        "RecoilDampingHandRotation", "RecoilStableIndexShot"
    ];

    private static Dictionary<string, object?>? runtimeGameplayBaseline;

    internal static void CaptureRuntimeBaseline(Dictionary<MongoId, TemplateItem> items)
    {
        if (!items.TryGetValue(WeaponId, out var weapon) || weapon.Properties is null)
            return;
        runtimeGameplayBaseline = MutableGameplayPropertyNames
            .Select(name => (name, property: weapon.Properties.GetType().GetProperty(name)))
            .Where(entry => entry.property is not null)
            .ToDictionary(entry => entry.name, entry => entry.property!.GetValue(weapon.Properties));
    }

    private static void ReportGameplayDrift(TemplateItem weapon, Action<string> warn)
    {
        var expectedProperties = runtimeGameplayBaseline
            ?? SourceGameplayProperties.ToDictionary(entry => entry.Name, entry => (object?)entry.Expected);
        foreach (var (name, expected) in expectedProperties)
        {
            var property = weapon.Properties?.GetType().GetProperty(name);
            var runtime = property?.GetValue(weapon.Properties);
            if (!Equals(runtime, expected))
            {
                warn($"WARNING [GAMEPLAY_BALANCE] Runtime property changed: {name} expected={expected} runtime={runtime ?? "<missing>"}; leaving runtime value unchanged.");
            }
        }
    }

    private static string[] ReadEnumerableProperty(object? instance, string name)
    {
        var value = instance?.GetType().GetProperty(name)?.GetValue(instance) as System.Collections.IEnumerable;
        return value?.Cast<object>().Select(item => item.ToString()?.ToLowerInvariant() ?? "<null>").ToArray() ?? [];
    }

    private static void ReportFilterDrift(
        string path,
        HashSet<MongoId> runtime,
        MongoId[] expected,
        Action<string> warn)
    {
        var removed = expected.Where(id => !runtime.Contains(id)).ToArray();
        var added = runtime.Where(id => !expected.Contains(id)).ToArray();
        if (removed.Length > 0)
            warn($"WARNING [STRUCTURAL] Runtime filter changed: {path} removed=[{string.Join(", ", removed)}]; usable path remains.");
        if (added.Length > 0)
            warn($"WARNING [ADDITIVE_EXTENSION] Runtime filter extended: {path} added=[{string.Join(", ", added)}].");
    }


    internal static void RegisterPresets(
        GlobalTable globals,
        Dictionary<MongoId, TemplateItem> templates,
        Dictionary<MongoId, Preset> presets,
        JsonUtil jsonUtil)
    {
        if (presets.Count != 2 || !presets.ContainsKey(Auto9PresetId) || !presets.ContainsKey(StockPresetId))
        {
            throw new InvalidDataException("Beretta93R presets.json does not contain exactly the two authoritative presets.");
        }

        foreach (var (presetId, preset) in presets)
        {
            ValidatePreset(presetId, preset, templates);
            if (globals.ItemPresets.TryGetValue(presetId, out var existing))
            {
                if (!StructurallyEqual(existing, preset, jsonUtil))
                {
                    throw new InvalidDataException($"Preset {presetId} already exists with conflicting structure.");
                }
                continue;
            }

            if (!globals.ItemPresets.TryAdd(presetId, preset))
            {
                throw new InvalidDataException($"Preset {presetId} could not be added without a conflict.");
            }
        }
    }

    private static bool StructurallyEqual(Preset left, Preset right, JsonUtil jsonUtil)
    {
        var leftNode = JsonNode.Parse(jsonUtil.Serialize(left, false) ?? throw new InvalidDataException("Could not serialize existing preset."));
        var rightNode = JsonNode.Parse(jsonUtil.Serialize(right, false) ?? throw new InvalidDataException("Could not serialize expected preset."));
        return JsonNode.DeepEquals(leftNode, rightNode);
    }

    private static void ValidatePreset(
        MongoId presetId,
        Preset preset,
        Dictionary<MongoId, TemplateItem> templates)
    {
        if (preset.Id != presetId)
        {
            throw new InvalidDataException($"Preset {presetId} has inconsistent identity metadata.");
        }

        if (preset.Items.Select(item => item.Id).Distinct().Count() != preset.Items.Count)
        {
            throw new InvalidDataException($"Preset {presetId} contains duplicate instance IDs.");
        }
        var instances = preset.Items.ToDictionary(item => item.Id);

        var roots = preset.Items.Where(item => item.ParentId is null).ToList();
        if (roots.Count != 1 || roots[0].Template != WeaponId || roots[0].Id != preset.Parent)
        {
            throw new InvalidDataException($"Preset {presetId} does not have its authoritative Beretta93R root.");
        }

        foreach (var item in preset.Items)
        {
            if (!templates.ContainsKey(item.Template))
            {
                throw new InvalidDataException($"Preset {presetId} references missing template {item.Template}.");
            }
            if (item.ParentId is null)
            {
                continue;
            }
            if (!instances.TryGetValue(item.ParentId, out var parent) || parent is null)
            {
                throw new InvalidDataException($"Preset {presetId} references missing parent {item.ParentId}.");
            }
            var slot = FindSlot(templates[parent.Template], item.SlotId!);
            if (slot?.Properties?.Filters?.Any(filter => filter.Filter?.Contains(item.Template) is true) is not true)
            {
                throw new InvalidDataException(
                    $"Preset {presetId} parent {parent.Id} does not accept {item.Template} in {item.SlotId}.");
            }
        }

        foreach (var item in preset.Items)
        {
            var visited = new HashSet<MongoId>();
            var current = item;
            while (current.ParentId is not null)
            {
                if (!visited.Add(current.Id) || !instances.TryGetValue(current.ParentId, out current))
                {
                    throw new InvalidDataException($"Preset {presetId} contains a cycle or disconnected item tree.");
                }
            }
            if (current.Id != roots[0].Id)
            {
                throw new InvalidDataException($"Preset {presetId} contains a disconnected item tree.");
            }
        }
    }

    private static void RegisterPresetLocale(LocaleTable localeTable)
    {
        if (!localeTable.Global.TryGetValue("en", out var english))
        {
            throw new InvalidDataException("SPT locale database does not contain the authoritative English locale.");
        }

        english.AddTransformer(data =>
        {
            if (data!.TryGetValue(Auto9PresetId, out var existing) && existing != "Auto 9")
            {
                throw new InvalidDataException(
                    $"Preset locale {Auto9PresetId} conflicts with the authoritative value Auto 9.");
            }
            data[Auto9PresetId] = "Auto 9";
            return data;
        });
    }

    private static void RegisterMastery(GlobalTable globals)
    {
        var entries = globals.Configuration.Mastering.ToList();
        var preferred = entries.Where(entry => entry.Templates.Contains(M9A3Id)).ToList();
        var candidates = preferred.Count > 0
            ? preferred
            : entries.Where(entry => entry.Name == P226MasteryName).ToList();
        if (candidates.Count != 1)
        {
            throw new InvalidDataException(
                $"Expected exactly one {(preferred.Count > 0 ? "M9A3" : "P226 fallback")} mastery entry; found {candidates.Count}.");
        }

        var target = candidates[0];
        if (target.Templates.Contains(WeaponId))
        {
            return;
        }

        if (target.Templates is ICollection<MongoId> mutable && !mutable.IsReadOnly)
        {
            mutable.Add(WeaponId);
        }
        else
        {
            target.Templates = [.. target.Templates, WeaponId];
        }
    }

    private static Slot? FindSlot(TemplateItem item, string name) =>
        item.Properties?.Slots?.FirstOrDefault(slot => slot.Name == name);

    private static void ValidateFilter(Slot? slot, params MongoId[] expected)
    {
        var filter = slot?.Properties?.Filters?.FirstOrDefault()?.Filter;
        if (filter is null || expected.Any(id => !filter.Contains(id)))
        {
            throw new InvalidDataException(
                $"Beretta93R slot {slot?.Name ?? "<missing>"} does not contain its authoritative filters.");
        }
    }
}
