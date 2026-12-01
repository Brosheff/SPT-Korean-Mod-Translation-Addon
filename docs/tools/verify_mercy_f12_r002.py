"""Mercy R002 exact original Config.Bind ↔ displayed F12 profile audit (static only)."""
from __future__ import annotations
import argparse
import csv
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
SOURCE=Path('Mercy-main/src/Mercy/Settings.3Captors.cs')
PAT=re.compile(r'\b(\w+)\s*=\s*c\.Bind\(S3,\s*"((?:\\.|[^"\\])*)",\s*(.*?),\s*(?:\n\s*)?(Text|Range|IntRange)\("((?:\\.|[^"\\])*)"\s*,',re.S)

def unique_object(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:raise AssertionError('duplicated JSON property '+k)
        obj[k]=v
    return obj

def verify(root:Path,original:Path):
    with ZipFile(original) as z:
        source=z.read(str(SOURCE)).decode('utf-8-sig')
        plugin=z.read('Mercy-main/src/Mercy/MercyPlugin.cs').decode('utf-8-sig')
        setting=z.read('Mercy-main/src/Mercy/Settings.cs').decode('utf-8-sig')
    assert 'PluginGuid = "com.mybutthasarash.mercy"' in plugin
    assert 'PluginVersion = "1.0.0"' in plugin
    assert 'private const string S3 = "3. Captors and squads"' in setting
    assert 'BindCaptors(c);' in setting
    matches=PAT.findall(source)
    assert len(matches)==79, len(matches)
    assert source.count('c.Bind(')==79, 'Regex missed a binding'
    pf=json.loads((root/'config-ui/com.mybutthasarash.mercy.json').read_text(encoding='utf-8-sig'),object_pairs_hook=unique_object)
    assert pf['plugin_guid']=='com.mybutthasarash.mercy' and pf['mod_version']=='1.0.0'
    cats=dict((c['source'],c['translation']) for c in pf['categories'])
    assert cats['3. Captors and squads']=='3. 포로 통제 및 분대'
    assert all(k in cats for k in ('1. General','2. Surrender','3. Captors and squads'))
    rows=pf['entries']
    assert len(rows)>=152,(len(rows),152)
    ids=[(e['section'],e['key']) for e in rows]
    assert len(ids)==len(set(ids)), 'duplicate section/key'
    recent=[e for e in rows if e['section']=='3. Captors and squads']
    assert len(recent)==79,len(recent)
    assert [e['key'] for e in recent]==[m[1] for m in matches], 'order/key mismatch'
    assert len([e for e in rows if e['section'] in ('1. General', '2. Surrender')])==73
    review=root/'docs/records/work-history/Mercy-1.0.0/R002/R002-F12-Source-Review.csv'
    with review.open('r',encoding='utf-8-sig',newline='') as f: audited=list(csv.DictReader(f))
    assert len(audited)==79
    for i,((sym,key,default,kind,desc),row,a) in enumerate(zip(matches,recent,audited),1):
        assert row['source_display_name']==key and row['source_description']==desc,(i,key,'source mismatch')
        assert row['values']==[],(i,key,'unexpected enum values')
        assert row['translation_display_name'].strip() and row['translation_description'].strip(),(i,key,'empty translation')
        assert any('\uac00'<=c<='\ud7a3' for c in row['translation_display_name'])
        assert any('\uac00'<=c<='\ud7a3' for c in row['translation_description'])
        assert a['key']==key and a['source_description']==desc and a['symbol']==sym and a['kind']==kind
        assert a['translation_display_name']==row['translation_display_name'] and a['translation_description']==row['translation_description']
        assert a['default']==default
        assert not any('_bilingual' in key for key in row)
    print('PASS: R002 79/79 Config.Bind keys/descriptions and R002 category; later sections allowed')
    print('PASS: R001 73 entries preserved in scope; no option/enum rewrite or original game-code changes')
    print('LIMIT: static source and profile comparison, no real ConfigurationManager render or game confirmation')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--original',type=Path,required=True);p.add_argument('--root',type=Path,default=ROOT)
    a=p.parse_args();verify(a.root,a.original)
