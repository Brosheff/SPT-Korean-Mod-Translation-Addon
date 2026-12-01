#!/usr/bin/env python3
"""Independent regression check for the WTT item short-name follow-up.
Usage: python -B docs/tools/test_20261101_wtt_commonlib_followup.py --mod-sources Mod_Sources.zip --baseline PREVIOUS_SOURCE.zip
This tool does not modify the project. It does not assert in-game rendering.
"""
import argparse, collections, hashlib, io, json, pathlib, zipfile

ROOT=pathlib.Path(__file__).resolve().parents[2]
ADDED=ROOT/'docs/records/work-history/20261101-wtt-commonlib-followup/added_rows.json'
TARGETS=['JSOC Service Weapon Replacment Program.json','WTT- Armory.json','C11 - True North.json']

def check(mod_sources, baseline):
    additions=json.loads(ADDED.read_text(encoding='utf-8'))
    assert len(additions)==38, len(additions)
    assert len({x['key'] for x in additions}) == len(additions), 'duplicate added IDs'
    assert len({(x['archive'],x['item_id'],x['key']) for x in additions})==len(additions)
    source_cache={}
    overrides={}
    with zipfile.ZipFile(mod_sources) as archives, zipfile.ZipFile(baseline) as before:
        for row in additions:
            a=row['archive']
            if a not in source_cache:
                source_cache[a]=zipfile.ZipFile(io.BytesIO(archives.read(a)))
            inner=source_cache[a]
            original=inner.read(row['source_file'])
            assert hashlib.sha256(original).hexdigest()==row['source_sha256'],row['key']
            data=json.loads(original.decode('utf-8-sig'))
            initial=data[row['item_id']]['locales']['en']['shortName']
            if a not in overrides:
                en={}
                for name in inner.namelist():
                    if '/customlocales/' in name.lower() and name.lower().endswith('/en.json'):
                        en.update(json.loads(inner.read(name).decode('utf-8-sig')))
                overrides[a]=en
            effective=overrides[a].get(row['key'],initial)
            assert effective==row['expected_english'],(a,row['key'],effective,row['expected_english'])
        prev={}
        for name in TARGETS:
            current=json.loads((ROOT/'translations'/name).read_text(encoding='utf-8-sig'))
            original=json.loads(before.read('translations/'+name).decode('utf-8-sig'))
            prev[name]=len(original['channels']['locale'])
            new_rows=[r for r in additions if r['target_profile']==name]
            assert list(current)==list(original),name
            orig_count=len(original['channels']['locale'])
            assert current['channels']['locale'][:orig_count]==original['channels']['locale'],name
            assert current['channels']['locale'][orig_count:]==[
                {k:v for k,v in [('key',r['key']),('source',r['expected_english']),('translation',r['translation']),('match_mode','item_decorated')]}
                for r in new_rows], name
            masked=dict(current);masked['channels']=dict(current['channels']);masked['channels']['locale']=original['channels']['locale']
            assert masked==original,'unexpected profile metadata changed: '+name
            assert current.get('mod_version')==original.get('mod_version')
            seen=set()
            for entry in current['channels']['locale']:
                assert entry['key'] not in seen, 'duplicate row '+entry['key']; seen.add(entry['key'])
        for name in before.namelist():
            if name.startswith('translations/') and name.endswith('.json') and pathlib.PurePosixPath(name).name not in TARGETS:
                assert (ROOT/name).read_bytes()==before.read(name),'unrelated profile altered: '+name
    # all profiles: guard against another profile's new key shadowing
    index=collections.defaultdict(list)
    for f in (ROOT/'translations').glob('*.json'):
        obj=json.loads(f.read_text(encoding='utf-8-sig'))
        for e in obj.get('channels',{}).get('locale',[]):index[e['key'].lower()].append(f.name)
    for row in additions:
        assert index[row['key'].lower()]==[row['target_profile']],('cross-profile duplicate',row['key'],index[row['key'].lower()])
    return prev

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mod-sources',required=True);p.add_argument('--baseline',required=True)
    a=p.parse_args()
    counts=check(a.mod_sources,a.baseline)
    print('PASS: 38 exact item IDs/English source paths, CustomLocales overrides, source SHA-256')
    print('PASS: all previous locale rows retained; other translation profiles byte-for-byte unchanged')
    print('PASS: no added-key collisions; all three profiles retained their mod_version')
    print('baseline profile counts:',counts)
    print('NOTE: runtime server locales, compilation and in-game display were not tested')
