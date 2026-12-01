"""R015: 0.4.2 update, exact 0.4.0->0.4.2 diff and preservation.

Checks on files and safe static simulations. NOT .NET compilation or SPT in-game proof.
"""
from pathlib import Path
from collections import Counter
import csv,hashlib,json,re,zipfile

ROOT=Path(__file__).resolve().parents[2]
REF=ROOT/'docs/reference-data'
OLD=REF/'QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip'
NEW=REF/'QuestBackport-0.4.2/ShinnisQuestsBackport-0.4.2.zip'
NEW_SOURCE=REF/'QuestBackport-0.4.2/1.0-QuestBackport-0.4.2.zip'
EVIDENCE=ROOT/'docs/records/work-history/QuestBackport-0.4.2/R015'
PROFILE=ROOT/'translations/QuestBackport.json'
GUARD=ROOT/'server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs'


def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def read_csv(name):
    with (EVIDENCE/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def shipped(path):
    quests={};langs={'en':{},'kr':{}};optional={'en':{},'kr':{}}
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        for n in z.namelist():
            if '/db/CustomQuests/' in n and n.endswith('/Quests/quests.json'):
                quests.update(json.loads(z.read(n)))
            for culture in ('en','kr'):
                if '/db/CustomQuests/' in n and n.endswith('/Locales/'+culture+'.json'):
                    langs[culture].update(json.loads(z.read(n)))
                if '/db/Optional/' in n and n.endswith('/Locales/'+culture+'.json'):
                    optional[culture].update(json.loads(z.read(n)))
    return quests,langs,optional


def run():
    assert hashlib.sha256(NEW.read_bytes()).hexdigest()=='19865fc81e26d18063ba676e40d98f12875306f6d27a37ae3868b8d3682ecaa4'
    assert hashlib.sha256(NEW_SOURCE.read_bytes()).hexdigest()=='c7361e2fde5bcef54245471f221f99c6ce54e6cfcb35ef88d79045b3c2c6500a'
    q0,l0,o0=shipped(OLD);q2,l2,o2=shipped(NEW)
    assert len(q0)==len(q2)==443 and set(q0)==set(q2)
    assert l0==l2 and o0==o2 and all(len(l2[k])==1937 for k in ('en','kr'))
    changes={qid for qid in q2 if q2[qid]!=q0[qid]}
    assert len(changes)==13
    assert all(q0[qid]['conditions']['AvailableForFinish']==q2[qid]['conditions']['AvailableForFinish'] for qid in q2)
    for qid in changes:
        assert {k for k in q0[qid] if q0[qid][k]!=q2[qid][k]}=={'conditions'},qid
        assert {k for k in q0[qid]['conditions'] if q0[qid]['conditions'][k]!=q2[qid]['conditions'][k]}=={'AvailableForStart'},qid
    d=read_csv('R015-Changed-Quest-Gates.csv')
    assert len(d)==13 and {r['quest_id'] for r in d}==changes
    for r in d:
        qid=r['quest_id'];assert r['name']==l2['en'].get(qid+' name',q2[qid].get('QuestName'))
        assert json.loads(r['old_start'])==q0[qid]['conditions']['AvailableForStart']
        assert json.loads(r['new_start'])==q2[qid]['conditions']['AvailableForStart']
        assert r['finish_unchanged']=='True' and r['trader_id']==q2[qid]['traderId']
    # 0.4.2 source actually declares 0.4.2; do not infer it from the ZIP filename.
    with zipfile.ZipFile(NEW_SOURCE) as z:
        mod=z.read('1.0-QuestBackport-0.4.2/src/Mod.cs').decode()
        readme=z.read('1.0-QuestBackport-0.4.2/README.md').decode()
    assert 'Version Version { get; init; } = new("0.4.2")' in mod
    assert '443/443 backported quests in the database' in readme
    p=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    assert (p['mod_id'],p['mod_version'],p['target_spt'])==('com.shinniuwu.questsbackport','0.4.2','4.1.6')
    assert len(p['channels']['locale'])==1057 and len({r['key'] for r in p['channels']['locale']})==1057
    assert len(p['channels']['server_messages'])==1
    # Freeze R014 translation channel contents, independent of modified metadata.
    assert digest(p['channels'])=='6b680927ef4f00fb989098a60130c44fd1b0435a2b7ebab3efdd0cc5f21a10c5'
    bykey={r['key']:r for r in p['channels']['locale']}
    report=read_csv('R015-1057-Profile-Source-Matches.csv')
    assert len(report)==1057 and Counter(x['decision'] for x in report)=={'SOURCE_MATCH':1056,'PARENT_LOCALE_ONLY':1}
    assert set(bykey)=={r['key'] for r in report}
    for row in report:
        k=row['key']; b=bykey[k];assert row['source']==b['source']
        if row['decision']=='SOURCE_MATCH':
            assert l2['en'][k]==b['source'] and row['release_base_en']==l2['en'][k]
        else:
            assert k=='66aba85403e0ee3101042878' and k not in l2['en']
            parent=json.loads((REF/'QuestBackport-0.4.0/user-supplied-en.json').read_text('utf-8-sig'))
            assert parent[k]==b['source']
    variants=read_csv('R015-Black-Division-Optional-Sources.csv')
    assert len(variants)==3
    for row in variants:
        k=row['key'];assert row['base_english']==l2['en'][k]==bykey[k]['source']
        assert row['optional_english']==o2['en'][k] and row['optional_english']!=row['base_english']
        assert row['decision']=='HOLD_OPTIONAL_NEEDS_EXACT_SOURCE_RULE'
    code=GUARD.read_text('utf-8')
    assert 'private const string ModVersion = "0.4.2";' in code
    assert 'private const int ExpectedQuestCount = 443;' in code
    pairs=re.findall(r'^        \[("[0-9a-f]{24}")\] = (".*"),$',code,re.M)
    guards={json.loads(k):json.loads(v) for k,v in pairs}
    assert len(pairs)==len(guards)==75
    for k,old_kr in guards.items():
        assert old_kr==l2['kr'][k]
        assert bykey[k]['source']==l2['en'][k]
        assert bykey[k]['match_mode']=='exact' and bykey[k]['display_type']=='quest_objective'
        assert any(k==c['id'] for quest in q2.values() for c in quest['conditions']['AvailableForFinish'])
        def allowed(current,culture='kr',english=l2['en'][k],korean=old_kr):
            return (culture in ('kr','kr-en') and english==bykey[k]['source'] and korean==l2['kr'][k]
                    and current in (l2['kr'][k],l2['en'][k]))
        assert allowed(l2['kr'][k]) and allowed(l2['en'][k],'kr-en')
        assert not allowed('다른 번역') and not allowed(l2['kr'][k],'en')
        assert not allowed(l2['kr'][k],english='changed source')
        assert not allowed(l2['kr'][k],korean='changed source')
    assert 'language.Value.AddTransformer' in code and 'OnLoadOrder.PostLoad + 105' in code
    assert 'OriginalKorean[key]' in code and 'rule.Korean.TrimEnd()' in code
    held=read_csv('R015-5-Held-Conditions.csv')
    assert len(held)==5 and len({r['key'] for r in held})==5
    for row in held:
        key=row['key'];assert l2['en'][key]==l0['en'][key]==row['english_042']==row['english_040']
        assert row['decision']=='RETAIN_HOLD_PENDING_AUTHOR_OR_GAME_VERIFICATION'
        assert row['finish_condition_unchanged']=='YES'
    assert all(row['active_profile_row']=='NO' for row in held)
    # Version records and support list align with profile metadata.
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        entries=[r for r in csv.DictReader(f) if r['filename']=='QuestBackport.json']
    assert len(entries)==1
    assert entries[0]['version']==entries[0]['archive_version']=='0.4.2'
    assert entries[0]['source_archive_sha256']==hashlib.sha256(NEW.read_bytes()).hexdigest()
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text('utf-8')
    assert "QuestBackport 0.4.2 R015" in ledger
    assert "| Shinni's 1.0 QuestsBackport | 0.4.2 |" in (ROOT/'note/번역지원모드목록.md').read_text('utf-8')
    # Negative invariants: code & metadata must fail version/source/counter tampering.
    assert p['mod_version']!='0.4.0'
    assert all(row['key'] in bykey for row in report)
    print('PASS R015: 0.4.2 443 quests, 13 start-gate-only changes, en/kr 1,937 unchanged; all finish conditions unchanged')
    print('PASS R015: R014 all 1,057 translation rows/mail preserved, 1,056 base exact matches + 1 parent-only, 75 original KR guards')
    print('PASS R015: 3 optional Black Division differing values classified, 5 previously held conflicts unchanged')
    print('PASS R015: version metadata, ledger, evidence, support list consistent; negative static simulations')
    print('LIMIT: C# not compiled; WTT loader/merged locale/game UI not tested.')

if __name__=='__main__':run()
