#!/usr/bin/env python3
"""K9 Companion 1.3.2, R002: source/translation/hook static audit.

Pass extracted K9Companion-1.3.2/K9Companion path. This cannot
prove real Harmony installation, TMP redraw, or Unity Korean glyph support.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

project = Path(__file__).resolve().parents[2]
original = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if original is None or not (original / 'Lang.cs').is_file():
    sys.exit('Usage: python -B docs/tools/test_k9_companion_r002.py /path/to/K9Companion-1.3.2/K9Companion')

upstream = json.loads((original / 'lang/en.json').read_text(encoding='utf-8'))
keys = list(upstream)
assert len(keys) == 398 and keys[0] == '_about', len(keys)
assert all(k == v for k, v in list(upstream.items())[1:]), 'original en.json is a source catalogue'

legacy = json.loads((project / 'translations/K9Companion.json').read_text(encoding='utf-8'))
assert legacy['mod_id'] == 'jrs.k9companion' and legacy['mod_version'] == '1.3.2'
assert len(legacy['channels']['locale']) == 167  # unchanged old server data; R004 pending
rows = legacy['channels']['small_ui']
assert len({r['id'] for r in rows}) == len(rows)
assert len({r['source'] for r in rows}) == len(rows)
assert sum(not r['id'].startswith(('k9-132-r002-', 'k9-132-r003-', 'k9-132-r005-')) for r in rows) == 162
exact = {r['source']:r for r in rows if r.get('match_mode', 'exact') == 'exact'}
segment = {r['source']:r for r in rows if r.get('match_mode') == 'segment'}
new = [r for r in rows if r['id'].startswith('k9-132-r002-')]
assert len(new) == 127, len(new)
assert sum(r['match_mode'] == 'template' for r in new) >= 30
selected = set(range(176,187)) | set(range(194,361)) | set(range(371,398))
assert len(selected) == 205
# hh\\:mm\\:ss is a TimeSpan format string, not visible text; original uses
# it in .ToString, not as Lang.T language payload. It must never be translated.
assert keys[380] == r'hh\:mm\:ss'
source_map = {r['source']:r for r in new}
for i in selected - {380}:
    text = keys[i]
    assert text in exact or text in segment or text in source_map, (i, 'no modern lookup', text)
    # If the native 1.1.0 rule was non-exact, only three audited segments are allowed.
    if text not in exact and text not in source_map:
        assert text in {'ready to deploy', "Complete Dr. Yang's quest Trust Is Earned",
                        'ready to build in your Rest Space'}
for row in new:
    source, target = row['source'], row['translation']
    assert source in upstream or source == 'LOCKED', source
    assert target and target != source
    assert set(re.findall(r'\{(\d+)\}', source)) == set(re.findall(r'\{(\d+)\}', target)), row['id']
    assert all(tag in target for tag in re.findall(r'</?[^>]*>', source)), row['id']
    if row['match_mode'] == 'template':
        assert re.search(r'\{\d+\}', source), row['id']
    else:
        assert row['match_mode'] == 'exact'
assert source_map['LOCKED']['translation'] == '잠김'
assert 'Lang.T("LOCKED")' in (original / 'Kennel.cs').read_text()
assert 'LOCKED' not in upstream

original_lang = (original / 'Lang.cs').read_text()
assert 'internal static string T(string text)' in original_lang
assert 'Load();' in original_lang and 'if (language == loaded) return;' in original_lang
assert 'Path.Combine(Plugin.AssetFolder, "lang", language + ".json")' in original_lang
assert 'private static string Whole(string text, int depth)' in original_lang
assert 'cache[text] = result' in original_lang
assert 'internal static ConfigEntry<string> DogName, Language;' in (original / 'Plugin.cs').read_text()
for file, anchor in [('DogScreen.cs','label.text = Lang.T(text)'),
                     ('DogScreen.cs','a.Title.text = Lang.T(a.Text())'),
                     ('Kennel.cs','Lang.T("K9 KENNEL UPGRADES")'),
                     ('Kennel.cs','Lang.T(Features[level - 1])')]:
    assert anchor in (original / file).read_text(), (file, anchor)

hook = (project / 'src/K9CompanionLangHooks.cs').read_text()
plugin = (project / 'src/Plugin.cs').read_text()
assert 'ExpectedVersion = "1.3.2"' in hook and 'AssemblyName = "K9Companion"' in hook
assert 'GetRawConstantValue()' in hook and 'method.ReturnType != typeof(string)' in hook
assert 'GetMethod("T", StaticFlags, null, new[] { typeof(string) }, null)' in hook
assert 'nameof(AfterTranslate)' in hook and 'postfix:' in hook
assert '__0, ref string __result' in hook
assert '!LocaleMode.IsKoreanMode()' in hook
assert '!string.Equals(__0, __result, StringComparison.Ordinal)' in hook
assert 'ConfigEntry<string>' in hook
for required in ['"auto"','"kr"','"kr-en"']:
    assert required in hook
assert 'new TextRules(selected)' in hook and '"exact"' in hook
# Composite displays build a full string from kennel name, remaining time or
# quest lock condition. Only the twelve source-verified legacy rules may run.
for n in range(142,154):
    rid = f'k9-screen-{n}'
    assert rid in hook and any(r['id'] == rid for r in rows), rid
assert 'VerifiedLegacyComposites.Contains(r.id)' in hook
legacy_ids_region = re.search(r'VerifiedLegacyExactIds =.*?\{(.*?)\};', hook, re.S)
assert legacy_ids_region
actual_legacy_ids = set(re.findall(r'"([^"\n]+)"', legacy_ids_region.group(1)))
expected_legacy_ids = {r['id'] for r in rows if not r['id'].startswith(('k9-132-r002-', 'k9-132-r003-', 'k9-132-r005-'))
                       and r['source'] in {keys[i] for i in selected-{380}}
                       and r.get('match_mode') == 'exact'}
assert len(actual_legacy_ids) == len(expected_legacy_ids) == 75
assert actual_legacy_ids == expected_legacy_ids
assert 'VerifiedLegacyExactIds.Contains(r.id)' in hook
assert 'r.source == "ready to deploy"' in hook
assert 'K9CompanionLangHooks.Enable(k9LangHarmony, assemblies, data)' in plugin
assert 'K9CompanionLangHooks.RetryPending();' in plugin
assert 'K9CompanionLangHooks.Disable();' in plugin
assert 'k9LangHarmony?.UnpatchSelf();' in plugin
assert 'skippedModernLanguageSystem' in (project / 'src/K9CompanionUiHooks.cs').read_text()

# Example semantic/placeholder fixtures independently written against original source.
expected = {
    'NOT BUILT':'미건설',
    'No jacket':'재킷 없음',
    'KENNEL MISSING':'', # deliberately absent/non-source
    'K9 KENNEL UPGRADES':'K9 견사 업그레이드',
    'LOCKED':'잠김',
    'LEVEL {0}':'{0}단계',
    'Health {0}%   Hunger {1}%   Thirst {2}%':'체력 {0}%   허기 {1}%   갈증 {2}%',
    'Under construction':'건설 중',
    'Veterinary station (+50% healing), 4 presets, faster recovery, military kennel':
        '동물 진료소(치료 효과 +50%), 프리셋 4개, 회복 속도 증가, 군용 견사',
}
for source, result in expected.items():
    if not result: assert source not in source_map; continue
    row = exact.get(source) or source_map.get(source)
    assert row is not None and row['translation'] == result, (source, row)
print('PASS: K9 R002: 205 source keys classified (204 translatable, one format token),'
      ' 127 modern rules including extra original-code LOCKED, source/callback structure checked (static only)')
