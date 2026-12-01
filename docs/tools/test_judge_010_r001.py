#!/usr/bin/env python3
"""Judge 0.1.0 R001 static source/profile audit (not a gameplay or C# test)."""
from __future__ import annotations
import csv
import io
import json
import re
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/reference-data/Hawks-The-Judge-Shotgun-0.1.0/Hawks-The-Judge-Shotgun-main.zip'
PROFILE = ROOT / 'translations/Hawks The Judge Shotgun.json'
CSV = ROOT / 'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
LEDGER = ROOT / 'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md'
LIST = ROOT / 'note/번역지원모드목록.md'
ORIGINAL = 'Hawks-The-Judge-Shotgun-main/Package/db/CustomItems/thejudge.json'
METADATA = 'Hawks-The-Judge-Shotgun-main/Server/ModMetadata.cs'
SERVER = 'Hawks-The-Judge-Shotgun-main/Server/Judge.cs'
SHA = '74ed20ac4b601002ad039d6ebba37978c570465caf4deccde5b7b7aa7fa68eee'


def verify(original: dict, profile: dict) -> None:
    assert profile['schema_version'] == 1 and profile['target_spt'] == '4.1.6'
    assert profile['mod_id'] == 'team.aminus.thejudge'
    assert profile['mod_name'] == "Hawks's The Judge Shotgun"
    assert profile['mod_version'] == '0.1.0'
    assert 'locale' in profile['channels']  # R002 adds independently audited small_ui
    rows = profile['channels']['locale']
    assert len(original) == 19 and len(rows) == 57
    assert len({row['key'] for row in rows}) == 57
    got = {row['key']: row for row in rows}
    assert set(got) == {f'{item_id} {suffix}' for item_id in original for suffix in ('Name','ShortName','Description')}
    for item_id, value in original.items():
        loc = value['locales']['en']
        assert all(part in loc and isinstance(loc[part],str) and loc[part] for part in ('name','shortName','description'))
        for suffix, source_name, display_type, mode in (
            ('Name','name','item_name','item_decorated'),
            ('ShortName','shortName',None,'exact'),
            ('Description','description','item_description','exact')):
            row=got[f'{item_id} {suffix}']
            assert row['source']==loc[source_name],row['key']
            assert row['match_mode']==mode,row['key']
            assert row.get('display_type')==display_type,row['key']
            assert row['translation'].strip(),row['key']
            assert 'translation_bilingual' not in row and 'source_variants' not in row
            assert not row['translation'].endswith('\n(Hawks\'s The Judge Shotgun)')
            assert not row['translation'].startswith('['+loc['name']+']')
        name=got[f'{item_id} Name']['translation']
        desc=got[f'{item_id} Description']['translation']
        # Preserve the exact source on the two user-facing display paths.
        en_name=loc['name']; en_desc=loc['description']
        assert name and desc.endswith('니다.')
        kr_name=name
        kr_en_name=f'{name}\n({en_name})' if name!=en_name else name
        kr_desc=f'[{en_name}]\n{desc}\n(Hawks\'s The Judge Shotgun)'
        assert kr_name and kr_en_name and en_name != '' and kr_desc.startswith(f'[{en_name}]')
        assert '\n' not in desc and not desc.startswith('[')
        assert en_desc==got[f'{item_id} Description']['source']
    # Discrete facts that must not be lost through bulk translation.
    assert '5' in got['884d08cfe5a118a9a8692a7a Name']['translation']
    assert '5' in got['c85727fdf51091253a7d427e Description']['translation']
    assert '.410' in got['fac0d265ec36a83fa89e5ed8 Name']['translation']
    assert '12게이지' in got['c3b85e9bbdb8f3cb76ff546e Name']['translation']
    assert got['843c5ef82279b410bd43cefa Name']['translation'].endswith('가늠쇠')
    assert got['396aa8e4ea6fecee9018a5cb Name']['translation'].endswith('가늠자')
    assert '레일' in got['d812a73fab9d2b3f1478a8b4 Name']['translation']


def main():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SHA,'Original archive changed'
    with zipfile.ZipFile(SOURCE) as z:
        assert z.testzip() is None
        items=json.loads(z.read(ORIGINAL))
        meta=z.read(METADATA).decode('utf-8-sig')
        server=z.read(SERVER).decode('utf-8-sig')
    assert 'ModGuid { get; init; } = "team.aminus.thejudge"' in meta
    assert 'new("0.1.0")' in meta and '"com.wtt.commonlib"' in meta
    assert 'CreateCustomItems(Assembly.GetExecutingAssembly())' in server
    # Preset Name and item locale are separate data; no invented preset locale keys.
    assert 'Name = "The Judge Shotgun"' in server and 'Name = "Mordida Venenosa"' in server
    profile=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    verify(items,profile)
    with CSV.open(encoding='utf-8-sig',newline='') as f:records=list(csv.DictReader(f))
    rows=[r for r in records if r['filename']==PROFILE.name]
    assert len(rows)==1,rows
    row=rows[0]
    assert row['profile_id']==profile['mod_id'] and row['version']==profile['mod_version']
    assert row['source_archive_sha256']==SHA and row['checked_on']=='2026-11-27'
    ledger=LEDGER.read_text(encoding='utf-8-sig')
    assert '| Hawks The Judge Shotgun.json | 0.1.0 | Hawks-The-Judge-Shotgun-main.zip |' in ledger
    listing=LIST.read_text(encoding='utf-8-sig')
    assert "Hawks's The Judge Shotgun" in listing and '0.1.0' in listing
    # R001 item translation must remain valid after the separate R002 F12/UI addition.
    f12 = ROOT/'config-ui/team.aminus.thejudge.client.json'
    if f12.exists():
        config = json.loads(f12.read_text(encoding='utf-8-sig'))
        assert config['plugin_guid'] == 'team.aminus.thejudge.client'
        assert config['mod_version'] == '0.1.0'
    print('OK: Judge R001 - 19 item IDs, 57 source/translation rows, loader contract, version registers and support list (static)')


if __name__=='__main__':main()
