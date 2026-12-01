using System.Linq;
using System.Collections.Generic;
using System.Reflection;
using System.Threading;
using System.Threading.Tasks;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Common;
using SPTarkov.Server.Core.Models.Eft.Common.Tables;
using SPTarkov.Server.Core.Models.Spt.Mod;
using SPTarkov.Server.Core.Models.Utils;
using SPTarkov.Common.Models.Logging;
using Range = SemanticVersioning.Range;
using Version = SemanticVersioning.Version;

namespace MauserC96.Server;

public record ModMetadata : IModMetadata
{
    public string ModGuid { get; init; } = "com.sankese.mauserc96";
    public string Name { get; init; } = "Mauser C96 (Anomaly)";
    public string Author { get; init; } = "Sankese";
    public List<string>? Contributors { get; init; }
    public Version Version { get; init; } = new("1.0.0");
    public Range SptVersion { get; init; } = new("~4.1.0");
    public bool HasPrepatcher { get; init; } = false;
    public List<string>? Incompatibilities { get; init; }
    public Dictionary<string, Range>? ModDependencies { get; init; } = new() { ["com.wtt.commonlib"] = new Range(">=2.0.0") };
    public string? Url { get; init; }
    public string License { get; init; } = "MIT";
}

// Registers db/CustomItems/C96.json and the Mechanic quests (db/CustomQuests/mechanic), fits a stripper clip to the gun offer,
// and adds any Mechanic offer WTT did not (the gun offer stays quest-locked by QuestAssort/C96.json).
[Injectable(TypePriority = OnLoadOrder.GameCallbacks + 2)]
public sealed class C96Loader(WTTServerCommonLib.WTTServerCommonLib wtt, SPTarkov.Server.Core.Helpers.Traders.TraderHelper traderHelper, ISptLogger<C96Loader> logger) : IOnLoad
{
    const string mechanic = "5a7c2eca46aef81a7ca2145d";
    public async Task OnLoadAsync(CancellationToken cancellationToken)
    {
        await wtt.CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly());
        await wtt.CustomQuestService.CreateCustomQuests(Assembly.GetExecutingAssembly());
        var offers = new[] {
            ("6c96a0de0c0de0000000da01", "6c96a0de0c0de00000000a01", 2, 48000, 2),
            ("6c96a0de0c0de0000000da11", "6c96a0de0c0de00000000a11", 1, 2500, 6)
        };
        var fits = new[] {
            ("6c96a0de0c0de00000000a01", "mod_magazine", "6c96a0de0c0de00000000a11")
        };
        int added = 0, fitted = 0;
        try
        {
            var assort = traderHelper.GetTraderAssortsByTraderId(new MongoId(mechanic));
            foreach (var (oid, tpl, ll, price, max) in offers)
            {
                if (assort.Items.Any(i => i.Template == new MongoId(tpl) && i.ParentId == "hideout")) continue;
                var id = new MongoId(oid);
                assort.Items.Add(new Item { Id = id, Template = new MongoId(tpl), ParentId = "hideout", SlotId = "hideout",
                    Upd = new Upd { UnlimitedCount = false, StackObjectsCount = max * 2, BuyRestrictionMax = max, BuyRestrictionCurrent = 0 } });
                assort.BarterScheme[id] = new List<List<BarterScheme>> { new List<BarterScheme> { new BarterScheme { Count = price, Template = new MongoId("5449016a4bdc2d6f028b456f") } } };
                assort.LoyalLevelItems[id] = ll;
                added++;
            }
            foreach (var (gunTpl, slot, tpl) in fits)
                foreach (var offer in assort.Items.Where(i => i.Template == new MongoId(gunTpl) && i.ParentId == "hideout").ToList())
                {
                    if (assort.Items.Any(c => c.ParentId == offer.Id.ToString() && c.SlotId == slot)) continue;
                    assort.Items.Add(new Item { Id = new MongoId(), Template = new MongoId(tpl), ParentId = offer.Id.ToString(), SlotId = slot });
                    fitted++;
                }
            var ours = assort.Items.Count(i => i.Template.ToString().StartsWith("6c96a0de0c0de") && i.ParentId == "hideout");
            logger.Info($"[Mauser C96] Mechanic: {ours} C96 offers ({added} added) | {fitted} parts fitted to the gun offer");
        }
        catch (System.Exception ex) { logger.Warning($"[Mauser C96] Mechanic offers: {ex.Message}"); }
        logger.Success("[Mauser C96] Mechanic quests Field Day > Broomhandle > Old Iron > Heirloom; C96 at Mechanic LL2 after Old Iron, clips at LL1");
    }
}
