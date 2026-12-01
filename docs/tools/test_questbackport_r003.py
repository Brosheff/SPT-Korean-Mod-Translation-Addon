"""QuestBackport R003 limited source-driven title regression (preserved after later dialogue additions).

Static checks of *32 titles only*. These never prove the generated SPT
CustomQuests database, a live WTT registration, or in-game rendering.
Run from project root: python -B docs/tools/test_questbackport_r003.py
"""
import csv
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
PROFILE = ROOT / 'translations/QuestBackport.json'
DRAFTS = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R003/R003-Conditional-Objective-Drafts.csv'
EXPECTED_ORIGINAL_SHA = '86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e'
PREFIX = '1.0-QuestBackport-0.4.0/'


def assert_profile(data, wiki, originals):
    if data.get('schema_version') != 1 or data.get('target_spt') != '4.1.6':
        raise AssertionError('Unexpected translation schema/target')
    if data.get('mod_id') != 'com.shinniuwu.questsbackport' or data.get('mod_version') != '0.4.2':
        raise AssertionError('Incorrect mod identity/version')
    if 'locale' not in data.get('channels', {}) or not set(data['channels']).issubset({'locale', 'server_messages'}):
        raise AssertionError('Unexpected QuestBackport channels or missing locale')
    all_rows = data['channels']['locale']
    rows = all_rows[:32]
    expected = {qid + ' name': originals[qid + ' name'] for qid in wiki}
    if len(rows) != 32 or len(rows) != len(expected):
        raise AssertionError('New quest title coverage changed from 32')
    keys = [row['key'] for row in rows]
    if len(set(keys)) != len(keys) or set(keys) != set(expected) or len({r['key'] for r in all_rows}) != len(all_rows):
        raise AssertionError('Quest title keys missing, duplicated or unsupported')
    if rows[0].get('match_mode') != 'exact':
        raise AssertionError('First-row exact match inheritance missing')
    for row in rows:
        if row.get('source') != expected[row['key']]:
            raise AssertionError('English title does not match upstream CSV')
        if row.get('display_type') != 'quest_title':
            raise AssertionError('Wrong display type (title bilingual suffix is runtime-generated)')
        if 'match_mode' in row and row['match_mode'] != 'exact':
            raise AssertionError('Non-exact matching not authorized')
        korean = row.get('translation', '')
        if not korean.strip() or korean == row['source']:
            raise AssertionError('Missing Korean title')
        for token in ('[PVE ZONE]',):
            if (token in row['source']) != (token in korean):
                raise AssertionError('Original display tag not preserved')
        if korean.endswith(' (' + row['source'] + ')'):
            raise AssertionError('Manually generated bilingual suffix')
    return keys


def rejects(mutated, wiki, originals):
    try:
        assert_profile(mutated, wiki, originals)
    except AssertionError:
        return True
    return False


def main():
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == EXPECTED_ORIGINAL_SHA, 'Original ZIP modified'
    with ZipFile(ORIGINAL) as archive:
        assert archive.testzip() is None
        wiki = json.loads(archive.read(PREFIX + 'data/wiki.json').decode('utf-8-sig'))
        upstream = list(csv.DictReader(io.StringIO(archive.read(PREFIX + 'translations/en.csv').decode('utf-8-sig'))))
        overrides = json.loads(archive.read(PREFIX + 'tools/overrides.json').decode('utf-8-sig'))
        names = archive.namelist()
        builder = archive.read(PREFIX + 'tools/build.py').decode('utf-8-sig')
        mod = archive.read(PREFIX + 'src/Mod.cs').decode('utf-8-sig')
    assert len(wiki) == 32 and len(upstream) == 1713
    originals = {r['id']: r['english'] for r in upstream}
    assert len(originals) == len(upstream) and all(qid + ' name' in originals for qid in wiki)
    assert not any(n.startswith(PREFIX + 'db/CustomQuests/') for n in names)
    assert PREFIX + 'translations/kr.csv' not in names
    assert 'def patch_quest(' in builder and 'def new_quest(' in builder and 'CreateCustomQuests' in mod

    data = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    keys = assert_profile(data, wiki, originals)
    assert len(keys) == 32
    with DRAFTS.open(encoding='utf-8-sig', newline='') as f:
        drafts = list(csv.DictReader(f))
    assert len(drafts) == 8 and len({r['key'] for r in drafts}) == 8
    assert set(overrides['text']) == {r['key'] for r in drafts}
    for draft in drafts:
        assert draft['state'] == 'blocked_not_active'
        assert originals[draft['key']] == draft['english'] == overrides['text'][draft['key']]
        assert draft['key'] not in keys, 'Unverified objective added to live title profile'

    for file in (ROOT / 'translations').glob('*.json'):
        if file == PROFILE:
            continue
        other = json.loads(file.read_text(encoding='utf-8-sig'))
        for channel in other.get('channels', {}).values():
            if not isinstance(channel, list):
                continue
            assert not any(isinstance(r, dict) and str(r.get('key','')).casefold() in {x.casefold() for x in keys}
                           for r in channel), f'Cross-profile duplicate title: {file.name}'

    # Verify each failure class is actually detected, rather than only running success cases.
    import copy
    wrong = copy.deepcopy(data); wrong['channels']['locale'][0]['source'] = 'altered upstream value'
    assert rejects(wrong, wiki, originals)
    wrong = copy.deepcopy(data); wrong['channels']['locale'].pop(31)
    assert rejects(wrong, wiki, originals)
    wrong = copy.deepcopy(data); wrong['channels']['locale'][1]['display_type'] = 'item_name'
    assert rejects(wrong, wiki, originals)
    wrong = copy.deepcopy(data); wrong['channels']['locale'][2]['key'] = wrong['channels']['locale'][1]['key']
    assert rejects(wrong, wiki, originals)
    wrong = copy.deepcopy(data); wrong['channels']['locale'][0]['translation'] += ' (' + wrong['channels']['locale'][0]['source'] + ')'
    assert rejects(wrong, wiki, originals)
    wrong = copy.deepcopy(data); wrong['channels']['locale'][0]['match_mode'] = 'contains'
    assert rejects(wrong, wiki, originals)
    print('OK: 32/32 wiki-to-CSV titles; 8 inactive objective drafts; no other-profile title keys; six negative controls')
    print('LIMIT: static source verification only; no generated db, true game locale, WTT registration or C# runtime test')


if __name__ == '__main__':
    main()
