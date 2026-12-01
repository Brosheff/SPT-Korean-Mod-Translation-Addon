#!/usr/bin/env python3
"""R006 independently check original inventory, candidate audit and cumulative non-regression.

Static-only checks. Does not compile C# or inspect EFT rendering/functional play.
"""
import collections
import csv
import hashlib
import json
import pathlib
import sys
import zipfile
sys.dont_write_bytecode = True

ROOT = pathlib.Path(__file__).resolve().parents[2]
ROUND = ROOT / 'docs/records/work-history/Stance-Overhaul-0.1.1/R006'
SOURCE = ROOT / 'docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip'
PREVIOUS = pathlib.Path('/mnt/data/SPT-Korean-Mod-Translation-Addon-v1.0.7-Stance-Overhaul-0.1.1-R005-Source.zip')

def sha(raw): return hashlib.sha256(raw).hexdigest()
def require(condition, message):
    if not condition: raise AssertionError(message)

def main():
    inventory=json.loads((ROUND/'inventory.json').read_text(encoding='utf-8'))
    with zipfile.ZipFile(SOURCE) as z:
        names={n for n in z.namelist() if not n.endswith('/')}
        require(set(inventory['files'])==names,'original inventory misses/repeats source files')
        for n, item in inventory['files'].items():
            require(sha(z.read(n))==item['sha256'], 'original file bytes altered '+n)
    require(len(inventory['files'])==59,'original file count')
    require(len(inventory['candidates'])==674,'string candidate count')
    candidate={c['id']:c for c in inventory['candidates']}
    require(len(candidate)==674,'candidate IDs duplicate')
    with (ROUND/'R006-candidate-audit.csv').open(encoding='utf-8-sig',newline='') as inp:
        rows=list(csv.DictReader(inp))
    require(len(rows)==674,'candidate audit row count')
    require({r['candidate_id'] for r in rows}==set(candidate),'candidate audit IDs mismatch')
    require(len({r['candidate_id'] for r in rows})==674,'duplicate audit rows')
    counts=collections.Counter()
    for r in rows:
        c=candidate[r['candidate_id']]
        require((r['original_path'],r['locator'],r['source'],r['kind']) == (c['file'],c['locator'],c['source'],c['kind']),'candidate field mismatch '+r['candidate_id'])
        require(r['review_reason'].strip() and r['original_code_excerpt'].strip(),'missing judgement evidence '+r['candidate_id'])
        require(r['status'] in ('translated','non_target'),'unresolved candidate '+r['candidate_id'])
        if r['status']=='translated':
            require(r['translation'].strip() and r['linked_profile_key'].strip(),'incomplete translated candidate '+r['candidate_id'])
        else:
            require(not r['translation'].strip(),'non-target has unexpected translation '+r['candidate_id'])
        counts[(r['status'],r['classification'])]+=1
    require(sum(v for (s,k),v in counts.items() if s=='translated')==411,'translated candidate count')
    require(sum(v for (s,k),v in counts.items() if s=='non_target')==263,'non-target candidate count')
    print('PASS: original 59 file digests, 674 extracted candidates, 674 individually classified records')
    print('PASS: 411 translated and 263 non-target candidate occurrences')
    with (ROUND/'R006-file-audit.csv').open(encoding='utf-8-sig',newline='') as inp:
        audit=list(csv.DictReader(inp))
    require(len(audit)==59 and set(r['original_path'] for r in audit)==set(inventory['files']),'file audit scope mismatch')
    per_file=collections.defaultdict(list)
    for row in rows: per_file[row['original_path']].append(row)
    for r in audit:
        src=inventory['files'][r['original_path']]
        require(r['sha256']==src['sha256'] and r['file_mode']==src['mode'],'file review checksum mismatch '+r['original_path'])
        require(int(r['candidate_count'])==len(per_file[r['original_path']]),'file candidate count mismatch')
        for name,st in [('translated_candidate_count','translated'),('non_target_candidate_count','non_target')]:
            require(int(r[name])==sum(v['status']==st for v in per_file[r['original_path']]),'file status count mismatch '+r['original_path'])
        require(r['file_review'] and r['visible_output_or_boundary'],'file review rationale missing')
    print('PASS: 59 file-by-file source/flow reviews cross-check with candidate audit')
    f12=json.loads((ROOT/'config-ui/com.fontaine.spt-stance-overhaul.json').read_text(encoding='utf-8-sig'))
    wheel=json.loads((ROOT/'translations/Stance Overhaul.json').read_text(encoding='utf-8-sig'))
    require(len(f12['entries'])==250 and len(f12['categories'])==17,'F12 profile scope changed')
    require(sum(bool(e['source_description']) for e in f12['entries'])==133,'nonempty descriptions changed')
    require(sum(not bool(e['source_description']) for e in f12['entries'])==117,'empty description count changed')
    require(len(wheel['channels']['small_ui'])==11,'wheel label count changed')
    require(sum(len(e.get('values',[])) for e in f12['entries'])==42,'6 slices x 7 enum display values changed')
    print('PASS: F12 250 settings, 17 sections, 133 descriptions / 117 empty, wheel 11 labels and 42 enum render mappings')
    if PREVIOUS.is_file():
        with zipfile.ZipFile(PREVIOUS) as z:
            for n in ['config-ui/com.fontaine.spt-stance-overhaul.json','translations/Stance Overhaul.json','src/StanceOverhaulWheelHooks.cs','src/Plugin.cs','src/ConfigManagerProfiles.cs','src/ConfigurationManagerHooks.cs']:
                require(sha(z.read(n))==sha((ROOT/n).read_bytes()),'regression: runtime/profile changed '+n)
        print('PASS: R005 runtime and translation profile files preserved byte-for-byte')
    else:
        print('LIMIT: cumulative R005 archive unavailable, comparison not run')
    handoff=json.loads((ROUND/'handoff.json').read_text(encoding='utf-8'))
    require(len(handoff['targets'])==674 and len(handoff['file_reviews'])==59,'handoff does not record all audit rows')
    require(collections.Counter(t['status'] for t in handoff['targets'])=={'translated':411,'non_target':263},'handoff status mismatch')
    print('PASS: handoff manifest coverage; does not substitute for build, game test or independent review')

if __name__=='__main__': main()
