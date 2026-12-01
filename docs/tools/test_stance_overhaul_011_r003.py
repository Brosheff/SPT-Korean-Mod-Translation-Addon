"""R003: 0.1.1 F12 source/version and previous cumulative data regression (static)."""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT/'docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip'
PROFILE = ROOT/'config-ui/com.fontaine.spt-stance-overhaul.json'
CORRECTIONS = {
    'Low Ready Transition From: Idle': '이전 자세가 없는 기본 상태에서 하향 대기로 전환하는 속도입니다.',
    'Low Ready Transition To: Idle': '다음 자세로 전환하지 않고 하향 대기에서 기본 자세로 복귀하는 속도입니다.',
    'Short-Stock Transition From: Idle': '이전 자세가 없는 기본 상태에서 단축 견착으로 전환하는 속도입니다.',
    'Short-Stock Transition To: Idle': '다음 자세로 전환하지 않고 단축 견착에서 기본 자세로 복귀하는 속도입니다.',
}


def upstream_bindings(src):
    sections = dict(re.findall(r'string\s+(\w+)\s*=\s*"([^"]+)"\s*;', src))
    pat = re.compile(r'^\s*\w+\s*=\s*config\.Bind(?:<[^>]+>)?\(\s*(\w+)\s*,\s*"((?:\\.|[^"\\])*)".*?new ConfigDescription\("((?:\\.|[^"\\])*)"', re.M)
    return [(sections[m.group(1)], m.group(2), m.group(3)) for m in pat.finditer(src)]


def validate(previous):
    with zipfile.ZipFile(SOURCE) as z:
        src = z.read('spt-stance-overhaul-0.1.1/src/PluginConfig.cs').decode('utf-8-sig')
        plugin = z.read('spt-stance-overhaul-0.1.1/src/Plugin.cs').decode('utf-8-sig')
    assert 'MOD_VERSION = "0.1.1"' in plugin and 'MOD_GUID = "com.fontaine.spt-stance-overhaul"' in plugin
    assert 'PluginConfig.InitConfigBindings(Config)' in plugin
    upstream = upstream_bindings(src)
    assert len(upstream) == len(set((s,k) for s,k,_ in upstream)) == 250
    assert [sum(1 for s,_,_ in upstream[130:180] if s==section) for section in ('11. Low Ready.','12. Short-Stocking.')]==[26,24]
    with zipfile.ZipFile(previous) as z:
        before = json.loads(z.read('config-ui/com.fontaine.spt-stance-overhaul.json'))
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    assert data['plugin_guid'] == 'com.fontaine.spt-stance-overhaul'
    assert data['target_spt'] == '4.1.6' and data['mod_version'] == '0.1.1'
    e = data['entries']
    assert len(e) == len(before['entries']) == 241
    assert e[:130] == before['entries'][:130], 'R001/R002 130 records must be preserved'
    assert e[180:] == before['entries'][180:], 'R004 legacy 61 records must be preserved'
    assert len(e[130:180])==50
    assert [(x['section'],x['key']) for x in e[:180]] == [(s,k) for s,k,_ in upstream[:180]]
    assert all(x['values']==[] for x in e)
    assert len(set((x['section'],x['key']) for x in e)) == len(e)
    legacy={x['key']:x for x in before['entries'][130:180]}
    changes=[]
    for (s,k,desc),item in zip(upstream[130:180],e[130:180]):
        previous_item=legacy[k]
        assert item['section']==s and item['key']==k
        assert item['source_display_name']==k and item['source_description']==desc
        assert previous_item['source_description']==desc
        assert item['translation_display_name']==previous_item['translation_display_name']
        assert item['translation_display_name'].strip()
        assert bool(item['translation_description'].strip())==bool(desc)
        assert set(item)==set(previous_item)
        for key in item:
            if key not in {'section','translation_description'}:
                assert item[key]==previous_item[key],(k,key)
        if item['translation_description'] != previous_item['translation_description']:
            assert item['translation_description']==CORRECTIONS[k]
            changes.append(k)
    assert set(changes)==set(CORRECTIONS)
    old_categories = before['categories']; cats=data['categories']
    assert len(cats)==len(old_categories)==16
    assert cats[:11]==old_categories[:11] and cats[13:]==old_categories[13:]
    assert cats[11:13]==[{'source':'11. Low Ready.','translation':'11. 하향 대기'},
                          {'source':'12. Short-Stocking.','translation':'12. 단축 견착'}]
    assert len(set(x['source'] for x in cats)) == len(cats)
    assert {s for s,_,_ in upstream[:180]}.issubset({x['source'] for x in cats})
    assert sum((s,k) in {(x['section'],x['key']) for x in e} for s,k,d in upstream)==180
    # Reminder: source guards and F12 metadata must be preserved; values/keys untouched.
    loader=(ROOT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8')
    hook=(ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
    for token in ['profiles.TryGetValue(source.plugin_guid, out var profile)',
                  'string.Equals(x.section, source.section, StringComparison.Ordinal)',
                  'string.Equals(x.key, source.key, StringComparison.Ordinal)',
                  'string.Equals(entry.source_description, source.source_description, StringComparison.Ordinal)']:
        assert token in loader
    assert 'AfterBuildSettingList' in hook and 'profiles.Resolve(source)' in hook
    assert 'RefreshLanguage' in hook and 'Disable()' in hook
    csvpath=ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with csvpath.open(encoding='utf-8-sig', newline='') as f:
        v=[x for x in csv.DictReader(f) if x['profile_type']=='F12' and x['filename']=='com.fontaine.spt-stance-overhaul.json']
    assert len(v)==1 and v[0]['version']=='0.1.1'
    assert v[0]['source_archive_sha256']==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert '180/250' in v[0]['basis'] and '70개' in v[0]['basis']
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8')
    assert '| com.fontaine.spt-stance-overhaul.json | 0.1.1 | spt-stance-overhaul-0.1.1.zip |' in ledger
    assert '180/250' in ledger
    assert '| Stance Overhaul | 0.1.1 |' in (ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    print('PASS R003 50 exact original keys/descriptions (26 Low Ready + 24 Short-Stocking)')
    print('PASS R001/R002 130 entries, R004 pending 61 old entries, 14 other categories untouched')
    print('PASS 2 updated categories, 4 independently checked Korean transitions, 180/250 source match')
    print('PASS version CSV/ledger/JSON and source SHA; F12 loader/source contract static')
    print('LIMIT actual C# build, F12 UI, language switching and SPT 4.1.6 gameplay not run')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--previous',type=Path,required=True)
    args=p.parse_args()
    validate(args.previous)
