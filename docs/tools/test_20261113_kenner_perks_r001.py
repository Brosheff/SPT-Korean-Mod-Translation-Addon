"""Static R001 provenance and exact-key audit for Dr K's Perk Beverages 0.1.0.

Usage: python -B docs/tools/test_20261113_kenner_perks_r001.py --original <unpacked-mod-dir> --previous <R006-addon.zip>
The check does not build, launch SPT, or prove GUI rendering.
"""
import argparse
import csv
import json
import re
import zipfile
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--original', type=Path, required=True)
p.add_argument('--previous', type=Path, required=True)
p.add_argument('--allow-perk-r002', action='store_true', help='allow only the audited R002 settings display hook addition')
a=p.parse_args()
root=Path(__file__).resolve().parents[2]
source=lambda f:f.read_text(encoding='utf-8-sig')
server=source(a.original/'server/PerkItems.cs')
plugin=source(a.original/'src/PerkPlugin.cs')
locale=json.loads(source(root/'translations/Dr Ks Perk Beverages.json'))
config=json.loads(source(root/'config-ui/com.kennerz.perkbeverages.json'))
assert locale['target_spt']==config['target_spt']=='4.1.6'
assert locale['mod_id']==config['plugin_guid']=='com.kennerz.perkbeverages'
assert locale['mod_version']==config['mod_version']=='0.1.0'
assert 'com.kennerz.perkbeverages' in plugin
assert 'PluginVersion = "0.1.0"' in plugin
assert '0.1.0' in source(a.original/'server/PerkServer.cs')
assert 'Prefix = "6a7f9e4b0c0a115000000"' in server
assert 'new MongoId(Prefix + "b" + nn)' in server
assert 'Locales = new Dictionary<string, LocaleDetails>' in server
assert '["en"]' in server
assert 'customItemService.CreateItemFromClone' in server
# Independently extract every Make() entry and reconstruct its actual runtime description.
rx=r'Make\("(\d{2})", "([^"\\]+)", "([^"\\]+)", "([^"\\]+)", "([^"\\]+)", "((?:\\.|[^"\\])*)"\)'
perks=re.findall(rx,server)
assert len(perks)==9
expected={}
for nn,code,name,short,color,escaped in perks:
    slogan=json.loads('"'+escaped+'"')
    key='6a7f9e4b0c0a115000000b'+nn
    desc=f"A bottle of {name} from Dr K's Perk Beverages. {slogan} Best enjoyed cold, straight from the machine."
    expected.update({f'{key} Name':name,f'{key} ShortName':short,f'{key} Description':desc})
rows=locale['channels']['locale']
assert len(rows)==27
assert len({x['key'] for x in rows})==27
assert {x['key']:x['source'] for x in rows}==expected
assert rows[0]['match_mode']=='exact' and all(x.get('seed_missing') is True for x in rows)
assert all(x['source'] and x['translation'] for x in rows)
assert all('[' not in x['translation'][:1] for x in rows)
assert all("(Dr K's Perk Beverages)" not in x['translation'] for x in rows)
# Source lexical capture (seven Config.Bind one-line Volume calls and three HUD multiline calls).
assert 'ReleaseMenu.Install(this, d => d.Section == "1. Volume" || d.Section == "2. HUD")' in plugin
binds={}
for m in re.finditer(r'Config.Bind\((audio|hud), "([^"]+)",[^;]+?\b(?:Volume|Tuning)\(\s*"((?:\\.|[^"\\])*)"',plugin,flags=re.S):
    section={'audio':'1. Volume','hud':'2. HUD'}[m[1]]
    binds[(section,m[2])]=json.loads('"'+m[3]+'"')
assert len(binds)==10,(len(binds),binds)
assert len([k for k in binds if k[0]=='1. Volume'])==7
assert len([k for k in binds if k[0]=='2. HUD'])==3
assert len(config['entries'])==10
assert len({(x['section'],x['key']) for x in config['entries']})==10
assert {(x['section'],x['key']):x['source_description'] for x in config['entries']}==binds
assert set(x['section'] for x in config['entries'])=={'1. Volume','2. HUD'}
assert set(x['source'] for x in config['categories'])=={'1. Volume','2. HUD'}
assert all(x['source_display_name']==x['key'] for x in config['entries'])
assert all(x['translation_display_name'] and x['translation_description'] and x['values']==[] for x in config['entries'])
assert not any('9. Debug'==x['section'] or '3. Drink view'==x['section'] for x in config['entries'])
# Verify preexisting mod code and translation profiles remain exactly as baseline.
with zipfile.ZipFile(a.previous) as z:
    for sub in ('src/','translations/','config-ui/'):
        originals=[n for n in z.namelist() if n.startswith(sub) and not n.endswith('/')]
        mismatches=[name for name in originals if (root/name).read_bytes()!=z.read(name)]
        if a.allow_perk_r002 and sub=='src/':
            assert set(mismatches)=={'src/KennerZombiesSettingsHooks.cs'}, mismatches
            assert 'nameof(AfterSoundGroups)' in source(root/'src/KennerZombiesSettingsHooks.cs')
        else:
            assert not mismatches, (sub,mismatches[:10])
# Minimal static binding and visibility contracts.
bridge=source(root/'src/AddonBridge.cs')
client=source(root/'src/ClientLocaleModOverlay.cs')
f12=source(root/'src/ConfigManagerProfiles.cs')
assert 'ClientLocaleModOverlay' in bridge
assert 'seed_missing' in client and 'existing_merged_translation_preserved' in client
assert 'ResolveValue' in f12
support=source(root/'note/번역지원모드목록.md')
assert "Dr K's Perk Beverages | 0.1.0 | 로케일, F12 설정" in support
assert 'com.kennerz.perkbeverages|com.kennerz.perkbeverages' in source(root/'build/build_supported_mods.py')
with (root/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
    ledger=list(csv.DictReader(f))
records=[r for r in ledger if r['profile_id']=='com.kennerz.perkbeverages']
assert len(records)==2 and {r['filename'] for r in records}=={'Dr Ks Perk Beverages.json','com.kennerz.perkbeverages.json'}
assert all(r['version']=='0.1.0' and r['source_archive_sha256'] for r in records)
print('OK: 9 source items / 27 exact locale rows, 10 F12 public bindings, source/consumer paths, full previous profile and hook preservation, version and support metadata')
