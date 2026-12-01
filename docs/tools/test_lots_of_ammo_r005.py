#!/usr/bin/env python3
"""R005: verify the conditional Lots-of-Ammo / MSGA shared-ammo reuse contract.
Static source/profile checks only; not an SPT runtime test.
"""
import copy
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'docs/reference-data/Lots-of-Ammo-2.0.0/Lots-of-Ammo-2.0.0.zip'
PROFILE = ROOT / 'translations/Make Shotguns Great Again!.json'
LOA_PROFILE = ROOT / 'translations/Lots of Ammo.json'
IN_ZIP = 'Lots-of-Ammo-2.0.0/'
FIELDS = {'name': 'Name', 'shortName': 'ShortName', 'description': 'Description'}


def original_data():
    result = {}
    with ZipFile(ORIGINAL) as z:
        files = sorted(n for n in z.namelist() if n.startswith(IN_ZIP + 'Server/db/SharedItems/msga/') and n.endswith('.json'))
        assert len(files) == 3, f'Unexpected shared-ammo files: {files}'
        for n in files:
            items = json.loads(z.read(n).decode('utf-8-sig'))
            for ident, item in items.items():
                assert ident not in result and len(ident) == 24
                result[ident] = (n, item['locales']['en'])
        loader = z.read(IN_ZIP + 'Server/LotsOfAmmoLoader.cs').decode('utf-8-sig')
        shared_locale = json.loads(z.read(IN_ZIP + 'Server/db/SharedLocales/msga/en.json'))
    return result, loader, shared_locale


def inherited_modes(rows):
    mode = None
    for i, row in enumerate(rows):
        mode = row.get('match_mode') or mode
        yield i, row, mode


def check_shared(original, msga_doc, lots_doc):
    assert msga_doc['mod_id'] == 'source3.make_shotguns_great_again'
    assert msga_doc['mod_version'] == '1.20.0'
    assert lots_doc['mod_id'] == 'com.vinihns.lotsofammo'
    assert lots_doc['mod_version'] == '2.0.0'
    sources = {ident + ' ' + field: en[lower] for ident, (_, en) in original.items() for lower, field in FIELDS.items()}
    assert len(original) == 16 and len(sources) == 48
    old = {r['key'] for r in lots_doc['channels']['locale']}
    assert not old.intersection(sources), 'Duplicated shared keys in Lots of Ammo profile'
    msg_rows = {}
    for i, r, mode in inherited_modes(msga_doc['channels']['locale']):
        if r['key'] in sources:
            assert r['key'] not in msg_rows, 'Duplicate key in MSGA profile'
            msg_rows[r['key']] = (i, r, mode)
    assert set(msg_rows) == set(sources), 'Missing or extra MSGA shared keys'
    stat = {'items': len(original), 'keys': len(sources), 'descriptions_ko': 0, 'kept_fields': 0}
    for key, source in sources.items():
        _, row, mode = msg_rows[key]
        assert row['source'] == source, f'Source mismatch: {key}'
        assert mode in ('exact', 'item_decorated')
        expected_type = ('item_name' if key.endswith(' Name') else 'item_description' if key.endswith(' Description') else 'default')
        resolved = row.get('display_type') or ('item_name' if key.endswith(' Name') else 'item_description' if key.endswith(' Description') else 'default')
        assert resolved == expected_type, f'Display type: {key}'
        translation = row['translation']
        if key.endswith(' Description'):
            assert '\uac00' <= next((c for c in translation if '\uac00' <= c <= '\ud7a3'), '\0') <= '\ud7a3', f'No Korean: {key}'
            assert not translation.endswith('(Make Shotguns Great Again!)'), f'Manual provenance suffix: {key}'
            stat['descriptions_ko'] += 1
        else:
            assert translation == source, f'Ammo Name/ShortName must be kept: {key}'
            stat['kept_fields'] += 1
    return stat


def main():
    original, loader, locale = original_data()
    assert 'private const string MsgaGuid = "com.vinihns.makeshotgunsgreatagain";' in loader
    assert 'loadedMods.Any(mod => mod.ModMetadata.ModGuid == MsgaGuid)' in loader
    assert 'CreateCustomItems(assembly, Path.Combine("db", "SharedItems", "msga"))' in loader
    assert 'CreateCustomLocales(assembly, Path.Combine("db", "SharedLocales", "msga"))' in loader
    assert loader.index('if (loadedMods.Any') < loader.index('CreateCustomItems(assembly, Path.Combine')
    assert locale == {'Caliber410g': '.410'}, 'Shared caliber locale changed'
    msg = json.loads(PROFILE.read_text('utf-8-sig'))
    lots = json.loads(LOA_PROFILE.read_text('utf-8-sig'))
    stats = check_shared(original, msg, lots)
    # Mutation tests: ensure different English, Korean and accidental duplicated keys are rejected.
    altered = copy.deepcopy(msg)
    target = next(r for r in altered['channels']['locale'] if r['key'] == next(iter(original)) + ' Description')
    target['source'] += '[wrong]'
    try: check_shared(original, altered, lots)
    except AssertionError: pass
    else: raise AssertionError('Source mutation went undetected')
    altered = copy.deepcopy(lots)
    altered['channels']['locale'].append({'key': next(iter(original)) + ' Name', 'source': 'x', 'translation': 'x'})
    try: check_shared(original, msg, altered)
    except AssertionError: pass
    else: raise AssertionError('Duplicate-row mutation went undetected')
    print('PASS: R005 shared 16 items/48 keys exactly match existing MSGA; 16 Korean descriptions, 32 preserved names; no duplicate LOA entries')
    print('NOTE: in-game SPT/WTT locale and credit attribution not exercised')


if __name__ == '__main__':
    main()
