"""R006 QuestBackport dialogue mapping and cumulative locale regression.

Static source/evidence test only: not a C# build, game or WTT runtime test.
Run: python -B docs/tools/test_questbackport_r006.py
"""
from pathlib import Path
from zipfile import ZipFile
import csv, json, io, hashlib, copy
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
PROFILE=ROOT/'translations/QuestBackport.json'
RECORDS=ROOT/'docs/records/work-history/QuestBackport-0.4.0/R006/R006-Dialogue-Trader-Mapping.csv'
PROVENANCE=ROOT/'docs/records/work-history/QuestBackport-0.4.0/R006/R006-Confirmed-Trader-Quest-Index.csv'
PREFIX='1.0-QuestBackport-0.4.0/'
EXPECTED_TITLE_SHA='c37245dbcae067ea510dbce4e4e84b3c05a2bb3bf03ed0b7706c21c13b28bf48'


def check(prof, dialogues, original, wiki, index):
    titles=prof['channels']['locale'][:32]
    title_hash=hashlib.sha256(json.dumps(titles,sort_keys=True,ensure_ascii=False,separators=(',', ':')).encode()).hexdigest()
    assert title_hash==EXPECTED_TITLE_SHA, 'R003 title rows changed'
    assert len(prof['channels']['locale'])>=92
    active=prof['channels']['locale'][32:92]
    assert len(active)==60 and len({r['key'] for r in prof['channels']['locale']})==len(prof['channels']['locale'])
    assert len(dialogues)==64 and len(index)==32
    assert {row['quest_id'] for row in index}==set(wiki)
    held={row['quest_id'] for row in index if row['status'].startswith('held:')}
    assert held=={'6a7af2e48fddc3979d0510b8','6a7b0df31ea00c9a980e2742'}
    row_by_key={row['locale_key']:row for row in dialogues}
    assert len(row_by_key)==64
    assert Counter(row['status'] for row in dialogues)=={'ACTIVATED_STATIC_EXTERNAL_TRADER':60,'HELD_NO_EXACT_ID_TRADER':4}
    for row in dialogues:
        key=row['locale_key']; qid=row['quest_id']; src=original[key]
        assert row['upstream_original']=='wiki.json and translations/en.csv exact'
        assert wiki[qid][row['field']]==row['source']==src
        assert row['runtime_0_4_0_trader_verified']==row['runtime_0_4_0_kr_loaded']=='NO'
        if row['status'].startswith('ACTIVATED'):
            assert row['trader_id'] not in ('', '미확인') and row['trader_name'] not in ('','미확인')
            assert row['external_same_id_evidence'].startswith('https://github.com/')
        else:
            assert qid in held and row['trader_id']=='미확인'
            assert key not in {r['key'] for r in active}
    for row in active:
        key=row['key']; ev=row_by_key.get(key)
        assert ev is not None and ev['status']=='ACTIVATED_STATIC_EXTERNAL_TRADER'
        assert row['source']==ev['source'] and row['translation']==ev['translation']
        assert row['match_mode']=='exact' and 'trader_id' not in row
        assert row['source']!=row['translation'] and any('\uac00'<=c<='\ud7a3' for c in row['translation'])
        assert (row.get('display_type')=='quest_description')==key.endswith(' description')
        assert not row['translation'].endswith('\n('+prof['mod_name']+')')
        assert not row['translation'].endswith(' ('+row['source']+')')
    assert len(prof['channels']['server_messages'])==1
    return True


def main():
    assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e'
    with ZipFile(SRC) as z:
        assert z.testzip() is None
        wiki=json.loads(z.read(PREFIX+'data/wiki.json'))
        raw=list(csv.DictReader(io.StringIO(z.read(PREFIX+'translations/en.csv').decode('utf-8-sig'))))
        original={r['id']:r['english'] for r in raw}
    assert len(original)==1713 and len(wiki)==32
    prof=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    with RECORDS.open(encoding='utf-8-sig',newline='') as f: records=list(csv.DictReader(f))
    with PROVENANCE.open(encoding='utf-8-sig',newline='') as f: index=list(csv.DictReader(f))
    check(prof,records,original,wiki,index)
    all_other=set()
    for path in sorted((ROOT/'translations').glob('*.json')):
        if path==PROFILE:continue
        for row in json.loads(path.read_text(encoding='utf-8-sig')).get('channels',{}).get('locale',[]):
            if isinstance(row,dict):all_other.add(str(row.get('key','')).casefold())
    assert not {row['key'].casefold() for row in prof['channels']['locale'][:92]}.intersection(all_other), 'Cross-profile locale collision'
    # Negative controls; mutate active translation without mutating original fixture.
    for mutation in ('source','key','display_type','remove','duplicate','style'):
        bad=copy.deepcopy(prof); rows=bad['channels']['locale']; target=rows[32]
        if mutation=='source':target['source']='wrong upstream source'
        elif mutation=='key':target['key']='missing key'
        elif mutation=='display_type':target['display_type']='item_description'
        elif mutation=='remove':rows.pop(32)
        elif mutation=='duplicate':rows[33]['key']=target['key']
        elif mutation=='style':target['translation']=''
        try:check(bad,records,original,wiki,index)
        except AssertionError:pass
        else:raise AssertionError(f'Negative control not rejected: {mutation}')
    print('OK: R006 30 quest trader mappings via external same-ID sources; 60 dialogue rows active; 4 held')
    print('OK: 32 prior titles untouched, 1 server mail unchanged, 64 original drafts preserved, no cross-profile locale key collisions')
    print('OK: 6 negative controls; source/writer static validation only, NOT SPT 0.4.0 generated trader DB or in-game proof')

if __name__=='__main__':main()
