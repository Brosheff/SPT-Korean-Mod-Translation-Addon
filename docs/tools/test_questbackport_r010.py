#!/usr/bin/env python3
"""R010 QuestBackport native-Korean correction audit. STATIC ONLY; no C# build or game."""
import csv
import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
H = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R010'
OLD = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R009'
P = ROOT / 'translations/QuestBackport.json'
C = ROOT / 'server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs'
Z = ROOT / 'docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip'
ORIGINAL_R9_HASH = '8b58e8797f1b90d54bf0ca4606c3a7fa264960500f3a670657e8d002da84f404'  # replaced by generated script
BANNED_KEY = '64f5deac39e45b527a7c4235'


def readcsv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def sha_rows(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def upstream():
    en, kr, quests, objectives = {}, {}, {}, {}
    with zipfile.ZipFile(Z) as z:
        assert z.testzip() is None
        for name in z.namelist():
            if '/CustomQuests/' not in name: continue
            if name.endswith('/Locales/en.json'): en.update(json.loads(z.read(name)))
            if name.endswith('/Locales/kr.json'): kr.update(json.loads(z.read(name)))
            if name.endswith('/Quests/quests.json'):
                definitions = json.loads(z.read(name))
                quests.update(definitions)
                for qid, q in definitions.items():
                    for obj in q.get('conditions', {}).get('AvailableForFinish', []):
                        objectives.setdefault(obj['id'], []).append((qid, obj))
    assert len(en) == len(kr) == 1937 and len(quests) == 443
    return en, kr, quests, objectives


def main():
    data = json.loads(P.read_text(encoding='utf-8'))
    rules = data['channels']['locale']
    assert data['mod_version']=='0.4.2' and len(rules)>=991
    assert len({x['key'].casefold() for x in rules})==len(rules)
    assert sha_rows(rules[:981]) == ORIGINAL_R9_HASH, 'R009 prefix unexpectedly changed'
    en, kr, quests, objectives = upstream()
    reviews = readcsv(H / 'R010-728-Native-Korean-Reaudit.csv')
    corrections = readcsv(H / 'R010-10-Corrected-Native-Objectives.csv')
    assert len(reviews)==728 and len({r['key'] for r in reviews})==728
    assert len(corrections)==10 and len({r['key'] for r in corrections})==10
    assert Counter(r['decision'] for r in reviews) == {
        'CORRECTED_NATIVE_0.4.0_EXACT_GUARD':10,
        'HELD_ENGLISH_20_VS_CONDITION_10':1,
        'STRUCTURAL_REVIEW_ONLY_SEMANTICS_PENDING':717}
    assert {r['key'] for r in corrections}=={r['key'] for r in rules[981:991]}
    assert BANNED_KEY not in {r['key'] for r in rules}
    assert len({r['key'] for r in reviews}.intersection({r['key'] for r in rules[:991]})) == 10
    for r in reviews:
        key = r['key']
        assert kr[key] == r['release_korean'] and en[key] == r['release_english']
        if r['kind'] == 'quest_title':
            assert key.endswith(' name') and key[:-5] in quests
        else:
            assert key in objectives
            qid, cond = objectives[key][0]
            assert qid == r['release_quest_id'] and cond['id'] == key
    for evidence, active in zip(corrections, rules[981:991]):
        k = evidence['key']; original = evidence['old_ko']; corrected = evidence['new_ko']
        assert active == {'key':k,'source':en[k],'translation':corrected,
                          'match_mode':'exact','display_type':'quest_objective'}
        assert evidence['source_en'] == en[k]
        assert kr[k] == original and original != corrected
        assert evidence['condition_id'] == k and k in objectives
        # Korean corrections must remain translation-only: no manually duplicated English originals.
        assert not corrected.endswith('('+en[k].strip()+')')
    old_review = readcsv(OLD / 'R009-728-Existing-Korean-Semantic-Audit.csv')
    assert {r['key'] for r in old_review} == {r['key'] for r in reviews}
    assert {r['key'] for r in old_review if r['specific_mismatch_category']} == \
        {r['key'] for r in corrections}|{BANNED_KEY}
    # One pre-existing third-party profile has the same key with a DIFFERENT
    # English source. It must remain an exact-match alternative, never a silent overwrite.
    overlaps = []
    for other_file in (ROOT / 'translations').glob('*.json'):
        if other_file.name == 'QuestBackport.json': continue
        other = json.loads(other_file.read_text(encoding='utf-8-sig'))
        for row in other.get('channels', {}).get('locale', []):
            if row.get('key') in {x['key'] for x in rules[981:991]}:
                overlaps.append((other_file.name, row['key'], row['source']))
    assert overlaps == [('Black and Blue.json', '65e08aa9f5879b2586d5fd4c',
         'Eliminate Scavs while wearing a UN uniform (UNTAR helmet, UNTAR body armor, M4A1 rifle) on Ground Zero')]
    assert overlaps[0][2] != next(x['source'] for x in rules[981:991] if x['key']==overlaps[0][1])
    # The actual adapter is the only new C# consumer of these locale rows.
    code = C.read_text(encoding='utf-8')
    assert '[Injectable(TypePriority = OnLoadOrder.PostLoad + 105)]' in code
    assert 'templateTable.Quests.Keys' in code
    assert 'language.Value.AddTransformer' in code
    assert 'current, OriginalKorean[key]' in code and 'current, rule.English' in code
    assert 'localeData[key] = rule.Korean.TrimEnd()' in code
    assert 'ProfileId = "com.shinniuwu.questsbackport"' in code
    assert 'ModVersion = "0.4.2"' in code
    assert 'ExpectedQuestCount = 443' in code
    assert 'File.Write' not in code and 'harmony.Patch' not in code
    pairs = re.findall(r'^        \[("[0-9a-f]{24}")\] = (".*"),$', code, flags=re.M)
    constants = {json.loads(k): json.loads(v) for k,v in pairs}
    assert len(constants)>=10 and len(pairs)>=10
    assert {k:constants[k] for k in (r['key'] for r in corrections)}=={r['key']:r['old_ko'] for r in corrections}
    # Negative-path decision matrix models the source guard; it is not C# execution.
    for r in corrections:
        native, english, corrected = r['old_ko'],r['source_en'],r['new_ko']
        allowed=lambda language,current: language in ('kr','kr-en') and current in (native,english)
        assert allowed('kr',native) and allowed('kr-en',english)
        assert not allowed('en',native)
        assert not allowed('kr',corrected)
        assert not allowed('kr','다른 번역자가 수정한 한국어')
        assert not allowed('kr',english+' changed')
    print('PASS R010: 10 native Korean objective fixes source+condition verified against 0.4.0 release')
    print('PASS R010: existing 981 locale rows kept, 728 native Korean inventoried, 1 contradictory condition held')
    print('PASS R010: key-specific native/English guard and non-target preservation statically checked')
    print('LIMIT: 717 native Korean rows pending individual semantic review; no C# compilation/server/in-game test')

if __name__=='__main__': main()
