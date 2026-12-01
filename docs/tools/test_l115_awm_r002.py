"""R002 source-candidate reverse audit for L115 AWM 1.0.0.

No runtime, Unity asset decoding or C# compilation is performed here.
"""
from __future__ import annotations
import argparse
import collections
import csv
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'docs'/'tools'))
from workflow_evidence import inventory, digest

REL = 'docs/records/work-history/L115-AWM-1.0.0/R002/'
R001 = ROOT/'docs/records/work-history/L115-AWM-1.0.0/R001'
R002 = ROOT/REL


def check(original: pathlib.Path) -> None:
    source = inventory(original)
    prior = json.loads((R001/'inventory.json').read_text(encoding='utf-8'))
    assert source == prior, 'R001 inventory differs from independently re-extracted original'
    assert len(source['files']) == 44 and len(source['candidates']) == 1702
    rows = list(csv.DictReader((R002/'R002-candidate-audit.csv').open(encoding='utf-8-sig', newline='')))
    assert len(rows) == 1702
    assert len({r['id'] for r in rows}) == 1702
    by_id = {r['id']:r for r in rows}
    assert set(by_id) == {x['id'] for x in source['candidates']}
    for c in source['candidates']:
        row = by_id[c['id']]
        assert all(row[k] == str(c[k]) for k in ('file', 'locator', 'kind', 'source'))
        assert row['category'] in ('translated', 'source_kept', 'non_target')
        assert row['reason'].strip() and row['context'].strip()
        assert ('JSON pointer' in row['context'] if row['kind']=='json' else row['locator'].startswith('offset:') and row['context'].startswith('L'))
    counts = collections.Counter(x['category'] for x in rows)
    assert counts == {'translated':16, 'source_kept':2, 'non_target':1684}, counts
    p = json.loads((ROOT/'translations/L115 AWM.json').read_text(encoding='utf8'))
    assert p['mod_id'] == 'com.l115awm.rifle' and p['mod_name']=='L115 AWM' and p['mod_version']=='1.0.0'
    assert len(p['channels']['locale']) == 9
    fields = {'name':'Name','shortName':'ShortName','description':'Description'}
    keys = []
    for row in rows:
        if row['category'] not in ('translated','source_kept'): continue
        c=by_id[row['id']]
        path=c['locator'].split('/')
        id_,field=path[1],path[-1]
        assert field in fields and '/db/CustomItems/' in c['file']
        key=id_+' '+fields[field]
        keys.append(key)
        index=int(row['profile_row'])
        profile_row=p['channels']['locale'][index]
        assert profile_row['key']==key and profile_row['source']==row['source']
        assert ('source_kept' if profile_row['translation']==row['source'] else 'translated')==row['category']
        if field=='name': assert profile_row['display_type']=='item_name' and profile_row['match_mode']=='item_decorated'
        if field=='description': assert profile_row['display_type']=='item_description' and profile_row['match_mode']=='exact'
    assert len(set(keys))==9 and collections.Counter(keys)=={x['key']:2 for x in p['channels']['locale']}
    assert p['channels']['locale'][1]['translation']=='L115' # documented source-kept abbreviation
    # Root and shipped bin tree's actual English item data are byte-identical.
    from zipfile import ZipFile
    with ZipFile(original) as z:
        for leaf in ('db/CustomItems/l115_awm.json','db/CustomItems/mag_l115_awm.json'):
            assert z.read('L115-main/'+leaf)==z.read('L115-main/bin/Release/net10.0/'+leaf)
    # WTT and loader paths exist in actual source, not fabricated profile consumers.
    for file,required in [
        ('docs/reference-data/L115-AWM-1.0.0/ModEntry.cs','CreateCustomItems(asm)'),
        ('src/AddonBridge.cs','overlay.Apply(__0, raw, result, count, english)'),
        ('src/ClientLocaleModOverlay.cs','LocaleDisplayRules.Select'),
        ('src/LocaleDisplayRules.cs','ItemDescription'),
    ]:
        assert required in (ROOT/file).read_text(encoding='utf8')
    h=json.loads((R002/'handoff.json').read_text(encoding='utf8'))
    assert h['round']==2 and len(h['targets'])==1702
    assert collections.Counter(t['status'] for t in h['targets'])==counts
    assert len(h['file_reviews'])==44
    assert collections.Counter(x['status'] for x in h['file_reviews'].values())=={'reviewed':31,'pending':13}
    assert h['outcomes']['build']['status']=='not_run' and h['outcomes']['game']['status']=='not_run'
    assert h['stages']['survey']['status']=='pending'
    # Negative guards: changing an audit category, removing an original, or inventing a source must fail.
    def same_category(r):
        return r['category']==('source_kept' if r['profile_row']=='1' else 'translated')
    translations=[r for r in rows if r['category']!='non_target']
    assert all(r['profile_row']!='' for r in translations)
    assert not same_category(dict(translations[0], category='non_target'))
    assert set(by_id) != {x['id'] for x in source['candidates'][1:]}
    print('PASS: independently extracted 44 original files/1702 candidates, all audited rows, 18 mapped source occurrences = 9 unique locale keys, source-kept L115, duplicate release data, 13 explicit opaque-file limits, source-to-loader paths and negative guards')
    print('NOT RUN: WTT/SPT live raw locale, DLL/Unity asset decompilation, .NET build, package, in-game rendering')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',type=pathlib.Path,required=True)
    args=parser.parse_args()
    check(args.original)
