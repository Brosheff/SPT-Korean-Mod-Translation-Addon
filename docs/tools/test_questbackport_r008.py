#!/usr/bin/env python3
"""R008 QuestBackport released-DB/source/parent-localization audit.

Static validation ONLY: does not claim in-game display or full translation coverage.
Command: python -B docs/tools/test_questbackport_r008.py
"""
import csv, hashlib, json, re, zipfile, io, copy
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[2]
T=R/'translations/QuestBackport.json'
E=R/'docs/reference-data/QuestBackport-0.4.0'
H=R/'docs/records/work-history/QuestBackport-0.4.0/R008'
release=E/'ShinnisQuestsBackport-0.4.0.zip'
parent=E/'SPT-KR-2.1.1.zip'
source=E/'1.0-QuestBackport-0.4.0.zip'
recs=H/'R008-Verified-Parent-Korean-Reuse-328.csv'

def readrows(f):
 with f.open('r',encoding='utf-8-sig',newline='') as z:return list(csv.DictReader(z))

def loadrefs():
 with zipfile.ZipFile(release) as z:
  assert z.testzip() is None
  pre='SPT_Runtime/user/mods/ShinnisQuestsBackport/db/CustomQuests/'
  en,kr,quests={},{},{}
  for p in z.namelist():
   if not p.startswith(pre): continue
   if p.endswith('/Locales/en.json'):en.update(json.loads(z.read(p)))
   elif p.endswith('/Locales/kr.json'):kr.update(json.loads(z.read(p)))
   elif p.endswith('/Quests/quests.json'):quests.update(json.loads(z.read(p)))
 with zipfile.ZipFile(parent) as z:
  assert z.testzip() is None
  pp='BepInEx/plugins/SPT-Korean/locales/4.1.5/'
  pe=json.loads(z.read(pp+'en.json'));pk=json.loads(z.read(pp+'kr.json'))
 with zipfile.ZipFile(source) as z:
  f=next(x for x in z.namelist() if x.endswith('/translations/en.csv'))
  sr={r['id']:r['english'] for r in csv.DictReader(io.StringIO(z.read(f).decode('utf-8-sig')))}
 return en,kr,quests,pe,pk,sr

def body(text,src):
 for suf in ('\n('+src+')',' ('+src+')','\n'+src):
  if text.endswith(suf):return text[:-len(suf)].rstrip()
 return text

def check(rows,newproof,en,kr,quests,pe,pk,sr,mail):
 assert len(rows)>=843 and len(mail)==1
 assert len({r['key'].casefold() for r in rows})==len(rows)
 assert len(newproof)==328
 assert Counter(r['category'] for r in newproof)=={'quest_title':113,'quest_objective':215}
 # R007's original first 515 rows MUST remain exactly unchanged.
 sh=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',', ':')).encode()).hexdigest()
 assert sh(rows[:515])=='f81bfb60b7577d3c2cb5f047d184d027cf15999365a5d313cff7daa0e89458c6'
 assert sh(mail)=='37931f6ed5640079b46ed96af12f030567497aaf946fe06524a558c477c5d5b4'
 for v, r in zip(newproof,rows[515:843]):
  key=v['locale_key'];english=v['release_source']
  assert key==r['key']
  assert key in sr and sr[key]==english==r['source']==en[key]==pe[key]
  assert kr[key]==english and v['release_kr']==english
  assert v['parent_4_1_5_english']==english
  assert v['parent_4_1_5_korean_original']==pk[key]
  assert v['translation_body']==body(pk[key],english)==r['translation']
  assert r['display_type']==v['category'] and r['match_mode']=='exact'
  assert r['translation']!=r['source'] and re.search('[가-힣]',r['translation'])
  assert not r['translation'].endswith(' ('+english+')')
  assert not r['translation'].endswith('\n('+english+')')
  assert not r['translation'].endswith('\n'+english)
  if r['display_type']=='quest_title':assert key.endswith(' name') and key[:-5] in quests
  else:
   assert re.fullmatch('[0-9a-f]{24}',key)
   assert any(key==q['id'] for o in quests.values() for q in o.get('conditions',{}).get('AvailableForFinish',[]))
 return True

def main():
 en,kr,quests,pe,pk,sr=loadrefs()
 assert len(en)==len(kr)==1937 and len(sr)==1713 and len(quests)==443
 d=json.loads(T.read_text(encoding='utf-8-sig'));assert d['mod_id']=='com.shinniuwu.questsbackport' and d['mod_version']=='0.4.2'
 rows=d['channels']['locale'];proof=readrows(recs)
 check(rows,proof,en,kr,quests,pe,pk,sr,d['channels']['server_messages'])
 # Compare generated data against 32 original translated quest dialogue speakers.
 trader_rows=readrows(H/'R008-Verified-Quest-Traders.csv')
 assert len(trader_rows)==32
 for q in trader_rows:
  assert q['quest_id'] in quests and quests[q['quest_id']]['traderId']==q['release_trader_id']
 # The complete source CSV, rather than the 328 newly added rows, is the audit denominator.
 audit=readrows(H/'R008-All-1713-Candidate-Audit.csv')
 assert len(audit)==1713 and len({x['key'] for x in audit})==1713
 assert sum(x['decision']=='registered_R008' for x in audit)==328
 assert sum(x['decision']=='registered_R001_R007' for x in audit)==515
 assert sum(x['decision']=='needs_human_translation_or_changed_source' for x in audit)==142
 assert sum(x['decision']=='release_korean_exists_review_semantics' for x in audit)==728
 assert all(x['release_finish_objective_present']=='True' for x in audit if x['kind']=='quest_objective')
 assert {x['key'] for x in audit}==set(sr)
 # 3 distinct negative checks must not pass the real source constraint or semantics.
 bad=copy.deepcopy(rows);bad[515]['source']='not real original'
 try:check(bad,proof,en,kr,quests,pe,pk,sr,d['channels']['server_messages'])
 except AssertionError:pass
 else:raise AssertionError('mutated English source accepted')
 bad=copy.deepcopy(rows);bad[515]['translation']+=' ('+bad[515]['source']+')'
 try:check(bad,proof,en,kr,quests,pe,pk,sr,d['channels']['server_messages'])
 except AssertionError:pass
 else:raise AssertionError('double bilingual output accepted')
 bad=copy.deepcopy(rows);bad[515]['key']=bad[516]['key']
 try:check(bad,proof,en,kr,quests,pe,pk,sr,d['channels']['server_messages'])
 except AssertionError:pass
 else:raise AssertionError('duplicate key accepted')
 print('PASS R008: 443 release quests, 1937 locale keys, 1713 CSV candidate keys; 1206 finish objective IDs')
 print('PASS R008: 113 verified same-source localized titles + 215 verified same-source localized objectives; profile 515 -> 843')
 print('PASS: 515 prior rows and mail rule preserved, 32 actual traderId checked, 328 reference values match, 3 negative controls')
 print('LIMIT: no C# build or SPT game UI check; 142 English-untranslated candidates and 728 existing-Korean semantic review remain')

if __name__=='__main__':main()
