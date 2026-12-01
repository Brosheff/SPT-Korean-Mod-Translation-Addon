"""Independent static upstream-to-profile audit for L115 AWM R001.

Usage: python -B docs/tools/test_l115_awm_r001.py --original /path/to/L115-main
This is not a runtime WTT/SPT or actual C# build test.
"""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIELDS = {'name': 'Name', 'shortName': 'ShortName', 'description': 'Description'}
IDS = {'075bf2c90db641beb8b42453': 0,
       'eec8a5a46424c950d2cc58f7': 5,
       '3a98207c131501610751e6d1': 10}


def check(original: Path, profile: dict):
    metadata = (original / 'ModMetadata.cs').read_text(encoding='utf-8-sig')
    entry = (original / 'ModEntry.cs').read_text(encoding='utf-8-sig')
    assert '"com.l115awm.rifle"' in metadata and 'new("1.0.0")' in metadata
    assert 'CustomItemServiceExtended.CreateCustomItems(asm)' in entry
    assert profile['mod_id'] == 'com.l115awm.rifle' and profile['mod_version'] == '1.0.0'
    assert profile['target_spt'] == '4.1.6' and profile['mod_name'] == 'L115 AWM'
    assert set(profile['channels']) == {'locale'}
    rows = profile['channels']['locale']
    keys = [r['key'] for r in rows]
    assert len(rows) == 9 and len(keys) == len(set(keys))
    upstream = {}
    for source in ('l115_awm.json', 'mag_l115_awm.json'):
        obj = json.loads((original / 'db' / 'CustomItems' / source).read_text(encoding='utf-8-sig'))
        for item_id, item in obj.items():
            assert item_id not in upstream
            assert set(item['locales']) == {'en'}
            for field, suffix in FIELDS.items():
                upstream[item_id + ' ' + suffix] = item['locales']['en'][field]
    assert set(keys) == set(upstream)
    by_key = {r['key']: r for r in rows}
    for key, source in upstream.items():
        r = by_key[key]
        assert r['source'] == source and r['translation'].strip(), key
        assert not any(f in r for f in ('translation_bilingual','source_variants','seed_missing','source_alternatives'))
        suffix = key.rsplit(' ', 1)[-1]
        if suffix == 'Name':
            assert r.get('display_type') == 'item_name' and r.get('match_mode') == 'item_decorated'
        elif suffix == 'Description':
            assert r.get('display_type') == 'item_description' and r.get('match_mode') == 'exact'
            assert r['translation'].endswith('입니다.') and not r['translation'].startswith('[')
            assert '(L115 AWM)' not in r['translation']
        else:
            assert r.get('match_mode') == 'exact'
    for item_id, capacity in IDS.items():
        name = by_key[item_id+' Name']['translation']
        short = by_key[item_id+' ShortName']['translation']
        if capacity:
            assert name.startswith(f'{capacity}발, '), name
            assert '.338 Lapua Magnum' in name and name.endswith('탄창'), name
            assert str(capacity) in by_key[item_id + ' Description']['source']
            assert re.search(r'\d+발', by_key[item_id+' Description']['translation'])
        else:
            assert '볼트액션 저격소총' in name
            assert short == 'L115'  # original model code is intentionally preserved
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    args = parser.parse_args()
    profile = json.loads((ROOT/'translations'/'L115 AWM.json').read_text(encoding='utf-8'))
    rows = check(args.original, profile)
    # Confirm data/ledger/source identity and public generated support metadata.
    csv_path = ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with csv_path.open(encoding='utf-8-sig', newline='') as fh:
        found = [r for r in csv.DictReader(fh) if r['filename'] == 'L115 AWM.json']
    assert len(found) == 1 and found[0]['profile_id'] == 'com.l115awm.rifle'
    assert found[0]['version'] == '1.0.0' and found[0]['archive'] == 'L115-main.zip'
    assert '| L115 AWM.json | 1.0.0 | L115-main.zip |' in (ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text()
    assert 'L115 AWM' in (ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8-sig')
    # The check must reject an actual introduced source mismatch and missing entry.
    mutated = json.loads(json.dumps(profile))
    mutated['channels']['locale'][0]['source'] += ' changed'
    try:
        check(args.original, mutated)
    except AssertionError:
        pass
    else:
        raise AssertionError('source mismatch was not detected')
    mutated = json.loads(json.dumps(profile))
    mutated['channels']['locale'].pop()
    try:
        check(args.original, mutated)
    except AssertionError:
        pass
    else:
        raise AssertionError('missing locale entry was not detected')
    print('PASS: L115 original identity, WTT call, 3 original IDs, 9 source keys and exact English, Korean semantic/format guards, 1 version CSV/ledger/support entry, negative mutation guards')
    print('NOT RUN: WTT 3.0.6 binary runtime, SPT server client merge, gameplay display, .NET compilation')


if __name__ == '__main__':
    main()
