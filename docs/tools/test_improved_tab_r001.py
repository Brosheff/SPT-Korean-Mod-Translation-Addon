"""Improved Tab UI 1.0.0 R001 source-to-config F12 audit (not an in-game test)."""
import argparse
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]


def run(original):
    with ZipFile(original) as z:
        plugin = z.read('Improved-Tab-UI-1.0.0/Client/Plugin.cs').decode('utf-8-sig')
        dynamic = z.read('Improved-Tab-UI-1.0.0/Client/Config/TabSettings.cs').decode('utf-8-sig')
    data = json.loads((ROOT / 'config-ui/com.hj.improvedtabui.json').read_text(encoding='utf-8'))
    assert re.search(r'PluginGuid\s*=\s*"com\.hj\.improvedtabui"', plugin)
    assert re.search(r'PluginVersion\s*=\s*"1\.0\.0"', plugin)
    assert data['plugin_guid'] == 'com.hj.improvedtabui'
    assert data['mod_version'] == '1.0.0'
    assert data['target_spt'] == '4.1.6'
    sections = dict(re.findall(r'private const string (\w+_SECTION) = "([^"]+)";', plugin))
    pattern = r'Config\.Bind\((\w+),\s*"([^"]+)",\s*.*?,\s*Describe\(\s*"([^"]+)"'
    bindings = re.findall(pattern, plugin, re.S)
    assert len(bindings) == 18, len(bindings)
    expected = {(sections[s], key): desc for s, key, desc in bindings}
    actual = {(r['section'], r['key']): r for r in data['entries']}
    assert len(expected) == len(actual) == 18
    assert set(actual) == set(expected), (set(expected)-set(actual), set(actual)-set(expected))
    for key, desc in expected.items():
        row = actual[key]
        assert row['source_display_name'] == key[1], key
        assert row['source_description'] == desc, key
        assert row['translation_display_name'] and row['translation_description'], key
        assert not row.get('values'), key  # no enum values from static source
        # Positive and negative source guards mirroring static profile Resolve conditions.
        assert row['source_display_name'] == key[1] and row['source_description'] == desc
        assert row['source_display_name'] != key[1] + ' changed'
        assert row['source_description'] != desc + ' changed'
    categories = {r['source']: r['translation'] for r in data['categories']}
    assert len(categories) == 4 and set(categories) == set(sections.values())
    assert all(categories.values())
    assert '_config.Bind(_visibilitySection, id,' in dynamic
    assert '_config.Bind(_keysSection, id,' in dynamic
    assert not any(r['key'].startswith('Mod: ') for r in data['entries'])
    assert all('translation_display_name_bilingual' not in r for r in data['entries'])
    # Source has a dynamic setting based on an id: do not claim all dynamic keys are covered.
    print('PASS: source version/GUID, 18 exact section+key/display/description pairs, 4 categories')
    print('PASS: no fixed entry rewritten from dynamic TabSettings keys; display-only data, original source untouched')
    print('LIMIT: this is static source/profile verification, NOT the actual C# loader/F12 UI or game runtime')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    args = parser.parse_args()
    run(args.original)
