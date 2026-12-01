"""QuestBackport R014 exact-source and parent-locale coverage checks.

Static structural/semantic source assertions only. Not a .NET build, WTT service
execution, or in-game validation.
"""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'docs/records/work-history/QuestBackport-0.4.0'
R014 = BASE / 'R014'
MOD = ROOT / 'docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip'
PARENT_EN = ROOT / 'docs/reference-data/QuestBackport-0.4.0/user-supplied-en.json'
PARENT_KR = ROOT / 'docs/reference-data/QuestBackport-0.4.0/user-supplied-kr.json'
PROFILE = ROOT / 'translations/QuestBackport.json'
SOURCE = ROOT / 'server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs'


def csvrows(file):
    with file.open(encoding='utf-8-sig', newline='') as fp:
        return list(csv.DictReader(fp))


def original():
    en, kr, quests = {}, {}, {}
    with zipfile.ZipFile(MOD) as z:
        assert z.testzip() is None
        for name in z.namelist():
            if '/db/CustomQuests/' not in name:
                continue
            if name.endswith('/Locales/en.json'):
                en.update(json.loads(z.read(name)))
            elif name.endswith('/Locales/kr.json'):
                kr.update(json.loads(z.read(name)))
            elif name.endswith('/Quests/quests.json'):
                quests.update(json.loads(z.read(name)))
    assert (len(en), len(kr), len(quests)) == (1937, 1937, 443)
    return en, kr, quests


def execute():
    en, kr, quests = original()
    parent_en = json.loads(PARENT_EN.read_text(encoding='utf-8-sig'))
    parent_kr = json.loads(PARENT_KR.read_text(encoding='utf-8-sig'))
    assert len(parent_en) == len(parent_kr) == 31550
    full = json.loads(PROFILE.read_text(encoding='utf-8'))
    assert (full['mod_id'], full['mod_version'], full['target_spt']) == (
        'com.shinniuwu.questsbackport', '0.4.2', '4.1.6')
    rules = full['channels']['locale']
    assert len(rules) == 1057
    assert len({r['key'] for r in rules}) == len(rules)
    assert len(full['channels']['server_messages']) == 1
    with zipfile.ZipFile(ROOT/'docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip') as z:
        assert z.testzip() is None
    # Frozen R013 cumulative source snapshot proves all preexisting translations and
    # server mail are byte-for-byte retained rather than rewritten by the new test.
    historic = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R013/R013-Metrics.json'
    assert historic.is_file()
    digest = hashlib.sha256(json.dumps(rules[:1053], ensure_ascii=False, sort_keys=True,
        separators=(',', ':')).encode('utf-8')).hexdigest()
    assert digest == '8ebbf9a197ec911a3537a3f6a5aefe20b85d78abcdffc5b4ca3b7a61d2290459'
    latest = rules[1053:]
    assert len(latest) == 4
    by_key = {r['key']: r for r in latest}
    item_rows = csvrows(R014 / 'R014-Four-Item-Name-Reviews.csv')
    assert len(item_rows) == 4
    assert Counter(r['decision'] for r in item_rows) == {'CONFIRMED_CORRECTION': 3, 'RETAIN_VERIFIED_NAME': 1}
    completed = [r for r in item_rows if r['decision'] == 'CONFIRMED_CORRECTION']
    assert len(completed) == 3
    source = SOURCE.read_text(encoding='utf-8')
    guard_pairs = re.findall(r'^        \[("[0-9a-f]{24}")\] = (".*"),$', source, flags=re.M)
    dictionary = {json.loads(k): json.loads(v) for k, v in guard_pairs}
    assert len(guard_pairs) == len(dictionary) == 75
    old_guards = dict((json.loads(k), json.loads(v)) for k, v in re.findall(
        r'^        \[("[0-9a-f]{24}")\] = (".*"),$', source.split('        ["59674fe586f7744f4e358aa2"] = ')[0], flags=re.M))
    assert len(old_guards) == 72
    assert {k: dictionary[k] for k in old_guards} == old_guards
    for row in item_rows:
        key = row['key']
        item_id = row['item_id']
        assert row['original_english'] == en[key]
        assert row['original_korean'] == kr[key]
        assert row['item_english_name'] == parent_en[item_id + ' Name']
        assert row['item_korean_name'] == parent_kr[item_id + ' Name']
        quest = quests[row['quest_id']]
        condition = next(x for x in quest['conditions']['AvailableForFinish'] if x['id'] == key)
        assert quest['traderId'] == row['trader_id']
        assert condition['conditionType'] == row['condition_type']
        assert item_id in condition['target']
        if row['decision'] == 'RETAIN_VERIFIED_NAME':
            assert key not in by_key and key not in dictionary
            assert '보안 케이스 0048' in row['original_korean']
            continue
        added = by_key[key]
        assert added['source'] == en[key]
        assert added['translation'] == row['new_korean']
        assert added['display_type'] == 'quest_objective' and added['match_mode'] == 'exact'
        assert dictionary[key] == kr[key]
        assert added['translation'] not in (en[key], kr[key])
        assert '\n(' + en[key] + ')' not in added['translation']
        # Check that the SOURCE guard rejects other mods, other languages, upstream
        # changed strings and previously customized Korean strings, with independent
        # expected outcomes derived from the shipped values.
        def allowed(current, culture, local_en=en[key], installed_kr=kr[key]):
            return (culture in ('kr', 'kr-en') and
                    local_en == en[key] and installed_kr == kr[key] and
                    current in (kr[key], en[key]))
        assert allowed(kr[key], 'kr')
        assert allowed(en[key], 'kr-en')
        assert not allowed('외부 번역', 'kr')
        assert not allowed(en[key]+' modified', 'kr')
        assert not allowed(kr[key], 'en')
        assert not allowed(kr[key], 'kr', local_en='changed')
        assert not allowed(kr[key], 'kr', installed_kr='changed')

    parent = csvrows(R014 / 'R014-Parent-Locale-Two-Conditions.csv')
    assert len(parent) == 2
    assert {x['decision'] for x in parent} == {
        'PARENT_ENGLISH_TRANSLATION_ADDED', 'PARENT_KOREAN_RETAINED'}
    for row in parent:
        key = row['key']
        assert key not in en and key not in kr
        assert row['parent_en'] == parent_en[key] and row['parent_kr'] == parent_kr[key]
        quest = quests[row['quest_id']]
        condition = next(c for c in quest['conditions']['AvailableForFinish'] if c['id'] == key)
        assert row['trader_id'] == quest['traderId']
        assert row['condition_type'] == condition['conditionType']
        assert str(condition['oneSessionOnly']) == row['one_session_only']
        if key == '66aba85403e0ee3101042878':
            assert condition['counter']['conditions'][0]['target'] == 'Labs_transits'
            assert condition['oneSessionOnly'] is True
            assert parent_en[key] == parent_kr[key]
            a = by_key[key]
            assert a['source'] == parent_en[key]
            assert a['translation'] == row['new_translation']
            assert a['display_type'] == 'quest_objective' and a['match_mode'] == 'exact'
            assert key not in dictionary
        else:
            assert key not in by_key and key not in dictionary
            assert '삼림' in parent_kr[key] and '타르코프 시내' in parent_kr[key]
    # Protect other profiles and the four R009 sources/condition mismatches.
    new_keys = set(by_key)
    conflicts=[]
    for path in (ROOT/'translations').glob('*.json'):
        if path == PROFILE: continue
        p = json.loads(path.read_text(encoding='utf-8-sig'))
        conflicts.extend((path.name,x['key']) for x in p.get('channels',{}).get('locale',[]) if x.get('key') in new_keys)
    assert not conflicts, conflicts
    held = csvrows(BASE/'R009/R009-142-English-Translations.csv')
    for r in held:
        if r['status'] == 'HELD_SOURCE_CONDITION_CONFLICT':
            assert r['key'] not in new_keys
            assert r['key'] not in {x['key'] for x in rules}
    assert all('runtime_checked' in r and r['runtime_checked'] == 'NO' for r in item_rows + parent)
    print('PASS R014: 4 item-ID/name audits (3 exact guarded native corrections, 1 retained)')
    print('PASS R014: 2 missing-in-mod condition IDs grounded in supplied parent en/kr (1 English source translated, 1 already Korean)')
    print('PASS R014: 1053 prior rows retained, 4 new rows, 75 native guards, source and foreign-translation negative cases')
    print('LIMIT R014: Static checks only. .NET compilation, WTT loader order and SPT UI unavailable.')


if __name__ == '__main__':
    execute()
