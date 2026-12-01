#!/usr/bin/env python3
"""ISB Aishi 2.0.7 R002 preset-source/locale static regression test.

Does not execute WTT CommonLib, SPT, or the .NET locale overlay.
"""
import argparse
import collections
import json
from pathlib import Path
from zipfile import ZipFile

EXPECTED = {
    '44b646f420b423a825fd5451': ('Blue Force Gear PLATEminus V2 Plate Carrier (Black Division)', '블루 포스 기어 PLATEminus V2 플레이트 캐리어 (블랙 디비전)', 'aishi_plateminus_bd_multicam.json'),
    '0e5bb5ce1f4650d0a3260d91': ('Blue Force Gear PLATEminus V2 Plate Carrier (Chaos Insurgency)', '블루 포스 기어 PLATEminus V2 플레이트 캐리어 (카오스 인서전시)', 'aishi_plateminus_chaos_insurgency.json'),
    '585e87178fb95b9598a3106b': ('Blue Force Gear PLATEminus V2 Plate Carrier (Chaos Insurgency)', '블루 포스 기어 PLATEminus V2 플레이트 캐리어 (카오스 인서전시)', 'aishi_plateminus_chaos_insurgency.json'),
    '6b92e3c7b5fc504cbb3e860a': ('Blue Force Gear PLATEminus V2 Plate Carrier (Chaos Insurgency)', '블루 포스 기어 PLATEminus V2 플레이트 캐리어 (카오스 인서전시)', 'aishi_plateminus_chaos_insurgency.json'),
    '9afb3f2c427d5a3084ecef97': ('Blue Force Gear PLATEminus V2 Plate Carrier (Chaos Insurgency)', '블루 포스 기어 PLATEminus V2 플레이트 캐리어 (카오스 인서전시)', 'aishi_plateminus_chaos_insurgency.json'),
    '5dfd33ec673553abadc021fb': ('Modified Glock 17 9x19 pistol', '개조 글록 17 9x19 권총', 'aishi_weapon_modified_glock17.json'),
    '89239ba55af556e393be6e1e': ('Modified Glock 17 9x19 pistol (FDE)', '개조 글록 17 9x19 권총 (사막색)', 'aishi_weapon_modified_glock17.json'),
}
COLLISION_KEYS = {'4225b3906d0b58c58adb91d5', '43477b2513995fb2afa2ed24', 'e3ed60320f6053119913facd'}

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def extract(db):
    occurrences = collections.defaultdict(list)
    for path in sorted((db / 'CustomWeaponPresets').rglob('*.json')):
        for key, obj in read(path).items():
            if isinstance(obj, dict) and isinstance(obj.get('_name'), str) and obj['_name'].strip():
                occurrences[key].append((path.relative_to(db).as_posix(), obj['_name']))
    for path in sorted((db / 'CustomItems').rglob('*.json')):
        for item in read(path).values():
            if not isinstance(item, dict):
                continue
            for preset in item.get('weaponPresets', []) or []:
                if isinstance(preset, dict) and isinstance(preset.get('_name'), str) and preset['_name'].strip():
                    occurrences[preset['_id']].append((path.relative_to(db).as_posix(), preset['_name']))
    en = read(db / 'CustomLocales' / 'en.json')
    sources = {key: en.get(key, records[0][1]) for key, records in occurrences.items()}
    return occurrences, sources

def audit(edited, original, current, negatives=False):
    rows = edited['channels']['locale']
    ids = [r['key'] for r in rows if 'key' in r]
    assert len(ids) == len(set(ids)), 'Duplicate locale key'
    before = {r['key']: r for r in original['channels']['locale'] if 'key' in r}
    after = {r['key']: r for r in rows if 'key' in r}
    assert edited['mod_id'] == original['mod_id'] == 'com.samc137.aishi'
    assert edited['mod_version'] == original['mod_version'] == '2.0.7'
    assert len(rows) == len(original['channels']['locale']) + 6, 'Wrong count of added rows'
    assert set(after) - set(before) == set(EXPECTED) - {'44b646f420b423a825fd5451'}
    assert set(before) <= set(after), 'Existing locale keys were deleted'
    for k in before:
        if k != '44b646f420b423a825fd5451':
            assert before[k] == after[k], f'Protected pre-R002 locale row modified: {k}'
    occurrences, source = current
    assert len(occurrences) == 403, f'Unexpected count: {len(occurrences)}'
    # All source names in the installed version have a matching profile row.
    for key, expected_source in source.items():
        assert key in after, f'Preset missing from profile: {key}'
        assert after[key]['source'] == expected_source, f'Preset source mismatch: {key}'
        # 25 existing CustomLocales/en.json preset titles deliberately use the default display rule; R002 preserves them.
        if key in EXPECTED:
            assert after[key].get('display_type') == 'item_name', f'R002 preset display type incorrect: {key}'
    assert len({k for k,v in occurrences.items() if len(set(n for _,n in v)) > 1}) == 3
    assert {k for k,v in occurrences.items() if len(set(n for _,n in v)) > 1} == COLLISION_KEYS
    for key, (src, trans, filename) in EXPECTED.items():
        assert after[key]['source'] == src, f'English source mismatch for {key}'
        assert after[key]['translation'] == trans, f'Korean meaning/terminology mismatch for {key}'
        assert after[key]['match_mode'] == 'item_decorated' and after[key]['display_type'] == 'item_name'
        assert any(file.endswith('/'+filename) and value == src for file,value in occurrences[key]), key
        assert '\n(' not in trans, 'Manual bilingual suffix forbidden'
    if negatives:
        import copy
        def rejected(changer, name):
            invalid=copy.deepcopy(edited)
            changer(invalid)
            try: audit(invalid, original, current)
            except AssertionError:
                print('REJECTED deliberate defect:',name)
            else: raise AssertionError('Defect escaped the regression test: '+name)
        def row(x,key):
            return next(r for r in x['channels']['locale'] if r.get('key') == key)
        k='44b646f420b423a825fd5451'
        b='0e5bb5ce1f4650d0a3260d91'
        rejected(lambda p: row(p,k).__setitem__('source','Blue Force Gear PLATEminus V2 Plate Carrier (MultiCam)'), 'obsolete MultiCam source')
        rejected(lambda p: row(p,b).__setitem__('source','Wrong source'), 'new item source mismatch')
        rejected(lambda p: row(p,b).__setitem__('translation','Wrong Korean'), 'translation mismatch')
        rejected(lambda p: row(p,b).__setitem__('display_type','default'), 'wrong display type')
        rejected(lambda p: p['channels']['locale'].remove(row(p,b)), 'missing new locale row')
        rejected(lambda p: row(p,'be5f08f5165055df89511f06 Name').__setitem__('translation','회귀 오류'), 'existing item translation mutation')
    return len(rows),len(occurrences)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--installed',required=True, type=Path)
    ap.add_argument('--source',required=True, type=Path)
    ap.add_argument('--baseline-zip',required=True, type=Path)
    ap.add_argument('--addon',type=Path,default=Path('.'))
    ap.add_argument('--negative-tests',action='store_true')
    args=ap.parse_args()
    installed=args.installed/'db'
    source=args.source/'db'
    edited=read(args.addon/'translations/ISB Aishi.json')
    with ZipFile(args.baseline_zip) as old:
        original=json.loads(old.read('translations/ISB Aishi.json'))
    current=extract(installed)
    for key,(eng,kor,filename) in EXPECTED.items():
        i=read(installed/'CustomItems'/filename)
        s=read(source/'CustomItems'/filename)
        assert i==s, f'Installed/source mismatch: {filename}'
    # The source registers presets and supplies fallback only where the global key is missing.
    code=(args.source/'AishiLocaleData.cs').read_text(encoding='utf-8-sig')
    fin=(args.source/'AishiLocaleFinalization.cs').read_text(encoding='utf-8-sig')
    registration=(args.source/'aishi_trader.cs').read_text(encoding='utf-8-sig')
    assert 'defaults.TryAdd(id.GetString()!, name.GetString()!)' in code
    assert 'defaults.TryAdd(entry.Name, name.GetString()!)' in code
    assert 'if (!locale.TryGetValue(entry.Key, out var value)' in code
    assert 'locale.AddTransformer' in fin and 'AishiLocaleData.Apply' in fin
    assert 'CreateCustomWeaponPresets(assembly)' in registration
    count,n=audit(edited,original,current,args.negative_tests)
    print(f'OK R002: installed/source files match; unique preset IDs={n}; profile locale rows={count}; 6 new + 1 corrected; 3 source-collision candidates preserved; static only')

if __name__=='__main__':main()
