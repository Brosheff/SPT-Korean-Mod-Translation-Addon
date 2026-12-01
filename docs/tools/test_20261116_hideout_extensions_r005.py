"""Source-backed offline checks for Hideout Extensions 1.1.0 R005.

These verify contracts and translation values only; NOT Harmony execution, C# build,
font/geometry behaviour or final in-game display.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
assert ORIGINAL and (ORIGINAL / 'Client/Interaction.cs').is_file(), 'Explicit upstream root required'
source = json.loads((ROOT/'translations/Hideout Extensions.json').read_text())
config = json.loads((ROOT/'config-ui/jrs.hideoutextensions.json').read_text())
plugin = (ROOT/'src/Plugin.cs').read_text()
code = (ROOT/'src/HideoutExtensionsInteractionMoverHooks.cs').read_text()
original = {name:(ORIGINAL/'Client'/name).read_text() for name in ('Interaction.cs','AreaMover.cs','Extensions.cs','OverviewIcons.cs','Plugin.cs','Performance.cs')}

assert 'internal static void Patch(Harmony harmony)' in original['Interaction.cs']
assert 'private static AvailableInteractionState For(' in original['Interaction.cs']
assert 'state.InitSelected();' in original['Interaction.cs']
assert 'private static void Block(AreaIcon icon, string name)' in original['AreaMover.cs']
assert 'private static TextMeshProUGUI hint;' in original['AreaMover.cs']
assert 'public static void Tick(Transform root, IEnumerable<Site> sites)' in original['OverviewIcons.cs']
assert 'internal static string Duration(long seconds)' in original['Extensions.cs']
assert '"jrs.hideoutextensions"' in original['Plugin.cs']
assert '"jrs.hideoutextensions"] = "jrs.hideoutextensions"' in (ROOT/'src/DisplayHooks.cs').read_text()
assert all(x in plugin for x in ('HideoutExtensionsInteractionMoverHooks.Enable','HideoutExtensionsInteractionMoverHooks.Disable','HideoutExtensionsInteractionMoverHooks.RefreshLanguage'))
for method in ('AfterInteraction','AfterBlock','AfterOverviewTick'):
    assert f'nameof({method})' in code
assert not (ROOT/'src/HideoutExtensionsUiHooks.cs').exists(), 'R001/R002 source leaked'

assert config['plugin_guid']=='jrs.hideoutextensions' and config['mod_version']=='1.1.0'
assert len(config['entries']) == 6 and len(config['categories']) == 3
assert len({(r['section'], r['key']) for r in config['entries']}) == 6
assert all('translation_bilingual' not in row and 'translation_display_name_bilingual' not in row for rows in [source['channels']['small_ui'], source['channels']['notifications'], config['entries']] for row in rows)
for entry in config['entries']:
    original_file = {'General':'Plugin.cs', 'Moving areas':'AreaMover.cs', 'Hideout performance':'Performance.cs'}[entry['section']]
    text = original[original_file]
    assert f'"{entry["section"]}", "{entry["key"]}"' in text
    assert entry['source_description'] in text
    assert entry['source_display_name']==entry['key']

# Small, deliberately independent Python implementation of TextRules' ordered
# matching to find source/placeholder mistakes. Does not execute the C# engine.
def change(text, rows):
    for row in rows:
        mode, source, translation = row['match_mode'], row['source'], row['translation']
        if mode=='exact':
            if text==source: text=translation
        elif mode=='segment':
            text=text.replace(source,translation)
        else:
            if mode=='regex_segment':
                pattern=re.sub(r'\(\?<([A-Za-z][A-Za-z0-9_]*)>', r'(?P<\1>', source)
                group_names=re.compile(pattern).groupindex
                match=re.search(pattern,text,re.S)
                if not match: continue
                replace=translation
                for name in group_names: replace=replace.replace('{'+name+'}',match.group(name))
                text=text[:match.start()]+replace+text[match.end():]
            else:
                offset=0; pattern=''; mapping={}
                for m in re.finditer(r'\{([A-Za-z_][A-Za-z0-9_]*)\}',source):
                    pattern+=re.escape(source[offset:m.start()])
                    name=m.group(1)
                    if name not in mapping: mapping[name]='p'+str(len(mapping))
                    pattern+='(?P<'+mapping[name]+'>.+?)'
                    offset=m.end()
                pattern+=re.escape(source[offset:])
                if mode=='template':pattern=r'\A'+pattern+r'\Z'
                match=re.search(pattern,text,re.S)
                if not match:continue
                replace=translation
                for name,g in mapping.items():replace=replace.replace('{'+name+'}',match.group(g))
                text=text[:match.start()]+replace+text[match.end():]
    return text

ui=source['channels']['small_ui']; notifications=source['channels']['notifications']
expect_ui={
    'Build Annex corridor':'별관 복도 건설',
    'Build Annex south room':'별관 남쪽 방 건설',
    'Open':'열기','Close':'닫기','Breach':'강제 개방',
    'Annex corridor: being built, 1 h 00 min left':'별관 복도: 건설 중, 1시간 00분 남음',
    'Locked: Build the Annex corridor first':'잠금: 먼저 별관 복도 건설을 완료해야 합니다.',
    'Build time: 30 s':'건설 시간: 30초',
    '<b>MOVING REST SPACE</b>\nClick to put it down · R to turn (Shift+R: a little) · Right-click to cancel · Backspace: back where the game has it':
      '<b>REST SPACE 이동 중</b>\n클릭: 내려놓기 · R: 회전(Shift+R: 조금씩) · 우클릭: 취소 · Backspace: 게임 기본 위치로 복귀',
    '1 h 03 min':'1시간 03분',
    'A new unregistered action':'A new unregistered action',
}
for src,expected in expect_ui.items():
    actual=change(src,ui)
    assert actual==expected, f'UI expected {expected!r}, got {actual!r}, from {src!r}'
expect_notifications={
    'Building Annex corridor: ready in 1 h 00 min.':'별관 복도 건설을 시작했습니다. 완료까지 1시간 00분 남았습니다.',
    'Annex south room is ready.':'별관 남쪽 방 건설이 완료되었습니다.',
    "Couldn't start building Annex north room (see the log).":'별관 북쪽 방 건설을 시작하지 못했습니다(로그를 확인하세요).',
    'You don\'t have everything it needs in your stash.':'보관함에 건설에 필요한 재료가 부족합니다.',
    'That room isn\'t built yet.':'해당 방은 아직 건설되지 않았습니다.',
    'REST SPACE stays where it is (it holds up other things).':'REST SPACE: 다른 시설을 지탱하고 있어 이동할 수 없습니다.',
    "Kennel can't go there: too close to wall":'Kennel: 이 위치에 배치할 수 없습니다. 사유: too close to wall',
    'Build the Annex corridor first':'먼저 별관 복도 건설을 완료해야 합니다.',
    'Requires EmergencyWall level 6':'비상벽 시설 6레벨이 필요합니다.',
    'An unrelated mod notification':'An unrelated mod notification',
}
for src, expected in expect_notifications.items():
    actual=change(src,notifications)
    assert actual==expected, f'notice expected {expected!r}, got {actual!r}, from {src!r}'
print('PASS: source signature and loader scopes, 6 F12 source guards, 3 lifecycle registrations,',len(expect_ui),'UI samples,',len(expect_notifications),'notice samples')
