"""R002 0.1.1 F12 source/profile and prior-cumulative regression (static, not game)."""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT/'config-ui/com.fontaine.spt-stance-overhaul.json'
SOURCE = ROOT/'docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip'


def bindings(src):
    vars_ = dict(re.findall(r'string\s+(\w+)\s*=\s*"([^"]+)"\s*;',src))
    pattern=re.compile(r'^\s*\w+\s*=\s*config\.Bind(?:<[^>]+>)?\(\s*(\w+)\s*,\s*"((?:\\.|[^"\\])*)".*?new ConfigDescription\("((?:\\.|[^"\\])*)"',re.M)
    return [(vars_[m.group(1)],m.group(2),m.group(3)) for m in pattern.finditer(src)]


def run(previous=None):
    with zipfile.ZipFile(SOURCE) as z:
        s=z.read('spt-stance-overhaul-0.1.1/src/PluginConfig.cs').decode('utf-8-sig')
        plugin=z.read('spt-stance-overhaul-0.1.1/src/Plugin.cs').decode('utf-8-sig')
    assert 'MOD_VERSION = "0.1.1"' in plugin and 'MOD_GUID = "com.fontaine.spt-stance-overhaul"' in plugin
    assert 'PluginConfig.InitConfigBindings(Config)' in plugin
    b=bindings(s)
    assert len(b)==250 and len(set((sect,key) for sect,key,_ in b))==250
    scope=b[:130]
    assert len(scope)==130 and len(b[77:130])==53
    assert sum(sect=='9. Active Aim.' for sect,key,desc in b[77:130])==27
    assert sum(sect=='10. High Ready.' for sect,key,desc in b[77:130])==26
    data=json.loads(PROFILE.read_text(encoding='utf-8'))
    assert data['plugin_guid']=='com.fontaine.spt-stance-overhaul'
    assert data['target_spt']=='4.1.6' and data['mod_version']=='0.1.1'
    entries=data['entries']; by_id={(e['section'],e['key']):e for e in entries}
    assert len(by_id)==len(entries)==241
    assert [(x['section'],x['key']) for x in entries[:130]]==[(sect,key) for sect,key,desc in scope]
    for section,key,desc in scope:
        e=by_id[(section,key)]
        assert e['source_display_name']==key
        assert e['source_description']==desc,(section,key)
        assert e['translation_display_name'].strip(),key
        assert (bool(e['translation_description'].strip()) == bool(desc)), key
        assert e['values']==[],key
        assert not any(k.endswith('_bilingual') for k in e)
    assert len(entries[130:])==111
    assert sum((section,key) in by_id for section,key,desc in b[130:])==0
    old_groups={'7. Active Aim','8. High Ready'}
    assert not any(e['section'] in old_groups for e in entries)
    cats={x['source']:x['translation'] for x in data['categories']}
    assert len(cats)==len(data['categories'])==16
    assert set(sect for sect,key,desc in scope).issubset(cats)
    assert cats['9. Active Aim.']=='9. 능동 조준'
    assert cats['10. High Ready.']=='10. 상향 대기'
    assert old_groups.isdisjoint(cats)
    assert by_id[('9. Active Aim.','Active Aim Stamina Rate')]['translation_display_name']=='능동 조준 팔 스태미나 소모 속도'
    assert by_id[('10. High Ready.','High Ready Stamina Rate')]['translation_display_name']=='상향 대기 팔 스태미나 회복률'
    assert '기본 단축키는 지정되지 않으며' in by_id[('9. Active Aim.','Active Aim Keybind')]['translation_description']
    assert '자세 선택 휠에서도 능동 조준을 선택할 수 있습니다' in by_id[('9. Active Aim.','Active Aim Keybind')]['translation_description']
    assert 'new KeyboardShortcut(KeyCode.Mouse3)' in s and 'Unbound By Default' in s
    for obsolete in ['Enable Alternative ADS','Enable Stance Stamina And Movement Effects','Idle Stam Drain Modifer']:
        assert obsolete not in {e['key'] for e in entries}
    if previous:
        with zipfile.ZipFile(previous) as z:
            before=json.loads(z.read('config-ui/com.fontaine.spt-stance-overhaul.json'))
        prev={e['key']:e for e in before['entries']}
        # R001's complete prior translation entries cannot be rewritten by R002
        assert data['entries'][:77]==before['entries'][:77]
        assert data['entries'][130:]==before['entries'][130:]
        assert data['categories'][:9]==before['categories'][:9]
        assert data['categories'][11:]==before['categories'][11:]
        changed=[key for section,key,desc in b[77:130] if any(
            by_id[(section,key)].get(field)!=prev[key].get(field)
            for field in ('translation_display_name','translation_description'))]
        assert set(changed)=={'Active Aim Keybind','Active Aim Stamina Rate',
            'Active Aim Transition From: Idle','Active Aim Transition To: Idle',
            'High Ready Transition From: Idle','High Ready Transition To: Idle'}
        assert len(prev)==241
    loader=(ROOT/'src/ConfigManagerProfiles.cs').read_text()
    hook=(ROOT/'src/ConfigurationManagerHooks.cs').read_text()
    for token in ('profiles.TryGetValue(source.plugin_guid, out var profile)',
        'string.Equals(x.section, source.section, StringComparison.Ordinal)',
        'string.Equals(x.key, source.key, StringComparison.Ordinal)',
        'string.Equals(entry.source_description, source.source_description, StringComparison.Ordinal)'):
        assert token in loader
    assert 'AfterBuildSettingList' in hook and 'profiles.Resolve(source)' in hook
    assert 'RefreshLanguage' in hook and 'Disable()' in hook
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        ver=[row for row in csv.DictReader(f) if row['profile_type']=='F12' and row['filename']=='com.fontaine.spt-stance-overhaul.json']
    assert len(ver)==1 and ver[0]['version']=='0.1.1'
    assert ver[0]['source_archive_sha256']==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert '130/250' in ver[0]['basis'] and '120개' in ver[0]['basis']
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text()
    assert '| com.fontaine.spt-stance-overhaul.json | 0.1.1 | spt-stance-overhaul-0.1.1.zip |' in ledger
    assert '130/250' in ledger
    assert '| Stance Overhaul | 0.1.1 |' in (ROOT/'note/번역지원모드목록.md').read_text()
    print('PASS R001 77 preserved + R002 53 precise 0.1.1 keys/descriptions in 11 sections; 2 new category names')
    print('PASS 6 reviewed Korean corrections, old unsupported groups removed, 111 future original translations preserved')
    print('PASS 130/250 current source matches; 120 remaining; version ledger/CSV/source zip match')
    print('WARNING upstream Active Aim Keybind English states unbound, code sets Mouse3; discrepancy recorded')
    print('LIMIT C# compile, actual F12 display, user game settings, hotkeys and SPT in-game not executed')

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--previous',type=Path)
    run(a.parse_args().previous)
