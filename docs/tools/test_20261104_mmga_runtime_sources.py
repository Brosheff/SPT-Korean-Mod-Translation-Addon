"""Independent static/semantic regression for the provided SIC SkeetIR report.

The Python renderer mirrors LocaleDisplayRules for the relevant item types;
actual Harmony installation and C# runtime rendering are NOT executed.
"""
import argparse
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ID = '6a668154ed607881737e22c4'
SCREEN_NAME = 'EOTech EXPS3 (Multicam Black) on LaRue riser w/ Trijicon SkeetIR'
SCREEN_DESCRIPTION = (
    'An EOTech EXPS3 holographic sight finished in Multicam Black Cerakote, '
    'mounted on a LaRue Tactical Picatinny riser to bring the reticle up to a '
    'comfortable heads-up position. A Trijicon SkeetIR thermal clip-on sits '
    'in front on a flip-to-side mount, swinging into line behind the holo '
    "when you need to see heat and folding out of the way when you don't."
)


def display(raw, korean, kind, mod, culture, name=None):
    if culture not in ('kr', 'kr-en'):
        return raw
    if kind == 'item_description':
        return (f'[{name}]\n' if name else '') + korean + '\n(' + mod + ')'
    if kind == 'item_name' and culture == 'kr-en' and korean != raw:
        return korean + '\n(' + raw + ')'
    return korean


def pick(rows, key, english, culture, mod, name=None):
    for row in rows:
        if row['key'] != key:
            continue
        sources = [(row['source'], row['translation'])]
        sources += [(v, row['translation']) for v in row.get('source_variants', [])]
        sources += [(a['source'], a['translation']) for a in row.get('source_alternatives', [])]
        for source, translated in sources:
            if source == english:
                return display(source, translated, row['display_type'], mod, culture, name=name)
    return english


def main(original_zip):
    profile = json.loads((ROOT/'translations/Make Magnifier Great Again.json').read_text('utf-8-sig'))
    rows = profile['channels']['locale']
    assert len(rows) == 15, '15 original keys must be preserved'
    assert len({r['key'] for r in rows}) == len(rows), 'unchanged unique keys'
    original = {r['key']: r for r in rows}
    name = original[ID + ' Name']
    description = original[ID + ' Description']
    assert name['source'] == 'Trijicon SkeetIR-L thermal clip-on (MMGA)'
    assert description['source'].startswith("JSOC's Trijicon SkeetIR-L upgraded by MakeMagnifierGreatAgain")
    assert name['source_alternatives'][0]['source'] == SCREEN_NAME
    assert description['source_alternatives'][0]['source'] == SCREEN_DESCRIPTION
    assert name['translation'] != name['source_alternatives'][0]['translation'], 'distinct equipment configuration'
    assert description['translation'] != description['source_alternatives'][0]['translation']
    credit = 'Make Magnifier Great Again'
    for culture in ('kr', 'kr-en', 'en'):
        actual_name = pick(rows, ID+' Name', SCREEN_NAME, culture, credit)
        actual_description = pick(rows, ID+' Description', SCREEN_DESCRIPTION, culture, credit, name=SCREEN_NAME)
        if culture == 'en':
            assert actual_name == SCREEN_NAME and actual_description == SCREEN_DESCRIPTION
        else:
            assert actual_name.startswith(name['source_alternatives'][0]['translation'])
            assert actual_description.startswith('[' + SCREEN_NAME + ']\n')
            assert actual_description.endswith('\n(' + credit + ')')
            if culture == 'kr': assert '\n(' + SCREEN_NAME + ')' not in actual_name
            else: assert actual_name.endswith('\n(' + SCREEN_NAME + ')')
        # Two originally supported sources remain functional; mismatched values do not become translations.
        assert pick(rows, ID+' Name', name['source'], culture, credit) == (
            name['source'] if culture == 'en' else display(name['source'], name['translation'], 'item_name', credit, culture))
        assert pick(rows, ID+' Name', 'UNRELATED_SOURCE', culture, credit) == 'UNRELATED_SOURCE'
        assert pick(rows, 'different-id Name', SCREEN_NAME, culture, credit) == SCREEN_NAME
    assert SCREEN_NAME not in {r['source'] for r in json.loads(
        (ROOT/'translations/JSOC Service Weapon Replacment Program.json').read_text('utf-8-sig'))['channels']['locale']}
    if original_zip:
        with zipfile.ZipFile(original_zip) as outer:
            with zipfile.ZipFile(io.BytesIO(outer.read('MakeMagnifierGreatAgain-0.7.2.zip'))) as src:
                f=next(n for n in src.namelist() if n.endswith('JsocSkeetIrIntegrationMod.cs'))
                code=src.read(f).decode('utf-8-sig')
                assert 'foreach (var language in locales.Global.Keys)' in code
                assert 'Trijicon SkeetIR-L thermal clip-on (MMGA)' in code
            with zipfile.ZipFile(io.BytesIO(outer.read('JSOC-3.0.1.zip'))) as src:
                f=next(n for n in src.namelist() if n.endswith('/CustomItems/SkeetIR.json'))
                item=json.loads(src.read(f))[ID]
                assert item['locales']['en']['name'] == 'Eotech EXPS3 w/ Trijicon Skeet IR'
    print('PASS: exact SIC ID + different-meaning sources, kr/kr-en/en item format, unrelated-key protection')
    print('PASS: original JSOC/MMGA source candidates preserved; original mod source inspected')
    print('LIMITATION: independent Python simulation only; compiled C# and game results not tested')


if __name__ == '__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--original',type=Path,default=None)
    args=arg.parse_args()
    main(args.original)
