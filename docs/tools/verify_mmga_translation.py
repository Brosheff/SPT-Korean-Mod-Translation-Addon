"""Static source-to-locale check for the user-supplied MakeMagnifierGreatAgain ZIP.

Optional GPT audit tool; never used during production build. Does not prove
that WTT CommonLib inserts the expected locale values in the live server.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

MMGA = 'MakeMagnifierGreatAgain-0.7.2/'
EXPECTED_ITEM_FILES = {
    'db/CustomItems/g33_magnifier.json',
    'db/CustomItems/epicaio_exps3_high_g33.json',
    'db/CustomItems/epicaio_uh1_high_g33.json',
    'db/CustomItems/epicaio_exps3_low_g33.json',
    'db/CustomItems/skeet_ir.json',
}
SKEET_ID = '6a668154ed607881737e22c4'


def extract_sources(z):
    filenames = [x[len(MMGA):] for x in z.namelist() if x.startswith(MMGA)]
    item_files = {x for x in filenames if x.startswith('db/CustomItems/') and x.endswith('.json')}
    assert item_files == EXPECTED_ITEM_FILES, f'custom item file change: {item_files ^ EXPECTED_ITEM_FILES}'
    items = {}
    for f in sorted(item_files):
        obj = json.loads(z.read(MMGA + f))
        for template, data in obj.items():
            assert template not in items
            en = data.get('locales', {}).get('en')
            if not en:
                raise ValueError('No English localization: ' + template)
            items[template] = {'Name': en['name'], 'ShortName': en['shortName'], 'Description': en['description']}
    assert len(items) == 4, len(items)
    code = z.read(MMGA + 'src/JsocSkeetIrIntegrationMod.cs').decode('utf-8-sig')
    assert 'foreach (var language in locales.Global.Keys)' in code
    assert 'localeService.GetLocaleDb(language)' in code
    assert 'SkeetIrIds.Template' in code
    skeet = {}
    for kind in ('Name', 'ShortName', 'Description'):
        pattern = r'locale\[\$"\{SkeetIrIds.Template\} ' + kind + r'"\]\s*=\s*(.*?);'
        found = re.search(pattern, code, re.S)
        assert found, f'no JSOC override of {kind}'
        # Runtime assignment contains only compile-time string literal pieces.
        expression = found.group(1)
        parts = re.findall(r'"((?:\\.|[^"\\])*)"', expression)
        residue = re.sub(r'"(?:\\.|[^"\\])*"', '', expression)
        assert parts and not re.sub(r'[\s+]', '', residue), (kind, residue)
        skeet[kind] = ''.join(json.loads('"' + part + '"') for part in parts)
    items[SKEET_ID] = skeet
    return items


def check(items, rows):
    expected = {f'{tpl} {kind}': text for tpl, fields in items.items() for kind, text in fields.items()}
    actual = {r['key']: r for r in rows}
    assert len(rows) == len(actual) == len(expected) == 15, 'missing/duplicate or extra locale row'
    assert set(actual) == set(expected), f'key mismatch: {set(expected)^set(actual)}'
    for key, source in expected.items():
        r = actual[key]
        assert r['source'] == source, f'English source mismatch: {key}'
        assert r['translation'].strip(), f'Empty translation: {key}'
        assert 'translation_bilingual' not in r, key
        field = key.split(' ')[-1]
        if field == 'Name':
            assert r['display_type'] == 'item_name'
            assert r['match_mode'] == 'item_decorated'
        elif field == 'Description':
            assert r['display_type'] == 'item_description'
            assert r['translation'].endswith(('니다.', '습니다.')), key
        else:
            assert 'display_type' not in r
    # These four specific model abbreviations are intentionally retained.
    # A count alone would also accept an unrelated untranslated field.
    kept = {
        '31d49a6fcf9e8c1864d7e401 ShortName': 'G33',
        '31d49a6fcf9e8c1864d7e420 ShortName': 'G33 FTC FDE',
        '31d49a6fcf9e8c1864d7e430 ShortName': 'G33 FTC',
        '6a668154ed607881737e22c4 ShortName': 'SkeetIR MMGA',
    }
    assert {key: row['source'] for key, row in actual.items()
            if row['translation'] == row['source']} == kept

    return expected


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--original', required=True)
    ap.add_argument('--profile', default='translations/Make Magnifier Great Again.json')
    args = ap.parse_args()
    with zipfile.ZipFile(args.original) as z:
        source = extract_sources(z)
    p = Path(args.profile)
    profile = json.loads(p.read_text('utf-8-sig'))
    assert profile['mod_id'] == 'com.alanyung-yl.makemagnifiergreatagain'
    assert profile['target_spt'] == '4.1.6'
    assert profile['mod_version'] == '0.7.2'
    expected = check(source, profile['channels']['locale'])
    assert len(expected) == 15
    # Regression: fake a changed source without touching any on-disk file.
    altered = [dict(row) for row in profile['channels']['locale']]
    altered[0]['source'] += ' CHANGED'
    try:
        check(source, altered)
    except AssertionError:
        pass
    else:
        raise AssertionError('Negative mismatch-detection test failed')
    print('PASS: 4 G33 items (12 fields) + existing JSOC SkeetIR override (3 fields).')
    print('PASS: all 15 keys and source values match the provided ZIP; negative mismatch test detects altered source.')
    print('CAUTION: external WTT CommonLib registration and actual game locale not verified.')


if __name__ == '__main__':
    main()
