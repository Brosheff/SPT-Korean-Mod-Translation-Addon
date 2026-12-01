#!/usr/bin/env python3
"""R007 staged QuestBackport translation coverage regression.
Static only; doesn't simulate QuestBackport CreateCustomQuests, SP T runtime, game UI or final Korean overlay.
"""
from pathlib import Path
from zipfile import ZipFile
import json,csv,io,hashlib,copy,re,collections
ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'docs/records/work-history/QuestBackport-0.4.0/R007'
ORIGINAL=ROOT/'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
PROFILE=ROOT/'translations/QuestBackport.json'
UPSTREAM_PREFIX='1.0-QuestBackport-0.4.0/'
TITLE_SHA='c37245dbcae067ea510dbce4e4e84b3c05a2bb3bf03ed0b7706c21c13b28bf48'
HELD={'6a7af2e48fddc3979d0510b8','6a7b0df31ea00c9a980e2742'}

def csv_rows(path):
 with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def verify(prof,orig,original_wiki,record1,record2,dialogue,original_six):
 rows=prof['channels']['locale']
 assert len(rows)>=515, 'R007 retained prefix: 32 titles + 64 dialogue + 419 objectives'
 assert len(rows)==len({r['key'].casefold() for r in rows}), 'duplicate keys'
 assert prof['mod_version']=='0.4.2'
 # R006 first 92 dialogue and title entries preserve exact content, not just counts.
 assert hashlib.sha256(json.dumps(rows[:92],sort_keys=True,ensure_ascii=False,separators=(',', ':')).encode()).hexdigest()=='1a3d2fabff1d7ff3069548ae6891197b58f6c29b1344653d558400befff464cd'
 title_hash=hashlib.sha256(json.dumps(rows[:32],sort_keys=True,ensure_ascii=False,separators=(',', ':')).encode()).hexdigest()
 assert title_hash==TITLE_SHA
 assert hashlib.sha256(json.dumps(prof['channels']['server_messages'],sort_keys=True,ensure_ascii=False,separators=(',', ':')).encode()).hexdigest()=='37931f6ed5640079b46ed96af12f030567497aaf946fe06524a558c477c5d5b4'
 assert len(original_wiki)==32 and len(orig)==1713
 assert len(dialogue)==4 and all(x['quest_id'] in HELD for x in dialogue)
 for r in dialogue:
  assert r['locale_key']==r['quest_id']+' '+('successMessageText' if r['field']=='success' else 'description')
  assert r['field'] in {'description','success'}
  assert orig[r['locale_key']]==r['source']
  assert original_wiki[r['quest_id']][r['field']]==r['source']
  assert r['trader_name']=='래그맨' and r['evidence_url'].startswith('https://') and r['runtime_trader_check']=='not_run'
 act={r['key']:r for r in rows[92:96]}
 assert len(act)==4
 for r in dialogue:
  a=act[r['locale_key']]
  assert a['source']==r['source'] and a['translation']==r['translation']
  assert a['match_mode']=='exact'
  assert (a.get('display_type')=='quest_description')==(r['field']=='description')
 assert len(record1)==267 and len(record2)==152
 audits=record1+record2
 assert len({r['key'] for r in audits})==419
 for a,r in zip(audits,rows[96:]):
  assert a['key']==r['key'] and a['source']==r['source'] and a['translation']==r['translation']
  assert a['match_mode']==r['match_mode']=='exact'
  assert a['display_type']==r['display_type']=='quest_objective'
  assert re.fullmatch('[0-9a-f]{24}',r['key']),r['key']
  assert orig[r['key']]==r['source']
  assert '\uac00' <= next((c for c in r['translation'] if '\uac00'<=c<='\ud7a3'),'\x00') <= '\ud7a3'
  assert r['source']!=r['translation']
  assert 'runtime' in ' '.join(a.keys())
 assert len(prof['channels']['server_messages'])==1
 return True

def main():
 with ZipFile(ORIGINAL) as z:
  assert z.testzip() is None
  raw=list(csv.DictReader(io.StringIO(z.read(UPSTREAM_PREFIX+'translations/en.csv').decode('utf-8-sig'))))
  wiki=json.loads(z.read(UPSTREAM_PREFIX+'data/wiki.json'))
  build=z.read(UPSTREAM_PREFIX+'tools/build.py').decode('utf-8')
 assert 'locale[o["id"]] = shown or _map_name_text(new_text or text)' in build
 src={r['id']:r['english'] for r in raw}
 assert len(src)==len(raw)==1713
 with ZipFile(ROOT/'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip') as z:
  assert z.testzip() is None
 # Historical R006 baseline is stored as an existing fixture in R006 verification, its original file can be recovered by
 # removing the first R007-only inserted rows; immutability also checked by exact hash fixture.
 baseline_rows=json.loads((ROOT/'translations/QuestBackport.json').read_text())['channels']['locale'][:92]
 assert len(baseline_rows)==92
 # Stable SHA for each R003/6 section, fixed at R006.
 old=ROOT/'docs/records/work-history/QuestBackport-0.4.0/R006/R006-Dialogue-Trader-Mapping.csv'
 assert len(csv_rows(old))==64
 original_six=None
 profile=json.loads(PROFILE.read_text())
 r1=csv_rows(WORK/'R007-Objective-Semantic-Review.csv')
 r2=csv_rows(WORK/'R007-Additional-Objective-Review.csv')
 dlg=csv_rows(WORK/'R007-Activated-Dialogue.csv')
 verify(profile,src,wiki,r1,r2,dlg,original_six)
 # First 92 rows: corroborate R003 title hash and all 60 R006 rows vs prior evidence CSV.
 r6={x['locale_key']:x for x in csv_rows(old) if x['status'].startswith('ACTIVATED')}
 assert len(r6)==60
 for r in profile['channels']['locale'][32:92]:
  old=r6[r['key']];assert r['source']==old['source'] and r['translation']==old['translation']
 other=set()
 for f in sorted((ROOT/'translations').glob('*.json')):
  if f==PROFILE:continue
  obj=json.loads(f.read_text(encoding='utf-8-sig'))
  for r in obj.get('channels',{}).get('locale',[]):
   if isinstance(r,dict):other.add(str(r.get('key','')).casefold())
 assert not {x['key'].casefold() for x in profile['channels']['locale'][:515]}.intersection(other)
 # Mandatory negative tests: mutation must be detectable.
 for typ in ('source','translate','duplicate','type','missing','dialogue'):
  bad=copy.deepcopy(profile);row=bad['channels']['locale'][96]
  if typ=='source':row['source']='source drift'
  elif typ=='translate':row['translation']=''
  elif typ=='duplicate':bad['channels']['locale'][97]['key']=row['key']
  elif typ=='type':row['display_type']='item_name'
  elif typ=='missing':bad['channels']['locale'].pop(96)
  elif typ=='dialogue':bad['channels']['locale'][92]['translation']=''
  try:verify(bad,src,wiki,r1,r2,dlg,original_six)
  except (AssertionError, KeyError):pass
  else:raise AssertionError('negative control not detected: '+typ)
 print('PASS R007: 32 titles, 64 descriptions/completion lines, 419 exact source-matched objectives, 1 system-message rule')
 print('PASS: upstream 1713 unique keys; R001-R006 old content retained; no other profile collision; 6 negative controls')
 print('LIMIT: no generated quest DB, Korean runtime, CommonLib registration, actual C# build or game UI verification')
if __name__=='__main__':main()
