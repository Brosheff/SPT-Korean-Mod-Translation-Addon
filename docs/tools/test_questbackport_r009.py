#!/usr/bin/env python3
"""R009 QuestBackport translation and source-condition consistency regression.
Static source/locale/condition verification. Not an in-game, CommonLib, or C# build test.
"""
import copy
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'translations/QuestBackport.json'
RELEASE = ROOT / 'docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip'
R9 = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R009'
HASH_R008_PREFIX = '3f7ad77e4d6cae7bf0f1f2fc53b5630eb0c9ff41944c0bee6c5946aff6c148fe'
HASH_MAIL = '37931f6ed5640079b46ed96af12f030567497aaf946fe06524a558c477c5d5b4'
HELD_INDEX = {15, 30, 93, 94}


def readcsv(p):
    with p.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def releases():
    en, kr, quests, objectives = {}, {}, {}, {}
    with zipfile.ZipFile(RELEASE) as z:
        assert z.testzip() is None
        pre = 'SPT_Runtime/user/mods/ShinnisQuestsBackport/db/CustomQuests/'
        for p in z.namelist():
            if not p.startswith(pre): continue
            if p.endswith('/Locales/en.json'): en.update(json.loads(z.read(p)))
            elif p.endswith('/Locales/kr.json'): kr.update(json.loads(z.read(p)))
            elif p.endswith('/Quests/quests.json'):
                q = json.loads(z.read(p))
                quests.update(q)
                for qid, definition in q.items():
                    for condition in definition.get('conditions', {}).get('AvailableForFinish', []):
                        objectives.setdefault(condition['id'], []).append((qid, condition))
    return en, kr, quests, objectives


def check(profile, record, source_en, source_kr, quests, objectives, review, audit):
    rows = profile['channels']['locale']
    assert profile['mod_version'] == '0.4.2' and len(rows) >= 981  # Later rounds append rows; validate the original R009 prefix
    assert len(rows) == len({x['key'].casefold() for x in rows})
    assert digest(rows[:843]) == HASH_R008_PREFIX, 'R008 cumulative locale prefix changed'
    assert digest(profile['channels']['server_messages']) == HASH_MAIL
    assert len(record) == 142 and Counter(r['kind'] for r in record) == {'quest_title': 29, 'quest_objective': 113}
    assert Counter(r['status'] for r in record) == {'REGISTERED_R009': 138, 'HELD_SOURCE_CONDITION_CONFLICT': 4}
    activated = [r for r in record if r['status'] == 'REGISTERED_R009']
    assert len(activated) == len(rows[843:981])
    for evidence, row in zip(activated, rows[843:981]):
        key = evidence['key']
        assert row['key'] == key and row['source'] == evidence['source_en'] == source_en[key]
        assert evidence['release_kr_before'] == source_kr[key] == source_en[key]
        assert row['translation'] == evidence['translation'] and re.search(r'[가-힣]', row['translation'])
        assert row['match_mode'] == 'exact' and row['display_type'] == evidence['kind']
        assert row['translation'] != row['source'] and not row['translation'].endswith('(' + row['source'] + ')')
        if row['display_type'] == 'quest_title':
            assert key.endswith(' name') and key[:-5] in quests
        else:
            assert key in objectives and re.fullmatch(r'[a-f0-9]{24}', key)
    held = [r for r in record if r['status'] == 'HELD_SOURCE_CONDITION_CONFLICT']
    assert {int(r['idx']) for r in held} == HELD_INDEX
    assert {r['key'] for r in held}.isdisjoint({r['key'] for r in rows})
    for x in record:
        assert source_en[x['key']] == x['source_en'] and x['source_en'] == source_kr[x['key']]
        assert (int(x['idx']) in HELD_INDEX) == (x['status'] == 'HELD_SOURCE_CONDITION_CONFLICT')
    # The blockers are verified against actual quest conditions, not merely the English text.
    k = record[14]['key']; c = objectives[k][0][1]
    kills = [t for t in c['counter']['conditions'] if t['conditionType'] == 'Kills'][0]
    assert kills['bodyPart'] == [] and source_en[k].find('headshot') >= 0
    k = record[29]['key']; c = objectives[k][0][1]
    locations = [t for t in c['counter']['conditions'] if t['conditionType'] == 'Location'][0]['target']
    assert 'RezervBase' not in locations and 'Reserve' in source_en[k]
    for n in (92, 93):
        k = record[n]['key']; c = objectives[k][0][1]
        kills = [t for t in c['counter']['conditions'] if t['conditionType'] == 'Kills'][0]
        assert kills['target'] == 'AnyPmc' and 'any target' in source_en[k]
    assert len(review) == 728 and len({x['key'] for x in review}) == 728
    assert Counter(x['status'] for x in review) == {'FLAGGED_CONFIRMED_SOURCE_MISMATCH': 11, 'NOT_SEMANTICALLY_VERIFIED': 717}
    assert {x['key'] for x in review}.isdisjoint({x['key'] for x in rows[:981]})
    for r in review:
        assert r['release_korean'] == source_kr[r['key']]
        assert r['release_english'] == source_en[r['key']]
        assert r['runtime_observed'] == 'NO'
    flagged = {x['key']: x for x in review if x['status'] == 'FLAGGED_CONFIRMED_SOURCE_MISMATCH'}
    assert flagged['69c2745137b8de0e367891c6']['specific_mismatch_category'] == 'MARKER_NAME_TYPO'
    assert flagged['64f5deac39e45b527a7c4235']['specific_mismatch_category'] == 'ORIGINAL_TEXT_VS_COMPLETION_VALUE'
    assert objectives['64f5deac39e45b527a7c4235'][0][1]['value'] == 10  # English says 20
    for k in ('6a7af67630b640e1392221b7', '6a7af6808295795b9de6d790'):
        assert objectives[k][0][1]['oneSessionOnly'] is True
    for k in ('64b694c8a857ea477002a408','65e08aa9f5879b2586d5fd4c'):
        assert flagged[k]['specific_mismatch_category'] in ('ALLOWED_LOCATION_OMITTED','BROKEN_LOCATION_PHRASE')
    assert len(audit) == 1713
    assert {r['key'] for r in audit} == set(source_en).intersection({r['key'] for r in audit})
    assert Counter(x['r009_decision'] for x in audit) == {
        'retained_prior_registration':843, 'registered_r009':138,
        'held_condition_contradiction':4,
        'preserve_original_Korean_pending_semantic_review':728}
    # Optional Black Division locale uses different English on three goal keys; no source_variants fabricated.
    optional = readcsv(ROOT/'docs/records/work-history/QuestBackport-0.4.0/R008/R008-Optional-Locale-Conflicts.csv')
    assert len(optional)==3
    for a in optional:
        key=a['key'];assert key in {r['key'] for r in rows}
        assert a['default_english']!=a['optional_english']
        assert not next(r for r in rows if r['key']==key).get('source_variants')
    return True


def main():
    source_en, source_kr, quests, objectives = releases()
    assert len(quests)==443 and len(source_en)==len(source_kr)==1937
    profile=json.loads(PROFILE.read_text(encoding='utf-8'))
    record=readcsv(R9/'R009-142-English-Translations.csv')
    review=readcsv(R9/'R009-728-Existing-Korean-Semantic-Audit.csv')
    audit=readcsv(R9/'R009-All-1713-Candidate-Audit.csv')
    check(profile,record,source_en,source_kr,quests,objectives,review,audit)
    # Negative tests catch broken source, a duplicate key, and accidental activation of blocked goals.
    for name in ('wrong source','duplicate key','activated blocker'):
        bad=copy.deepcopy(profile)
        if name=='wrong source':bad['channels']['locale'][980]['source']='WRONG ENGLISH'
        elif name=='duplicate key':bad['channels']['locale'][980]['key']=bad['channels']['locale'][979]['key']
        else:
            x=record[14];bad['channels']['locale'].append(dict(key=x['key'],source=x['source_en'],translation=x['translation'],match_mode='exact',display_type=x['kind']))
        try:check(bad,record,source_en,source_kr,quests,objectives,review,audit)
        except AssertionError:pass
        else:raise AssertionError('Negative control passed: '+name)
    print('PASS R009: 142 candidate translations drafted; 138 registered (29 titles, 109 objectives); 4 condition conflicts held')
    print('PASS R009: R008 original 843 rows and server mail retained; 728 original Korean values preserved')
    print('PASS R009: 11 source/Korean discrepancies flagged; 717 existing Korean meanings not yet individually verified')
    print('PASS R009: 3 optional-source divergences explicitly pending, 3 negative controls rejected')
    print('LIMIT: static only; no SPT CommonLib registration, actual C# build, or in-game language display examined')

if __name__=='__main__':main()
