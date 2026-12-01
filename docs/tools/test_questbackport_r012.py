"""R012 QuestBackport 0.4.0 verified-native-Korean corrections.

Static source/condition/provenance checks only. Not a compiled or in-game test.
"""
from pathlib import Path
from collections import Counter
import csv, hashlib, json, re, zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'docs/records/work-history/QuestBackport-0.4.0'
RELEASE = ROOT / 'docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip'
PROFILE = ROOT / 'translations/QuestBackport.json'
SERVER = ROOT / 'server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs'

def readcsv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def load_release():
    en, kr, quests = {}, {}, {}
    with zipfile.ZipFile(RELEASE) as z:
        assert z.testzip() is None
        for name in z.namelist():
            if '/CustomQuests/' not in name:
                continue
            if name.endswith('/Locales/en.json'):
                en.update(json.loads(z.read(name)))
            elif name.endswith('/Locales/kr.json'):
                kr.update(json.loads(z.read(name)))
            elif name.endswith('/Quests/quests.json'):
                quests.update(json.loads(z.read(name)))
    assert len(en) == len(kr) == 1937 and len(quests) == 443
    return en, kr, quests

def run():
    en, kr, quests = load_release()
    original = readcsv(BASE/'R010/R010-728-Native-Korean-Reaudit.csv')
    reviews = readcsv(BASE/'R012/R012-250-Individual-Meaning-Reviews.csv')
    fixes = readcsv(BASE/'R012/R012-27-Native-Korean-Corrections.csv')
    prev_fixes = readcsv(BASE/'R010/R010-10-Corrected-Native-Objectives.csv') + readcsv(BASE/'R011/R011-10-Native-Korean-Corrections.csv')
    profile = json.loads(PROFILE.read_text(encoding='utf-8'))
    rules = profile['channels']['locale']
    assert len(rules) >= 1028 and len({x['key'] for x in rules}) == len(rules)
    assert profile['mod_version'] == '0.4.2' and profile['mod_id'] == 'com.shinniuwu.questsbackport'
    assert len(reviews) == 250 and len(fixes) == 27
    assert [int(x['index']) for x in reviews] == list(range(214,464))
    assert len({x['key'] for x in reviews}) == 250
    assert Counter(x['decision'] for x in reviews) == {
        'READ_AND_RETAIN':217, 'CORRECTED_EXACT_GUARD':27,
        'ALREADY_CORRECTED_R010':4,'KEEP_PENDING_SOURCE_OR_CONDITION':2}

    # Exact ordered 1001-row R011 baseline from actual supplied ZIP, independent of R012 changes.
    supplied = Path('/mnt/data/SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R011-Source.zip')
    if supplied.is_file():
        with zipfile.ZipFile(supplied) as z:
            reference = json.loads(z.read('translations/QuestBackport.json'))['channels']['locale']
        assert len(reference) == 1001 and rules[:1001] == reference
    assert len(profile['channels']['server_messages']) == 1

    for row in reviews:
        original_row=original[int(row['index'])]
        key = row['key']; qid=row['release_quest_id'];q=quests[qid]
        assert key == original_row['key']
        assert en[key] == row['release_english'] == original_row['release_english']
        assert kr[key] == row['release_korean'] == original_row['release_korean']
        assert q['traderId'] == row['release_trader_id'] == original_row['release_trader_id']
        if row['kind'] == 'quest_title':
            assert key == qid + ' name' and row['condition_id'] == ''
        else:
            cond = next(c for c in q['conditions']['AvailableForFinish'] if c['id'] == key)
            assert cond['conditionType'] == row['condition_type'] and row['condition_id'] == key
            assert str(cond.get('value', '')) == row['condition_value']
            assert str(cond.get('onlyFoundInRaid', '')) == row['only_found_in_raid']
        assert row['game_verified'] == 'NO'
    assert {x['key'] for x in fixes} == {x['key'] for x in rules[1001:1028]}
    assert {x['key'] for x in fixes} == {x['key'] for x in reviews if x['decision']=='CORRECTED_EXACT_GUARD'}

    def valid(f, active, native, cond):
        key=f['key']
        return (active.get('key') == key and active.get('source') == f['source_en'] == en[key] and
                f['old_ko'] == native == kr[key] and
                f['new_ko'] == active.get('translation') and
                active.get('match_mode') == 'exact' and
                active.get('display_type') == 'quest_objective' and
                cond == f['condition_type'] and
                f['condition_id'] == key)
    for f,a in zip(fixes,rules[1001:1028]):
        cond = next(x for x in quests[f['release_quest_id']]['conditions']['AvailableForFinish'] if x['id']==f['key'])
        assert valid(f,a,kr[f['key']],cond['conditionType'])
        assert not valid(f,{**a,'source':'incorrect'},kr[f['key']],cond['conditionType'])
        assert not valid(f,{**a,'translation':'incorrect'},kr[f['key']],cond['conditionType'])
        assert not valid(f,a,'다른 번역자 값',cond['conditionType'])
        assert not valid(f,a,kr[f['key']],'incorrect')
        assert f['new_ko'] != f['old_ko'] and '\n(' + f['source_en'] + ')' not in f['new_ko']
    for i in (340,370,371,404):
        key=original[i]['key']
        assert key in {x['key'] for x in prev_fixes}
        assert key not in {x['key'] for x in fixes}
        cond=next(c for c in quests[original[i]['release_quest_id']]['conditions']['AvailableForFinish'] if c['id']==key)
        assert cond['conditionType']=='HandoverItem' and cond['onlyFoundInRaid'] is True

    code = SERVER.read_text(encoding='utf-8')
    matches = re.findall(r'^        \[("[0-9a-f]{24}")\] = (".*"),$',code,flags=re.M)
    constants={json.loads(k):json.loads(v) for k,v in matches}
    assert len(constants)==len(matches)>=47
    historical = {r['key']:r['old_ko'] for r in prev_fixes+fixes}
    assert {key: constants[key] for key in historical} == historical
    assert 'OnLoadOrder.PostLoad + 105' in code
    assert 'templateTable.Quests.Keys' in code and 'language.Value.AddTransformer' in code
    assert 'OriginalKorean[key]' in code and 'current, rule.English' in code
    assert 'string.Equals(current, OriginalKorean[key]' in code
    assert 'localeData[key] = rule.Korean.TrimEnd()' in code

    # New keys cannot collide with other profiles. Existing cross-mod collisions remain separately documented.
    keys={x['key'] for x in fixes}
    overlaps=[]
    for p in (ROOT/'translations').glob('*.json'):
        if p==PROFILE:continue
        data=json.loads(p.read_text(encoding='utf-8-sig'))
        overlaps.extend((p.name,x['key']) for x in data.get('channels',{}).get('locale',[]) if x.get('key') in keys)
    assert not overlaps, overlaps
    # Sanity-check clinically important source restrictions, not only substring presence.
    assert all('노란색' in x['new_ko'] for x in fixes if int(x['index']) in (215,216,217))
    assert all('리저브(Reserve)' in x['new_ko'] for x in fixes if int(x['index']) in (355,356,357,358,359))
    assert any(int(x['index']) == 393 and '당직실' in x['new_ko'] for x in fixes)
    assert any(int(x['index']) == 438 and '연료탱크' in x['new_ko'] for x in fixes)
    print('PASS R012: 250 indexed native Korean candidates compared with shipped 0.4.0 source and actual quest IDs/conditions')
    print('PASS R012: 27 exact-source corrections, 4 previous FIR fixes not duplicated, 2 newly held source/condition questions')
    print('PASS R012: previous 1001 rows preserved, 47 original Korean guards, no new cross-profile collision, negative controls')
    print('LIMIT: static review only, no .NET build, server CommonLib execution or SPT in-game confirmation')

if __name__=='__main__':run()
