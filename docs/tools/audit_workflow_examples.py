"""Repeatable source-only regression on the three supplied original ZIPs.

Missing profile entries are review findings, not proven in-game failures. Does
not rewrite originals, translations or manifests into a completed state.
"""
import argparse
import collections
import copy
import json
from pathlib import Path
import re
from workflow_evidence import inventory, read_json, strict_handoff, digest
from workspace_paths import require_record_output

ROOT = Path(__file__).resolve().parents[2]
ARCHIVES = ('ISB-Aishi-2.0.5.zip','ISB-Special-Forces-2.0.2.zip','PressurePads-1.1.3.zip')


def audit(original_dir, root=ROOT):
    profiles = [(p,read_json(p)) for p in (root/'translations').glob('*.json')]
    rows = collections.defaultdict(list)
    all_sources = set()
    for p, doc in profiles:
        for channel, entries in doc.get('channels',{}).items():
            if channel == 'reference_only':
                continue
            for row in entries:
                if isinstance(row.get('source'),str):
                    all_sources.add(row['source'])
                if channel == 'locale':
                    rows[row['key'].casefold()].append((p.name,row))
    for p in (root/'config-ui').glob('*.json'):
        doc=read_json(p)
        for row in doc.get('entries',[]):
            all_sources.update(v for k,v in row.items() if k.startswith('source_') and isinstance(v,str))
        for row in doc.get('categories',[]):
            all_sources.add(row.get('source',''))
    result={}
    for name in ARCHIVES:
        path=original_dir/name
        inv=inventory(path)
        findings=[]
        for c in inv['candidates']:
            file=c['file'].lower()
            if not c['source'].strip():
                continue # Empty optional messages are not missing translations.
            if c['kind']=='json' and '/locales/en/' in c['locator'].lower():
                if c['source'] not in all_sources:
                    area='clothing' if 'cloth' in file else 'item' if 'item' in file else 'embedded_locale'
                    findings.append({**c,'finding':'embedded_english_unregistered_review_generated_key','area':area})
                continue
            if c['kind']=='json' and re.search(r'/(?:en|en-us|english)\.json$',file):
                if 'subtitle' in file:
                    if c['key']=='text' and c['source'] not in all_sources:
                        findings.append({**c,'finding':'subtitle_text_unregistered_review_dedicated_loader','area':'subtitle'})
                    continue
                matches=rows.get((c['key'] or '').casefold(),[])
                if not matches:
                    state='unregistered_key_review_native_or_generated_path'
                elif not any(c['source'] in [r['source'],*(r.get('source_variants') or [])] for _,r in matches):
                    state='registered_key_source_mismatch_review_supplier'
                else:
                    continue
                area=('subtitle' if 'subtitle' in file else 'quest' if 'quest' in file else
                      'clothing' if 'cloth' in file else 'locale')
                findings.append({**c,'finding':state,'area':area})
            elif c['kind'] in ('literal','dynamic_literal','unparsed_literal') and re.search('[A-Za-z]',c['source']) and c['source'] not in all_sources:
                findings.append({**c,'finding':'unregistered_literal_review_display_context','area':'code'})
        broken=copy.deepcopy(inv)
        removed=broken['candidates'].pop()
        errors=strict_handoff(root,{'schema_version':2},broken,path,True)
        if not any('independent extraction' in e for e in errors):
            raise AssertionError('real-source inventory deletion was not detected: '+name)
        result[name]={'archive_sha256':digest(path.read_bytes()),'source_digest':inv['source_digest'],
                      'files':len(inv['files']),'candidates':len(inv['candidates']),
                      'file_modes':dict(collections.Counter(x['mode'] for x in inv['files'].values())),
                      'findings_by_area':dict(collections.Counter(x['area'] for x in findings)),
                      'findings_by_reason':dict(collections.Counter(x['finding'] for x in findings)),
                      'deliberate_candidate_deletion':{'id':removed['id'],'result':errors},
                      'findings':findings}
    return {'scope':'source-to-current-profiles; no build/game claims',
            'limitations':['Source ZIP release names differ from internal assembly versions.',
                           'Native, generated and dynamic routes need source review; English is not automatically a missing translation.',
                           'Existing partial translation ZIP identity has not been established; current profiles are the comparison baseline.'],
            'archives':result}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original-dir',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    output=require_record_output(args.report)
    report=audit(args.original_dir)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for name,data in report['archives'].items():
        print(name, json.dumps({k:v for k,v in data.items() if k not in ('findings','deliberate_candidate_deletion')},ensure_ascii=False))


if __name__=='__main__':
    main()
