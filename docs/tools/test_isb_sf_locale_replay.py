#!/usr/bin/env python3
"""ISB Special Forces/WTT *Python execution replay*, NOT a C# build or game run.

Uses the original 2.0.2 and WTT 3.0.6 English locale dictionaries and the
same decisions as IsbSpecialForcesLocales.cs. Ensures all profile rules are
reachable after WTT's documented English fallback, with no blanket overwrite.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path


def load_original(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for file in sorted(root.glob('**/Locales/en.json')):
        payload = json.loads(file.read_text(encoding='utf-8'))
        for key, value in payload.items():
            if key in result and result[key] != value:
                raise AssertionError(f'Conflicting original source for {key}: {file}')
            result[key] = value
    payload = json.loads((root / 'CustomLocales/en.json').read_text(encoding='utf-8'))
    for key, value in payload.items():
        if key in result and result[key] != value:
            raise AssertionError(f'Conflicting custom locale source for {key}')
        result[key] = value
    return result


def rules_for(profile: Path) -> dict[str, dict]:
    data = json.loads(profile.read_text(encoding='utf-8'))
    assert data['target_spt'] == '4.1.6'
    assert data['mod_id'] == 'com.samc137.isbspecialforces'
    assert data['mod_version'] == '2.0.2'
    result: dict[str, dict] = {}
    last_mode = 'exact'
    for row in data['channels']['locale']:
        last_mode = row.get('match_mode', last_mode)
        if not row.get('seed_missing') or row.get('enabled', True) is False:
            continue
        assert last_mode == 'exact', row
        assert row['key'] not in result, row['key']
        result[row['key']] = row
    return result


def format_rule(rule: dict, culture: str) -> str:
    source, korean = rule['source'], rule['translation']
    kind = rule.get('display_type', 'default')
    if kind in ('quest_description', 'achievement_description'):
        return korean.rstrip() + ('\n(ISB Special Forces)' if not korean.rstrip().endswith('\n(ISB Special Forces)') else '')
    if kind in ('quest_title', 'quest_objective') and korean.strip() != source.strip():
        ending = (' ' if kind == 'quest_title' else '\n') + '(' + source.strip() + ')'
        return korean.rstrip() if korean.rstrip().endswith(ending) else korean.rstrip() + ending
    if culture == 'kr-en' and kind in ('achievement_title', 'achievement_condition') and korean.strip() != source.strip():
        ending = (' ' if kind == 'achievement_title' else '\n') + '(' + source.strip() + ')'
        return korean.rstrip() if korean.rstrip().endswith(ending) else korean.rstrip() + ending
    return korean


def transform(locale: dict[str, str], rules: dict[str, dict], culture: str, installed: bool = True) -> dict[str, str]:
    if not installed or culture not in ('kr', 'kr-en'):
        return locale
    for key, row in rules.items():
        value = locale.get(key)
        if value is not None and value not in (row['source'], key):
            continue
        new = format_rule(row, culture)
        if value != new:
            locale[key] = new
    return locale


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument('--original', type=Path, required=True)
    arg.add_argument('--profile', type=Path, required=True)
    args = arg.parse_args()
    source = load_original(args.original)
    rules = rules_for(args.profile)
    assert len(source) >= 590 and len(rules) > 500, (len(source), len(rules))
    for key, row in rules.items():
        assert key in source, f'Missing original ISB source: {key}'
        assert source[key] == row['source'], f'Stale original source: {key}'
    print(f'Original source keys: {len(source)}; verified server rules: {len(rules)}')
    for culture in ('kr', 'kr-en'):
        wtt_fallback = dict(source)  # executed WTT code copies en where no kr locales exist
        translated = transform(wtt_fallback, rules, culture)
        for key, rule in rules.items():
            assert translated[key] == format_rule(rule, culture), f'{culture}: {key}'
        expected = dict(translated)
        assert transform(translated, rules, culture) == expected, f'{culture}: idempotence'
        print(f'{culture}: {len(rules)} English-fallback entries converted; idempotence passed')
    # Original English unaffected, even when installed.
    assert transform(dict(source), rules, 'en') == source
    assert transform(dict(source), rules, 'kr', installed=False) == source
    # Preserve other Korean translator, nonmatching source, and unrelated keys.
    protected_key = next(k for k, v in rules.items() if v['source'] != v['translation'])
    korean = dict(source)
    korean[protected_key] = '다른 번역자의 기존 한국어'
    korean['another.mod.key'] = '원래 문구'
    result = transform(korean, rules, 'kr')
    assert result[protected_key] == '다른 번역자의 기존 한국어'
    assert result['another.mod.key'] == '원래 문구'
    # Unsupported changed raw English source must not be overwritten.
    changed = dict(source)
    changed[protected_key] = 'Updated unknown upstream source'
    assert transform(changed, rules, 'kr')[protected_key] == 'Updated unknown upstream source'
    # Empty base locale: expected seed_missing behavior for every registered key.
    empty = transform({}, rules, 'kr')
    assert len(empty) == len(rules) and all(empty[k] for k in empty)
    # Control keys are not translation candidates.
    assert 'isb_subtitle_locale_code' not in rules
    # Verify real reported examples by source text, independent of their IDs.
    snippets = ['Chain of Custody', 'Containment Breach Labs', 'Hand over 6 Unidentified Operatives']
    for snippet in snippets:
        match = [r for r in rules.values() if snippet.lower() in r['source'].lower()]
        assert match, f'Actual screenshot string missing: {snippet}'
        print(f'In-game screenshot source covered: {snippet} ({len(match)} rows)')
    print('PASS: WTT 3.0.6 English fallback to ISB server locale transform replay (NOT compiled C# or in-game).')

if __name__ == '__main__':
    main()
