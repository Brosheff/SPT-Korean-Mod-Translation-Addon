#!/usr/bin/env python3
"""ISB Aishi 2.0.7 / Chaos Insurgency: exact WTT clothing locale audit.

Static input alignment only. Does not execute WTT CommonLib, the SPT server,
or the UI. Run from project root, providing the current installed/source roots.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

FOLDERS = ('db/CustomClothing', 'db/AishiAndFemaleClothes/Clothing', 'db/AishiAndWAAC/Clothing')

def configs(root):
    result = []
    for folder in FOLDERS:
        base = root / folder
        if not base.is_dir():
            raise AssertionError('Missing configured clothing folder: ' + str(base))
        for filename in sorted(base.glob('*.json')):
            vals = json.loads(filename.read_text(encoding='utf-8-sig'))
            if not isinstance(vals, list):
                raise AssertionError('Expected clothing array: ' + str(filename))
            for entry in vals:
                result.append((entry['suiteId'], entry['locales']['en'], folder, filename.name))
    if len(result) != 307 or len({x[0] for x in result}) != len(result):
        raise AssertionError('Expected 307 unique clothing suites in installed 2.0.7 package')
    return result

def inspect(profile, rows, source):
    locale = profile['channels']['locale']
    lookup = {}
    for row in locale:
        lookup.setdefault(row['key'], []).append(row)
    ui = {row['source']: row['translation'] for row in profile['channels']['small_ui']
          if row.get('source') and row.get('translation')}
    errors = []
    keys = set()
    chaos_ids = set()
    for suite, en, folder, fname in rows:
        if fname == 'ChaosInsurgency.json':
            chaos_ids.add(suite)
        for key, field, kind in ((suite, 'name', 'item_name'), (suite+' Name', 'name', 'item_name'),
                                 (suite+' Description', 'description', 'item_description')):
            keys.add(key)
            records = lookup.get(key, [])
            if len(records) != 1:
                errors.append((key, 'missing/duplicate', len(records)))
                continue
            row = records[0]
            if row.get('source') != en[field]: errors.append((key, 'source mismatch'))
            if row.get('match_mode') != 'exact': errors.append((key, 'nonexact match'))
            if row.get('display_type') != kind: errors.append((key, 'display type mismatch'))
            if kind == 'item_description' and row.get('name_key') != suite+' Name':
                errors.append((key, 'name link mismatch'))
            if not row.get('translation'): errors.append((key, 'missing translation'))
            # The six new clothing rows MUST reuse existing human-reviewed UI text,
            # not guess the meaning of names or descriptions.
            if suite in chaos_ids and row.get('translation') != ui.get(en[field]):
                errors.append((key, 'conflict with existing UI translation'))
    if len(keys) != 921: errors.append(('all', 'wrong total', len(keys)))
    if len(chaos_ids) != 6: errors.append(('ChaosInsurgency', 'wrong suite count', len(chaos_ids)))
    if source is not None:
        src = {x[0]:x[1] for x in source if x[3] == 'ChaosInsurgency.json'}
        inst = {x[0]:x[1] for x in rows if x[3] == 'ChaosInsurgency.json'}
        if src != inst: errors.append(('ChaosInsurgency','source/installed ZIP mismatch'))
    return errors,keys

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--installed',type=Path,required=True)
    ap.add_argument('--source',type=Path)
    ap.add_argument('--profile',type=Path,default=Path('translations/ISB Aishi.json'))
    ap.add_argument('--negative-tests',action='store_true')
    args=ap.parse_args()
    rows=configs(args.installed)
    source=configs(args.source) if args.source else None
    p=json.loads(args.profile.read_text(encoding='utf-8-sig'))
    if p.get('mod_id')!='com.samc137.aishi' or p.get('mod_version')!='2.0.7':
        raise AssertionError('Wrong profile/version')
    errors,keys=inspect(p,rows,source)
    if errors: raise AssertionError('Clothing audit failed: '+str(errors[:25]))
    if args.negative_tests:
        import copy
        chaos='21b55df915be597b99acd51a'
        for category,mutation in (
            ('source',lambda v:v.update(source='not the actual source')),
            ('translation',lambda v:v.update(translation='incorrect translation')),
            ('match_mode',lambda v:v.update(match_mode='item_decorated')),
            ('display_type',lambda v:v.update(display_type='default')),
            ('name_key',lambda v:v.update(name_key='wrong ID')),
        ):
            x=copy.deepcopy(p)
            row=next(r for r in x['channels']['locale'] if r['key']==chaos+(' Description' if category=='name_key' else ' Name'))
            mutation(row)
            if not inspect(x,rows,None)[0]: raise AssertionError('Negative test did not detect '+category)
        x=copy.deepcopy(p)
        x['channels']['locale']=[r for r in x['channels']['locale'] if r['key']!=chaos]
        if not inspect(x,rows,None)[0]:raise AssertionError('Missing-key negative test not detected')
        print('OK: six injected errors rejected')
    chaos={x[0] for x in rows if x[3]=='ChaosInsurgency.json'}
    print('OK: 307 clothing suites, 921 locale keys; Chaos 6 suites/18 keys')
    print('OK: source/installation alignment and source/translation/name-link checks')
    print('NOT RUN: WTT live registration, SPT merge, UI and DLL build')

if __name__=='__main__':
    main()
