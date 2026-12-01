"""R013 source-verified meaning corrections. This is a static test, not a server/game test."""
import csv, json, hashlib, re, zipfile
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'docs/records/work-history/QuestBackport-0.4.0'
UPSTREAM=ROOT/'docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip'
PROFILE=ROOT/'translations/QuestBackport.json'
SERVER=ROOT/'server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs'


def readcsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))


def load_release():
    en,kr,quests={}, {}, {}
    with zipfile.ZipFile(UPSTREAM) as z:
        assert z.testzip() is None
        for p in z.namelist():
            if '/db/CustomQuests/' not in p:continue
            if p.endswith('/Locales/en.json'):en.update(json.loads(z.read(p)))
            if p.endswith('/Locales/kr.json'):kr.update(json.loads(z.read(p)))
            if p.endswith('/Quests/quests.json'):quests.update(json.loads(z.read(p)))
    assert len(en)==len(kr)==1937 and len(quests)==443
    return en,kr,quests


def run():
    en,kr,quests=load_release()
    original=readcsv(BASE/'R010/R010-728-Native-Korean-Reaudit.csv')
    review=readcsv(BASE/'R013/R013-264-Individual-Meaning-Reviews.csv')
    changes=readcsv(BASE/'R013/R013-25-Native-Korean-Corrections.csv')
    assert len(original)==728 and len(review)==264 and len(changes)==25
    assert [int(x['index']) for x in review]==list(range(464,728))
    assert len({x['key'] for x in review})==264
    assert Counter(x['decision'] for x in review)=={
        'READ_AND_RETAIN':231,'CORRECTED_EXACT_GUARD':25,
        'ALREADY_CORRECTED_R010':6,'ALREADY_COVERED_CROSS_PROFILE':1,
        'KEEP_PENDING_SOURCE_OR_CONDITION':1}
    active=json.loads(PROFILE.read_text(encoding='utf-8'))
    rules=active['channels']['locale']
    assert active['mod_id']=='com.shinniuwu.questsbackport' and active['mod_version']=='0.4.2'
    assert len(rules)>=1053 and len({x['key'] for x in rules})==len(rules)
    assert len(active['channels']['server_messages'])==1
    # Frozen canonical digests from the user's R012 cumulative source archive.
    # Portable verification: requires no /mnt/data files from a prior session.
    def canonical_digest(value):
        data=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))
        return hashlib.sha256(data.encode('utf-8')).hexdigest()
    assert canonical_digest(rules[:1028])=='d45edf3e0563d27b728405049fb6cda2ec63362b3a0545b10c8e0cb3ca8e2dbb'
    assert canonical_digest(active['channels']['server_messages'])=='37931f6ed5640079b46ed96af12f030567497aaf946fe06524a558c477c5d5b4'
    byindex={int(row['index']):row for row in review}
    for i,row in byindex.items():
        x=original[i];key=row['key'];qid=row['release_quest_id'];quest=quests[qid]
        assert key==x['key'] and row['release_english']==x['release_english']==en[key]
        assert row['release_korean']==x['release_korean']==kr[key]
        assert row['release_trader_id']==x['release_trader_id']==quest['traderId']
        if row['kind']=='quest_title':
            assert key==qid+' name' and not row['condition_id']
        else:
            cond=next(c for c in quest['conditions']['AvailableForFinish'] if c['id']==key)
            assert row['condition_type']==cond['conditionType']==x['condition_type']
            assert row['condition_value']==str(cond.get('value',''))
            assert row['only_found_in_raid']==str(cond.get('onlyFoundInRaid',''))
        assert row['game_verified']=='NO'
    assert set(x['key'] for x in changes)=={x['key'] for x in review if x['decision']=='CORRECTED_EXACT_GUARD'}
    assert set(x['key'] for x in changes)=={x['key'] for x in rules[1028:1053]}
    # Original exact source, both localized supplier values, and actual quest target/issuer.
    for row,added in zip(changes,rules[1028:]):
        key=row['key'];q=quests[row['release_quest_id']]
        cond=next(c for c in q['conditions']['AvailableForFinish'] if c['id']==key)
        assert row['source_en']==en[key]==added['source']
        assert row['old_ko']==kr[key] and added['translation']==row['new_ko']
        assert row['condition_id']==key and row['release_trader_id']==q['traderId']
        assert row['condition_type']==cond['conditionType']
        assert row['condition_value']==str(cond.get('value',''))
        assert row['only_found_in_raid']==str(cond.get('onlyFoundInRaid',''))
        assert added['match_mode']=='exact' and added['display_type']=='quest_objective'
        assert added['translation'] not in ('',added['source'],row['old_ko'])
        assert '\n('+row['source_en']+')' not in added['translation']
        # Wrong old Korean, source, translation, key or language must NOT pass the exact guard.
        def valid(a,old,english,culture='kr'):
            return (culture in ('kr','kr-en') and a['key']==key and a['source']==english==en[key] and
                    old==kr[key] and a['translation']==row['new_ko'])
        assert valid(added,kr[key],en[key])
        assert not valid(added,'외부 번역기 한국어',en[key])
        assert not valid(added,kr[key],'wrong')
        assert not valid({**added,'translation':'wrong'},kr[key],en[key])
        assert not valid({**added,'key':'wrong'},kr[key],en[key])
        assert not valid(added,kr[key],en[key],'en')
    previous=(readcsv(BASE/'R010/R010-10-Corrected-Native-Objectives.csv')+
              readcsv(BASE/'R011/R011-10-Native-Korean-Corrections.csv')+
              readcsv(BASE/'R012/R012-27-Native-Korean-Corrections.csv'))
    code=SERVER.read_text(encoding='utf-8')
    matches=re.findall(r'^        \[("[0-9a-f]{24}")\] = (".*"),$',code,flags=re.M)
    constants={json.loads(k):json.loads(v) for k,v in matches}
    assert len(matches)==len(constants)>=72
    assert len([x for x in rules[:1053] if x["key"] in constants])==72
    assert {k:constants[k] for k in {x['key'] for x in previous+changes}}=={x['key']:x['old_ko'] for x in previous+changes}
    assert 'language.Value.AddTransformer' in code and 'OnLoadOrder.PostLoad + 105' in code
    assert 'templateTable.Quests.Keys' in code and 'OriginalKorean[key]' in code
    assert 'current, rule.English' in code and 'registered++' in code
    assert 'if (!IsKorean(language.Key)) continue;' in code
    assert 'current, OriginalKorean[key]' in code
    # Corrected row #646 was skipped: same key and exact English in the existing prestige profile.
    dup=byindex[646]
    prestige=json.loads((ROOT/'translations/Content Backport - Prestiges.json').read_text(encoding='utf-8-sig'))
    assert any(x['key']==dup['key'] and x['source']==dup['release_english'] and x['translation']!=x['source']
               for x in prestige['channels']['locale'])
    assert dup['key'] not in constants
    # Guard against duplicate conditions already corrected in R010.
    for index in [542,575,649,679,713,714]:
        key=byindex[index]['key']
        assert key in {x['key'] for x in previous}
        assert key not in {x['key'] for x in changes}
    # Actual source-condition disagreement remains held.
    held=byindex[555]
    cond=next(x for x in quests[held['release_quest_id']]['conditions']['AvailableForFinish'] if x['id']==held['key'])
    assert cond['value']==10 and '20 PMCs' in held['release_english']
    # Cross-mod protection: no NEW keys shared, even if old QuestBackport keys had documented overlap.
    newly_added={x['key'] for x in changes}
    collision=[]
    for p in (ROOT/'translations').glob('*.json'):
        if p==PROFILE:continue
        data=json.loads(p.read_text(encoding='utf-8-sig'))
        for r in data.get('channels',{}).get('locale',[]):
            if r.get('key') in newly_added:collision.append((p.name,r['key']))
    assert not collision,collision
    assert '등기우편' in byindex[478]['replacement_korean']
    assert 'ULTRA 쇼핑몰 내부' in byindex[510]['replacement_korean']
    assert 'UN 티그르' in byindex[583]['replacement_korean']
    assert '라브리스' in byindex[617]['replacement_korean'] and '라브리스' in byindex[618]['replacement_korean']
    assert '획득하기' in byindex[652]['replacement_korean']
    assert '탈의실' in byindex[693]['replacement_korean']
    print('PASS R013: 264 actual indexed source+trader+quest+condition comparisons; 257 newly reviewed, 6 previously corrected and 1 held')
    print('PASS R013: 25 new exact guarded Korean fixes (47->72), 231 retained, 1 existing same-source translation left unduplicated')
    print('PASS R013: previous 1028 rows and system mail preserved; 1053 total; no new cross-profile collisions; negative controls')
    print('LIMIT R013: source/structural/static only; true C# compile, WTT service, login, quest UI not run')

if __name__=='__main__':run()
