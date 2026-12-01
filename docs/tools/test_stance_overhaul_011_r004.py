"""R004 Stance Overhaul 0.1.1: exact 250-source F12 translation and prior cumulative protection.

Checks static source/profile contract only. Does not execute the game/UI/loader DLL.
"""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'config-ui/com.fontaine.spt-stance-overhaul.json'
SOURCE = ROOT / 'docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip'
ENUM_TRANSLATIONS = {
    'None': '없음', 'HighReady': '상향 대기', 'LowReady': '하향 대기',
    'ActiveAim': '능동 조준', 'ShortStock': '단축 견착',
    'Patrol': '순찰 자세', 'LeftShoulder': '왼쪽 어깨 견착',
}
SECTION_COUNTS = {
    '13. Patrol Stance.': 26,
    '14. Left Shoulder.': 23,
    '15. Pistol Stance.': 13,
    '16. Stance Selection Wheel.': 8,
}
NEW_KEYS = {
    'Patrol Search Speed Bonus', 'Stance Selection Wheel Keybind',
    'Stance Selection Wheel Sensitivity', 'Up Slice Stance',
    'Upper Left Slice Stance', 'Lower Left Slice Stance',
    'Down Slice Stance', 'Upper Right Slice Stance',
    'Lower Right Slice Stance',
}
CHANGED_WORDING = {
    'Patrol Transition From: Idle', 'Patrol Transition To: Idle',
    'Left Shoulder Transition From: Idle', 'Left Shoulder Transition To: Idle',
    'Pistol Transition From: Idle', 'Pistol Transition To: Idle',
    'Left Shoulder Stamina Rate', 'Pistol Enter Walk Speed Modifier',
    'Pistol Enter Sprint Accel Modifier', 'Pistol Enter Hipfire Bonus',
    'Pistol Speed Modifier', 'Pistol Chamber Reload Speed Modifier',
}


def binding_rows(source):
    section_vars = dict(re.findall(r'string\s+(\w+)\s*=\s*"([^"]+)"\s*;', source))
    expr = re.compile(r'^\s*\w+\s*=\s*config\.Bind(?:<[^>]+>)?\(\s*(\w+)\s*,\s*"((?:\\.|[^"\\])*)".*?new ConfigDescription\("((?:\\.|[^"\\])*)"', re.M)
    return [(section_vars[m.group(1)],m.group(2),m.group(3)) for m in expr.finditer(source)]


def validate(previous):
    with zipfile.ZipFile(SOURCE) as z:
        source = z.read('spt-stance-overhaul-0.1.1/src/PluginConfig.cs').decode('utf-8-sig')
        plugin = z.read('spt-stance-overhaul-0.1.1/src/Plugin.cs').decode('utf-8-sig')
        enum = z.read('spt-stance-overhaul-0.1.1/src/Enums/EWheelStance.cs').decode('utf-8-sig')
        left_stance = z.read('spt-stance-overhaul-0.1.1/src/Stances/LeftShoulder.cs').decode('utf-8-sig')
    assert 'MOD_VERSION = "0.1.1"' in plugin and 'MOD_GUID = "com.fontaine.spt-stance-overhaul"' in plugin
    assert 'PluginConfig.InitConfigBindings(Config)' in plugin
    upstream = binding_rows(source)
    assert len(upstream)==250 and len(set((s,k) for s,k,d in upstream))==250
    assert Counter(s for s,k,d in upstream[180:]) == SECTION_COUNTS
    assert all(re.search(r'\b' + re.escape(val) + r'\b',enum) for val in ENUM_TRANSLATIONS)
    assert 'EStanceStaminaType.Drain' in left_stance, 'Left Shoulder rate is drain, not regeneration'

    with zipfile.ZipFile(previous) as z:
        before = json.loads(z.read('config-ui/com.fontaine.spt-stance-overhaul.json'))
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    assert data['schema_version']==1 and data['target_spt']=='4.1.6'
    assert data['plugin_guid']=='com.fontaine.spt-stance-overhaul' and data['mod_version']=='0.1.1'
    assert len(before['entries'])==241 and len(before['categories'])==16
    assert len(data['entries'])==250 and len(data['categories'])==17
    assert data['entries'][:180] == before['entries'][:180], 'R001~R003 changes are forbidden'
    assert data['categories'][:13] == before['categories'][:13]
    assert [(e['section'],e['key'],e['source_description']) for e in data['entries']]==upstream
    assert set(s for s,k,d in upstream)==set(c['source'] for c in data['categories'])
    assert len({c['source'] for c in data['categories']})==17
    assert data['categories'][13:]==[
        {'source':'13. Patrol Stance.','translation':'13. 순찰 자세'},
        {'source':'14. Left Shoulder.','translation':'14. 왼쪽 견착'},
        {'source':'15. Pistol Stance.','translation':'15. 권총 자세'},
        {'source':'16. Stance Selection Wheel.','translation':'16. 자세 선택 휠'},
    ]
    prior={e['key']:e for e in before['entries'][180:]}
    assert len(prior)==61 and set(k for s,k,d in upstream[180:])-set(prior)==NEW_KEYS
    seen_edits=set()
    for e in data['entries'][180:]:
        key=e['key']
        assert e['source_display_name']==key
        assert e['translation_display_name'].strip()
        assert bool(e['source_description']) == bool(e['translation_description'].strip())
        assert not any(k.endswith('_bilingual') for k in e)
        if key in prior:
            old=prior[key]
            assert set(e)==set(old), key
            assert e['source_display_name']==old['source_display_name']
            assert e['source_description']==old['source_description']
            assert e['values']==old['values']
            different={k for k in ('translation_display_name','translation_description') if old[k]!=e[k]}
            if different:seen_edits.add(key)
        if e['section']=='16. Stance Selection Wheel.' and key.endswith('Slice Stance'):
            assert {v['source']:v['translation'] for v in e['values']}==ENUM_TRANSLATIONS,key
        else:
            assert e['values']==[],key
    assert seen_edits==CHANGED_WORDING,(seen_edits-CHANGED_WORDING,CHANGED_WORDING-seen_edits)
    lookup={x['key']:x for x in data['entries']}
    assert '소모' in lookup['Left Shoulder Stamina Rate']['translation_display_name']
    assert '소모' in lookup['Left Shoulder Stamina Rate']['translation_description']
    assert '0.25' in lookup['Patrol Search Speed Bonus']['translation_description']
    assert '1.25배' in lookup['Patrol Search Speed Bonus']['translation_description']
    assert '권총' in lookup['Stance Selection Wheel Keybind']['translation_description']
    assert '우선' in lookup['Stance Selection Wheel Keybind']['translation_description']
    assert '다음' in lookup['Upper Left Slice Stance']['translation_description']
    assert 'Mouse4' in source and 'StanceSelectorKeybind = config.Bind' in source
    for e in data['entries']:
        if e['source_description']=='':assert e['translation_description']==''

    loader=(ROOT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8')
    hook=(ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
    for token in ('profiles.TryGetValue(source.plugin_guid, out var profile)',
                  'string.Equals(x.section, source.section, StringComparison.Ordinal)',
                  'string.Equals(x.key, source.key, StringComparison.Ordinal)',
                  'string.Equals(entry.source_description, source.source_description, StringComparison.Ordinal)',
                  'internal string ResolveValue(ConfigUiSource source, object rawValue, string renderedSource)',
                  'string.Equals(x.source, rawText, StringComparison.Ordinal)'):
        assert token in loader,token
    for token in ('AfterBuildSettingList','AfterObjectToGuiContent','RefreshLanguage','Disable()',
                  'profiles.ResolveValue(activeValueSource, __0, sourceText)'):
        assert token in hook,token

    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        records=[x for x in csv.DictReader(f) if x['profile_type']=='F12' and x['filename']=='com.fontaine.spt-stance-overhaul.json']
    assert len(records)==1 and records[0]['version']=='0.1.1'
    assert records[0]['source_archive_sha256']==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert '250/250' in records[0]['basis'] and '17/17' in records[0]['basis']
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8')
    assert '| com.fontaine.spt-stance-overhaul.json | 0.1.1 | spt-stance-overhaul-0.1.1.zip |' in ledger
    assert '250/250' in ledger
    assert '| Stance Overhaul | 0.1.1 |' in (ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    print('PASS source 250/250 exact section/key/description, all 17 categories')
    print('PASS R001/R002/R003 180 entries and 13 categories preserved byte-equivalent after JSON parse')
    print('PASS R004 61 legacy moved, 9 new, 12 Korean wording corrections')
    print('PASS selection wheel 7 enum display values x 6 slices; source enum values unchanged')
    print('PASS version JSON/ledger/CSV/source archive SHA and static loader binding')
    print('LIMIT F12 Unity rendering, saved enum values, language switching, compiled DLL and game not executed')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--previous',required=True,type=Path)
    validate(p.parse_args().previous)
