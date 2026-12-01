#!/usr/bin/env python3
"""Static source/metadata regression checks; NOT a C# runtime or in-game test."""
import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path


def flatten_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for child in value:
            yield from flatten_strings(child)
    elif isinstance(value, dict):
        for child in value.values():
            yield from flatten_strings(child)


def run(project, original, baseline):
    outer = zipfile.ZipFile(original)
    mod_zip = outer.read('Make-Shotguns-Great-Again-1.20.0.zip')
    shotgun_source = zipfile.ZipFile(io.BytesIO(mod_zip))
    en_source = set()
    for p in shotgun_source.namelist():
        if not p.endswith('.json'):
            continue
        try:
            en_source.update(flatten_strings(json.loads(shotgun_source.read(p).decode('utf-8-sig'))))
        except (ValueError, UnicodeError):
            continue
    server_project = next(p for p in shotgun_source.namelist() if p.endswith('Server/makeshotgunsgreatagain.csproj'))
    assert '<Version>1.20.0</Version>' in shotgun_source.read(server_project).decode('utf-8-sig')
    target = 'translations/Make Shotguns Great Again!.json'
    profile = json.loads((project / target).read_text(encoding='utf-8-sig'))
    assert profile['mod_version'] == '1.20.0'
    rows = profile['channels']['locale']
    assert len(rows) == 327
    missing = [(r['key'], r['source']) for r in rows if r['source'] not in en_source]
    assert not missing, f'Original 1.20.0 English missing for {missing[:6]}'
    sk = next(r for r in rows if r['key'] == '6910e8d90b57259e9dd34f78 Description')
    assert '725mm' in sk['source'] and '750mm' not in sk['source']
    # The development branch is not a newer release; it still has a 750mm description.
    development = zipfile.ZipFile(io.BytesIO(outer.read('Make-Shotguns-Great-Again-main.zip')))
    barrel_path = next(p for p in development.namelist() if p.endswith('/MP700_barrel.json'))
    dev_source = json.loads(development.read(barrel_path))['6910e8d90b57259e9dd34f78']['locales']['en']['description']
    assert '750mm' in dev_source

    jsoc = json.loads((project / 'translations/JSOC Service Weapon Replacment Program.json').read_text())
    mmga = json.loads((project / 'translations/Make Magnifier Great Again.json').read_text())
    key_id = '6a668154ed607881737e22c4'
    jsoc_rows = {r['key']: r for r in jsoc['channels']['locale'] if r['key'].startswith(key_id)}
    mmga_rows = {r['key']: r for r in mmga['channels']['locale'] if r['key'].startswith(key_id)}
    assert len(jsoc_rows) == 2 and len(mmga_rows) == 3
    assert jsoc_rows[key_id+' Name']['source'] != mmga_rows[key_id+' Name']['source']
    assert jsoc_rows[key_id+' Description']['source'] != mmga_rows[key_id+' Description']['source']
    jsoc_zip = zipfile.ZipFile(io.BytesIO(outer.read('JSOC-3.0.1.zip')))
    skeet_name = next(p for p in jsoc_zip.namelist() if p.endswith('CustomItems/SkeetIR.json'))
    skeet = json.loads(jsoc_zip.read(skeet_name))[key_id]['locales']['en']
    assert jsoc_rows[key_id+' Name']['source'] == skeet['name']
    assert jsoc_rows[key_id+' Description']['source'] == skeet['description']
    mmga_zip = zipfile.ZipFile(io.BytesIO(outer.read('MakeMagnifierGreatAgain-0.7.2.zip')))
    mmga_source = next(p for p in mmga_zip.namelist() if p.endswith('src/JsocSkeetIrIntegrationMod.cs'))
    script = mmga_zip.read(mmga_source).decode('utf-8-sig')
    assert 'OnLoadOrder.Preload + 20' in script
    assert 'foreach (var language in locales.Global.Keys)' in script
    for sub in ('Name', 'ShortName', 'Description'):
        assert '"' + key_id + ' '+sub+'"' not in script # composed from SkeetIrIds.Template
        assert f'SkeetIrIds.Template}} {sub}' in script
    assert mmga_rows[key_id+' Name']['source'] in script
    assert mmga_rows[key_id+' ShortName']['source'] in script
    # description is a concatenation of two consecutive literals in C#
    desc=mmga_rows[key_id+' Description']['source']
    assert 'JSOC\'s Trijicon SkeetIR-L upgraded by MakeMagnifierGreatAgain:' in script
    assert 'a standalone 1x thermal clip-on with a separated mount base and a child optic slot.' in script
    assert desc.startswith("JSOC's Trijicon SkeetIR-L")
    assert all('source_variants' not in r for r in list(jsoc_rows.values())+list(mmga_rows.values()))

    # The previous 1.19.0 record is retained as historical evidence; only general translation
    # is brought to the newly source-verified 1.20.0 mod. F12 DLL was not inspected here.
    f12=json.loads((project/'config-ui/com.vinihns.makeshotgunsgreatagain.json').read_text())
    assert f12['mod_version']=='1.19.0'
    register = project/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with register.open(encoding='utf-8-sig', newline='') as f: lines=list(csv.DictReader(f))
    record=next(x for x in lines if x['profile_type']=='일반 번역' and x['filename']=='Make Shotguns Great Again!.json')
    assert record['version']==profile['mod_version']=='1.20.0'
    assert record['source_archive_sha256']==hashlib.sha256(mod_zip).hexdigest()
    assert record['checked_on']=='2026-11-01' and record['evidence_type']
    ledger=(project/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text()
    assert '| Make Shotguns Great Again!.json | 1.20.0 |' in ledger
    assert '이전 1.19.0' in ledger
    code=(project/'src/ClientLocaleModOverlay.cs').read_text()
    guard=re.compile(r'if\s*\(presentInRaw\s*&&\s*result\.TryGetValue\(key,\s*out\s+var\s+mergedValue\)\s*&&\s*!string\.Equals\(mergedValue,\s*incoming,\s*StringComparison\.Ordinal\)\)', re.S)
    assert guard.search(code), 'Parent/other already translated key guard missing'
    assert code.index('if (presentInRaw && result.TryGetValue') < code.index('foreach (var e in pair.Value)')
    assert code.index('if (presentInRaw && result.TryGetValue') > code.index('var presentInRaw = raw.TryGetValue')
    assert 'existing_merged_translation_preserved' in code
    assert 'result[key] = selected;' in code

    with zipfile.ZipFile(baseline) as z:
        names={p for p in z.namelist() if not p.endswith('/')}
        expected={'src/ClientLocaleModOverlay.cs','translations/Make Shotguns Great Again!.json',
            'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv',
            'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md',
            'note/번역지원모드목록.md'}
        diffs=[]
        for p in names:
            current=project/p
            if not current.is_file(): diffs.append(('deleted',p))
            elif current.read_bytes()!=z.read(p): diffs.append(('changed',p))
        assert set(p for t,p in diffs)==expected, f'Unexpected baseline changes {diffs}'
        assert all(t=='changed' for t,p in diffs)
        for p in names:
            if p.startswith('translations/') and p!=target:
                assert (project/p).read_bytes()==z.read(p),f'Other translation changed: {p}'
        previous=json.loads(z.read(target))
        current=dict(profile); old=dict(previous)
        assert old.pop('mod_version')=='1.19.0'
        assert current.pop('mod_version')=='1.20.0'
        assert old==current,'Translations changed unexpectedly with version update'
    print('PASS: source 1.20.0 version, 327/327 original profile strings, 725mm branch distinction')
    print('PASS: JSOC/MMGA supplier keys and exact-match candidates; no unverified aliases')
    print('PASS: parent/other merged translation source guard in locale overlay (static code inspection only)')
    print('PASS: version CSV/ledger/F12 separation and baseline preservation; 5 modified old files')
    print('NOT RUN: compiled C# and actual MergeGlobal/locale runtime/game checks')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,required=True)
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2])
    args=p.parse_args()
    run(args.project,args.original,args.baseline)
