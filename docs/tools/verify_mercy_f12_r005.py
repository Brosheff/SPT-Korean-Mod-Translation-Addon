"""Mercy R005 source-to-F12 static audit for 96 Animations binds (not a runtime test)."""
from __future__ import annotations
import argparse,csv,json,re
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[2]
SOURCE='Mercy-main/src/Mercy/Settings.6Animations.cs'
PAT=re.compile(r'\b(\w+)\s*=\s*c\.Bind\(S6,\s*"((?:\\.|[^"\\])*)",\s*(.*?),\s*(?:\n\s*)?(Text|Range|IntRange)\("((?:\\.|[^"\\])*)"\s*,',re.S)

def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError(f'Duplicate JSON property: {k}')
  out[k]=v
 return out

def verify(root,original):
 with ZipFile(original) as z:
  src=z.read(SOURCE).decode('utf-8-sig')
  main=z.read('Mercy-main/src/Mercy/Settings.cs').decode('utf-8-sig')
  plugin=z.read('Mercy-main/src/Mercy/MercyPlugin.cs').decode('utf-8-sig')
  layout=z.read('Mercy-main/src/Mercy/Settings.Layout.cs').decode('utf-8-sig')
 assert 'private const string S6 = "6. Animations"' in main and 'BindAnimations(c);' in main
 assert 'PluginGuid = "com.mybutthasarash.mercy"' in plugin and 'PluginVersion = "1.0.0"' in plugin
 matches=list(PAT.finditer(src))
 assert len(matches)==src.count('c.Bind(')==96
 p=json.loads((root/'config-ui/com.mybutthasarash.mercy.json').read_text('utf-8-sig'),object_pairs_hook=unique)
 assert p['plugin_guid']=='com.mybutthasarash.mercy' and p['mod_version']=='1.0.0'
 cats={c['source']:c['translation'] for c in p['categories']}
 assert len(cats)==len(p['categories']) and cats['6. Animations']=='6. 애니메이션'
 assert len(p['entries'])>=377
 keys=[(x['section'],x['key']) for x in p['entries']];assert len(keys)==len(set(keys))
 current=[x for x in p['entries'] if x['section']=='6. Animations']
 assert len(current)==96 and [x['key'] for x in current]==[m.group(2) for m in matches]
 assert [e['section'] for e in p['entries'][:281]]==['1. General']*15+['2. Surrender']*58+['3. Captors and squads']*79+['4. Prisoner escape and recovery']*74+['5. Commands and dialogue']*55
 with (root/'docs/records/work-history/Mercy-1.0.0/R005/R005-F12-Source-Review.csv').open(encoding='utf-8-sig',newline='') as f:
  reviews=list(csv.DictReader(f))
 assert len(reviews)==96
 for i,(m,r,v) in enumerate(zip(matches,current,reviews),1):
  sym,key,default,kind,desc=m.groups()
  assert r['section']=='6. Animations' and r['key']==key==r['source_display_name'] and r['source_description']==desc
  assert r['translation_display_name'].strip() and r['translation_description'].strip()
  assert any('\uac00'<=c<='\ud7a3' for c in r['translation_display_name'])
  assert any('\uac00'<=c<='\ud7a3' for c in r['translation_description'])
  assert int(v['index'])==i and int(v['source_line'])==src.count('\n',0,m.start())+1
  assert v['symbol']==sym and v['key']==key and v['default']==default and v['kind']==kind
  for col in ('source_description','translation_display_name','translation_description'): assert v[col]==r[col]
  assert not any(col.endswith('_bilingual') for col in r)
  if sym!='HandsBehindHeadStyle':assert r['values']==[]
  else:
   assert 'enum HandsStyle { Laced, OneOverTheOther, SideBySide }' in layout
   assert [x['source'] for x in r['values']]==['Laced','OneOverTheOther','SideBySide']
   assert [x['translation'] for x in r['values']]==['손가락 깍지 끼기','한 손을 다른 손 위에 겹치기','손바닥을 나란히 놓기']
 print('PASS R005: 96/96 original binds, 192 display translations, 3 enum values, 377 cumulative F12 entries (static)')

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--original',type=Path,required=True);a.add_argument('--root',type=Path,default=ROOT)
 p=a.parse_args();verify(p.root,p.original)
