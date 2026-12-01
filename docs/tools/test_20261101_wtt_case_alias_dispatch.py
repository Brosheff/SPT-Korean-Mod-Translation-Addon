#!/usr/bin/env python3
"""Regression of locale key alias dispatch using real profile candidates.

Independent Python reference model + C# control-flow inspection only: C# compilation
and execution on SPT are deliberately NOT claimed.
"""
from __future__ import annotations
from collections import defaultdict, Counter
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / 'src/ClientLocaleModOverlay.cs'
RULES = ROOT / 'src/LocaleDisplayRules.cs'


def group_rows():
    groups = defaultdict(list)
    for p in sorted((ROOT/'translations').glob('*.json')):
        profile = json.loads(p.read_text(encoding='utf-8-sig'))
        for row in profile.get('channels', {}).get('locale', []):
            groups[row['key'].lower()].append((p.name, row))
    return groups


def dispatch(group, raw, result):
    """Reference counterpart of ExpandLocaleTargets + source-guard + protection."""
    assert len({key.lower() for key in raw}) <= 1
    assert len({key.lower() for key in result}) <= 1
    raw_keys, result_keys = list(raw), list(result)
    if len(raw_keys) <= 1 and len(result_keys) <= 1:
        raw_key = raw_keys[0] if raw_keys else None
        result_key = result_keys[0] if result_keys else None
        preferred = raw_key or result_key or group[0][1]['key']
        ordered = sorted(group, key=lambda item: (item[1]['key'] != preferred))
        targets = [(result_key or raw_key or preferred, raw_key, ordered)]
    else:
        targets = []
        for key in dict.fromkeys([*raw_keys, *result_keys]):
            exact = [item for item in group if item[1]['key'] == key]
            if exact:
                targets.append((key, key if key in raw else None, exact))
    results = result.copy()
    for key, rawkey, candidates in targets:
        present = rawkey is not None
        incoming = raw[rawkey] if present else result.get(key)
        if not present and not any(row.get('seed_missing') for _,row in candidates):
            continue
        if present and key in results and results[key] != incoming:
            continue
        for _,row in candidates:
            if not present and not row.get('seed_missing'): continue
            candidate_incoming = incoming if present else row['source'] if incoming is None or incoming==key else incoming
            if candidate_incoming != row['source']:
                continue
            results[key] = row['translation']
            break
    return results


def main():
    source = CODE.read_text(encoding='utf-8-sig')
    requirements = [
        'private static Dictionary<string, List<string>> IndexLocaleKeys(',
        'new Dictionary<string, List<string>>(StringComparer.OrdinalIgnoreCase)',
        'private static IEnumerable<LocaleTarget> ExpandLocaleTargets(',
        'var rawIndex = IndexLocaleKeys(raw.Keys);',
        'var resultIndex = IndexLocaleKeys(result.Keys);',
        'if (rawKeys.Count <= 1 && resultKeys.Count <= 1)',
        'var preferredKey = rawKey ?? resultKey ?? group.Key;',
        'rawKeys.Concat(resultKeys).Distinct(StringComparer.Ordinal)',
        'string.Equals((string)e["key"], key, StringComparison.Ordinal)',
        'foreach (var target in ExpandLocaleTargets(entries, raw, result))',
        'var candidates = target.Candidates;',
        'var presentInRaw = target.RawKey != null && raw.TryGetValue(target.RawKey, out incoming);',
        'if (presentInRaw && result.TryGetValue(key, out var mergedValue)',
        'foreach (var e in candidates)',
        'result[key] = selected;',
        'var rawNameKeyIndex = IndexLocaleKeys(raw.Keys);',
        'rawNameKeyIndex.TryGetValue(nameKey, out var availableNames)',
        'string.Equals((string)n["key"], nameKey, StringComparison.Ordinal)',
    ]
    for r in requirements: assert r in source, f'C# implementation contract absent: {r}'
    assert 'foreach (var pair in entries)' not in source
    assert source.index('IndexLocaleKeys(raw.Keys)') < source.index('foreach (var target in ExpandLocaleTargets')

    allgroups = group_rows()
    profile_count = 0
    differing = []
    for k, items in allgroups.items():
        # Limit paired alias test to entries from the same profile to avoid mixing mod ownership.
        byfile = defaultdict(list)
        for filename, row in items: byfile[filename].append(row)
        for filename, rows in byfile.items():
            unique_keys = {row['key'] for row in rows}
            if len(unique_keys) <= 1: continue
            if filename not in ('Black and Blue.json', 'Tactical Gear Component.json', 'WTT- Armory.json'): continue
            profile_count += 1
            source_pairs = {row['key']: row['source'] for row in rows}
            actual = dispatch([(filename,row) for row in rows],source_pairs,source_pairs)
            assert set(actual) == set(source_pairs)
            for row in rows:
                assert actual[row['key']] == row['translation'], f'alias lost: {filename} / {row["key"]}'
            if len(set(row['translation'] for row in rows))>1: differing.append((filename,k))
            # A lone entry must still work, even if its key is lower-case or upper-case.
            for row in rows:
                raw = {row['key']:row['source']}
                selected = dispatch([(filename,r) for r in rows],raw,raw)
                assert selected[row['key']] == row['translation']
            # An earlier Korean translation on one branch must be left untouched.
            a,b=rows[:2]
            protected={a['key']:'기존 한국어',b['key']:b['source']}
            got=dispatch([(filename,r) for r in rows],source_pairs,protected)
            assert got[a['key']]=='기존 한국어'
            assert got[b['key']]==b['translation']
            # Changing one raw source invalidates only that candidate, not its sibling.
            bad=dict(source_pairs);bad[a['key']]='different source'
            got=dispatch([(filename,r) for r in rows],bad,bad)
            assert got[a['key']]=='different source'
            assert got[b['key']]==b['translation']
    assert profile_count==121, profile_count
    assert len(differing)==3,differing

    # Case-only mismatch across input/merged dictionaries (without two aliases in either)
    row={'key':'id Name','source':'An item','translation':'물품'}
    assert dispatch([('test',row)],{'id Name':'An item'},{'id name':'An item'}) == {'id name':'물품'}
    assert dispatch([('test',row)],{'id Name':'An item'},{'id name':'기존 번역'}) == {'id name':'기존 번역'}
    # Absence is not permission to seed unless the row explicitly opts in.
    assert dispatch([('test',row)],{},{})=={}
    assert dispatch([('test',dict(row,seed_missing=True))],{},{})=={'id Name':'물품'}

    # Description header lookup also needs exact-case ownership: an original
    # Black and Blue item uses AVS in `Name` but JPC in `name` for the same ID.
    rules = RULES.read_text(encoding='utf-8-sig')
    for needle in (
        'private readonly HashSet<string> exactKeys = new HashSet<string>(StringComparer.Ordinal)',
        'private readonly Dictionary<string, string> exactNameSources = new Dictionary<string, string>(StringComparer.Ordinal)',
        'exactKeys.Add(row.key);',
        'exactNameSources.Add(row.key, row.source);',
        'row.key.Substring(split + 1) == "description" && exactKeys.Contains(id + " name")',
        'exactNameSources.TryGetValue(key, out var exactSource)',
    ):
        assert needle in rules, 'Missing C# case-specific name source selection: ' + needle
    changed = []
    for profile in sorted((ROOT/'translations').glob('*.json')):
        rows = json.loads(profile.read_text(encoding='utf-8-sig')).get('channels',{}).get('locale',[])
        exact_source = {r['key']:r['source'] for r in rows}
        folded_source = {}
        for r in rows: folded_source.setdefault(r['key'].lower(),r['source'])
        for r in rows:
            key = r['key']
            if not key.endswith((' Description', ' description')):continue
            prefix, field = key.rsplit(' ',1)
            name_key = r.get('name_key')
            if not name_key:
                if prefix.lower() in folded_source and (prefix+' Name').lower() not in folded_source:
                    name_key = prefix
                elif field=='description' and prefix+' name' in exact_source:
                    name_key=prefix+' name'
                else: name_key=prefix+' Name'
            old = folded_source.get(name_key.lower())
            new = exact_source.get(name_key, old)
            if old != new: changed.append((profile.name,key,old,new))
    assert len(changed)==1, changed
    assert changed[0] == ('Black and Blue.json', '69115d79ee9f1b63fd3afe4e description',
                           'Crye Precision AVS plate carrier (UN)',
                           'Crye Precision JPC Plate Carrier (UN-Blue)'), changed

    print('PASS: 121 real profile alias pairs (242 field representations) independently addressed in reference model')
    print('PASS: 3 Black and Blue source/translation conflicts retain exact-case ownership')
    print('PASS: lone-key casing, earlier translation protection, changed source rejection, explicit seeding')
    print('PASS: indexed C# dispatch and source-guard wiring inspected (no quadratic key rescans)')
    print('PASS: exact-case description header source corrected for 1 AVS/JPC case; other existing rows unchanged (model)')
    print('PASS: runtime name-source variants cannot cross between two observed name spellings (static guard)')
    print('NOT RUN: real C# invocation, .NET compilation, SPT runtime or in-game display')

if __name__ == '__main__': main()
