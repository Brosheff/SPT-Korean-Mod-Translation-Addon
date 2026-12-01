#!/usr/bin/env python3
"""Static contract and reference-model checks, not execution of C# or SPT."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile


def model_clone_field_updates(raw, merged, translated_parent):
    """Independent field-level preservation requirement for the clone path."""
    out = dict(merged)
    for field in ('Name', 'Description', 'ShortName'):
        key = 'child ' + field
        raw_value = raw.get(key)
        if raw_value is None:
            continue
        if key in out and out[key] != raw_value:
            continue
        if field == 'ShortName' and raw.get('child ShortName') != raw.get('parent ShortName'):
            continue
        out[key] = translated_parent[field]
    return out


def run(root, baseline_zip):
    code = (root/'src/ClientLocaleModOverlay.cs').read_text(encoding='utf-8-sig')
    with ZipFile(baseline_zip) as z:
        original = z.read('src/ClientLocaleModOverlay.cs').decode('utf-8-sig')
        # Only one source file may change; in particular all translated text is retained.
        baseline = {n for n in z.namelist() if not n.endswith('/')}
        missing = [n for n in baseline if not (root/n).is_file()]
        assert not missing, f'deleted files: {missing[:5]}'
        changed = [n for n in baseline if (root/n).read_bytes() != z.read(n)]
        assert changed == ['src/ClientLocaleModOverlay.cs'], f'unexpected changes: {changed}'
        json_profiles = [n for n in baseline if n.startswith('translations/') and n.endswith('.json')]
        assert len(json_profiles) == 121, len(json_profiles)
        assert all((root/n).read_bytes() == z.read(n) for n in json_profiles)
    start = code.index('var expectedChildName = rawParentName + " " + sourceSuffix;')
    stop = code.index('#if LOCALE_DIAGNOSTICS\n                if (appliedChildField) cloneApplied++;', start)
    section = code[start:stop]
    original_section = original[original.index('var expectedChildName = rawParentName + " " + sourceSuffix;'):]
    assert 'childNamePreserved' not in original_section
    assert 'childDescriptionPreserved' not in original_section
    assert 'var childNamePreserved = result.TryGetValue(childNameKey, out var currentChildName)' in section
    assert 'var childDescriptionPreserved = result.TryGetValue(childDescriptionKey, out var currentChildDescription)' in section
    assert 'if (!childNamePreserved)\n                {' in section
    assert 'if (!childDescriptionPreserved)\n                {' in section
    assert re.search(r'if \(!childNamePreserved\).*?result\[childNameKey\] =', section, re.S)
    assert re.search(r'if \(!childDescriptionPreserved\).*?result\[childDescriptionKey\] =', section, re.S)
    assert '(!result.TryGetValue(childShortNameKey, out var currentChildShortName) ||' in section
    assert 'string.Equals(currentChildShortName, rawChildShortName, StringComparison.Ordinal)' in section
    assert 'string.Equals(rawChildName, expectedChildName, StringComparison.Ordinal)' in section
    assert 'string.Equals(rawChildDescription, expectedChildDescription, StringComparison.Ordinal)' in section
    # Regular locale branch protection must still be retained; no relaxations to source guard.
    assert 'existing_merged_translation_preserved' in code
    assert 'Translate(key, candidateIncoming, sourceCandidate, translation, allowDecorations)' in code
    clone_profiles = []
    for n in json_profiles:
        profile = json.loads((root/n).read_text(encoding='utf-8-sig'))
        rows = profile.get('channels', {}).get('locale_clone_suffix', [])
        if rows:
            clone_profiles.append((n, len(rows)))
    assert clone_profiles == [("translations/SamSWAT's Anime Rear Sights - 4.0 Port.json", 21)], clone_profiles

    raw = {'child Name':'parent [Anti]', 'child Description':'parent description\nextra',
           'child ShortName':'P', 'parent ShortName':'P'}
    target = {'Name':'부모 [안티]', 'Description':'부모 설명\n추가', 'ShortName':'부모'}
    cases = [
        ('untranslated', {}, target),
        ('already translated name', {'child Name':'사용자 번역'},
         {'Name':'사용자 번역', 'Description':target['Description'], 'ShortName':target['ShortName']}),
        ('already translated description', {'child Description':'다른 번역 설명'},
         {'Name':target['Name'], 'Description':'다른 번역 설명', 'ShortName':target['ShortName']}),
        ('already translated short name', {'child ShortName':'기존 약칭'},
         {'Name':target['Name'], 'Description':target['Description'], 'ShortName':'기존 약칭'}),
        ('all fields already translated', {'child Name':'A', 'child Description':'B', 'child ShortName':'C'},
         {'Name':'A', 'Description':'B', 'ShortName':'C'}),
    ]
    for label, merged, expected in cases:
        got = model_clone_field_updates(raw, merged, target)
        got = {key[len('child '):]: value for key, value in got.items()}
        assert got == expected, (label, got, expected)
    print('PASS: clone source relation and field-level existing-translation guards (static C# inspection)')
    print('PASS: 5 reference-model cases: untranslated / protected name / description / short name / all')
    print('PASS: 21 clone rows in one profile; 121 translation JSON files byte-for-byte preserved')
    print('PASS: previous generic locale guard and source matching unchanged')
    print('NOT RUN: C# compilation, actual MergeGlobal, WTT runtime, game display')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--project', type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument('--baseline', type=Path, required=True)
    args = p.parse_args()
    run(args.project, args.baseline)
