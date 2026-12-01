#!/usr/bin/env python3
"""R007 controlled negative tests: deliberately invalid snapshots must be rejected.

All mutations are in an OS temp directory; project/runtime files remain untouched.
"""
import hashlib
import json
import shutil
import tempfile
from pathlib import Path
import test_russian_sf_pack_r007 as audit


def run_negative(name, relative, edit, expected_fragment):
    with tempfile.TemporaryDirectory(prefix='rsf-r007-negative-') as temp:
        scratch = Path(temp) / 'R007'
        shutil.copytree(audit.REF, scratch)
        original = audit.REF
        checksums = dict(audit.EXPECTED_SHA256)
        try:
            p = scratch / relative
            edit(p)
            audit.REF = scratch
            audit.EXPECTED_SHA256[relative] = hashlib.sha256(p.read_bytes()).hexdigest()
            try:
                audit.analyze()
            except AssertionError as exc:
                assert expected_fragment in str(exc), f'{name}: wrong rejection reason {exc}'
                print(f'OK: negative {name} rejected: {exc}')
            else:
                raise AssertionError(f'{name}: broken snapshot was not rejected')
        finally:
            audit.REF = original
            audit.EXPECTED_SHA256 = checksums


def bad_root(p):
    src = json.loads(p.read_text(encoding='utf-8-sig'))
    src['PRAPOR']['items'][0]['_tpl'] = '0' * 24
    p.write_text(json.dumps(src, ensure_ascii=False), encoding='utf-8')


def bad_parent(p):
    src = json.loads(p.read_text(encoding='utf-8-sig'))
    src['PRAPOR']['items'][1]['parentId'] = '0' * 24
    p.write_text(json.dumps(src, ensure_ascii=False), encoding='utf-8')


def bad_quest_reference(p):
    src = p.read_text(encoding='utf-8-sig')
    src = src.replace('VEPR12\n            ]);', 'UNKNOWN_VEPR12\n            ]);', 1)
    assert 'UNKNOWN_VEPR12' in src
    p.write_text(src, encoding='utf-8')


def bad_price(p):
    src = json.loads(p.read_text(encoding='utf-8-sig'))
    assert len(src['PRAPOR']['barter_scheme']) == 16
    first = next(iter(src['PRAPOR']['barter_scheme']))
    src['PRAPOR']['barter_scheme'].pop(first)
    p.write_text(json.dumps(src, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    assort = 'Resources/db/CustomAssortSchemes/prapor_assort.json'
    run_negative('orphan item parent', assort, bad_parent, 'orphan attachment')
    run_negative('undefined root item', assort, bad_root, 'unknown top-level mod item')
    run_negative('unpriced sale offer', assort, bad_price, 'root/price/loyalty count mismatch')
    run_negative('undefined quest weapon symbol', 'Helpers/EcoQuestHelper.cs', bad_quest_reference, 'unknown quest weapon symbol')
