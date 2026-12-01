#!/usr/bin/env python3
"""Optional offline integrity/regression checks for the 2026-10-31 WTT item patch.

Reads user-supplied archives via explicit arguments. Does not run during build.
Verifies JSON data and original source, NOT runtime rendering.
"""
import argparse
import copy
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / 'docs/records/work-history/20261031-wtt-commonlib-items/added_rows.json'
PROFILE_NAME = "Epic's All in One.json"


def check_rows(rows, expected):
    by_key = {}
    for row in rows:
        k = row.get('key')
        if k in by_key:
            raise AssertionError('duplicate key: ' + str(k))
        by_key[k] = row
    for data in expected:
        key = data['key']
        if key not in by_key:
            raise AssertionError('missing key: ' + key)
        row = by_key[key]
        for field in ('source', 'translation'):
            if row.get(field) != data[field]:
                raise AssertionError(key + ': ' + field + ' was changed')
        if not row.get('translation'):
            raise AssertionError('empty translation: ' + key)
        if 'translation_bilingual' in row or 'source_variants' in row or row.get('seed_missing'):
            raise AssertionError('unverified workaround: ' + key)
    # Critical: inherited mode remains item_decorated for all added slots.
    mode = None
    for row in rows:
        mode = row.get('match_mode', mode)
        if row.get('key') in {r['key'] for r in expected} and mode != 'item_decorated':
            raise AssertionError('wrong effective match_mode: ' + row['key'])
    return len(by_key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mod-sources', required=True, type=Path)
    ap.add_argument('--baseline', required=True, type=Path)
    args = ap.parse_args()
    target = json.loads((ROOT/'translations'/PROFILE_NAME).read_text(encoding='utf-8'))
    manifest = json.loads(RECORD.read_text(encoding='utf-8'))
    entries = target['channels']['locale']
    expected = manifest['records']
    assert len(expected)==60 and len({r['key'] for r in expected})==60
    check_rows(entries, expected)
    assert target['mod_version']=='5.0.2'
    # All previous localization rows and their order must remain unchanged.
    with ZipFile(args.baseline) as z:
        old = json.loads(z.read('translations/'+PROFILE_NAME).decode('utf-8-sig'))
    assert target['channels']['locale'][:len(old['channels']['locale'])] == old['channels']['locale'], 'existing locale rows changed'
    assert {k:v for k,v in target.items() if k!='channels'} == {k:v for k,v in old.items() if k!='channels'}, 'profile metadata changed'
    assert {k:v for k,v in target['channels'].items() if k!='locale'} == {k:v for k,v in old['channels'].items() if k!='locale'}, 'other channels changed'
    assert len(entries)-len(old['channels']['locale'])==60
    # Source strings must match direct original CustomItems English, not old JSON values.
    with ZipFile(args.mod_sources) as outer:
        import hashlib
        inner_bytes=outer.read('EpicRangeTime-Weapons-5.0.2.zip')
        assert hashlib.sha256(inner_bytes).hexdigest()==manifest['source_archive_sha256']
        with ZipFile(io.BytesIO(inner_bytes)) as inner:
            cache={}
            for data in expected:
                fn=data['original_path']
                if fn not in cache:cache[fn]=json.loads(inner.read(fn).decode('utf-8-sig'))
                id_, field = data['key'].split(' ',1)
                field_name={'Name':'name','ShortName':'shortName','Description':'description'}[field]
                assert cache[fn][id_]['locales']['en'][field_name] == data['source'], ('original mismatched',data['key'])
            # For these keys, verify there is no CustomLocales/en.json override that would change their effective source.
            overrides={}
            for name in inner.namelist():
                if '/customlocales/' in name.lower() and name.lower().endswith('/en.json'):
                    try: overrides.update(json.loads(inner.read(name).decode('utf-8-sig')))
                    except Exception:pass
            for data in expected:
                assert data['key'] not in overrides or overrides[data['key']]==data['source'], ('locale override',data['key'])
    # Ensure these keys do not exist in any other profile; first-match winner must be unambiguous.
    added_keys={e['key'].lower() for e in expected}
    for f in (ROOT/'translations').glob('*.json'):
        if f.name==PROFILE_NAME:continue
        other=json.loads(f.read_text(encoding='utf-8-sig'))
        conflicting=[r['key'] for r in other.get('channels',{}).get('locale',[]) if r['key'].lower() in added_keys]
        assert not conflicting, (f.name,conflicting)
    # Verify tests can actually detect the critical regressions, not just pass a golden sample.
    cases=0
    for variant in ('drop','source','translation','match_mode','duplicate'):
        test=copy.deepcopy(entries)
        idx=next(i for i,r in enumerate(test) if r.get('key')==expected[0]['key'])
        if variant=='drop':test.pop(idx)
        elif variant=='source':test[idx]['source']='incorrect input'
        elif variant=='translation':test[idx]['translation']='corrupt translation'
        elif variant=='match_mode':test[idx]['match_mode']='exact'
        elif variant=='duplicate':test.append(copy.deepcopy(test[idx]))
        try:check_rows(test,expected)
        except AssertionError:cases+=1
        else:raise AssertionError('mutation was not detected: '+variant)
    print('PASS: source 60/60; old rows preserved; no overlapping keys; inherited modes; 5/5 negative injections')

if __name__=='__main__':main()
