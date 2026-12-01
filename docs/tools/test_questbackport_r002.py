"""Source-only R002 audit invariants, independent negative/positive branch fixtures."""
import csv
import hashlib
import importlib.util
import io
import json
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
RECORD=ROOT/'docs/records/work-history/QuestBackport-0.4.0/R002'
ORIGINAL=ROOT/'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
with ZipFile(ORIGINAL) as z:
    prefix='1.0-QuestBackport-0.4.0/'
    csv_rows=list(csv.DictReader(io.StringIO(z.read(prefix+'translations/en.csv').decode('utf-8-sig'))))
    # Load only the original mod's pure-python translation selector; no external inputs.
    src=z.read(prefix+'tools/translations.py').decode('utf-8-sig')
ns={'__file__':str(ROOT/'docs/tools/_in_memory_questbackport_translations.py'),'__name__':'questbackport_translations_test'}
exec(compile(src,'QuestBackport-0.4.0/tools/translations.py','exec'), ns)
selector=ns['localize']
en={'k':'1.0 text','same':'Unchanged old text','rewrite':'Changed 1.0 text'}
live={'k':'1.0 한국어','same':'새 한국어','rewrite':'기존 1.0 한국어'}
live_en={'k':'1.0 text','same':'Unchanged old text','rewrite':'Previous 1.0 English'}
native={'k':'구 SPT 한국어','same':'SPT 한국어','rewrite':'옛 SPT 한국어'}
native_en={'k':'Other old text','same':'Unchanged old text','rewrite':'Previous SPT English'}
out=selector(en, {}, native, native_en, live, live_en)
assert out=={'k':'1.0 한국어','same':'새 한국어','rewrite':'Changed 1.0 text'},out
out2=selector(en, {'rewrite':'새 수동 번역','k':'새 수동 번역'},native,native_en,live,live_en)
assert out2['rewrite']=='새 수동 번역' and out2['k']=='새 수동 번역'
# Native fallback when no live target translation exists and English is equal.
out3=selector({'one':'Exact English'}, {}, {'one':'SPT 기존 한국어'}, {'one':'Exact English'}, {}, {})
assert out3['one']=='SPT 기존 한국어'
# No raw-key or locale existence may be inferred when underlying sources are absent.
out4=selector({'one':'New English'}, {}, {'one':'SPT 기존 한국어'}, {'one':'Old English'}, {}, {})
assert out4['one']=='New English'
with (RECORD/'R002-Candidate-Decision-Matrix.csv').open(encoding='utf-8-sig',newline='') as f:
    matrix=list(csv.DictReader(f))
with (RECORD/'R002-Cross-Mod-Locale-Collisions.csv').open(encoding='utf-8-sig',newline='') as f:
    collisions=list(csv.DictReader(f))
assert {(r['id'],r['english']) for r in matrix}=={(r['id'],r['english']) for r in csv_rows}
assert len(matrix)==1713 and len(collisions)==8
assert Counter(r['same_exact_source'] for r in collisions)=={'true':4,'false':4}
assert Counter(x['existing_profile'] for x in collisions)=={'Black and Blue.json':4,'Content Backport - Prestiges.json':4}
assert all(x['english']==next(v['english'] for v in csv_rows if v['id']==x['id']) for x in matrix)
assert all(x['in_game_match']=='not_tested' for x in matrix)
assert Counter(x['decision'] for x in matrix)=={
    'generated_quest_and_runtime_source_required':443,
    'generated_condition_id_required':1198,
    'existing_addon_different_source_manual_resolution':4,
    'speaker_trader_id_required_before_dialogue_translation':64,
    'existing_addon_same_source_verify_provider_and_display':4,
}
# Guard against changes to any program/translation files protected in previous round.
for name, oldhash in json.loads((ROOT/'docs/records/work-history/QuestBackport-0.4.0/R001/baseline.json').read_text()).items():
    assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==oldhash, f'Unexpected protected change: {name}'
print('PASS: R002 all source keys retained, 8/8 addon overlaps classified (4 exact, 4 different).')
print('PASS: original fallback selector exercised for manual/live/native/English and negative mismatches.')
print('PASS: R001 protected code and translation files unchanged; no live Korean locale inferred.')
