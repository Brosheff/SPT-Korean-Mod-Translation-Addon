"""Mercy R003 source-to-F12-profile audit. This does not execute the game/ConfigurationManager."""
from __future__ import annotations
from pathlib import Path
from zipfile import ZipFile
import argparse, csv, json, re
ROOT=Path(__file__).resolve().parents[2]
SRC='Mercy-main/src/Mercy/Settings.4Escape.cs'
PAT=re.compile(r'\b(\w+)\s*=\s*c\.Bind\(S4,\s*"((?:\\.|[^"\\])*)",\s*(.*?),\s*(?:\n\s*)?(Text|Range|IntRange)\("((?:\\.|[^"\\])*)"\s*,',re.S)

def reject_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError(f'Duplicate JSON property: {k}')
        out[k]=v
    return out

def verify(root, original):
    with ZipFile(original) as z:
        content=z.read(SRC).decode('utf-8-sig')
        main=z.read('Mercy-main/src/Mercy/Settings.cs').decode('utf-8-sig')
        plugin=z.read('Mercy-main/src/Mercy/MercyPlugin.cs').decode('utf-8-sig')
    assert 'private const string S4 = "4. Prisoner escape and recovery"' in main
    assert 'BindEscape(c);' in main
    assert 'PluginGuid = "com.mybutthasarash.mercy"' in plugin
    assert 'PluginVersion = "1.0.0"' in plugin
    matches=list(PAT.finditer(content))
    assert len(matches)==content.count('c.Bind(')==74, (len(matches),content.count('c.Bind('))
    p=json.loads((root/'config-ui/com.mybutthasarash.mercy.json').read_text(encoding='utf-8-sig'),object_pairs_hook=reject_duplicates)
    assert p['plugin_guid']=='com.mybutthasarash.mercy'
    assert p['mod_version']=='1.0.0'
    cats={c['source']:c['translation'] for c in p['categories']}
    assert cats['4. Prisoner escape and recovery']=='4. 포로 탈출 및 회복'
    assert len(p['categories'])>=4
    entries=p['entries'];assert len(entries)>=226
    ids=[(e['section'],e['key']) for e in entries]
    assert len(ids)==len(set(ids)), 'Duplicate section/key'
    recent=[e for e in entries if e['section']=='4. Prisoner escape and recovery']
    assert len(recent)==74
    assert [e['key'] for e in recent]==[m.group(2) for m in matches]
    with (root/'docs/records/work-history/Mercy-1.0.0/R003/R003-F12-Source-Review.csv').open(encoding='utf-8-sig',newline='') as f:
        reviews=list(csv.DictReader(f))
    assert len(reviews)==74
    for i,(m,row,review) in enumerate(zip(matches,recent,reviews),1):
        sym,key,default,kind,desc=m.groups()
        assert row['source_display_name']==key
        assert row['source_description']==desc
        assert row['values']==[]
        assert row['translation_display_name'].strip() and row['translation_description'].strip()
        assert any('\uac00'<=c<='\ud7a3' for c in row['translation_display_name'])
        assert any('\uac00'<=c<='\ud7a3' for c in row['translation_description'])
        assert all(row.get(x) == review.get(x) for x in ('key','source_description','translation_display_name','translation_description'))
        assert review['symbol']==sym and review['kind']==kind and review['default']==default
        assert int(review['index'])==i
        assert int(review['source_line'])==content.count('\n',0,m.start())+1
    assert [e['section'] for e in entries[:152]]==['1. General']*15+['2. Surrender']*58+['3. Captors and squads']*79
    print('PASS Mercy R003 74/74 source bindings, Korean labels/descriptions and review evidence; 226 cumulative rows')
    print('SCOPE Static only; no ConfigurationManager GUI/Spt runtime/build verification')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original',required=True,type=Path);ap.add_argument('--root',type=Path,default=ROOT)
    a=ap.parse_args();verify(a.root,a.original)
