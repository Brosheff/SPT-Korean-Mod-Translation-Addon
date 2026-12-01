#!/usr/bin/env python3
"""Verify R076 TGC original English source snapshot; no runtime assertion."""
import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
P=ROOT/'translations/Tactical Gear Component.json'
A=ROOT/'docs/records/audits/weapon_20261103_R076_TGC/individual_57_semantic_reviews.csv'
def main():
 d=json.loads(P.read_text(encoding='utf-8'))
 assert d['mod_version']=='3.0.0'
 lookup={x['key']:x for x in d['channels']['locale']}
 assert len(lookup)==len(d['channels']['locale'])==341
 rows=list(csv.DictReader(A.open(encoding='utf-8-sig',newline='')))
 assert len(rows)==57 and len(set(r['history_record_index'] for r in rows))==57
 for r in rows:
  assert lookup[r['key']]['source']==r['source'],r['key']
  assert r['source_exact_ng']=='yes'
  # assert every current R076 correction still present; later work must provide follow-up rationale rather than silent regression
  if r['semantic_decision']=='corrected':assert lookup[r['key']]['translation']==r['after_translation'],r['key']
 print('PASS: R076 57 historical rows source snapshot; note: not runtime evidence')
if __name__=='__main__':main()
