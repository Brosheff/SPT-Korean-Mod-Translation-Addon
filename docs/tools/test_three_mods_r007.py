#!/usr/bin/env python3
"""R007: independent source->locale cross-check for three supplied SPT mods.

Static evidence only: does not execute WTT, Harmony, or the game.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / 'docs/records/work-history'
ARCHIVES = {
    'judge': (ROOT / 'docs/reference-data/Hawks-The-Judge-Shotgun-0.1.0/Hawks-The-Judge-Shotgun-main.zip', '74ed20ac4b601002ad039d6ebba37978c570465caf4deccde5b7b7aa7fa68eee'),
    'ammo': (ROOT / 'docs/reference-data/Lots-of-Ammo-2.0.0/Lots-of-Ammo-2.0.0.zip', '613777f8a437f430f2269d92fc2d369310b91a3a91cfd68162ded303a68afa3c'),
    'legends': (ROOT / 'docs/reference-data/WTT-Legends-1.0.1/WTT-Legends-main.zip', '549212e9f04932b2f65b21c4c43a91a230c913c6b8a1cff90c054cac6f0a5856'),
}
FIELDS = {'name': 'Name', 'shortName': 'ShortName', 'description': 'Description'}


def check(flag: bool, message: str):
    if not flag:
        raise AssertionError(message)


def load_english(z: zipfile.ZipFile, marker: str):
    names = [n for n in z.namelist() if n.endswith(marker) and '/bin/' not in n]
    check(len(names) == 1, f'Expected one authoritative source for {marker}, got {names}')
    payload = json.loads(z.read(names[0]))
    out = {}
    for item_id, item in payload.items():
        en = item.get('locales', {}).get('en', {})
        for fld, suffix in FIELDS.items():
            check(fld in en and en[fld] is not None, f'Missing English {item_id} {fld}')
            key = f'{item_id} {suffix}'
            check(key not in out, f'Duplicate source key {key}')
            out[key] = en[fld]
    return out


def as_locale(profile_name: str, expected_version: str):
    data = json.loads((ROOT / 'translations' / profile_name).read_text(encoding='utf-8-sig'))
    check(data['mod_version'] == expected_version, f'Bad version {profile_name}')
    rows = data['channels']['locale']
    keys = [r['key'] for r in rows]
    check(len(set(keys)) == len(keys), f'Duplicate locale key in {profile_name}')
    return data, {r['key']: r for r in rows}


def assert_sources(name: str, expected: dict, actual: dict):
    check(set(expected) == set(actual), f'{name}: missing/unexpected keys: {set(expected)^set(actual)}')
    for key, value in expected.items():
        check(actual[key]['source'] == value, f'{name}: source mismatch for {key}')
        check(actual[key].get('translation'), f'{name}: empty translated field {key}')


def inventory_check(label: str, archive: zipfile.ZipFile, rel: str):
    prev = json.loads((RECORDS / rel / 'inventory.json').read_text(encoding='utf-8'))
    new = json.loads((RECORDS / 'Three-Mods-R007' / f'{label}-inventory-reextracted.json').read_text(encoding='utf-8'))
    check(prev['source_digest'] == new['source_digest'], f'{label}: source digest changed')
    check(prev['files'] == new['files'], f'{label}: file inventory changed')
    check({c['id'] for c in prev['candidates']} == {c['id'] for c in new['candidates']}, f'{label}: candidate set changed')
    check(set(prev['files']) == set(x for x in archive.namelist() if not x.endswith('/')), f'{label}: source file list mismatch')
    return len(new['candidates'])


def run():
    opened = {}
    for name, (path, expected_hash) in ARCHIVES.items():
        check(path.exists(), f'Missing preserved original archive: {path}')
        check(hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash, f'Original archive hash changed: {name}')
        opened[name] = zipfile.ZipFile(path)

    judge_source = load_english(opened['judge'], 'Package/db/CustomItems/thejudge.json')
    ammo_source = {}
    ammo_shared = {}
    for filename in opened['ammo'].namelist():
        if re.search(r'/Server/db/CustomItems/[^/]+\.json$', filename):
            new = load_english(opened['ammo'], filename)
            check(not set(ammo_source).intersection(new), 'Duplicate ordinary ammo ID')
            ammo_source.update(new)
        elif re.search(r'/Server/db/SharedItems/msga/[^/]+\.json$', filename):
            new = load_english(opened['ammo'], filename)
            check(not set(ammo_shared).intersection(new), 'Duplicate shared ammo ID')
            ammo_shared.update(new)
    legends_source = {}
    for marker in ['Resources/db/CustomItems/AWM.json','Resources/db/CustomItems/Howa_Type_64.json']:
        legends_source.update(load_english(opened['legends'], marker))

    # Original mod source -> each individual translation, and no cross-mod conflicts.
    judge, judge_rows = as_locale('Hawks The Judge Shotgun.json', '0.1.0')
    ammo, ammo_rows = as_locale('Lots of Ammo.json', '2.0.0')
    legends, legends_rows = as_locale('WTT Legends.json', '1.0.1')
    msga, msga_rows = as_locale('Make Shotguns Great Again!.json', '1.20.0')
    check([len(judge_source), len(ammo_source), len(ammo_shared), len(legends_source)] == [57,108,48,63], 'Source size changed')
    assert_sources('The Judge', judge_source, judge_rows)
    assert_sources('Lots of Ammo ordinary', ammo_source, ammo_rows)
    assert_sources('WTT Legends', legends_source, legends_rows)
    # Numeric/units integrity of the descriptions. Repeated exact numbers in an
    # English sentence need not be duplicated in a naturally translated sentence.
    numbers = lambda t: set(x.replace(',', '') for x in re.findall(r'\d[\d,]*(?:\.\d+)?', t))
    for label, rows in [('Judge', judge_rows), ('Lots of Ammo', ammo_rows), ('WTT Legends', legends_rows)]:
        for key, row in rows.items():
            if key.endswith(' Description'):
                check(numbers(row['source']) <= numbers(row['translation']), f'{label}: numeric evidence lost in {key}')
    check(not set(judge_rows).intersection(ammo_rows), 'Judge/Ammo duplicate')
    check(not set(judge_rows).intersection(legends_rows), 'Judge/Legends duplicate')
    check(not set(ammo_rows).intersection(legends_rows), 'Ammo/Legends duplicate')
    check(not set(ammo_rows).intersection(ammo_shared), 'Shared rounds incorrectly copied into Lots of Ammo')
    for key, value in ammo_shared.items():
        check(key in msga_rows, f'MSGA shared source missing: {key}')
        check(msga_rows[key]['source'] == value, f'MSGA shared source mismatch: {key}')
    check(len({k.rsplit(' ',1)[0] for k in ammo_shared}) == 16, 'Expected 16 distinct shared ammo IDs')
    # The Debug distribution duplicates must not supply a different English source.
    for itemfile in ['AWM.json', 'Howa_Type_64.json']:
        src = next(n for n in opened['legends'].namelist() if n.endswith('/Resources/db/CustomItems/'+itemfile) and '/bin/' not in n)
        debug = next(n for n in opened['legends'].namelist() if '/bin/Debug/' in n and n.endswith('/Resources/db/CustomItems/'+itemfile))
        check(opened['legends'].read(src) == opened['legends'].read(debug), f'WTT Debug source differs: {itemfile}')

    # Mutation testing on independent in-memory copies (never touch actual files).
    broken = {k: dict(v) for k,v in ammo_rows.items()}
    sample = next(iter(broken))
    broken[sample]['source'] += ' mutation'
    try:
        assert_sources('mutation', ammo_source, broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('Negative test failed to detect altered English original')
    broken = dict(judge_rows)
    broken.pop(next(iter(broken)))
    try:
        assert_sources('missing-key', judge_source, broken)
    except AssertionError:
        pass
    else:
        raise AssertionError('Negative test failed to detect missing translation row')

    # Direct source paths and conditions that must not be mistaken for locale keys.
    get = lambda z, marker: z.read(next(n for n in z.namelist() if n.endswith(marker))).decode('utf-8-sig')
    judge_server = get(opened['judge'], 'Server/Judge.cs')
    judge_client = get(opened['judge'], 'Client/JudgeIronSights.cs')
    ammo_loader = get(opened['ammo'], 'Server/LotsOfAmmoLoader.cs')
    quest = get(opened['legends'], 'Helpers/EcoQuestHelper.cs')
    legends_server = get(opened['legends'], 'WTTLegends.cs')
    check('CustomItemServiceExtended.CreateCustomItems' in judge_server and 'CustomItemServiceExtended.CreateCustomItems' in legends_server, 'WTT item registration not verified')
    check('CustomItemServiceExtended.CreateCustomItems(assembly)' in ammo_loader, 'Ammo WTT registration not verified')
    check('if (loadedMods.Any' in ammo_loader and 'ModGuid == MsgaGuid' in ammo_loader and 'CustomLocaleService.CreateCustomLocales' in ammo_loader, 'Conditional MSGA fallback missing')
    check('Caliber410g' in get(opened['ammo'], 'Server/db/SharedLocales/msga/en.json'), '.410 shared locale not reviewed')
    check('Name = "The Judge Shotgun"' in judge_server and 'Name = "Mordida Venenosa"' in judge_server, 'Judge preset names changed')
    check('GUILayout.Window' in judge_client and 'DrawControls' in judge_client and 'BindProfiles' in judge_client, 'Judge GUI path changed')
    check(len(re.findall(r'AddWeaponsToKillCondition\(', quest)) == 12, 'Unexpected number of quest-condition patches')
    check(not re.search(r'CreateCustomQuests|CreateCustomDialogues|AddTraderToLocales', legends_server + quest), 'New text supply route appeared')

    hooks = (ROOT / 'src/HawksTheJudgeUiHooks.cs').read_text(encoding='utf-8-sig')
    plugin = (ROOT / 'src/Plugin.cs').read_text(encoding='utf-8-sig')
    check(all(s in hooks for s in ['TranslateOnGui','TranslateDrawWindow','TranslateDrawControls','TranslateAxis']), 'Judge patch implementation missing')
    check('HawksTheJudgeUiHooks' in plugin, 'Judge hook registration missing')
    check(len(judge['channels'].get('small_ui',[])) == 47, 'Judge UI row regression')
    f12 = json.loads((ROOT/'config-ui/team.aminus.thejudge.client.json').read_text(encoding='utf-8'))
    check(f12['plugin_guid'] == 'team.aminus.thejudge.client' and f12['mod_version']=='0.1.0' and len(f12['entries'])==1, 'Judge F12 mapping regression')

    for name, original, previous in [
        ('judge',opened['judge'],'Hawks-The-Judge-Shotgun-0.1.0/R002'),
        ('ammo',opened['ammo'],'Lots-of-Ammo-2.0.0/R005'),
        ('legends',opened['legends'],'WTT-Legends-1.0.1/R006'),
    ]:
        size = inventory_check(name, original, previous)
        print(f'{name}: original {len(original.namelist())} archive entries, inventory candidates {size}, digest/candidate IDs preserved')

    # Metadata consistency with the single source registry (not runtime applicability).
    registry = list(csv.DictReader((ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig')))
    for filename, version in [('Hawks The Judge Shotgun.json','0.1.0'),('Lots of Ammo.json','2.0.0'),('WTT Legends.json','1.0.1')]:
        rows = [r for r in registry if r['filename']==filename and r['profile_type']=='일반 번역']
        check(len(rows)==1 and rows[0]['version']==version and rows[0]['source_archive_sha256'] in [h for _,h in ARCHIVES.values()], f'{filename}: provenance mismatch')
    print('OK R007 independent source/locale/conditional routing/F9-F12/12 quest paths/version records')
    print('OK sizes: Judge=19/57, Lots ordinary=36/108, MSGA shared=16/48, WTT Legends=21/63, Judge UI=47 + F12=1')

if __name__=='__main__':
    run()
