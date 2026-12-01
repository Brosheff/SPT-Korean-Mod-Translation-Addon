"""R001 static source/display contract. Does not execute the game or C# hooks."""
import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip'
PROFILE=ROOT/'config-ui/com.fontaine.spt-stance-overhaul.json'


def extract_bindings(src):
    variables=dict(re.findall(r'string\s+(\w+)\s*=\s*"([^"]+)"\s*;',src))
    patt=re.compile(r'^\s*\w+\s*=\s*config\.Bind(?:<[^>]+>)?\(\s*(\w+)\s*,\s*"((?:\\.|[^"\\])*)".*?new ConfigDescription\("((?:\\.|[^"\\])*)"',re.M)
    entries=[]
    for m in patt.finditer(src):
        section,key,description=m.groups()
        assert section in variables,section
        entries.append((variables[section],key,description))
    return entries,variables


def run(previous=None):
    with zipfile.ZipFile(SOURCE) as z:
        files=z.namelist()
        prefix='spt-stance-overhaul-0.1.1/'
        assert len([x for x in files if x.endswith('.cs')])==52
        src=z.read(prefix+'src/PluginConfig.cs').decode('utf-8-sig')
        plugin=z.read(prefix+'src/Plugin.cs').decode('utf-8-sig')
    assert 'MOD_VERSION = "0.1.1"' in plugin and 'MOD_GUID = "com.fontaine.spt-stance-overhaul"' in plugin
    assert 'PluginConfig.InitConfigBindings(Config)' in plugin
    bindings,sections=extract_bindings(src)
    assert len(bindings)==250 and len(set((s,k) for s,k,d in bindings))==250
    assert len(sections)==17
    required=bindings[:77]
    assert len(set(s for s,k,d in required))==9
    data=json.loads(PROFILE.read_text())
    assert data['mod_version']=='0.1.1' and data['plugin_guid']=='com.fontaine.spt-stance-overhaul'
    assert data['target_spt']=='4.1.6'
    by_id={(r['section'],r['key']):r for r in data['entries']}
    assert len(by_id)==len(data['entries'])==241
    for section,key,desc in required:
        assert (section,key) in by_id,(section,key)
        row=by_id[(section,key)]
        assert row['source_display_name']==key
        assert row['source_description']==desc,(section,key)
        assert row['translation_display_name'].strip(), key
        assert row['translation_description'].strip() if desc else row['translation_description']=='',key
        assert row['values']==[]
        assert not any(k.endswith('_bilingual') for k in row)
    assert sum((section,key) in by_id for section,key,desc in bindings[77:])==0,'Unreviewed 0.1.1 settings must not masquerade as applied'
    assert len([e for e in data['entries'] if e['section'] in ['7. Active Aim','8. High Ready','9. Low Ready','10. Short-Stocking','11. Patrol Stance','12. Left Shoulder','13. Pistol Stance']])==164
    cats={c['source']:c['translation'] for c in data['categories']}
    assert len(cats)==len(data['categories'])==16
    assert set(s for s,k,d in required).issubset(cats)
    for key in ['Enable Alternative ADS','Enable Stance Stamina And Movement Effects','Idle Stam Drain Modifer']:
        assert not any(e['key']==key for e in data['entries']),'Obsolete upstream key left behind: '+key
    if previous:
        with zipfile.ZipFile(previous) as z:
            before=json.loads(z.read('config-ui/com.fontaine.spt-stance-overhaul.json'))
        old={e['key']:e for e in before['entries']}
        reused=[(s,k,d) for s,k,d in required if k in old]
        assert len(reused)==62
        for s,k,d in reused:
            now=by_id[(s,k)]
            for fld in ('translation_display_name','translation_description','source_description','values'):
                assert now[fld]==old[k][fld],(k,fld)
        remaining={k:v for k,v in old.items() if k not in [x[1] for x in required] and k not in ['Enable Alternative ADS','Enable Stance Stamina And Movement Effects','Idle Stam Drain Modifer']}
        assert len(remaining)==164
        for v in remaining.values(): assert v in data['entries'],v['key']
    loader=(ROOT/'src/ConfigManagerProfiles.cs').read_text()
    renderer=(ROOT/'src/ConfigurationManagerHooks.cs').read_text()
    assert 'profiles.TryGetValue(source.plugin_guid, out var profile)' in loader
    assert 'string.Equals(x.section, source.section, StringComparison.Ordinal)' in loader
    assert 'string.Equals(x.key, source.key, StringComparison.Ordinal)' in loader
    assert 'string.Equals(entry.source_description, source.source_description, StringComparison.Ordinal)' in loader
    assert 'AfterBuildSettingList' in renderer and 'profiles.Resolve(source)' in renderer
    assert 'RefreshLanguage' in renderer and 'Disable()' in renderer
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text()
    assert '| com.fontaine.spt-stance-overhaul.json | 0.1.1 | spt-stance-overhaul-0.1.1.zip |' in ledger
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        ver=[x for x in csv.DictReader(f) if x['filename']=='com.fontaine.spt-stance-overhaul.json']
    assert len(ver)==1
    assert ver[0]['version']=='0.1.1' and ver[0]['source_archive_sha256']==hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert ver[0]['checked_on']=='2026-11-26'
    assert '| Stance Overhaul | 0.1.1 |' in (ROOT/'note/번역지원모드목록.md').read_text()
    print('PASS 77 settings/9 groups exact 0.1.1 source, 15 new+62 reused, 164 pending preserved; 3 obsolete keys removed')
    print('PASS existing F12 hook source guard, version evidence, JSON structure, baseline translation comparison' if previous else 'PASS existing F12 hook source guard, version evidence, JSON structure; prior ZIP not compared')
    print('LIMIT: C# compilation, ConfigurationManager rendering, game controls and UI untested')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--previous',type=Path)
    run(p.parse_args().previous)
