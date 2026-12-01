"""Bring Back Concussion v1.2.2 config-ui coverage test.

Usage: python -B docs/tools/test_bringbackconcussion_122.py --original /path/to/BringBackConcussion-1.2.2.zip
This tool compares the raw original Plugin.cs literals, the exact F12 profile, and the loader's relevant call sites.
It does not execute the game, BepInEx, or Harmony.
"""
import argparse
import csv
import io
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'config-ui' / 'com.harmonyzt.BringBackConcussion.json'


def extract(source):
    binds = list(re.finditer(r'Config\.Bind\(\s*"([^"]+)",\s*"([^"]+)"', source))
    output = {}
    for i, match in enumerate(binds):
        chunk = source[match.end():binds[i + 1].start() if i + 1 < len(binds) else source.index('// save the Logger')]
        desc = re.search(r'new\s+ConfigDescription\(\s*"((?:[^"\\]|\\.)*)"', chunk)
        assert desc, f'No description for {match.group(2)}'
        key = (match.group(1), match.group(2))
        assert key not in output, key
        output[key] = desc.group(1)
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    args = parser.parse_args()
    with zipfile.ZipFile(args.original) as z:
        matches = [x for x in z.namelist() if x.endswith('/Plugin.cs')]
        assert len(matches) == 1, matches
        upstream = z.read(matches[0]).decode('utf-8-sig')
    assert '[BepInPlugin("com.harmonyzt.BringBackConcussion", "Bring Back Concussion", "1.2.2")]' in upstream
    binds = extract(upstream)
    assert len(binds) == 22, (len(binds), binds)
    p = json.loads(PROFILE.read_text('utf-8-sig'), object_pairs_hook=_unique)
    assert p['plugin_guid'] == 'com.harmonyzt.BringBackConcussion'
    assert p['mod_version'] == '1.2.2'
    assert p['target_spt'] == '4.1.6'
    assert len(p['entries']) == 22
    actual = {}
    for row in p['entries']:
        k = (row['section'], row['key'])
        assert k not in actual, k
        assert row['source_display_name'] == row['key'], k
        assert row['source_description'] == binds.get(k), (k, row['source_description'], binds.get(k))
        assert row['values'] == []
        assert row['translation_display_name'] and row['translation_description'], k
        actual[k] = row
    assert binds.keys() == actual.keys(), (binds.keys()-actual.keys(),actual.keys()-binds.keys())
    assert {r['source'] for r in p['categories']} == {s for s,k in binds}
    assert len(p['categories']) == 3
    assert all(x['translation'] for x in p['categories'])
    # Reasoned semantic checks: these must remain independent of stored config IDs.
    assert '0으로' in actual['General', 'Panic Stress Resistance XP']['translation_description']
    assert '헤드셋' in actual['Misc', 'Ignore Tinnitus Equipment Checks']['translation_description']
    assert '별도 설정' in actual['Misc', 'Frag Grenades Always Concuss']['translation_description']
    assert '미터' in actual['General', 'Explosion Effect Radius']['translation_description']
    resolver = (ROOT / 'src/ConfigManagerProfiles.cs').read_text('utf-8-sig')
    manager = (ROOT / 'src/ConfigurationManagerHooks.cs').read_text('utf-8-sig')
    better = (ROOT / 'src/BetterBepInExF12Hooks.cs').read_text('utf-8-sig')
    assert 'profiles.TryGetValue(source.plugin_guid' in resolver
    assert 'string.Equals(x.section, source.section' in resolver and 'string.Equals(x.key, source.key' in resolver
    assert 'entry.source_description, source.source_description' in resolver
    assert 'profiles.Resolve(source)' in manager and 'profiles.Resolve(source)' in better
    ledger = (ROOT / 'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text('utf-8-sig')
    assert '| com.harmonyzt.BringBackConcussion.json | 1.2.2 |' in ledger
    with (ROOT / 'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig', newline='') as f:
        found = [r for r in csv.DictReader(f) if r['filename'] == 'com.harmonyzt.BringBackConcussion.json']
        assert len(found) == 1 and found[0]['version'] == '1.2.2' and found[0]['checked_on'] == '2026-11-12'
    assert '| Bring Back Concussion | 1.2.2 |' in (ROOT/'note/번역지원모드목록.md').read_text('utf-8-sig')
    print('PASS: 22/22 original Config.Bind sections, keys and descriptions; 44 Korean name/description fields; 3 categories; no duplicate keys; both F12 loader static call sites; version CSV/ledger/public list.')
    print('LIMIT: no actual game/F12 render, language switching or DLL build in this test.')


def _unique(pairs):
    result = {}
    for k,v in pairs:
        if k in result:
            raise AssertionError('Duplicate JSON property: '+k)
        result[k]=v
    return result

if __name__ == '__main__':
    main()
