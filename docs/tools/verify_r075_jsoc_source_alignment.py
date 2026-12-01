#!/usr/bin/env python3
"""Verify JSOC 3.0.1 static source snapshot including exact trailing whitespace.
Does not prove that server or game used these strings at runtime.
Future version changes require a new evidence snapshot, not just a changed checksum.
"""
import csv
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'translations/JSOC Service Weapon Replacment Program.json'
EVIDENCE = ROOT / 'docs/records/audits/weapon_20261102_R075_JSOC/source_provider_289.csv'

def main():
    p = json.loads(PROFILE.read_text(encoding='utf-8'))
    assert p.get('mod_version') == '3.0.1', 'new JSOC source version requires new source evidence'
    locale = p['channels']['locale']
    lookup = {r['key']: r for r in locale}
    assert len(lookup) == len(locale), 'duplicate JSOC locale keys'
    with EVIDENCE.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 289 and len(lookup) == 289
    for record in rows:
        item = lookup[record['key']]
        assert item['source'] == record['expected_source'], (record['key'], 'exact source mismatch incl. spaces/newlines')
    assert len({r['key'] for r in rows}) == 289
    print('PASS: JSOC 3.0.1 source 289/289 matches recorded original, including trailing whitespace')
    print('NOTE: static source match, not runtime or in-game localization verification')

if __name__ == '__main__':
    main()
