"""QuestBackport R004 dialogue source/draft audit (not in-game implementation).

Run from project root: python -B docs/tools/test_questbackport_r004.py.
R004 historical draft rows remain unchanged as R004 evidence.
Later rounds may activate a subset with distinct evidence; this test only
protects original 64 drafts and the initial 32 title rows.
"""
import csv
import hashlib
import io
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
PREFIX = '1.0-QuestBackport-0.4.0/'
RECORDS = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R004'
PROFILE = ROOT / 'translations/QuestBackport.json'
EXPECTED_ORIGINAL_SHA = '86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e'
EXPECTED_TITLE_ROWS_SHA = 'c37245dbcae067ea510dbce4e4e84b3c05a2bb3bf03ed0b7706c21c13b28bf48'  # R003 locale rows only


def check(rows, wiki, en):
    expected = {(qid, field) for qid in wiki for field in ('description', 'success')}
    if len(rows) != 64 or {(r['quest_id'], r['field']) for r in rows} != expected:
        raise AssertionError('Expected exactly 32 descriptions + 32 success messages')
    if len({r['locale_key'] for r in rows}) != 64:
        raise AssertionError('Duplicate dialogue locale key')
    for row in rows:
        qid = row['quest_id']
        suffix = {'description':'description', 'success':'successMessageText'}[row['field']]
        key = qid + ' ' + suffix
        if row['locale_key'] != key or row['source'] != wiki[qid][row['field']] or en.get(key) != row['source']:
            raise AssertionError('Draft source/key differs from upstream wiki.json/en.csv')
        if row['source_sha256'] != hashlib.sha256(row['source'].encode('utf-8')).hexdigest():
            raise AssertionError('Stale source digest')
        if row['draft_sha256'] != hashlib.sha256(row['translation_draft'].encode('utf-8')).hexdigest():
            raise AssertionError('Stale translation draft digest')
        if not row['translation_draft'].strip() or not any('\uac00' <= ch <= '\ud7a3' for ch in row['translation_draft']):
            raise AssertionError('Missing Korean draft')
        if (row['activation'], row['trader_id']) != ('NOT_APPLIED', '미확인'):
            raise AssertionError('Unknown trader dialogue must not be activated')
        if row['speaker'] != '미확인 (추정으로 확정 금지)':
            raise AssertionError('Unverified speaker stated as established')
        if row['source_verified'] != 'wiki.json/en.csv exact':
            raise AssertionError('Unsupported source provenance')
    return True


def rejects(rows, wiki, en):
    try:
        check(rows, wiki, en)
        return False
    except (AssertionError, KeyError, ValueError):
        return True


def main():
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == EXPECTED_ORIGINAL_SHA
    with ZipFile(ORIGINAL) as z:
        assert z.testzip() is None
        wiki = json.loads(z.read(PREFIX + 'data/wiki.json').decode('utf-8-sig'))
        data = list(csv.DictReader(io.StringIO(z.read(PREFIX + 'translations/en.csv').decode('utf-8-sig'))))
        en = {r['id']:r['english'] for r in data}
        names = z.namelist()
        code = z.read(PREFIX + 'tools/build.py').decode('utf-8-sig')
    assert len(wiki) == 32 and len(data) == len(en) == 1713
    assert 'traderId' in code and 't["trader"]' in code
    assert not any('/db/CustomQuests/' in name for name in names)
    assert not any(name.endswith('/data/tasks_pve.json') for name in names)
    with (RECORDS / 'R004-Dialogue-Drafts.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert check(rows, wiki, en)
    assert Counter(r['field'] for r in rows) == {'description':32,'success':32}
    profile = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    assert len(profile['channels']['locale']) >= 32
    titles = profile['channels']['locale'][:32]
    current_title_hash = hashlib.sha256(json.dumps(titles, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()
    assert current_title_hash == EXPECTED_TITLE_ROWS_SHA, 'R003 active title rows were altered'
    assert {r['key'] for r in titles} == {qid + ' name' for qid in wiki}
    assert not {r['locale_key'] for r in rows}.intersection({r['key'] for r in titles})
    summaries = json.loads((RECORDS/'R004-Source-and-Draft-Metrics.json').read_text(encoding='utf-8'))
    assert summaries['draft_rows'] == 64 and summaries['trader_ids_confirmed'] == 0
    assert summaries['activated_locale_rows_this_round'] == 0
    bad = deepcopy(rows);bad[0]['source'] = 'incorrect';assert rejects(bad,wiki,en)
    bad = deepcopy(rows);bad[1]['locale_key'] = bad[0]['locale_key'];assert rejects(bad,wiki,en)
    bad = deepcopy(rows);bad[0]['activation'] = 'APPLIED';assert rejects(bad,wiki,en)
    bad = deepcopy(rows);bad[0]['trader_id'] = 'assumed trader';assert rejects(bad,wiki,en)
    bad = deepcopy(rows);bad[0]['translation_draft'] = '';assert rejects(bad,wiki,en)
    bad = deepcopy(rows);bad.pop();assert rejects(bad,wiki,en)
    print('OK: 64 dialogue drafts / 32 quests / 1713-source reconciliation; R003 title profile unchanged; 6 negative controls')
    print('LIMIT: R004 drafts are historical; later R006 active dialogue rows are checked separately')


if __name__ == '__main__':
    main()
