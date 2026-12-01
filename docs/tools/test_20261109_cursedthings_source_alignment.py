"""Independent static source/display guard for Cursed Things 0.1.0.

The original is a byte-preserved reference snapshot under docs/reference-data.
This test does not assert that the missing WTT/prefab runtime has been executed.
"""
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[2]
ORIG=ROOT/'docs/reference-data/20261109_CursedThings_010'
def read_json(p):return json.loads(p.read_text(encoding='utf-8'))
def verify(original_locale=None, f12_profile=None):
    items={}
    for file in sorted((ORIG/'Server/db/CustomItems').glob('*.json')):
        for item_id, data in read_json(file).items():
            assert item_id not in items
            items[item_id]=data['locales']['en']
    assert len(items)==11, f'item count {len(items)}'
    original={item_id+' '+field:value for item_id,data in items.items() for attr,field in [('name','Name'),('shortName','ShortName'),('description','Description')] for value in [data[attr]]}
    assert len(original)==33
    tr=original_locale if original_locale is not None else read_json(ROOT/'translations/CursedThings.json')
    assert tr['mod_id']=='viniHNS.CursedThings' and tr['mod_version']=='0.1.0' and tr['target_spt']=='4.1.6'
    rows=tr['channels']['locale']
    assert len(rows)==33
    actual={r['key']:r for r in rows}
    assert len(actual)==33 and actual.keys()==original.keys()
    assert rows[0]['match_mode']=='item_decorated'
    for k,v in original.items():
        row=actual[k];assert row['source']==v, ('incorrect source',k)
        assert row['translation'].strip(),('missing translation',k)
        if k.endswith(' Description'):assert row['display_type']=='item_description'
        if k.endswith(' Name'):assert row['display_type']=='item_name'
        assert not ('\n(Cursed Things)' in row['translation'] or row['translation'].startswith('[')), ('incorrect manually-decorated item string',k)
    client=(ORIG/'Client/Plugin.cs').read_text(encoding='utf-8')
    assert '[BepInPlugin("viniHNS.CursedThings", "CursedThings", "0.1.0")]' in client
    regexp=r'Config\.Bind\(\s*"([^"]+)",\s*"([^"]+)",\s*(?:true|false|[0-9.]+f|NukeEffectsQuality\.High)\s*,\s*new ConfigDescription\("([^"]+)"'
    original_bind=re.findall(regexp,client)
    assert len(original_bind)==14
    names={(sec,name):desc for sec,name,desc in original_bind}
    assert len(names)==14
    assert '"Defaults Version"' in client and 'Browsable = false' in client
    f12=f12_profile if f12_profile is not None else read_json(ROOT/'config-ui/viniHNS.CursedThings.json')
    assert f12['plugin_guid']=='viniHNS.CursedThings' and f12['mod_version']=='0.1.0' and f12['target_spt']=='4.1.6'
    entries=f12['entries']; assert len(entries)==14
    got={(e['section'],e['key']):e for e in entries}
    assert got.keys()==names.keys()
    for k,src in names.items():
        e=got[k]
        assert e['source_display_name']==k[1] and e['source_description']==src,('source description mismatch',k)
        assert e['translation_display_name'].strip() and e['translation_description'].strip()
        if k[1]=='Effects Quality':assert {v['source']:v['translation'] for v in e['values']} == {'High':'높음','Low':'낮음'}
        else:assert not e['values']
    assert {c['source']:c['translation'] for c in f12['categories']} == {'BFR .50 BMG':'BFR .50 BMG','Nuclear Grenade':'핵 수류탄'}
    enum=(ORIG/'Client/Nuke/NukeFxLoader.cs').read_text(encoding='utf-8')
    assert re.search(r'enum\s+NukeEffectsQuality\s*{[^}]*\bHigh\s*,\s*Low\s*,?',enum,re.S), 'Enum changed'
    presets={}
    for p in (ORIG/'Server/db/weaponPresets/GlobalPresets').glob('*.json'):
        presets.update({key: value['_name'] for key,value in read_json(p).items()})
    en=read_json(ORIG/'Server/db/CustomLocales/en.json')
    assert len(presets)==3 and presets.keys()==en.keys() and all(value=='' for value in en.values()),'preset source contract changed; re-evaluate plan'
    assert not (presets.keys() & {k.split(' ')[0] for k in actual}), 'unknown preset locale binding present'
    server=(ORIG/'Server/Mod.cs').read_text(encoding='utf-8')
    methods=['CreateCustomBuffs','CreateCustomItems','CreateCustomWeaponPresets','CreateCustomLocales','CreateCustomAssortSchemes']
    positions=[server.index(name) for name in methods]
    assert positions==sorted(positions), 'server registration order changed'
    return {'item_ids':len(items),'item_locale_rows':len(rows),'f12_entries':len(entries),'f12_options':2,'preset_unverified':len(presets)}
if __name__=='__main__':
    result=verify()
    # Intentional negative tests: guard must reject a missing row and a wrong source.
    tr=read_json(ROOT/'translations/CursedThings.json');tr['channels']['locale'].pop()
    try:verify(original_locale=tr)
    except AssertionError:pass
    else:raise AssertionError('missing-row negative check did not fail')
    f12=read_json(ROOT/'config-ui/viniHNS.CursedThings.json');f12['entries'][0]['source_description']='changed description'
    try:verify(f12_profile=f12)
    except AssertionError:pass
    else:raise AssertionError('source-description negative check did not fail')
    print('PASS: static original source, 11 item IDs/33 fields, 14 F12 items, options, 3 empty preset locales, 2 negative controls; runtime unverified',result)
