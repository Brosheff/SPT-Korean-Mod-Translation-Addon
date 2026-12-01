#!/usr/bin/env python3
"""Optional R006 source-backed static regression test. Run with --before R005-source.zip.

Checks profile migration, not a C#/SPT runtime result.
"""
import argparse
import collections
import csv
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
OLD_PREFIX = 'translations/Sankese Arms - '
NEW = 'translations/Sankese Arms.json'
F12 = ('config-ui/com.sankese.malorian3516.json', 'config-ui/com.yama.stanceweaponexclude.json')

def effective_modes(rows):
    current = None
    values = {}
    for item in rows:
        current = item.get('match_mode') or current
        assert current in ('item_decorated', 'exact'), (item['key'], current)
        values[item['key']] = current
    return values

def main(before):
    with zipfile.ZipFile(before) as zipf:
        files = sorted(n for n in zipf.namelist() if n.startswith(OLD_PREFIX) and n.endswith('.json'))
        assert len(files) == 8, files
        docs = {name:json.loads(zipf.read(name).decode('utf-8-sig')) for name in files}
        old = {r['key']:r for doc in docs.values() for r in doc['channels']['locale']}
        assert len(old) == 404, len(old)
        before_mode = {r['key']:mode for doc in docs.values() for r,mode in
                    ((r, effective_modes(doc['channels']['locale'])[r['key']]) for r in doc['channels']['locale'])}
        for name in F12:
            assert zipf.read(name) == (ROOT/name).read_bytes(), name
        # A one-profile grouping must preserve every other project file, except the
        # regenerated support list, builder aggregation, version evidence and new records.
        exclusions = set(files) | {'build/build_supported_mods.py', 'note/번역지원모드목록.md',
           'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md',
           'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'}
        protected = [n for n in zipf.namelist() if n not in exclusions]
        assert all((ROOT/n).is_file() and zipf.read(n) == (ROOT/n).read_bytes() for n in protected), 'protected previous file mismatch'
    merged = json.loads((ROOT/NEW).read_text(encoding='utf-8'))
    assert merged['mod_id']=='SankeseArms' and merged['mod_name']=='Sankese Arms' and merged['mod_version']=='1.0.0'
    rows=merged['channels']['locale']; bykey={r['key']:r for r in rows}
    assert len(rows)==len(bykey)==404 and set(bykey)==set(old)
    assert len({k.casefold() for k in bykey})==404
    assert all(bykey[k]==r for k,r in old.items()), 'original source/translation/row metadata drift'
    assert effective_modes(rows)==before_mode, 'inherited match mode changed after merge'
    assert not list((ROOT/'translations').glob('Sankese Arms - *.json'))
    assert len([k for k in bykey if k.endswith(' Name')])==128
    assert len([k for k in bykey if k.endswith(' Description')])==128
    quest=sum(1 for k in bykey if k.endswith(' description') or k.endswith(' name') or k.endswith(' startedMessageText') or k.endswith(' successMessageText') or k.endswith('372'))
    # Quest entries verified via explicit display types and C96 records, not a generic key suffix.
    assert sum(1 for r in rows if r.get('display_type')=='quest_title')==4
    assert sum(1 for r in rows if r.get('display_type')=='quest_objective')==4
    assert sum(1 for r in rows if r.get('display_type')=='quest_description')==4
    # Both F12 plugins remain separate, but one public support-list entry.
    note=(ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    hits=[line for line in note.splitlines() if line.startswith('| Sankese Arms |')]
    assert len(hits)==1 and '로케일, F12 설정' in hits[0]
    assert 'com.sankese.malorian3516.json' in hits[0] and 'com.yama.stanceweaponexclude.json' in hits[0]
    assert not any(line.startswith('| Sankese Arms -') for line in note.splitlines())
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        csvrows=list(csv.DictReader(f))
    matches=[r for r in csvrows if r['filename']=='Sankese Arms.json' and r['profile_id']=='SankeseArms']
    assert len(matches)==1 and matches[0]['version']=='1.0.0'
    assert not any(r['filename'] in (Path(f).name for f in files) for r in csvrows)
    assert '| Sankese Arms.json | 1.0.0 |' in (ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8')
    print('OK: 8→1, all 404 locale rows byte-for-byte equivalent as JSON values, key uniqueness, inherited match modes, previous protected files, F12 unchanged, public listing and version evidence.')
    print('NOTE: mod_name credit deliberately changes from submodule name to Sankese Arms in Korean description displays; no C# runtime or SPT game execution checked.')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--before',type=Path,required=True)
    main(parser.parse_args().before)
