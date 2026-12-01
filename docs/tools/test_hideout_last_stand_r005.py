#!/usr/bin/env python3
"""R005 regression: source-owned display paths and previous translations, static only.

No compilation, Harmony installation, EFT render or runtime validation.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def check(test, reason):
    if not test:
        raise AssertionError(reason)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    parser.add_argument('--prior', type=Path, required=True)
    a=parser.parse_args()
    data=json.loads((ROOT/'translations/Hideout Last Stand.json').read_text('utf8'))
    ui=data['channels']['small_ui']
    check(data['mod_id']=='jrs.hideoutsiege' and data['mod_version'] in {'0.1.0','0.1.3'},'version/guid mismatch')
    with zipfile.ZipFile(a.prior) as z:
        old=json.loads(z.read('translations/Hideout Last Stand.json'))
        for channel, rules in old['channels'].items():
            current=data['channels'][channel]
            check(current[:len(rules)]==rules,'prior rules were modified in '+channel)
        current_f12=json.loads((ROOT/'config-ui/jrs.hideoutsiege.json').read_text())
        prior_f12=json.loads(z.read('config-ui/jrs.hideoutsiege.json'))
        check([e for e in current_f12['entries'] if e['key'] != 'Announcements'] == prior_f12['entries'],'original F12 entries altered')
    rows={r['source']:r for r in ui}
    required={
      "You can't go that way": '그쪽으로는 갈 수 없습니다',
      "They've cut the power": '적이 전력을 차단했습니다',
      'Turn on the generator': '발전기 켜기',
      'Turn off the generator': '발전기 끄기',
    }
    check(len(ui)==len(old['channels']['small_ui'])+len(required),'R005 rows unexpectedly added or removed')
    for src,ko in required.items():
        check(src in rows and rows[src]['match_mode']=='exact' and rows[src]['translation']==ko,'bad R005 rule '+src)
        check(sum(r['source']==src for r in ui)==1,'duplicate R005 rule '+src)
    nogo=(a.original/'client/SiegeNoGo.cs').read_text('utf8')
    gen=(a.original/'client/SiegeEffects.cs').read_text('utf8')
    breach=(a.original/'client/SiegeBreach.cs').read_text('utf8')
    defences=(a.original/'client/SiegeDefences.cs').read_text('utf8')
    man=(a.original/'client/SiegeMannequins.cs').read_text('utf8')
    for src in required:
        check(src in (nogo+gen+breach),'not in source '+src)
    check('SiegeState.Notify("You can\'t go that way")' in nogo, 'no HUD notification route')
    check('internal static string ActionName' in gen and 'StationInteractionPatch' in breach,'generator path missing')
    check('Error = "They\'ve cut the power"' in breach and 'Name = SiegeGenerator.ActionName' in breach, 'station output paths missing')
    check('class TakeLoadoutPatch' in defences and 'Take Mannequin {mannequin}' in defences, 'extra mannequin path missing')
    check('Take Mannequin {part.Mannequin}' in man, 'prior mannequin path missing')
    hook=(ROOT/'src/HideoutLastStandInteractionHooks.cs').read_text('utf8')
    r002=(ROOT/'src/HideoutLastStandUiHooks.cs').read_text('utf8')
    for token in ('GetRawConstantValue()', 'ProfileId = "jrs.hideoutsiege"', 'HideoutLastStandVersionGuard.IsSupported(',
                  'HideoutSiege.StationInteractionPatch', 'HideoutSiege.TakeLoadoutPatch',
                  'AfterTakeLoadout(object[] __args)', 'AfterGeneratorInteraction(object[] __args)',
                  'harmony.Patch(takeAction, postfix:', 'harmony.Patch(generatorAction, postfix:',
                  'if (name != "Turn on the generator" && name != "Turn off the generator") continue',
                  'original.StartsWith("Take Mannequin "', 'original.EndsWith("\'s loadout"',
                  'TranslateDisplay(name)', 'Write(action, "Name", translated)'):
        check(token in hook,'hook missing '+token)
    check('.GetMethod("GetAvailableActions"' not in hook and 'InteractionContextHelper.GetAvailableActions' not in hook, 'unexpected global EFT interaction hook')
    check('HideoutSiege.SiegeUi' in r002 and 'BeforeText' in r002 and 'small_ui' in r002,'HUD route missing')
    check('Net.Send' not in hook and 'SiegeState.Banner' not in hook and not re.search(r'\bAction\s*=', hook),'game/network mutation risk')
    check('OnAssemblyLoad' in hook and 'Disable()' in hook,'lifecycle missing')
    print('OK: R005 4 display rules and 2 distinct direct interaction outputs; prior R001-R004 unchanged (static)')

if __name__ == '__main__': main()
