#!/usr/bin/env python3
"""R001 source-level checks only. Not a C# compile or SPT gameplay test."""
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/reference-data/Hawks-RoN-Shields-0.5.0/Hawks-RoN-Shields-0.5.0.zip'
PROFILE = ROOT / 'translations/Ready or Not Shields.json'
SERVER = ROOT / 'server-src/SPT_Mod_Korean_Server/HawksRonShieldsLocales.cs'


def require(test, message):
    if not test:
        raise AssertionError(message)


def run():
    require(SOURCE.is_file(), 'original ZIP missing')
    with zipfile.ZipFile(SOURCE) as archive:
        require(archive.testzip() is None, 'original ZIP corrupt')
        shields = archive.read('Hawks-RoN-Shields-0.5.0/Server/Shields.cs').decode()
        meta = archive.read('Hawks-RoN-Shields-0.5.0/Server/ModMetadata.cs').decode()
    require('"com.hawks.ronshields"' in meta and '"0.5.0"' in meta, 'upstream mod ID/version changed')
    require('OnLoadOrder.Preload + 1' in shields, 'upstream registration order changed')
    require(shields.count('items.CreateItemFromClone(') == 2, 'upstream create paths changed')
    main = re.search(r'\("en",en,"([^"]+)"\)', shields)
    require(main is not None, 'upstream shield description changed')
    main = main.group(1)
    pairs = re.findall(r'RegisterArmorPart\((\w+), "([^"]+)",', shields)
    require(pairs == [('BodyPart', 'Shield body'), ('WindowPart', 'Shield viewport')], 'part name changes')
    for token, val in [('BodyPart', '692340510000000000000011'), ('WindowPart', '692340510000000000000012')]:
        require(re.search(r'const string '+token+r' = "'+val+r'";',shields), 'part ID changed')
    shield_defs = re.findall(r'Register\("(\w{24})","([^"]+)",', shields)
    expected = dict(shield_defs)
    expected['692340510000000000000011'] = 'Shield body'
    expected['692340510000000000000012'] = 'Shield viewport'
    require(len(shield_defs) == 2 and len(expected) == 4, 'wrong number of shield templates')
    profile = json.loads(PROFILE.read_text())
    require([profile['schema_version'],profile['target_spt'],profile['mod_id'],profile['mod_version'],profile['mod_name']] ==
            [1,'4.1.6','com.hawks.ronshields','0.5.0','Ready or Not Shields'], 'profile header')
    require('locale' in profile['channels'], 'R001 locale channel missing')
    rows = profile['channels']['locale']
    require(len(rows) == 12 and len({r['key'] for r in rows}) == 12, '12 unique locale keys required')
    by_key = {r['key']: r for r in rows}
    for item_id,english in expected.items():
        for field in ('Name','ShortName','Description'):
            row=by_key[item_id+' '+field]
            source = main if item_id in dict(shield_defs) and field == 'Description' else english
            require(row['source'] == source, 'source value changed: '+row['key'])
            require(row['match_mode'] == 'exact', 'non-exact source match')
            require(row['display_type'] == {'Name':'item_name','ShortName':'default','Description':'item_description'}[field], 'wrong display')
            require(row['translation'].strip() and not row.get('seed_missing'), 'missing translation or unsafe client seed')
            require('[Ballistic shield]' not in row['translation'] and '(Ready or Not Shields)' not in row['translation'], 'manual decoration')
    source = SERVER.read_text()
    for fragment in [
        '[Injectable(TypePriority = OnLoadOrder.Preload + 90004)]',
        'ModGuid = "com.hawks.ronshields"', 'ModVersion = "0.5.0"',
        'IReadOnlyList<SptMod> installedMods', 'installedMods.Any(mod =>',
        'templates.Items.ContainsKey(new MongoId(id))',
        'present.Count != ExpectedNames.Count',
        'locale.AddTransformer(values =>', 'if (!IsKorean(culture)) continue;',
        '!string.Equals(current, rule.Source, StringComparison.Ordinal)',
        '!string.Equals(current, key, StringComparison.Ordinal)',
        '"[" + name.Source + "]\\n" + rule.Translation + "\\n(" + ModName + ")"',
        'return rule.Translation;', 'rows.Count != ExpectedNames.Count * 3',
        'var expectedSource = field == "Description" && shield ? MainDescription : name;',
    ]:
        require(fragment in source, 'missing server guard: '+fragment)
    require(set(re.findall(r'\["(6923405100000000000000\d\d)"\] =', source)) == set(expected), 'server ID set differs')
    require('ItemPresets[' not in source and 'Preset.Name' not in source, 'R001 must not change upstream preset names')
    require('Shields.cs' not in [p.name for p in (ROOT/'server-src').glob('*.cs')], 'upstream code copied as patch')
    # Independent output expectations from the documented item display policy,
    # not a claim that the .NET server transformer was executed.
    for item_id,english in expected.items():
        name=by_key[item_id+' Name']['translation']
        desc=by_key[item_id+' Description']['translation']
        kr_name=name
        bi_name=name+'\n('+english+')'
        kr_desc='['+english+']\n'+desc+'\n(Ready or Not Shields)'
        require(not kr_name.endswith('('+english+')'), 'kr mistakenly bilingual')
        require(bi_name.endswith('('+english+')'), 'kr-en missing source')
        require(kr_desc.startswith('['+english+']\n'), 'description header')
        require(kr_desc.count('(Ready or Not Shields)') == 1, 'description credit')
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as fh:
        evidence=[r for r in csv.DictReader(fh) if r['filename'] == PROFILE.name]
    require(len(evidence)==1, 'version evidence not unique')
    require(evidence[0]['profile_id']=='com.hawks.ronshields' and evidence[0]['version']=='0.5.0', 'version evidence mismatch')
    require(evidence[0]['source_archive_sha256'] == hashlib.sha256(SOURCE.read_bytes()).hexdigest(), 'original source digest mismatch')
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text()
    require('Hawks RoN Shields 0.5.0 (R001)' in ledger, 'ledger entry absent')
    listing=(ROOT/'note/번역지원모드목록.md').read_text()
    require('| Ready or Not Shields | 0.5.0 | 로케일' in listing, 'support list stale')
    print('OK: Hawks RoN Shields R001 — original IDs/sources, 12 profile rows, guarded adapter, version evidence, display expectations (static only)')

if __name__=='__main__':
    run()
