"""Mercy R004 exact 55 F12 Config.Bind source↔profile audit. STATIC ONLY."""
from __future__ import annotations
import argparse,csv,json,re
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[2]
SOURCE='Mercy-main/src/Mercy/Settings.5Commands.cs'
PAT=re.compile(r'\b(\w+)\s*=\s*c\.Bind\(S5,\s*"((?:\\.|[^"\\])*)",\s*(.*?),\s*(?:\n\s*)?(Text|Range|IntRange)\("((?:\\.|[^"\\])*)"\s*,',re.S)

def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError(f'Duplicate property: {k}')
  out[k]=v
 return out

def verify(root,original):
 with ZipFile(original) as z:
  source=z.read(SOURCE).decode('utf-8-sig')
  main=z.read('Mercy-main/src/Mercy/Settings.cs').decode('utf-8-sig')
  plugin=z.read('Mercy-main/src/Mercy/MercyPlugin.cs').decode('utf-8-sig')
  layout=z.read('Mercy-main/src/Mercy/Settings.Layout.cs').decode('utf-8-sig')
 assert 'private const string S5 = "5. Commands and dialogue"' in main
 assert 'BindCommands(c);' in main
 assert 'PluginGuid = "com.mybutthasarash.mercy"' in plugin and 'PluginVersion = "1.0.0"' in plugin
 matches=list(PAT.finditer(source))
 assert len(matches)==source.count('c.Bind(')==55
 profile=json.loads((root/'config-ui/com.mybutthasarash.mercy.json').read_text(encoding='utf-8-sig'),object_pairs_hook=unique)
 assert profile['plugin_guid']=='com.mybutthasarash.mercy' and profile['mod_version']=='1.0.0'
 cats={x['source']:x['translation'] for x in profile['categories']}
 assert cats['5. Commands and dialogue']=='5. 명령 및 대화'
 assert all(s in cats for s in ('1. General','2. Surrender','3. Captors and squads','4. Prisoner escape and recovery'))
 entries=profile['entries']; assert len(entries)>=281
 keys=[(e['section'],e['key']) for e in entries];assert len(keys)==len(set(keys))
 section=[e for e in entries if e['section']=='5. Commands and dialogue']
 assert len(section)==55 and [e['key'] for e in section]==[m.group(2) for m in matches]
 assert [e['section'] for e in entries[:226]]==['1. General']*15+['2. Surrender']*58+['3. Captors and squads']*79+['4. Prisoner escape and recovery']*74
 with (root/'docs/records/work-history/Mercy-1.0.0/R004/R004-F12-Source-Review.csv').open(encoding='utf-8-sig',newline='') as f:
  reviews=list(csv.DictReader(f))
 assert len(reviews)==55
 for idx,(m,row,rev) in enumerate(zip(matches,section,reviews),1):
  sym,key,default,kind,desc=m.groups()
  assert row['key']==key==row['source_display_name'] and row['source_description']==desc
  assert row['translation_display_name'].strip() and row['translation_description'].strip()
  assert any('\uac00'<=x<='\ud7a3' for x in row['translation_display_name'])
  assert any('\uac00'<=x<='\ud7a3' for x in row['translation_description'])
  assert rev['symbol']==sym and rev['key']==key and rev['default']==default and rev['kind']==kind
  assert int(rev['source_line'])==source.count('\n',0,m.start())+1 and int(rev['index'])==idx
  assert all(rev[f]==row[f] for f in ('source_description','translation_display_name','translation_description'))
  assert not any(x.endswith('_bilingual') for x in row)
  if sym!='NumberKeysChoice':assert row['values']==[],(sym,'unexpected option values')
  else:
   assert 'enum NumberKeysMode { Off, TopRow, Numpad }' in layout
   assert [v['source'] for v in row['values']]==['Off','TopRow','Numpad']
   assert [v['translation'] for v in row['values']]==['사용 안 함','상단 숫자 키','숫자 키패드 포함']
 print('PASS R004: 55/55 source binds, 110 Korean labels/descriptions, 3 enum display values, 281 cumulative entries')
 print('SCOPE: source/static only, not an actual ConfigurationManager/SPT game runtime test')

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--original',type=Path,required=True);ap.add_argument('--root',type=Path,default=ROOT)
 a=ap.parse_args();verify(a.root,a.original)
