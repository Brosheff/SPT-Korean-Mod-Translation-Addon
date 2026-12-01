"""R001 source/candidate integrity check (not a gameplay translation test).
Run from project root: python -B docs/tools/test_questbackport_r001.py
"""
import csv
import io
import json
import hashlib
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parents[2]
record = root / 'docs/records/work-history/QuestBackport-0.4.0/R001'
source = root / 'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
assert source.is_file(), 'Preserved original source missing'
metrics = json.loads((record / 'R001-Source-Metrics.json').read_text(encoding='utf-8'))
assert hashlib.sha256(source.read_bytes()).hexdigest() == metrics['source_sha256']
with ZipFile(source) as z:
    assert z.testzip() is None
    prefix = '1.0-QuestBackport-0.4.0/'
    def read(rel):
        return z.read(prefix + rel).decode('utf-8-sig')
    original = list(csv.DictReader(io.StringIO(read('translations/en.csv'))))
    wiki = json.loads(read('data/wiki.json'))
    overrides = json.loads(read('tools/overrides.json'))
    cs = read('src/Mod.cs')
    names = [x for x in original if x['id'].endswith(' name')]
    descriptions = [x for x in original if x['id'].endswith(' description')]
    success = [x for x in original if x['id'].endswith(' successMessageText')]
    objectives = [x for x in original if x not in names and x not in descriptions and x not in success]
    assert list(Counter(x['id'] for x in original).values()).count(1) == len(original)
    assert (len(original),len(names),len(objectives),len(descriptions),len(success)) == (1713,443,1206,32,32)
    table = {x['id']:x['english'] for x in original}
    assert len(wiki) == 32
    for qid, item in wiki.items():
        assert table.get(qid+' description') == item['description']
        assert table.get(qid+' successMessageText') == item['success']
    assert all(table.get(k) == v for k,v in overrides['text'].items())
    assert len(overrides['text']) == 8
    assert 'com.shinniuwu.questsbackport' in cs and 'new("0.4.0")' in cs
    assert prefix+'translations/kr.csv' not in z.namelist()
    assert not any(x.startswith(prefix+'db/CustomQuests/') for x in z.namelist())
with (record/'R001-Locale-Candidates.csv').open(encoding='utf-8-sig',newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows)==len(original)
assert {(x['id'],x['english']) for x in rows} == {(x['id'],x['english']) for x in original}
assert Counter(x['field_class'] for x in rows) == {
    'quest_title':443,'objective_candidate':1206,'new_quest_description':32,'new_quest_success':32}
for path, saved in json.loads((record/'baseline.json').read_text()).items():
    current=root/path
    assert current.exists(), f'Previously protected source absent: {path}'
    assert hashlib.sha256(current.read_bytes()).hexdigest() == saved, f'Previously protected source changed: {path}'
print('PASS: R001 preserved source, 1713 candidates, 32 wiki entries, 8 overrides, protected code baseline')
print('NOTE: Does not validate generated quest DB, runtime locale, WTT registration or gameplay.')
