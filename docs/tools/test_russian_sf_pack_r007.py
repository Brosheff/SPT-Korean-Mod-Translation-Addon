#!/usr/bin/env python3
"""R007 source-backed static audit: trader assort, quest references, locale preservation.

This test does not execute WTT/SPT quest helpers, trader registration or UI rendering.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R007'
PROFILE = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
EXPECTED_SHA256 = {
    'RussianSFPack.cs': 'ac4d5fb735ee8a783d76518972b3899e9f84791cf4a8216a0d0f3a32c82eacae',
    'Helpers/EcoQuestHelper.cs': '3c20f2b7b32a65f29d7186fd23dbac7add26ba1edf440de021ac4d6093bed4fc',
    'Resources/db/CustomAssortSchemes/prapor_assort.json': 'cc47996dc3609b4ec6fdf6443e4a7742abeadc0b82e273daf1d91439b9488da2',
}
PROFILE_SHA256 = 'bec3ce9451d7a918c2e710018215913f84bd81c398ad34167c90e6b39285813f'
COLLIDING_ID = '6aa1c6a6a10e3944e7f07fd8'
VSK_VKS_ID = '6ab051dcb07a9b85e5577d0c'


def analyze():
    for relative, expected in EXPECTED_SHA256.items():
        p = REF / relative
        assert hashlib.sha256(p.read_bytes()).hexdigest() == expected, f'upstream snapshot changed: {relative}'
    assert hashlib.sha256(PROFILE.read_bytes()).hexdigest() == PROFILE_SHA256, 'R006 translations changed unexpectedly'
    entry = (REF / 'RussianSFPack.cs').read_text(encoding='utf-8-sig')
    load = entry.index('public async Task OnLoad()')
    body = entry[load:]
    calls = [body.index(s) for s in (
        'CreateCustomItems(assembly)',
        'CreateCustomAssortSchemes(assembly)',
        'ecoQuestHelper.ModifyQuests()',
    )]
    assert calls == sorted(calls) and 'com.wtt.russiansfpack' in entry
    assert '~4.0.13' in entry and '~2.0.24' in entry, 'upstream dependency declaration changed'

    itemfiles = sorted((REF / 'Resources/db/CustomItems').rglob('*.json'))
    assert len(itemfiles) == 17
    items = {}
    supply = {}
    for path in itemfiles:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        for item_id, item in data.items():
            assert item_id == item_id.lower() and re.fullmatch(r'[0-9a-f]{24}', item_id)
            items.setdefault(item_id, []).append(item)
            supply.setdefault(item_id, []).append(path.relative_to(REF).as_posix())
    assert sum(map(len, items.values())) == 123
    assert len(items) == 122
    assert {k for k,v in items.items() if len(v)>1} == {COLLIDING_ID}, 'different duplicate ID scope'
    assert {p.rsplit('/',1)[-1] for p in supply[COLLIDING_ID]} == {'SVCH.json', 'ORSIS_127x99.json'}

    profile = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    assert profile['mod_id'] == 'mod_628a0eba3644' and profile['mod_version'] == '2.0.2'
    rows = profile['channels']['locale']
    index = {r['key']: r for r in rows}
    assert len(rows) == len(index) == 366
    assert set(index) == {f'{k} {field}' for k in items for field in ('Name','ShortName','Description')}
    inconsistent = set()
    for item_id, definitions in items.items():
        for it in definitions:
            en = it['locales']['en']
            for kind, suffix in [('name','Name'),('shortName','ShortName'),('description','Description')]:
                r = index[f'{item_id} {suffix}']
                if r['source'] != en[kind]:
                    variants = r.get('source_variants', [])
                    if en[kind] not in variants:
                        inconsistent.add((item_id, suffix))
    assert inconsistent == {(COLLIDING_ID, suffix) for suffix in ('Name','ShortName','Description')}, inconsistent
    # Previously evidenced VSK/VKS variants must not silently be retired.
    for suffix in ('Name', 'Description'):
        assert 'VKS' in index[f'{VSK_VKS_ID} {suffix}']['source_variants'][0]

    assort = json.loads((REF / 'Resources/db/CustomAssortSchemes/prapor_assort.json').read_text(encoding='utf-8-sig'))
    assert list(assort) == ['PRAPOR']
    rec = assort['PRAPOR']
    assert set(rec) == {'items','barter_scheme','loyal_level_items'}
    parts = rec['items']
    assert len(parts) == 119
    part_by_id = {p['_id']: p for p in parts}
    assert len(part_by_id) == len(parts), 'duplicate assortment entry instance ID'
    top = {p['_id']:p for p in parts if p['parentId'] == 'hideout'}
    assert len(top) == 16
    assert len(rec['barter_scheme']) == len(rec['loyal_level_items']) == 16, 'root/price/loyalty count mismatch'
    assert set(top) == set(rec['barter_scheme']) == set(rec['loyal_level_items']), 'root/price/loyalty mismatch'
    assert all(p['parentId'] == 'hideout' or p['parentId'] in part_by_id for p in parts), 'orphan attachment'
    for p in parts:
        path = set()
        now = p
        while now['parentId'] != 'hideout':
            assert now['_id'] not in path, 'assort part parent cycle'
            path.add(now['_id'])
            now = part_by_id[now['parentId']]
    for item in top.values():
        assert item['_tpl'] in items, f'unknown top-level mod item {item["_tpl"]}'
        assert f'{item["_tpl"]} Name' in index
    for offer_id in top:
        barter = rec['barter_scheme'][offer_id]
        assert len(barter) == 1 and len(barter[0]) == 1, 'unexpected barter structure'
        assert barter[0][0]['_tpl'] == '5449016a4bdc2d6f028b456f' and barter[0][0]['count'] > 0
        assert rec['loyal_level_items'][offer_id] in (1,2,3,4)

    quest = (REF / 'Helpers/EcoQuestHelper.cs').read_text(encoding='utf-8-sig')
    active = re.sub(r'(?m)^\s*//.*$', '', quest)
    constants = dict(re.findall(r'private const string\s+(\w+)\s*=\s*"([0-9a-f]{24})"\s*;', active))
    assert len(constants) == 15 and all(val in items for val in constants.values())
    shooter = re.search(r'var tarkovShooterWeapons\s*=\s*new\[\]\s*\{([^}]+)\}', active)
    assert shooter
    shooter_syms = [s.strip() for s in shooter.group(1).split(',') if s.strip()]
    assert shooter_syms == ['VSSK','ORSIS_12_7']
    calls = []
    for func, quest_id, arg in re.findall(r'questHelper\.(AddWeaponsToKillCondition|AddWeaponsToFindOrHandoverCondition|AddWeaponModToCondition)\(quests,\s*"([0-9a-f]{24})"\s*,(.*?)\);',active,re.S):
        if func == 'AddWeaponModToCondition':
            m = re.fullmatch(r'\s*(\w+)\s*,\s*"([0-9a-f]{24})"\s*,\s*(true|false)\s*',arg)
            assert m, 'unrecognized mod-condition call'
            syms = [m[1]]
            assert m[2] == '593d489686f7745c6255d58a' and m[3] == 'true'
        else:
            if arg.strip() == 'tarkovShooterWeapons':
                syms = shooter_syms
            else:
                m = re.fullmatch(r'\s*\[([^]]+)\]\s*', arg)
                assert m, f'unrecognized quest weapons expression {arg}'
                syms = [s.strip() for s in m[1].split(',') if s.strip()]
        assert syms and all(sym in constants for sym in syms), f'unknown quest weapon symbol: {syms}'
        calls.append((func,quest_id,syms))
    assert len(calls) == 22 and len(set(q for _,q,_ in calls)) == 21
    assert sum(f == 'AddWeaponsToKillCondition' for f,_,_ in calls) == 20
    assert sum(f == 'AddWeaponsToFindOrHandoverCondition' for f,_,_ in calls) == 1
    assert sum(f == 'AddWeaponModToCondition' for f,_,_ in calls) == 1
    assert sum(q == '5bc4856986f77454c317bea7' for _,q,_ in calls) == 2
    assert constants['VSSK_Suppressor'] == '6ab05288b07a9b85e5577d0e'
    assert all(f'{constants[s]} Name' in index for _,_,syms in calls for s in syms)
    return top, rec, index, calls, constants


def main():
    top, rec, index, calls, const = analyze()
    print('OK: R007 source static audit; 17 original CustomItems JSON, 123 definitions/122 unique; 366 locale rows preserved')
    print('OK: PRAPOR 119 assort item records; 16 root sale offers with exact barter/loyalty keys, valid parent chains')
    print('OK: 22 quest helper calls / 21 unique quest IDs (20 kill, 1 handover, 1 mod condition); all referenced mod item IDs resolved')
    print('HOLD: 1 duplicate item ID across SVCH/ORSIS, 3 conflicting locale keys; WTT/SPT 4.1.6 runtime unresolved')


if __name__ == '__main__':
    try: main()
    except (AssertionError, OSError, KeyError, ValueError, TypeError) as e:
        print(f'FAIL: R007 {e}', file=sys.stderr)
        sys.exit(1)
