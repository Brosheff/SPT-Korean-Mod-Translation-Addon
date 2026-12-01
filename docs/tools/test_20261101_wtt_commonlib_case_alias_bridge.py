#!/usr/bin/env python3
"""Case-alias bridge regression: static C# wiring plus independent key-set model.

This test does NOT execute AddonBridge.cs and is NOT a substitute for dotnet build
or in-game locale snapshots.
"""
from __future__ import annotations

import collections
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def collision_keys(keys):
    seen = set()
    for key in keys:
        folded = key.casefold()
        if folded in seen:
            return True
        seen.add(folded)
    return False


def simulated_copy(original, has_aliases):
    # A stand-in for the intended comparer choice, not the runtime C# method.
    if has_aliases:
        return dict(original)
    result = {}
    for k, v in original.items():
        folded = k.casefold()
        if folded in result:
            raise ValueError('case-insensitive key collision')
        result[folded] = v
    return result


def main():
    code = (ROOT / 'src/AddonBridge.cs').read_text(encoding='utf-8-sig')
    marker = code.index('private static bool HasCaseAliases(')
    merge = code.index('private static void AfterMerge(', marker)
    assert marker < merge
    # Ensure real C# code, not a source comment, selects the comparer *before* either copy.
    body = code[merge:]
    for required in (
        'var comparer = HasCaseAliases(__result.Keys) || HasCaseAliases(__1.Keys)',
        '? StringComparer.Ordinal : StringComparer.OrdinalIgnoreCase;',
        'new Dictionary<string,string>(__result, comparer)',
        'new Dictionary<string,string>(comparer)',
        'foreach (var e in __1) raw[e.Key] = e.Value;',
        'overlay.Apply(__0, raw, result, count, english);',
        '__result = result;',
    ):
        assert required in body, f'missing C# contract: {required}'
    assert 'new HashSet<string>(StringComparer.OrdinalIgnoreCase)' in code[marker:merge]
    assert body.index('var comparer = ') < body.index('new Dictionary<string,string>(__result, comparer)')
    # Ordinary inputs must stay on the original case-insensitive branch.
    simple = {'X Name': 'raw', 'Y Description': 'raw2'}
    assert not collision_keys(simple)
    assert simulated_copy(simple, False) == {'x name': 'raw', 'y description': 'raw2'}
    # Two distinct entries can appear in raw, merged output, or both.
    aliased = {'some-id Name': 'English item name', 'some-id name': 'English clothing name'}
    assert collision_keys(aliased)
    assert simulated_copy(aliased, True) == aliased
    assert len(simulated_copy(aliased, True)) == 2
    assert collision_keys([*simple, 'x name'])
    # Demonstrate source-backed candidates: profile alone cannot prove runtime registration.
    actual = collections.defaultdict(list)
    profiles = sorted((ROOT / 'translations').glob('*.json'))
    assert len(profiles) == 121, len(profiles)
    for path in profiles:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        for row in data.get('channels', {}).get('locale', []):
            actual[(path.name, row['key'].casefold())].append(row['key'])
    aliases = [(file, keys) for (file, _), keys in actual.items()
               if len(keys) > 1 and len(set(keys)) > 1]
    by_profile = collections.Counter(file for file, _ in aliases)
    assert by_profile == {'Black and Blue.json': 27, 'Tactical Gear Component.json': 12,
                          'WTT- Armory.json': 82}, by_profile
    print('PASS: original non-aliased dictionary copy behavior retained (model)')
    print('PASS: separate case aliases preserved when seen in merged/raw input (model)')
    print('PASS: guarded comparer selection occurs before C# result/raw copies (static)')
    print(f'PASS: source-backed case-only alias candidates: {sum(by_profile.values())} groups across {len(by_profile)} profiles')
    print('NOT RUN: actual C# invocation, SPT MergeGlobal input aliases, dotnet build or game display')


if __name__ == '__main__':
    main()
