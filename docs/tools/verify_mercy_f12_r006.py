"""Mercy R006: 67 visible F12 Debugging options + 34 enum display choices, not an in-game test."""
from __future__ import annotations
import argparse,csv,json,re
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[2]
SRC='Mercy-main/src/Mercy/Settings.7Debugging.cs'
PAT=re.compile(r'\b(\w+)\s*=\s*c\.Bind\(S7,\s*"((?:\\.|[^"\\])*)",\s*(.*?),\s*(?:\n\s*)?(Text|Range|IntRange)\("((?:\\.|[^"\\])*)"\s*,',re.S)
ENUMS={
 'ComplianceTest':['Auto','DropsAll','KeepsOne','Refuses'],
 'KneelTestInterrupt':['Reverse','Hit','Run','Draw','Kill'],
 'KneelTestDuring':['GoingDown','GettingUp'],
 'KneelTestStyle':['Auto','Steady','Frightened','OneKneeFirst'],
 'KneelTestRise':['Auto','Compliant','Defensive','Escape'],
 'KneelTestBrace':['Auto','Always','Never'],
 'KneelTestEscape':['Auto','Commit','BackDown','StandUp'],
 'KneelPoseIsolate':['All','LookAlign','PelvisSquare','TorsoSquare','LegHinge','Head','Hands','BodyOnly']}
ENAMES={'ComplianceTest':'ComplianceChoice','KneelTestInterrupt':'KneelInterrupt','KneelTestDuring':'KneelInterruptDuring','KneelTestStyle':'KneelStyleChoice','KneelTestRise':'KneelRiseChoice','KneelTestBrace':'KneelBraceChoice','KneelTestEscape':'KneelEscapeChoice','KneelPoseIsolate':'KneelPoseIsolate'}
def no_dup(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError('duplicate JSON key '+k)
  out[k]=v
 return out

def verify(root,original):
 with ZipFile(original) as z:
  src=z.read(SRC).decode('utf-8-sig')
  settings=z.read('Mercy-main/src/Mercy/Settings.cs').decode('utf-8-sig')
  kneel=z.read('Mercy-main/src/Mercy/Kneel.cs').decode('utf-8-sig')
  plugin=z.read('Mercy-main/src/Mercy/MercyPlugin.cs').decode('utf-8-sig')
  layout=z.read('Mercy-main/src/Mercy/Settings.Layout.cs').decode('utf-8-sig')
 assert 'PluginGuid = "com.mybutthasarash.mercy"' in plugin and 'PluginVersion = "1.0.0"' in plugin
 assert 'private const string S7 = "7. Debugging"' in settings and 'BindDebugging(c);' in settings
 assert src.count('c.Bind(')==68
 assert 'Browsable = false' in src and 'Config version (set by the mod)' in src
 matches=list(PAT.finditer(src)); assert len(matches)==67
 p=json.loads((root/'config-ui/com.mybutthasarash.mercy.json').read_text(encoding='utf-8-sig'),object_pairs_hook=no_dup)
 assert p['mod_version']=='1.0.0' and p['plugin_guid']=='com.mybutthasarash.mercy'
 assert len(p['entries'])==444 and len(p['categories'])==7
 assert p['categories'][-1]=={'source':'7. Debugging','translation':'7. 디버깅'}
 old_sections=['1. General']*15+['2. Surrender']*58+['3. Captors and squads']*79+['4. Prisoner escape and recovery']*74+['5. Commands and dialogue']*55+['6. Animations']*96
 assert [e['section'] for e in p['entries'][:377]]==old_sections
 assert len({(e['section'],e['key']) for e in p['entries']})==444
 current=p['entries'][377:]
 assert all(e['section']=='7. Debugging' for e in current)
 path=root/'docs/records/work-history/Mercy-1.0.0/R006/R006-F12-Source-Review.csv'
 with path.open('r',encoding='utf-8-sig',newline='') as f: csvrows=list(csv.DictReader(f))
 assert len(csvrows)==67
 for ix,(m,e,review) in enumerate(zip(matches,current,csvrows),1):
  sym,key,default,kind,desc=m.groups()
  assert e['key']==e['source_display_name']==key
  assert e['source_description']==desc
  assert e['translation_display_name'].strip() and e['translation_description'].strip()
  assert any('\uac00'<=x<='\ud7a3' for x in e['translation_display_name']+e['translation_description'])
  assert int(review['index'])==ix and int(review['source_line'])==src.count('\n',0,m.start())+1
  assert review['source_file']==SRC and review['symbol']==sym and review['section']=='7. Debugging' and review['key']==key
  assert review['default']==default and review['kind']==kind and review['source_description']==desc
  assert review['translation_display_name']==e['translation_display_name'] and review['translation_description']==e['translation_description']
  assert json.loads(review['enum_values'])==e['values']
  assert [v['source'] for v in e['values']]==ENUMS.get(sym,[])
  if sym in ENUMS:
   ename=ENAMES[sym]; text=settings if sym=='ComplianceTest' else kneel
   assert re.search(r'enum\s+'+ename+r'\s*\{\s*'+r'\s*,\s*'.join(re.escape(x) for x in ENUMS[sym])+r'\s*\}',text),ename
   assert all(v['translation'] and '\uac00'<=next((c for c in v['translation'] if '\uac00'<=c<='\ud7a3'),'')<='\ud7a3' for v in e['values'])
 assert 'enum HandsStyle { Laced, OneOverTheOther, SideBySide }' in layout
 assert all('Config version' not in e['key'] for e in p['entries'])
 print('PASS R006:',len(current),'Debugging F12 binds, 34 enum display choices, 444 visible binds in profile, hidden version excluded (static)')

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--original',type=Path,required=True);a.add_argument('--root',type=Path,default=ROOT);args=a.parse_args()
 verify(args.root,args.original)
