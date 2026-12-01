using System.Collections.Generic;
using System.Linq;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Utils;
using SPTarkov.Common.Models.Logging;
using SPTarkov.Server.Core.Models.Spt.Tables;
using Range = SemanticVersioning.Range;
using Version = SemanticVersioning.Version;

namespace InsScopes.Server;

public record ModMetadata : IModMetadata
{
    public string ModGuid { get; init; } = "com.sankese.insscopes";
    public string Name { get; init; } = "Insurgency Sandstorm Scopes";
    public string Author { get; init; } = "Sankese";
    public List<string>? Contributors { get; init; }
    public Version Version { get; init; } = new("0.1.0");
    public Range SptVersion { get; init; } = new("~4.1.0");
    public bool HasPrepatcher { get; init; } = false;
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, Range>? ModDependencies { get; init; } = new() { ["com.wtt.commonlib"] = new Range(">=2.0.0") };
    public string? Url { get; init; }
    public string License { get; init; } = "MIT";
}

// Registers the scopes in db/CustomItems (WTT); the bundles in bundles/ load through bundles.json.
[Injectable(TypePriority = OnLoadOrder.GameCallbacks + 2)]
public sealed class InsScopesLoader(WTTServerCommonLib.WTTServerCommonLib wtt, SPTarkov.Server.Core.Helpers.Items.ItemHelper itemHelper, ISptLogger<InsScopesLoader> logger) : IOnLoad
{
    public async Task OnLoadAsync(CancellationToken cancellationToken)
    {
        await wtt.CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly());
        // the two pistol red dots fit handguns only: the mod_scope slots that exist only on handgun parts (PistolSlots.cs)
        string[] pistolDots = { "0d07521204987836b42d44d8", "aa77195644d6293bd912c426" };
        int added = 0;
        foreach (var (itemId, slotName) in PistolSlots.All)
        {
            var (found, item) = itemHelper.GetItem(new MongoId(itemId));
            if (!found || item?.Properties?.Slots == null) continue;
            foreach (var slot in item.Properties.Slots.Where(sl => sl.Name == slotName))
                foreach (var f in slot.Properties?.Filters ?? Enumerable.Empty<SlotFilter>())
                    foreach (var id in pistolDots)
                        if (f.Filter != null && f.Filter.Add(new MongoId(id))) added++;
        }
        logger.Success($"[Sandstorm Scopes] scopes added (Mechanic, loyalty 1); pistol red dots fit {added / 2} handgun slots.");
    }
}

// After every other mod has loaded: weapon mods that add their guns after this one (WTT-ContentBackport's Type 20, QBZ-191,
// HK 416 parts...) never got the scopes from WTT's addtoModSlots. Puts the magnified scopes in every slot that takes the HAMR,
// the red dots / holos in every slot that takes the Kobra EKP-8-18, and the two pistol dots in every handgun-only scope slot
// (an item is handgun-only when everything that can hold it is a handgun or another handgun-only part).
[Injectable(TypePriority = OnLoadOrder.PostLoad + 100)]
public sealed class InsScopesLateSlots(TemplateTable templates, ISptLogger<InsScopesLateSlots> logger) : IOnLoad
{
    const string Handgun = "5447b5cf4bdc2d65278b4567";
    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        var items = templates.Items;
        var mag = OurScopes.Magnified.Select(x => new MongoId(x)).ToArray();
        var reflex = OurScopes.Reflex.Select(x => new MongoId(x)).ToArray();
        var pistol = OurScopes.Pistol.Select(x => new MongoId(x)).ToArray();
        MongoId hamr = new(OurScopes.Hamr), kobra = new(OurScopes.Kobra);
        int magSlots = 0, reflexSlots = 0, added = 0;
        var holders = new Dictionary<MongoId, HashSet<MongoId>>();
        foreach (var it in items.Values)
            foreach (var sl in it.Properties?.Slots ?? Enumerable.Empty<Slot>())
                foreach (var f in sl.Properties?.Filters ?? Enumerable.Empty<SlotFilter>())
                {
                    if (f.Filter == null) continue;
                    foreach (var x in f.Filter) { if (!holders.TryGetValue(x, out var h)) holders[x] = h = new HashSet<MongoId>(); h.Add(it.Id); }
                    if (f.Filter.Contains(hamr)) { magSlots++; foreach (var id in mag) if (f.Filter.Add(id)) added++; }
                    if (f.Filter.Contains(kobra)) { reflexSlots++; foreach (var id in reflex) if (f.Filter.Add(id)) added++; }
                }
        // handgun-only parts (fixpoint), then their mod_scope slots
        bool IsHandgun(TemplateItem it) { var p = it.Parent; for (int i = 0; i < 20 && items.TryGetValue(p, out var t); i++) { if (p == new MongoId(Handgun)) return true; p = t.Parent; } return false; }
        var hg = items.Values.Where(it => it.Type == "Item" && IsHandgun(it)).Select(it => it.Id).ToHashSet();
        var carry = new HashSet<MongoId>(); var stack = new Stack<MongoId>(hg);
        while (stack.Count > 0)
            foreach (var sl in items[stack.Pop()].Properties?.Slots ?? Enumerable.Empty<Slot>())
                foreach (var f in sl.Properties?.Filters ?? Enumerable.Empty<SlotFilter>())
                    foreach (var x in f.Filter ?? new HashSet<MongoId>())
                        if (items.TryGetValue(x, out var t) && t.Type == "Item" && !hg.Contains(x) && carry.Add(x)) stack.Push(x);
        var ok = new HashSet<MongoId>(carry);
        while (true)
        {
            var bad = ok.Where(x => holders.TryGetValue(x, out var h) && !h.All(y => hg.Contains(y) || ok.Contains(y))).ToList();
            if (bad.Count == 0) break;
            ok.ExceptWith(bad);
        }
        int pistolSlots = 0;
        foreach (var id in ok.Concat(hg))
            foreach (var sl in items[id].Properties?.Slots ?? Enumerable.Empty<Slot>())
            {
                if (sl.Name == null || !sl.Name.StartsWith("mod_scope")) continue;
                pistolSlots++;
                foreach (var f in sl.Properties?.Filters ?? Enumerable.Empty<SlotFilter>())
                    if (f.Filter != null) foreach (var p in pistol) if (f.Filter.Add(p)) added++;
            }
        logger.Success($"[Sandstorm Scopes] all mods loaded: scopes fit {magSlots} HAMR slots, red dots/holos {reflexSlots} Kobra slots, pistol dots {pistolSlots} handgun slots ({added} new entries).");
        return Task.CompletedTask;
    }
}
