using System.Text.Json.Nodes;
using System.Text.Json.Serialization;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Spt.Tables;
using SPTarkov.Server.Core.Utils;

namespace Beretta93R;

public sealed record TraderIntegrationData
{
    [JsonPropertyName("items")]
    public required List<Item> Items { get; init; }

    [JsonPropertyName("barter_scheme")]
    public required Dictionary<MongoId, List<List<BarterScheme>>> BarterSchemes { get; init; }

    [JsonPropertyName("loyal_level_items")]
    public required Dictionary<MongoId, int> LoyaltyLevels { get; init; }
}

public static class TraderIntegration
{
    internal static readonly MongoId PeacekeeperId = new("5935c25fb3acc3127c3d8cd9");

    public static void Register(
        TradersTable traders,
        Dictionary<MongoId, TemplateItem> templates,
        TraderIntegrationData data,
        JsonUtil jsonUtil)
    {
        if (!traders.TryGetValue(PeacekeeperId, out var peacekeeper))
        {
            throw new InvalidDataException($"Required Peacekeeper trader {PeacekeeperId} is unavailable.");
        }

        ValidateData(data, templates);
        RegisterOffers(peacekeeper.Assort, data, jsonUtil);
    }

    private static void ValidateData(
        TraderIntegrationData data,
        Dictionary<MongoId, TemplateItem> templates)
    {
        if (data.Items.Select(item => item.Id).Distinct().Count() != data.Items.Count)
        {
            throw new InvalidDataException("Peacekeeper 93R assortment contains duplicate instance IDs.");
        }

        var instances = data.Items.ToDictionary(item => item.Id);
        var roots = data.Items
            .Where(item => item.ParentId == "hideout" && item.SlotId == "hideout")
            .ToList();
        var rootIds = roots.Select(item => item.Id).ToHashSet();
        if (roots.Count != 10
            || !rootIds.SetEquals(data.BarterSchemes.Keys)
            || !rootIds.SetEquals(data.LoyaltyLevels.Keys))
        {
            throw new InvalidDataException(
                "Peacekeeper 93R roots, barter schemes, and loyalty mappings do not contain the same ten offers.");
        }

        foreach (var root in roots)
        {
            var isPlateOffer = root.Id.ToString().StartsWith("7e5ada71000000000000000", StringComparison.Ordinal);
            var expectedLoyalty = isPlateOffer ? 2 : 1;
            var validStock = isPlateOffer
                ? root.Upd?.StackObjectsCount == 25
                : root.Upd?.StackObjectsCount is 2375 or 5732;
            if (root.Upd?.UnlimitedCount is not true
                || !validStock
                || data.LoyaltyLevels[root.Id] != expectedLoyalty)
            {
                throw new InvalidDataException($"Peacekeeper 93R offer {root.Id} has invalid stock or loyalty data.");
            }
        }

        foreach (var item in data.Items)
        {
            if (!templates.ContainsKey(item.Template))
            {
                throw new InvalidDataException(
                    $"Peacekeeper 93R item {item.Id} references missing template {item.Template}.");
            }
            if (rootIds.Contains(item.Id))
            {
                continue;
            }
            if (item.ParentId is null || !instances.TryGetValue(item.ParentId, out var parent) || parent is null)
            {
                throw new InvalidDataException($"Peacekeeper 93R item {item.Id} references a missing parent.");
            }
            var slot = templates[parent.Template].Properties?.Slots?
                .FirstOrDefault(candidate => candidate.Name == item.SlotId);
            if (slot?.Properties?.Filters?.Any(filter => filter.Filter?.Contains(item.Template) is true) is not true)
            {
                throw new InvalidDataException(
                    $"Peacekeeper 93R parent {parent.Id} does not accept {item.Template} in {item.SlotId}.");
            }
        }

        var connected = new HashSet<MongoId>();
        foreach (var root in roots)
        {
            foreach (var item in GetOfferTree(root.Id, data.Items))
            {
                if (!connected.Add(item.Id))
                {
                    throw new InvalidDataException($"Peacekeeper 93R item {item.Id} belongs to multiple offers.");
                }
                var visited = new HashSet<MongoId>();
                var current = item;
                while (current.Id != root.Id)
                {
                    if (!visited.Add(current.Id)
                        || current.ParentId is null
                        || !instances.TryGetValue(current.ParentId, out current))
                    {
                        throw new InvalidDataException(
                            $"Peacekeeper 93R offer {root.Id} contains a cycle or disconnected item.");
                    }
                }
            }
        }
        if (connected.Count != data.Items.Count)
        {
            throw new InvalidDataException("Peacekeeper 93R assortment contains a disconnected item tree.");
        }

        foreach (var (rootId, alternatives) in data.BarterSchemes)
        {
            if (alternatives.Count == 0 || alternatives.Any(requirements => requirements.Count == 0))
            {
                throw new InvalidDataException($"Peacekeeper 93R offer {rootId} has an empty barter alternative.");
            }
            foreach (var requirement in alternatives.SelectMany(requirements => requirements))
            {
                if (!templates.ContainsKey(requirement.Template) || requirement.Count is null or <= 0)
                {
                    throw new InvalidDataException(
                        $"Peacekeeper 93R offer {rootId} has an invalid payment template or count.");
                }
            }
        }
    }

    private static void RegisterOffers(
        TraderAssort assort,
        TraderIntegrationData data,
        JsonUtil jsonUtil)
    {
        var roots = data.Items.Where(item => item.ParentId == "hideout" && item.SlotId == "hideout").ToList();
        lock (assort)
        {
            var missing = new List<(Item Root, List<Item> Tree)>();
            foreach (var root in roots)
            {
                var expectedTree = GetOfferTree(root.Id, data.Items);
                var expectedIds = expectedTree.Select(item => item.Id).ToHashSet();
                var existingItems = assort.Items.Where(item => expectedIds.Contains(item.Id)).ToList();
                var hasBarter = assort.BarterScheme.TryGetValue(root.Id, out var existingBarter);
                var hasLoyalty = assort.LoyalLevelItems.TryGetValue(root.Id, out var existingLoyalty);

                if (existingItems.Count == 0 && !hasBarter && !hasLoyalty)
                {
                    missing.Add((root, expectedTree));
                    continue;
                }

                if (existingItems.Count != expectedTree.Count
                    || !TreeStructurallyEqual(existingItems, expectedTree, jsonUtil)
                    || !hasBarter
                    || !StructurallyEqual(existingBarter!, data.BarterSchemes[root.Id], jsonUtil)
                    || !hasLoyalty
                    || existingLoyalty != data.LoyaltyLevels[root.Id])
                {
                    throw new InvalidDataException(
                        $"Peacekeeper 93R offer {root.Id} conflicts with an existing or partial registration.");
                }
            }

            // Mutate only after every existing custom ID and metadata entry has passed validation.
            foreach (var (root, tree) in missing)
            {
                assort.Items.AddRange(tree);
                assort.BarterScheme.Add(root.Id, data.BarterSchemes[root.Id]);
                assort.LoyalLevelItems.Add(root.Id, data.LoyaltyLevels[root.Id]);
            }
        }
    }

    private static bool TreeStructurallyEqual(
        List<Item> existing,
        List<Item> expected,
        JsonUtil jsonUtil)
    {
        var actualById = existing.ToDictionary(item => item.Id);
        return expected.All(item =>
            actualById.TryGetValue(item.Id, out var actual)
            && StructurallyEqual(actual, item, jsonUtil));
    }

    private static List<Item> GetOfferTree(MongoId rootId, List<Item> items)
    {
        var result = new List<Item>();
        var pending = new Queue<MongoId>();
        pending.Enqueue(rootId);
        while (pending.TryDequeue(out var itemId))
        {
            var item = items.First(candidate => candidate.Id == itemId);
            result.Add(item);
            var parentId = itemId.ToString();
            foreach (var child in items.Where(candidate => candidate.ParentId == parentId))
            {
                pending.Enqueue(child.Id);
            }
        }
        return result;
    }

    private static bool StructurallyEqual<T>(T left, T right, JsonUtil jsonUtil)
    {
        var leftJson = jsonUtil.Serialize(left, false)
            ?? throw new InvalidDataException("Could not serialize existing Peacekeeper offer data.");
        var rightJson = jsonUtil.Serialize(right, false)
            ?? throw new InvalidDataException("Could not serialize authoritative Peacekeeper offer data.");
        return JsonNode.DeepEquals(JsonNode.Parse(leftJson), JsonNode.Parse(rightJson));
    }
}
