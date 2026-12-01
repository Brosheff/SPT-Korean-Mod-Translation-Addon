#!/usr/bin/env python3
"""Hoxton H003 independent source-to-profile reverse audit. Not a C#/game execution test."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PARSER = argparse.ArgumentParser(description='Hoxton 0.3.1 original-to-addon static audit')
PARSER.add_argument('--original', type=Path, help='Optional user-provided Hoxton source ZIP; original copied inside docs is always checked')
ARGS = PARSER.parse_args()
SOURCE_ZIP = ARGS.original
PREFIX = 'SPT-Hoxton-the-British-Gentleman-main/'
REF = ROOT/'docs/reference-data/Hoxton-the-British-Gentleman-0.3.1'
LOCALE = ROOT/'translations/Hoxton the British Gentleman.json'
F12 = ROOT/'config-ui/team.aminus.hoxton.client.json'
SERVER = ROOT/'server-src/SPT_Mod_Korean_Server/HoxtonLocales.cs'

def get_bytes(z, relative):
    return z.read(PREFIX+relative)

def simple_const(text, constant):
    match=re.search(r'\b(?:const|readonly)\s+string\s+'+re.escape(constant)+r'\s*=\s*"([^"]+)"',text)
    assert match, f'missing constant {constant}'
    return match.group(1)

def triple_rows(ids, label):
    return {f'{id} {field}':val for id,val in ids for field in ('Name','ShortName','Description')}

SOURCE_ID=json.loads((ROOT/'docs/records/work-history/Hoxton-the-British-Gentleman-0.3.1/H000/H000-SourceIdentity.json').read_text('utf-8-sig'))
originals={rel:(REF/rel).read_bytes() for rel in SOURCE_ID['all_file_hashes']}
assert len(originals)==12 and sum(n.endswith('.cs') for n in originals)==9
for rel,raw in originals.items():
    assert hashlib.sha256(raw).hexdigest()==SOURCE_ID['all_file_hashes'][rel], rel
if SOURCE_ZIP:
    assert SOURCE_ZIP.is_file(), SOURCE_ZIP
    assert hashlib.sha256(SOURCE_ZIP.read_bytes()).hexdigest()==SOURCE_ID['sha256']
    with zipfile.ZipFile(SOURCE_ZIP) as z:
        assert z.testzip() is None
        actual={i.filename[len(PREFIX):]:z.read(i) for i in z.infolist()
                if not i.is_dir() and i.filename.startswith(PREFIX) and not i.filename.startswith(PREFIX+'screenshots/')}
        assert actual==originals, 'User ZIP and original bytes retained in docs/reference-data differ'
src={rel:b.decode('utf-8-sig') for rel,b in originals.items() if rel.endswith('.cs')}

mod=src['Hoxton GitHub Source 153921/Server/HoxtonMod.cs']
clothing=src['Hoxton GitHub Source 153921/Server/HoxtonClothing.cs']
voice=src['Hoxton GitHub Source 153921/Server/HoxtonVoice.cs']
client=src['Hoxton GitHub Source 153921/Client/VoiceEvents.cs']
plugin=src['Hoxton GitHub Source 153921/Client/Plugin.cs']
head_id=simple_const(mod,'HeadId')
mask_id=simple_const(mod,'Id')
voice_id=simple_const(voice,'VoiceId')
mask_en=re.search(r'\("en",\s*"([^"]+)",\s*"([^"]+)"\)',mod)
assert mask_en, 'No upstream English mask locale'
mask_name, mask_description=mask_en.groups()
head_en=re.search(r'\("en",\s*"([^"]+)"\)',mod)
voice_en=re.search(r'\("en",\s*"([^"]+)"\)',voice)
assert head_en and voice_en
id_for={name:simple_const(clothing,name) for name in ('Upper','Hands','Lower','UpperSuite','LowerSuite')}
cloth_en=re.search(r'\("en",\s*"([^"]+)",\s*"([^"]+)",\s*"([^"]+)"\)',clothing)
assert cloth_en
jacket,trousers,gloves=cloth_en.groups()
expected = {
    mask_id+' Name':mask_name,
    mask_id+' ShortName':mask_name,
    mask_id+' Description':mask_description,
    **triple_rows([(head_id,head_en.group(1)),(voice_id,voice_en.group(1))], 'headvoice'),
    **triple_rows([(id_for['Upper'],jacket),(id_for['UpperSuite'],jacket),
                  (id_for['Hands'],gloves),(id_for['Lower'],trousers),
                  (id_for['LowerSuite'],trousers)],'clothing'),
}
assert len(expected)==24
profile=json.loads(LOCALE.read_text('utf-8-sig'))
assert (profile['mod_id'],profile['mod_version'],profile['target_spt']) == ('team.aminus.hoxton','0.3.1','4.1.6')
rows=profile['channels']['locale']; current={r['key']:r['source'] for r in rows}
assert len(rows)==24 and len(current)==24
assert current==expected, {'missing':sorted(set(expected)-set(current)), 'extra': sorted(set(current)-set(expected)),
                           'wrong_sources': [k for k in set(expected)&set(current) if current[k]!=expected[k]]}
assert len([x for x in rows if x['display_type']=='item_name'])==1
assert len([x for x in rows if x['display_type']=='item_description'])==1
assert all(x['match_mode']=='exact' and x['translation'] and not x.get('seed_missing',False) for x in rows)
assert '$NL;$NL;' in mask_description and '$NL;$NL;' in next(x['translation'] for x in rows if x['key']==mask_id+' Description')
assert any('Localization' not in x for x in [client])

f12=json.loads(F12.read_text('utf-8-sig'))
assert (f12['plugin_guid'],f12['mod_version'])==('team.aminus.hoxton.client','0.3.1')
upstream_f12=re.findall(r'\bconfig\.Bind\("([^"\n]+)",\s*"([^"\n]+)",\s*KeyboardShortcut\.Empty\s*\)',client)
assert len(upstream_f12)==3
assert {(e['section'],e['key']) for e in f12['entries']} == set(upstream_f12)
assert len(f12['entries'])==3 and len(f12['categories'])==1 and f12['categories'][0]['source']=='Voice'
assert all(e['source_display_name']==e['key'] and not e.get('source_description') and e['values']==[] for e in f12['entries'])
assert 'BepInPlugin("team.aminus.hoxton.client"' in plugin

# Verify the original user-facing producers while categorizing unrelated internal symbols.
assert 'CustomItemService customItems' in mod and 'LocaleTable locales' in mod
assert all(s in mod for s in ('OriginalLocales','HoxtonHead','AddTransformer'))
assert all(s in clothing for s in ('AddPart(', 'AddSuite(', 'AddLocales()', 'traders.GetTrader(Ragman)'))
assert 'AddTransformer' in voice
assert 'VoiceModule.Play(' in client and 'OnFirstContact' in client
assert 'const string VoiceBundle' in src['Hoxton GitHub Source 153921/Client/VoiceModule.cs']
assert not re.search(r'\("kr(?:-en)?",',mod+clothing+voice)

# Code linkage: source-only structural assurance, not C# execution.
code=SERVER.read_text('utf-8-sig')
for part in ('team.aminus.hoxton', 'Hoxton the British Gentleman.json',
             'installedMods.Any(', 'PresentHoxtonEntity(key, templates)',
             'localeTable.Global', 'locale.AddTransformer',
             'data.TryGetValue(key, out var current)',
             'templates.Items.ContainsKey(mongoId)', 'templates.Customization.ContainsKey(mongoId)'):
    assert part in code, part
assert 'translations", ProfileName' in code
f12hook=(ROOT/'src/ConfigurationManagerHooks.cs').read_text('utf-8-sig')
f12profile=(ROOT/'src/ConfigManagerProfiles.cs').read_text('utf-8-sig')
assert 'AfterBuildSettingList' in f12hook and 'profiles.Resolve(source)' in f12hook
assert 'source.plugin_guid' in f12profile and 'source.section' in f12profile and 'source.key' in f12profile

# Versions are only metadata, not runtime proof.
with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
    version_rows=list(csv.DictReader(f))
sha=SOURCE_ID['sha256']
assert sha=='e4138fe8cbfd6c9a07964e47ec25328ccbc132b59a84d23e8fb2bb92c6290b6d'
for name,guid in ((LOCALE.name,'team.aminus.hoxton'),(F12.name,'team.aminus.hoxton.client')):
    arr=[r for r in version_rows if r['filename']==name and r['profile_id']==guid]
    assert len(arr)==1 and arr[0]['version']=='0.3.1' and arr[0]['source_archive_sha256']==sha, name
print('PASS H003 independent upstream ZIP reverse audit: 12 files (9 C#), 8 locale IDs/24 exact English fields, 3 F12 keys + category, version/source SHA')
print('PASS H003 structural client/server linkage; source data, internal voice identifiers and original ZIP preserved')
print('NOT RUN: actual C# compiled code, server locale output, EFT UI display, F12 persistence/voice playback')
