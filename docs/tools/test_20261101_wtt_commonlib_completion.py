#!/usr/bin/env python3
"""Check original item ShortName/source and seven-profile additive regression.

Run: python -B docs/tools/test_20261101_wtt_commonlib_completion.py --original Mod_Sources.zip --baseline SPT-Korean-Mod-Translation-Addon-1.0.4-WTT-CommonLib-Followup-Source.zip
Static evidence only; not a game or compile test.
"""
import argparse, collections, csv, hashlib, io, json, pathlib, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
REC=ROOT/'docs/records/work-history/20261101-wtt-commonlib-completion'

def run(mod_sources,baseline):
    additions=json.loads((REC/'added_rows.json').read_text(encoding='utf-8'))
    reviews=list(csv.DictReader((REC/'candidate_final_review.csv').open(encoding='utf-8-sig',newline='')))
    assert len(reviews)==1061 and len(additions)==30
    assert len({x['key'].casefold() for x in reviews})==1061
    assert set(x['key'] for x in additions)==set(x['key'] for x in reviews if x['final_decision']=='translate_shortname')
    assert all(x['direct_source_agrees']=='true' for x in reviews)
    with zipfile.ZipFile(mod_sources) as big,zipfile.ZipFile(baseline) as old:
        orig={}; overridden={}; toadd=collections.defaultdict(list)
        for row in additions:
            if row['archive'] not in orig:
                orig[row['archive']]=zipfile.ZipFile(io.BytesIO(big.read(row['archive'])))
            z=orig[row['archive']]
            raw=z.read(row['source_file'])
            assert hashlib.sha256(raw).hexdigest()==row['original_file_sha256'],row['key']
            obj=json.loads(raw.decode('utf-8-sig'))
            val=obj[row['item_id']]['locales']['en']['shortName']
            if row['archive'] not in overridden:
                all_en={}
                for name in z.namelist():
                    if '/customlocales/' in name.casefold() and name.casefold().endswith('/en.json'):
                        all_en.update(json.loads(z.read(name).decode('utf-8-sig')))
                overridden[row['archive']]=all_en
            assert overridden[row['archive']].get(row['key'],val)==row['expected_english'],row['key']
            assert row['key'].endswith(' ShortName')
            assert row['final_translation'].strip()==row['final_translation'] and row['final_translation']
            toadd[row['profile']].append({k:row['key' if k=='key' else 'expected_english' if k=='source' else 'final_translation' if k=='translation' else k] if k!='match_mode' else 'item_decorated' for k in ('key','source','translation','match_mode')})
        assert len(toadd)==7
        path_map={p.name:p for p in (ROOT/'translations').glob('*.json')}
        beforeprofiles={p for p in old.namelist() if p.startswith('translations/') and p.endswith('.json')}
        assert beforeprofiles=={'translations/'+name for name in path_map}
        for name,path in path_map.items():
            source=old.read('translations/'+name)
            if name not in toadd:
                assert path.read_bytes()==source, 'unrelated profile changed: '+name
            else:
                before=json.loads(source.decode('utf-8-sig'))
                after=json.loads(path.read_text('utf-8-sig'))
                assert before['mod_version']==after['mod_version']
                assert list(after)==list(before)
                assert after['channels']['locale'][:len(before['channels']['locale'])]==before['channels']['locale'],name
                assert after['channels']['locale'][len(before['channels']['locale']):]==toadd[name],name
                prev_ids=collections.Counter(x['key'].casefold() for x in before['channels']['locale'])
                ids=collections.Counter(x['key'].casefold() for x in after['channels']['locale'])
                assert {k:v for k,v in ids.items() if v>1}=={k:v for k,v in prev_ids.items() if v>1},'new locale alias collision: '+name
        globally=collections.defaultdict(list)
        for name,path in path_map.items():
            for e in json.loads(path.read_text('utf-8-sig')).get('channels',{}).get('locale',[]):
                globally[e['key'].casefold()].append(name)
        for row in additions:
            assert globally[row['key'].casefold()]==[row['profile']],(row['key'],globally[row['key'].casefold()])
        csvpath=ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
        version={r['filename']:r for r in csv.DictReader(csvpath.open(encoding='utf-8-sig',newline=''))}
        for name in toadd:
            data=json.loads(path_map[name].read_text('utf-8-sig'))
            assert data.get('mod_version')==version[name]['version']
        return dict((name,len(rows)) for name,rows in toadd.items())

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--original',required=True);a.add_argument('--baseline',required=True);p=a.parse_args()
    print('PASS: 30 independent source ID/English key/CustomLocales and item-file SHA-256 checks')
    print('PASS: 1,061 complete candidate decisions (static source; not runtime)',run(p.original,p.baseline))
    print('PASS: 121 profile regression; 7 append-only, others unchanged; no new key collision')
    print('PASS: changed profile mod_version metadata matches version register')
