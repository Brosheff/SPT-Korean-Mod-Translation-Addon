#!/usr/bin/env python3
"""Hoxton H001 static audit only; does not execute server C# or EFT UI."""
from __future__ import annotations
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H000 = ROOT / 'docs/records/work-history/Hoxton-the-British-Gentleman-0.3.1/H000'
PROFILE = ROOT / 'translations/Hoxton the British Gentleman.json'
SERVER = ROOT / 'server-src/SPT_Mod_Korean_Server/HoxtonLocales.cs'
SOURCE = ROOT / 'docs/reference-data/Hoxton-the-British-Gentleman-0.3.1'

profile = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
assert (profile['schema_version'], profile['target_spt'], profile['mod_id'],profile['mod_version']) == (1,'4.1.6','team.aminus.hoxton','0.3.1')
rows = profile['channels']['locale']
assert len(rows) == 24
bykey = {r['key']:r for r in rows}
assert len(bykey) == len(rows)
ids = {k[:24] for k in bykey}
assert len(ids) == 8 and all(re.fullmatch(r'[0-9a-f]{24} (?:Name|ShortName|Description)',k) for k in bykey)
assert all({x+' '+suffix for suffix in ('Name','ShortName','Description')} <= set(bykey) for x in ids)
assert all(r['match_mode']=='exact' and 'seed_missing' not in r and r['translation'] and r['source'] for r in rows)
with (H000/'H000-LocaleCandidates.csv').open(encoding='utf-8-sig',newline='') as f:
    base=list(csv.DictReader(f))
print('H000 candidate CSV headings:',list(base[0]) if base else [])
assert len(base)==24
# Source data must be unchanged against the independently collected H000 record.
assert all('source' in a and 'key' in a for a in base)
assert {a['key']:a['source'] for a in base} == {k:r['source'] for k,r in bykey.items()}
mask='686a04000000000000000001'
assert bykey[mask+' Name']['display_type']=='item_name'
assert bykey[mask+' Description']['display_type']=='item_description'
assert '$NL;$NL;' in bykey[mask+' Description']['translation']
assert all(r['display_type']=='default' for r in rows if r['key'] not in (mask+' Name',mask+' Description'))
# Verify source file registered explicit IDs and all three fields, not just arbitrary JSON keys.
mod=(SOURCE/'Hoxton GitHub Source 153921/Server/HoxtonMod.cs').read_text(encoding='utf-8-sig')
clothing=(SOURCE/'Hoxton GitHub Source 153921/Server/HoxtonClothing.cs').read_text(encoding='utf-8-sig')
voice=(SOURCE/'Hoxton GitHub Source 153921/Server/HoxtonVoice.cs').read_text(encoding='utf-8-sig')
for id in ids:
    assert id in (mod+clothing+voice),id
assert 'loc ales' not in (mod+clothing+voice)
assert all('data[' in s or 'data![' in s for s in [mod,clothing,voice])
# Static flow guards in added C#; these tests do not claim to execute the C# implementation.
code=SERVER.read_text(encoding='utf-8-sig')
for token in ('IReadOnlyList<SptMod> installedMods', 'ModGuid = "team.aminus.hoxton"',
              'ModVersion = "0.3.1"','installedMods.Any', 'PresentHoxtonEntity(key, templates)',
              'templates.Items.ContainsKey(mongoId)', 'templates.Customization.ContainsKey(mongoId)',
              'locale.AddTransformer', 'IsKorean(culture)', 'data.TryGetValue(key, out var current)',
              'AuditedIds.Count * 3', 'rules.TryAdd', 'rule.Source', '"kr-en"', '"kr"'):
    assert token in code,token
assert 'return rule.Translation + "\\n(" + rule.Source + ")"' in code
assert 'return "[" + name.Source + "]\\n" + rule.Translation + "\\n(" + ModName + ")";' in code
# Standalone functional expectation matrix for the documented display formula.
def formatted(key,culture):
    r=bykey[key]
    if r['display_type']=='item_name' and culture=='kr-en' and r['source']!=r['translation']:
        return r['translation']+'\n('+r['source']+')'
    if r['display_type']=='item_description':
        name=bykey[key.replace(' Description',' Name')]['source']
        return '['+name+']\n'+r['translation']+'\n('+profile['mod_name']+')'
    return r['translation']
for culture in ('kr','kr-en'):
    for row in rows:
        result=formatted(row['key'],culture)
        assert result and ('\n(Hoxton Reborn)' in result if row['key']==mask+' Name' and culture=='kr-en' else True)
# Three static gating cases: no installed matching mod -> zero writes;
# installed mod but no registered item -> zero writes; already localized -> protect value.
def simulate(original, installed=True, present=True, culture='kr'):
    if not installed or not present or culture not in ('kr','kr-en'):
        return dict(original)
    out=dict(original)
    for k,r in bykey.items():
        current=out.get(k)
        if current is not None and current not in (r['source'],k):
            continue
        out[k]=formatted(k,culture)
    return out
assert simulate({}, installed=False)=={}
assert simulate({}, present=False)=={}
assert simulate({},culture='en')=={}
assert simulate({mask+' Name':'다른 번역'})[mask+' Name']=='다른 번역'
assert simulate({mask+' Name':'Hoxton Reborn'},culture='kr-en')[mask+' Name']=='혹스턴 리본\n(Hoxton Reborn)'
assert simulate({})[mask+' Description'].startswith('[Hoxton Reborn]\n')
print('PASS: 24 server locale keys (8 IDs), H000 source exact match, bilingual formatting, noninstall/foreign-Korean preservation static modeled checks')
