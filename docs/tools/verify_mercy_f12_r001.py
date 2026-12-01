"""Mercy R001: compare exact F12 Bind labels/descriptions to the working profile.

This is a SOURCE-level assertion, not a ConfigurationManager execution test.
"""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
PAT = re.compile(
    r'\b(\w+)\s*=\s*c\.Bind\(S[12],\s*"((?:\\.|[^"\\])*)",\s*(.*?),\s*'
    r'(?:\n\s*)?(Text|Range|IntRange)\("((?:\\.|[^"\\])*)"\s*,', re.S)


def verify(original, root=ROOT):
    with ZipFile(original) as archive:
        source = {}
        for section, file in [('1. General', 'Settings.1General.cs'), ('2. Surrender', 'Settings.2Surrender.cs')]:
            content = archive.read('Mercy-main/src/Mercy/' + file).decode('utf-8-sig')
            matches = PAT.findall(content)
            assert len(matches) == (15 if section == '1. General' else 58), (file, len(matches))
            for symbol, key, default, kind, desc in matches:
                assert (section, key) not in source, (section, key)
                source[(section, key)] = desc
        meta = archive.read('Mercy-main/src/Mercy/MercyPlugin.cs').decode('utf-8-sig')
        assert 'PluginGuid = "com.mybutthasarash.mercy"' in meta
        assert 'PluginVersion = "1.0.0"' in meta
    path = root / 'config-ui/com.mybutthasarash.mercy.json'
    def no_duplicate_pairs(pairs):
        keys = [k for k,v in pairs]
        if len(keys) != len(set(keys)):
            raise ValueError('Duplicate JSON property')
        return dict(pairs)
    profile = json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=no_duplicate_pairs)
    assert profile['schema_version'] == 1
    assert profile['target_spt'] == '4.1.6'
    assert profile['plugin_guid'] == 'com.mybutthasarash.mercy'
    assert profile['mod_version'] == '1.0.0'
    sections = {x['source']:x['translation'] for x in profile['categories']}
    assert {k: sections.get(k) for k in ('1. General', '2. Surrender')} == {'1. General':'1. 일반','2. Surrender':'2. 항복'}, sections
    entries = [e for e in profile['entries'] if e['section'] in {'1. General', '2. Surrender'}]
    assert len(entries) == 73
    actual = {}
    for e in entries:
        k = (e['section'], e['key'])
        assert k not in actual, f'duplicate setting {k}'
        assert k in source, f'unknown setting {k}'
        assert e['source_display_name'] == e['key'], f'display-name mismatch {k}'
        assert e['source_description'] == source[k], f'description mismatch {k}'
        assert e['translation_display_name'].strip() and e['translation_description'].strip(), k
        assert any('\uac00' <= c <= '\ud7a3' for c in e['translation_display_name']), k
        assert any('\uac00' <= c <= '\ud7a3' for c in e['translation_description']), k
        assert e.get('values',[]) == [], 'Unexpected enum translation in bool/number setting'
        assert not any(key.endswith('_bilingual') for key in e)
        actual[k] = e
    assert set(actual) == set(source), f'missing {set(source)-set(actual)}'
    print('PASS: Mercy R001 73/73 original Config.Bind keys/English descriptions match')
    print('PASS: 73 Korean labels and 73 descriptions, 2 category translations')
    print('SCOPE: source/static only; no BepInEx ConfigurationManager or SPT runtime check')


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',required=True,type=Path)
    p.add_argument('--root',default=ROOT,type=Path)
    a=p.parse_args()
    verify(a.original,a.root)
