#!/usr/bin/env python3
"""P001 K9 1.5.0: independently audit source-limited status/kennel composition.

This is a *static contract and data* test. It does not execute the Harmony
postfix, compile C#, or demonstrate what SPT displayed in-game.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEGACY_EXCLUSIONS = {
    'k9-132-r003-068', 'k9-132-r003-078', 'k9-132-r003-082',
    'k9-132-r003-145', 'k9-132-r003-169'
}


def get_set(code: str, name: str) -> set[str]:
    m = re.search(r'private static readonly HashSet<string> ' + re.escape(name)
                  + r' = new HashSet<string>\(StringComparer.Ordinal\)\s*\{(.*?)\};', code, re.S)
    assert m, f'missing original C# rule selector {name}'
    return set(re.findall(r'"([^"\n]+)"', m.group(1)))


def source_original(path: Path) -> Path:
    if (path / 'K9Companion' / 'DogScreen.cs').is_file():
        return path / 'K9Companion'
    return path / 'K9Companion-1.5.0' / 'K9Companion'


def verify(original: Path, before: Path) -> None:
    original = source_original(original)
    assert (original / 'DogScreen.cs').is_file(), 'original 1.5.0 source unavailable'
    screen = (original / 'DogScreen.cs').read_text(encoding='utf-8-sig')
    kennel = (original / 'Kennel.cs').read_text(encoding='utf-8-sig')
    k9 = (original / 'K9.cs').read_text(encoding='utf-8-sig')
    native = (original / 'Lang.cs').read_text(encoding='utf-8-sig')
    hook = (ROOT / 'src/K9CompanionLangHooks.cs').read_text(encoding='utf-8-sig')
    profile = json.loads((ROOT / 'translations/K9Companion.json').read_text(encoding='utf-8-sig'))

    # Source discovery must be from both the suppliers and the last display writes.
    assert 'headerLine.text = Lang.T("K9 dog  ·  " + state' in screen
    assert 'ConditionText(needs)' in screen and 'K9.NotDeployable()' in screen
    assert 'string condition = K9.Condition(needs);' in screen
    assert 'internal static string NotDeployable(bool scav = false)' in k9
    assert 'internal static string Condition(DogNeeds needs)' in k9
    assert 'kennelNext.text = Lang.T(building != null ?' in screen
    assert 'held = KennelUi.Locked(level + 1, profile)' in screen
    assert 'return "Needs a dog: Dr. Yang\'s quest Trust Is Earned";' in kennel
    assert 'return "Build the " + K9.KennelNames[level - 2] + " first";' in kennel
    assert 'return K9.YangLoyalty(profile) < loyalty ?' in kennel
    assert 'internal static string T(string text)' in native
    assert 'string[] parts = Breaks.Split(text);' in native

    # Actual installed hook: no global Harmony patch, no changes to state or controls.
    assert 'new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterTranslate))' in hook
    assert 'if (!UseKoreanDisplay()) return;' in hook
    assert '!string.Equals(__0, __result, StringComparison.Ordinal)' in hook
    assert 'TryTranslateDogStatusLine(__0, culture, out var statusLine)' in hook
    assert 'TryTranslateKennelNextLine(__0, culture, out var kennelLine)' in hook
    for name in ('TryTranslateDogStatusLine', 'TryTranslateKennelNextLine',
                 'UnwrapK9Colour', 'TranslateK9ColourPart'):
        assert 'private static ' in hook and name in hook, name
    assert 'english.StartsWith("K9 dog" + separator, StringComparison.Ordinal)' in hook
    assert 'english.StartsWith(prefix, StringComparison.Ordinal)' in hook
    assert 'parts[0] != "Makeshift Kennel"' in hook
    assert 'text.StartsWith("<color=", StringComparison.Ordinal)' in hook
    assert 'open + clientText.Translate(inner, culture) + end' in hook
    assert 'return true;' in hook
    assert 'K9CompanionUiHooks' not in hook, 'should not enable legacy 1.1.0 hooks'

    # Rule list considered by the actual K9 1.5.0 Enable selector.
    chosen_exact_ids = get_set(hook, 'VerifiedLegacyExactIds') | get_set(hook, 'VerifiedRaidLegacyExactIds')
    chosen_composite_ids = get_set(hook, 'VerifiedLegacyComposites')
    selected = [r for r in profile['channels']['small_ui'] if r.get('enabled', True)
                and r['translation'] and r['id'] not in LEGACY_EXCLUSIONS
                and (r['id'].startswith(('k9-150-r002-', 'k9-150-r003-', 'k9-132-r002-',
                                          'k9-132-r003-', 'k9-132-r005-'))
                     or (r['id'] in chosen_exact_ids and r['match_mode'] == 'exact')
                     or r['id'] in chosen_composite_ids
                     or (r['match_mode'] == 'segment' and r['source'] == 'ready to deploy'))]
    plain = [r for r in selected if not r['id'].startswith('k9-150-r002-term-')]
    assert len(plain) > 400
    by_source = {r['source']: r for r in plain}
    assert len(by_source) == len(plain), 'selected TextRules collision'

    # Golden values use source-defined source terms, not regex on a screenshot.
    for source, expected in {
        'K9 dog': '반려견',
        'No dog yet': '반려견 없음',
        'you have no dog yet': '아직 반려견이 없습니다.',
        'Healthy': '건강',
        'Dead': '사망',
        'in the raid with you': '레이드에 동행 중',
        "Needs a dog: Dr. Yang's quest Trust Is Earned":
            "반려견 필요: 양 박사의 '신뢰는 쌓는 것입니다' 퀘스트",
        'Makeshift Kennel': '임시 견사',
        'Working Dog Station': '사역견 시설',
        'Tactical K9 Facility': '전술 K9 시설',
    }.items():
        r = by_source.get(source)
        assert r and r['match_mode'] == 'exact' and r['translation'] == expected, (source, r)
    for source in ('Next: Makeshift Kennel', 'Next: Working Dog Station',
                   'Next: Tactical K9 Facility',
                   "Complete Dr. Yang's quest Trust Is Earned",
                   'Build the Makeshift Kennel first', 'Build the Working Dog Station first',
                   'ready to build in your Rest Space'):
        r = by_source.get(source)
        assert r and r['match_mode'] in ('exact', 'segment'), source
    r = by_source.get('Requires Dr. Yang loyalty level {0}')
    assert r and r['match_mode'] == 'template' and '{0}' in r['translation']
    assert by_source.get('ready to deploy', {}).get('match_mode') == 'segment'

    # Scenario expectations are independent examples of required component
    # translations, NOT a claim the C# code was executed.
    expected_header = '반려견  ·  반려견 없음  ·  <color=#c9705f>아직 반려견이 없습니다.</color>'
    assert expected_header.split('  ·  ')[0] == by_source['K9 dog']['translation']
    assert expected_header.split('  ·  ')[1] == by_source['No dog yet']['translation']
    assert '<color=#c9705f>' in expected_header and expected_header.endswith('</color>')
    assert by_source['No dog yet']['source'] in screen
    assert 'K9.KennelNames[level]' in screen and 'Next: {next}  ·  {held}' in screen
    assert 'K9 dog' in screen and '  ·  ' in screen

    # No unauthorized mutation anywhere in the baseline; retain P000 evidence.
    with zipfile.ZipFile(before) as z:
        old_paths = {f.filename for f in z.infolist() if not f.is_dir()}
        for name in old_paths:
            current = ROOT / name
            assert current.is_file(), 'baseline file removed: ' + name
            if name == 'src/K9CompanionLangHooks.cs':
                assert current.read_bytes() != z.read(name), 'expected source fix not present'
            else:
                assert hashlib.sha256(current.read_bytes()).digest() == hashlib.sha256(z.read(name)).digest(), \
                    'unexpected edit of original file: ' + name
    assert profile['mod_version'] == '1.5.0'
    assert len(profile['channels']['locale']) == 215
    assert len(profile['channels']['small_ui']) == 565
    assert len(profile['channels']['notifications']) == 9
    print('OK P001 static: source UI calls/branch conditions, exact selector, ' 
          'scoped composite guards, pre-P001 data unchanged, P000 baseline preserved; '
          'C# compile/game NOT RUN')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--original', type=Path, required=True)
    p.add_argument('--before', type=Path, required=True)
    a = p.parse_args()
    verify(a.original, a.before)
