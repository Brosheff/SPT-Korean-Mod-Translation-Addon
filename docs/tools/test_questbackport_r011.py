#!/usr/bin/env python3
"""QuestBackport R011: 214 source/condition reviewed, 10 precise native-Korean corrections.

STATIC verification only. Does not execute the C# adapter or simulate SPT load order.
"""
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
H = ROOT / 'docs/records/work-history/QuestBackport-0.4.0'
RELEASE = ROOT / 'docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip'
PROFILE = ROOT / 'translations/QuestBackport.json'
SERVER = ROOT / 'server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs'


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def upstream():
    en, kr, quests, objectives = {}, {}, {}, {}
    with zipfile.ZipFile(RELEASE) as z:
        assert z.testzip() is None
        for name in z.namelist():
            if '/CustomQuests/' not in name:
                continue
            if name.endswith('/Locales/en.json'):
                en.update(json.loads(z.read(name)))
            if name.endswith('/Locales/kr.json'):
                kr.update(json.loads(z.read(name)))
            if name.endswith('/Quests/quests.json'):
                this = json.loads(z.read(name))
                quests.update(this)
                for quest_id, quest in this.items():
                    for condition in quest['conditions'].get('AvailableForFinish', []):
                        objectives.setdefault(condition['id'], []).append((quest_id, condition))
    assert len(en) == len(kr) == 1937 and len(quests) == 443
    return en, kr, quests, objectives


def test():
    en, kr, quests, objectives = upstream()
    review = rows(H / 'R011/R011-214-Individual-Meaning-Reviews.csv')
    fixes = rows(H / 'R011/R011-10-Native-Korean-Corrections.csv')
    before = rows(H / 'R010/R010-728-Native-Korean-Reaudit.csv')
    profile = json.loads(PROFILE.read_text(encoding='utf-8'))
    active = profile['channels']['locale']
    assert len(active) >= 1001 and len(set(x['key'] for x in active)) == len(active)
    assert profile['mod_id'] == 'com.shinniuwu.questsbackport' and profile['mod_version'] == '0.4.2'
    assert len(review) == 214 and len({r['key'] for r in review}) == 214
    assert len(fixes) == 10 and len({r['key'] for r in fixes}) == 10
    assert Counter(r['decision'] for r in review) == {
        'READ_AND_RETAIN': 200,
        'CORRECTED_EXACT_GUARD': 10,
        'KEEP_PENDING_ITEM_NAMING_CONTEXT': 4,
    }
    assert {r['key'] for r in review} == {r['key'] for r in before[:214]}
    assert {r['key'] for r in fixes} == {r['key'] for r in active[991:1001]}
    assert {r['key'] for r in before[:214] if r['decision']=='CORRECTED_NATIVE_0.4.0_EXACT_GUARD'} == set()

    def canon(v):
        return hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True,
                                 separators=(',', ':')).encode()).hexdigest()
    assert canon(active[:991]) == '94b53005474f92789da0226199f4eae90828418a20fb7b939bb890fcb2ed103c'  # SHA256 of R010 ZIP's 991 locale rows
    assert canon(profile['channels']['server_messages']) == '37931f6ed5640079b46ed96af12f030567497aaf946fe06524a558c477c5d5b4'

    for row, before_row in zip(review, before[:214]):
        k = row['key']
        assert k == before_row['key']
        assert en[k] == row['release_english'] == before_row['release_english']
        assert kr[k] == row['release_korean'] == before_row['release_korean']
        assert row['release_trader_id'] == quests[row['release_quest_id']]['traderId']
        if row['kind'] == 'quest_title':
            assert k == row['release_quest_id'] + ' name'
            assert row['condition_id'] == ''
        else:
            assert row['condition_id'] == k
            assert any(qid == row['release_quest_id'] and cond['conditionType'] == row['condition_type']
                       for qid, cond in objectives[k])
    for evidence, rule in zip(fixes, active[991:1001]):
        key = evidence['key']
        assert evidence['source_en'] == rule['source'] == en[key]
        assert evidence['old_ko'] == kr[key]
        assert evidence['new_ko'] == rule['translation']
        assert rule['display_type'] == 'quest_objective' and rule['match_mode'] == 'exact'
        assert evidence['old_ko'] != evidence['new_ko']
        assert not rule['translation'].endswith('\n(' + rule['source'] + ')')
        assert evidence['condition_id'] == key and key in objectives
        assert evidence['release_quest_id'] == objectives[key][0][0]

    # Existing cross-mod collision safety: the 10 new keys must be unique even
    # among all supported translation profiles, not merely in QuestBackport.
    newkeys = {r['key'] for r in active[991:1001]}
    collisions = []
    for path in (ROOT / 'translations').glob('*.json'):
        if path == PROFILE:
            continue
        content = json.loads(path.read_text(encoding='utf-8-sig'))
        collisions.extend((path.name, r['key']) for r in content.get('channels', {}).get('locale', [])
                          if r.get('key') in newkeys)
    assert not collisions, collisions

    # New source guard uses actual released KR rows as the *only* overwritable
    # native values. This proves source data/constant exactness, not C# runtime.
    code = SERVER.read_text(encoding='utf-8')
    entries = re.findall(r'^        \[("[0-9a-f]{24}")\] = (".*"),$', code, flags=re.M)
    constants = {json.loads(k): json.loads(v) for k, v in entries}
    assert len(constants) == len(entries) >= 20
    historical = {**{r['key']:r['old_ko'] for r in rows(H/'R010/R010-10-Corrected-Native-Objectives.csv')}, **{r['key']:r['old_ko'] for r in fixes}}
    assert {r['key'] for r in fixes}.issubset(constants)
    assert {k:constants[k] for k in historical} == historical
    assert '[Injectable(TypePriority = OnLoadOrder.PostLoad + 105)]' in code
    assert 'templateTable.Quests.Keys' in code
    assert 'language.Value.AddTransformer' in code
    assert 'current, OriginalKorean[key]' in code and 'current, rule.English' in code
    assert 'localeData[key] = rule.Korean.TrimEnd()' in code
    assert 'File.Write' not in code and 'harmony.Patch' not in code

    # Fault injection against the new rows: wrong source, key, translation or
    # original native Korean must be rejected by a proof predicate.
    def valid(e, a, existing_korean):
        key=e['key']
        return key==a['key'] and e['source_en']==a['source']==en[key] and \
            e['old_ko']==existing_korean==kr[key] and \
            e['new_ko']==a['translation'] and \
            a['display_type']=='quest_objective' and key in objectives
    for e,a in zip(fixes,active[991:]):
        assert valid(e,a,kr[e['key']])
        assert not valid(e,{**a,'source':'bogus'},kr[e['key']])
        assert not valid(e,{**a,'translation':'unexpected'},kr[e['key']])
        assert not valid(e,a,'다른 번역자의 한국어')
        # The server only rewrites native or exact-English values in kr/kr-en.
        assert kr[e['key']] != e['new_ko'] and e['source_en'] != e['new_ko']

    print('PASS R011: 214 individually compared source/translation/quest/condition rows; 10 exact native corrections')
    print('PASS R011: 991 prior translations and server mail preserved; 200 native Korean retained, 4 naming contexts held')
    print('PASS R011: 20 native Korean adapter guards match shipped 0.4.0, all 10 new keys without cross-profile collisions')
    print('LIMIT: pending native Korean review and contradictory game conditions; C# build and game execution not run')

if __name__ == '__main__':
    test()
