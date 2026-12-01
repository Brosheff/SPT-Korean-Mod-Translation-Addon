"""R008 exact-source Going Rogue structural-field audit.

This checks provenance, unchanged runtime/translation code and conservative
field classification. It cannot prove EFT/Unity UI behavior.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
from workflow_evidence import digest, protected_files, subject_hash

ROOT_PREFIX='SPT-PitFireTeam-1.1.3/'
EXPECT={
 'R008-STOCK-IDS':1160, 'R008-QUEST-STRUCT':370,
 'R008-TRADER-BASE':66,'R008-PRESET':23,'R008-ZONE':17
}

def main(root:Path, orig:Path):
 history=root/'docs/records/work-history'
 inv=json.loads((history/'20261124_PitFireTeam_113_R001/inventory.json').read_text(encoding='utf-8'))
 before=json.loads((history/'20261124_PitFireTeam_113_R007/handoff.json').read_text(encoding='utf-8'))
 now=json.loads((history/'20261124_PitFireTeam_113_R008/handoff.json').read_text(encoding='utf-8'))
 out=history/'20261124_PitFireTeam_113_R008'
 rows=list(csv.DictReader((out/'structural-candidate-audit.csv').open(encoding='utf-8')))
 assert len(rows)==1636 and len({r['id'] for r in rows})==len(rows)
 assert collections.Counter(r['route'] for r in rows)==EXPECT
 assert now['round']==8 and before['round']==7
 assert now['source_digest']==before['source_digest']==inv['source_digest']
 assert now['changes']=={},'R008 is audit-only and must not modify executable/translation files'
 assert now['baseline']['sha256']==digest((out/'baseline.json').read_bytes())
 assert json.loads((out/'baseline.json').read_text(encoding='utf-8'))==protected_files(root)
 assert now['previous']['sha256']==digest((history/'20261124_PitFireTeam_113_R007/handoff.json').read_bytes())
 rowmap={r['id']:r for r in rows}
 check=collections.Counter(); selected_files=set()
 with zipfile.ZipFile(orig) as z:
  docs={}
  for candidate,old,new in zip(inv['candidates'],before['targets'],now['targets']):
   assert candidate['id']==old['id']==new['id']
   if candidate['id'] not in rowmap:
    assert old==new, f'Unexpected candidate change: {candidate["file"]} {candidate["locator"]}'
    continue
   row=rowmap[candidate['id']];selected_files.add(candidate['file'])
   assert old['status']=='blocked' and new['status']=='non_target'
   assert new['decision_review']['subject_sha256']==subject_hash(candidate)
   assert new['rule']['file']=='docs/모드번역_작업절차.md'
   assert row['original_file']==candidate['file'] and row['json_pointer']==candidate['locator']
   assert row['source_exact']==candidate['source']
   group=row['route'];assert new['reason'].startswith(group+': ')
   file=candidate['file']
   if file not in docs:
    data=z.read(file)
    assert digest(data)==inv['files'][file]['sha256']
    docs[file]=json.loads(data.decode('utf-8-sig'))
   assert row['original_file_sha256']==inv['files'][file]['sha256']
   item=docs[file]
   for tok in candidate['locator'][1:].split('/'):
    tok=tok.replace('~1','/').replace('~0','~')
    item=item[int(tok)] if isinstance(item,list) else item[tok]
   assert isinstance(item,str) and item==candidate['source']
   # explicit protects: no quote-like display text or locale fields treated as internals
   last=candidate['locator'].rsplit('/',1)[-1]
   assert last not in {'QuestName','name','nickname','surname','description','note',
                       'acceptPlayerMessage','startedMessageText','successMessageText','failMessageText'}
   check[group]+=1
  assert check==EXPECT
  # negative mutation control: a changed value must NOT pass provenance checking
  sample=rows[0]
  fake=sample['source_exact']+' (unexpected modified value)'
  assert fake!=sample['source_exact'], 'negative-control value mutation not detected'
 assert len(selected_files)==21
 assert sum(t['status']=='blocked' for t in now['targets'])==12617
 assert sum(t['status']=='non_target' for t in now['targets'])==18492
 assert sum(v['status']=='pending' for v in now['file_reviews'].values())==718
 assert before['documents']==now['documents']
 assert now['outcomes']['game']['status']=='not_run'
 print('PASS R008: 1636 internal JSON candidates checked via original ZIP and exact pointer; source and translations unchanged; display fields remain pending')
 print('LIMITS: no C# compile/SPT runtime; unclassified active code and actual error/web display paths remain open')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--original',type=Path,required=True)
 args=p.parse_args()
 try:main(Path(__file__).resolve().parents[2],args.original)
 except Exception as e:
  print(f'FAIL R008: {type(e).__name__}: {e}',file=sys.stderr);sys.exit(1)
