"""Scope Handjob 1.0.3 R002: independent static candidate/file and F12 regressions.

This audit does NOT compile C# or execute SPT/ConfigurationManager and does not
prove human translation quality or in-game rendering.
"""
from __future__ import annotations
import argparse
import collections
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT/'docs/records/work-history/Scope-Handjob-1.0.3/R002'
sys.path.insert(0,str(ROOT/'docs/tools'))
sys.path.insert(0,str(ROOT/'build'))
import workflow_evidence as we
from test_scope_handjob_103_r001 import run as check_r001


def run(original: Path) -> None:
    original = original.resolve()
    assert original.is_file(), original
    fresh = we.inventory(original)
    inventory = json.loads((RECORD/'inventory.json').read_text(encoding='utf-8'))
    assert fresh == inventory, 'candidate inventory not an independent original extraction'
    assert len(inventory['files']) == 23
    assert len(inventory['candidates']) == 1103
    with (RECORD/'R002-candidate-audit.csv').open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1103
    assert [x['id'] for x in rows] == [x['id'] for x in inventory['candidates']]
    assert all(x['file'] == cand['file'] and x['source'] == cand['source'] and
               x['locator'] == cand['locator'] and x['reason']
               for x,cand in zip(rows,inventory['candidates']))
    counts = collections.Counter(x['status'] for x in rows)
    assert counts == {'translated': 28, 'non_target': 1075}, counts
    classes = collections.Counter(x['category'] for x in rows)
    assert classes['pose_data'] == 874 and classes['f12_name'] == 16 and classes['f12_category'] == 4
    assert classes['f12_description'] == 8 and classes['f12_fragment'] == 21
    assert sum(classes.values()) == 1103
    with (RECORD/'R002-file-audit.csv').open(encoding='utf-8-sig',newline='') as f:
        files = list(csv.DictReader(f))
    assert len(files) == 23
    indexed = {x['source_file']:x for x in files}
    assert set(indexed) == set(inventory['files'])
    for name,info in inventory['files'].items():
        f = indexed[name]
        assert f['sha256'] == info['sha256'] and f['reviewed_component'] and f['file_usage_and_display_reason']
        assert int(f['extracted_strings']) == sum(x['file'] == name for x in rows), name
    data = json.loads((ROOT/'config-ui/scopehandjob.spt416.json').read_text(encoding='utf-8'))
    entries = data['entries']; categories = data['categories']
    assert len(entries) == 16 and len(categories) == 4
    for row in rows:
        if row['status'] == 'translated':
            bits = row['pointer'].split('/')
            assert len(bits) == 3
            obj = entries[int(bits[2])] if bits[1]=='entries' else categories[int(bits[2])]
            source_field = {'translation_display_name':'source_display_name',
                            'translation_description':'source_description', 'translation':'source'}[row['field']]
            assert obj[source_field] == row['source'] and obj[row['field']] != row['source'], row['id']
        else:
            assert not row['pointer'] and not row['field']
    assert sum(x['file'].endswith('/poses.json') for x in inventory['candidates']) == 874
    manifest = json.loads((RECORD/'handoff.json').read_text(encoding='utf-8'))
    assert len(manifest['targets']) == 1103 and manifest['round'] == 2
    assert not we.strict_handoff(ROOT,manifest,inventory,original,complete=True), 'strict R002 static handoff evidence invalid'
    protected = json.loads((RECORD/'baseline.json').read_text(encoding='utf-8'))
    assert protected == we.protected_files(ROOT), 'build, active translation or addon code was modified in R002'
    check_r001(original)
    source = (ROOT/'docs/reference-data/Scope-Handjob-1.0.3/Settings.cs').read_text(encoding='utf-8-sig')
    plugin = (ROOT/'docs/reference-data/Scope-Handjob-1.0.3/Plugin.cs').read_text(encoding='utf-8-sig')
    assert 'Settings.Bind(Config)' in plugin and 'config.Bind(' in source
    assert all(x['status']=='not_run' for x in manifest['outcomes'].values())
    print('PASS: R002 23 original files and 1103 candidate records correspond to original ZIP')
    print('PASS: 28 translated literal occurrences, 1075 non-target occurrences; 874 original pose values unchanged')
    print('PASS: 16 F12 complete descriptions, 4 categories, R001 regression, strict schema-2 handoff')
    print('PASS: protected source/translation/build data unchanged from R002 baseline')
    print('LIMIT: no C# compilation, BepInEx/F12 runtime execution or SPT in-game verification')


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,required=True)
    run(p.parse_args().original)
