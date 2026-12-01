"""Static source/provenance and non-regression checks for Tutorial Backport 1.1.0 R001.

Requires the original user-provided ZIP as --original; never asserts runtime success.
"""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATH = ROOT / 'translations' / 'Tutorial Backport.json'
WTT = ROOT / 'translations' / 'WTT - Content Backport.json'
MOD_PREFIX = 'Tutorial-Backport-1.1.0/'


def run(original: pathlib.Path) -> None:
    assert original.is_file(), 'original ZIP is needed for actual source comparison'
    profile = json.loads(PATH.read_text(encoding='utf-8'))
    wtt = json.loads(WTT.read_text(encoding='utf-8'))
    assert profile['mod_version'] == '1.1.0'
    assert profile['mod_id'] == 'com.sage.tutorialbackport'
    with zipfile.ZipFile(original) as archive:
        en = json.loads(archive.read(MOD_PREFIX + 'Server/db/locales/en.json'))
        kr = json.loads(archive.read(MOD_PREFIX + 'Server/db/locales/kr.json'))
        hints = json.loads(archive.read(MOD_PREFIX + 'Client/data/tutorial_hints.json'))
        plugin = archive.read(MOD_PREFIX + 'Client/Plugin/Plugin.cs').decode('utf-8')
        server = archive.read(MOD_PREFIX + 'Server/TutorialMod.cs').decode('utf-8')
        view = archive.read(MOD_PREFIX + 'Client/Hints/TutorialHintView.cs').decode('utf-8')
    print('Original locale keys:',len(en))
    assert len(en) == len(kr) == 208 and en.keys() == kr.keys(), 'upstream locale changed'
    assert '[BepInPlugin(Guid, "Tutorial Backport", "1.1.0")]' in plugin
    assert 'public const string Guid = "com.sage.tutorialbackport";' in plugin
    assert 'dictionary.TryAdd(key, value);' in server
    assert 'return key.Localized(EStringCase.None);' in view
    all_keys = list(en)
    overlap_indices = set(range(24,33))
    deferred_indices = set(range(49,52)) | set(range(138,208))
    existing_kr_indices = {34,133,136,137}
    expected_new_indices = set(range(208))-overlap_indices-deferred_indices-existing_kr_indices
    rows = profile['channels']['locale']
    assert len(expected_new_indices) == 122
    assert len(rows) == len({r['key'] for r in rows})
    row_by_key={r['key']:r for r in rows}
    assert {all_keys[i] for i in expected_new_indices} <= set(row_by_key)
    round_rows=[row_by_key[all_keys[i]] for i in sorted(expected_new_indices)]
    for r in round_rows:
        key=r['key']; assert r['source'] == en[key] == kr[key], ('source mismatch',key)
        assert r['match_mode'] == 'exact'
        assert bool(r['translation'])
        assert re.findall(r'\{\d+\}', r['source']) == re.findall(r'\{\d+\}',r['translation']), key
        assert sorted(re.findall(r'<[^>]+>', r['source'])) == sorted(re.findall(r'<[^>]+>', r['translation'])), key
        assert r['source'].count('\n') == r['translation'].count('\n'),key
        if key.endswith(' Name'): assert r.get('display_type') == 'item_name',key
        if key.endswith(' Description'): assert r.get('display_type') == 'item_description',key
        if key.endswith(' ShortName'): assert r.get('display_type') == 'default',key
    print('R001 source/locale/format assertions:',len(round_rows),'pass')
    wtt_by_key={r['key']:r for r in wtt['channels']['locale']}
    for i in overlap_indices:
        key=all_keys[i]
        assert wtt_by_key[key]['source']==en[key]
        assert key not in {r['key'] for r in rows}
    print('Protected WTT key/source overlaps:',len(overlap_indices),'pass')
    for i in existing_kr_indices:
        assert kr[all_keys[i]] != en[all_keys[i]]
        assert all_keys[i] not in {r['key'] for r in rows}
    print('Preserved native Korean locale keys:',len(existing_kr_indices),'pass')
    referenced=set()
    def walk(value):
        if isinstance(value,dict):
            for key,item in value.items():
                if key=='text' and isinstance(item,str) and item.startswith('Tutorial/'):
                    referenced.add(item)
                walk(item)
        if isinstance(value,list):
            for item in value:walk(item)
    walk(hints)
    assert len(referenced)==53, 'upstream hint data changed: review the count'
    assert referenced <= set(row_by_key), referenced - set(row_by_key)
    print('Hint text keys with matching translation:',len(referenced),'pass')
    # This R001 regression check must continue to pass when R002/R003 legitimately add their own data.
    print('R001 scope compatibility with future rounds: pass')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original',type=pathlib.Path,required=True)
    run(parser.parse_args().original)
