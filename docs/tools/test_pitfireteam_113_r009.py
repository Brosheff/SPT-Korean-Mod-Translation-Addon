#!/usr/bin/env python3
"""Scoped PitFireTeam 1.1.3 fallback text static contract (not an in-game test)."""
import argparse
import json
import hashlib
import re
from pathlib import Path
from zipfile import ZipFile

SOURCES = {
    'missing profile equipment, stash, or inventory controller': '프로필 장비, 보관함 또는 인벤토리 컨트롤러가 없습니다.',
    'ItemUiContext.Instance is null': '아이템 UI 컨텍스트를 사용할 수 없습니다.',
    'failed to create local editor inventory': '로컬 장비 편집용 인벤토리를 생성하지 못했습니다.',
}
ORIG = 'SPT-PitFireTeam-1.1.3/client/Patches/OtherPlayerProfileScreenPatch.LoadoutUi.cs'


def check(root: Path, original: Path, previous: Path | None):
    with ZipFile(original) as z:
        code = z.read(ORIG).decode('utf-8-sig')
    assert re.search(r'private static void CreateLoadoutEditorFallbackText\s*\(\s*Transform parent,\s*string name,\s*string body\s*\)', code)
    assert re.search(r'private static void CreateLoadoutEditorFallbackText[\s\S]*?CreateOverlayText\s*\(\s*name,\s*parent,',code)
    assert re.search(r'CustomTextMeshProUGUI label[\s\S]{0,120}label\.text\s*=\s*text;',code)
    assert 'string.Format(GetSocialUiText("PlayerStashPlaceholder"), missingReason)' in code
    assert 'string.Format(GetSocialUiText("BotInventoryPlaceholder"), reason)' in code
    for source in SOURCES:
        assert ('"' + source + '"') in code, source
    for k in ('pitFireTeam_PlayerStashFallback','pitFireTeam_BotInventoryFallback'):
        assert '"'+k+'"' in code

    profile = json.loads((root/'translations/PIT Fireteam.json').read_text(encoding='utf8'))
    assert profile['mod_id']=='pitfireteam.trader.locale' and profile['mod_version']=='1.1.3'
    rules = profile['channels']['small_ui']
    for i,(source,translation) in enumerate(SOURCES.items(),1):
        selected=[x for x in rules if x['id']==f'pit.ui.loadout.fallback.reason.{i:02}']
        assert len(selected)==1 and selected[0]['source']==source and selected[0]['translation']==translation and selected[0]['match_mode']=='exact'
        for template in ('복제된 보관함 화면을 불러오지 못했습니다.\n{0}', '복제된 분대원 인벤토리를 불러오지 못했습니다.\n{0}'):
            expected=template.format(source)
            translated=expected[:-len(source)]+translation
            assert translated==template.format(translation)
    assert len({r['id'] for r in rules})==len(rules)
    for fn in ('kren.json','krx.json'):
        native=json.loads((root/'native-locales/pitfireteam'/fn).read_text('utf8'))
        serialized=json.dumps(native,ensure_ascii=False)
        for k in ('PlayerStashPlaceholder','BotInventoryPlaceholder'):
            assert k in serialized
    source=(root/'src/PitFireTeamLoadoutFallbackHooks.cs').read_text('utf8')
    for clause in ('pitTeam.Patches.OtherPlayerProfileScreenPatch','CreateLoadoutEditorFallbackText',
                   'typeof(Transform), typeof(string), typeof(string)',
                   'BindingFlags.Static | BindingFlags.NonPublic', 'method.ReturnType != typeof(void)',
                   'pitFireTeam_PlayerStashFallback','pitFireTeam_BotInventoryFallback',
                   'LocaleMode.IsKoreanCulture(culture)', 'data.Translate(ProfileId, Channel, source, culture)',
                   '__2.EndsWith(source, StringComparison.Ordinal)', 'BeforeFallback(string __1, ref string __2)',
                   '__2 = __2.Substring(0, __2.Length - source.Length) + localized;'):
        assert clause in source,clause
    assert 'return false' not in source
    plugin=(root/'src/Plugin.cs').read_text('utf8')
    for term in ('PitFireTeamLoadoutFallbackHooks.Enable','PitFireTeamLoadoutFallbackHooks.Disable',
                 'pitFireTeamFallbackHarmony?.UnpatchSelf()', 'pitFireTeamFallbackPending'):
        assert term in plugin
    assert plugin.count('PitFireTeamLoadoutFallbackHooks.Enable')==2
    assert plugin.count('PitFireTeamLoadoutFallbackHooks.Disable')==3
    for json_path, v in [('config-ui/xyz.pit.fireteam.json','1.1.3'),('translations/PIT Fireteam Going Rogue.json','1.0.1')]:
        assert json.loads((root/json_path).read_text('utf8'))['mod_version']==v
    if previous:
        with ZipFile(previous) as z:
            protected=[]
            for f in z.namelist():
                if '/' not in f or not f.startswith(('src/','server-src/','build/','translations/','config-ui/','native-locales/','contract-locales/')):continue
                if f.endswith('/') or any(x in ('bin','obj','__pycache__') for x in f.split('/')):continue
                protected.append(f)
            changed=[]
            for f in protected:
                after=(root/f).read_bytes()
                if after != z.read(f): changed.append(f)
            assert set(changed)=={'src/Plugin.cs','translations/PIT Fireteam.json'}, changed
    print('PASS R009: three original-confirmed TMP fallback reasons; 2 panel display contexts; exact-only Korean rules, registration/lifecycle; prior protected code/data preserved')
    print('UNVERIFIED: repair IResult final EFT rendering; actual Harmony installation/game client; web editor Korean and remaining candidate survey')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--previous',type=Path)
    args=parser.parse_args()
    check(Path(__file__).resolve().parents[2],args.original,args.previous)
