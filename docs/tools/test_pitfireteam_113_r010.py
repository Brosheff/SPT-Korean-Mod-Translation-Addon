#!/usr/bin/env python3
"""Static proof of R010's six scoped source-literal patches; not an EFT runtime test."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

BASE = 'SPT-PitFireTeam-1.1.3/client/Patches/'
MAP = {
    'This teammate loadout item cannot be repaired from the editor': '분대원의 이 장비는 편집 화면에서 수리할 수 없습니다.',
    'This teammate loadout item must remain on teammate equipment to be repaired': '수리하려면 해당 아이템이 분대원 장비에 장착된 상태여야 합니다.',
    'The teammate repair response was empty': '분대원 장비 수리에 대한 서버 응답이 비어 있습니다.',
    'The teammate trader repair response was empty': '분대원 장비의 상인 수리에 대한 서버 응답이 비어 있습니다.',
    'Failed to repair teammate loadout item': '분대원의 장비를 수리하지 못했습니다.',
    'Loadout editor default equipment was unavailable for save.': '장비 편집기의 기본 장비 데이터를 저장할 수 없습니다.'
}


def run(root, original, previous):
    with ZipFile(original) as z:
        loadout = z.read(BASE + 'OtherPlayerProfileScreenPatch.LoadoutUi.cs').decode('utf-8-sig')
        context = z.read(BASE + 'LoadoutEditorEquipmentRootContext.cs').decode('utf-8-sig')
    for english in MAP:
        assert 'new FailedResult("' + english + '"' in loadout + context, english
    for fn in ('RepairLoadoutEditorEquipmentWithKitAsync',
               'RepairLoadoutEditorEquipmentWithTraderAsync',
               'PrepareLoadoutEditorRepairTargetAsync',
               'CommitLoadoutEditorStateBeforeServiceAsync'):
        assert re.search(r'async\s+Task<IResult>\s+' + fn + r'\s*\(', loadout), fn
    assert context.count('private static bool PatchPrefix(') >= 2
    assert 'typeof(EFT.EftClientBackendSession), nameof(EFT.EftClientBackendSession.RepairItemsByRepairKit)' in context
    assert 'typeof(EFT.Trading.Trader), nameof(EFT.Trading.Trader.RepairItems)' in context
    assert 'ref Task<IResult> __result' in context
    assert 'return SuccessfulResult.New;' in loadout
    assert 'SetLoadoutEditorBusy(false);' in loadout

    data = json.loads((root/'translations/PIT Fireteam.json').read_text('utf8'))
    assert data['mod_id'] == 'pitfireteam.trader.locale' and data['mod_version'] == '1.1.3'
    rules = data['channels']['small_ui']
    for i, (english, korean) in enumerate(MAP.items(),1):
        found = [r for r in rules if r.get('id')==f'pit.ui.loadout.repair.failure.{i:02}']
        assert len(found)==1 and found[0]['source']==english and found[0]['translation']==korean
        assert found[0]['match_mode']=='exact'
    assert len({r['id'] for r in rules})==len(rules)
    cs = (root/'src/PitFireTeamRepairFailureHooks.cs').read_text('utf8')
    for eng in MAP:
        assert '"'+eng+'"' in cs
    for phrase in ('AssemblyName = "pitFireTeam"', 'Owner = "pitTeam.Patches.OtherPlayerProfileScreenPatch"',
                   'pitTeam.Patches.LoadoutEditorRepairByKitPatch', 'pitTeam.Patches.LoadoutEditorRepairByTraderPatch',
                   'GetCustomAttributes(typeof(AsyncStateMachineAttribute), false)',
                   'OpCodes.Ldstr', 'OpCodes.Call', 'Reasons.Contains(source)',
                   'LocaleMode.IsKoreanCulture(culture)', 'data.Translate(ProfileId, Channel, source, culture)',
                   'harmony.Patch(target, transpiler: transpiler)', 'profiles = null;',
                   'method.GetParameters().Length == parameterCount'):
        assert phrase in cs, phrase
    assert 'FailedResult(' not in cs and 'return false;' not in cs
    plugin=(root/'src/Plugin.cs').read_text('utf8')
    for name in ('pitFireTeamRepairPending', 'PitFireTeamRepairFailureHooks.Enable',
                 'PitFireTeamRepairFailureHooks.Disable', 'pitFireTeamRepairHarmony?.UnpatchSelf()'):
        assert name in plugin
    assert plugin.count('PitFireTeamRepairFailureHooks.Enable')==2
    assert plugin.count('PitFireTeamRepairFailureHooks.Disable')==3
    assert json.loads((root/'config-ui/xyz.pit.fireteam.json').read_text('utf8'))['mod_version']=='1.1.3'
    assert json.loads((root/'translations/PIT Fireteam Going Rogue.json').read_text('utf8'))['mod_version']=='1.0.1'
    if previous:
        with ZipFile(previous) as z:
            prev=set(z.namelist())
            protected={p for p in prev if p.startswith(('src/','server-src/','build/','translations/',
                              'config-ui/','native-locales/','contract-locales/')) and not p.endswith('/')}
            changes=[p for p in protected if z.read(p)!=(root/p).read_bytes()]
            assert set(changes)=={'src/Plugin.cs','translations/PIT Fireteam.json'},changes
            # New file must be truly new; no old supported code removed.
            assert 'src/PitFireTeamRepairFailureHooks.cs' not in prev
    print('PASS R010: six exact upstream FailedResult sources, four async owners + two scoped prefixes; 6 translations; language guard/lifecycle; other source files preserved.')
    print('UNVERIFIED: actual Harmony transpiler installation, EFT IResult.Error display behavior, C# build, game operation and rest of source inventory.')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--original', type=Path, required=True)
    ap.add_argument('--previous',type=Path)
    args=ap.parse_args()
    run(Path(__file__).resolve().parents[2],args.original,args.previous)
