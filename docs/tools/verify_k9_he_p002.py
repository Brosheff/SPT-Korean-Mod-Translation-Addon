#!/usr/bin/env python3
"""P002 K9 1.5.0 direct approach label: source/profile/baseline static audit.

Does NOT run C# / Harmony / Unity or prove in-game UI behaviour.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APPROACH = {
    'Straight at anything within {0} m, and works its way in to anything further off.':
        '{0}m 이내의 적에게는 곧장 돌격하고, 더 먼 적에게는 은밀하게 접근합니다.',
    'Works its way in out of sight, then rushes the last few metres.':
        '시야에 들키지 않고 접근하다가 마지막 몇 미터에서 돌진합니다.',
    'Runs straight at them.':
        '적을 향해 곧바로 돌진합니다.',
}


def main(original: Path, before: Path) -> None:
    root = original / 'K9Companion'
    if not (root / 'DogScreen.cs').is_file():
        root = original / 'K9Companion-1.5.0' / 'K9Companion'
    assert (root / 'DogScreen.cs').is_file(), 'missing original K9 1.5.0 source'
    upstream = (root / 'DogScreen.cs').read_text(encoding='utf-8-sig')
    plugin = (root / 'Plugin.cs').read_text(encoding='utf-8-sig')
    hook = (ROOT / 'src/K9CompanionLangHooks.cs').read_text(encoding='utf-8-sig')
    profile = json.loads((ROOT / 'translations/K9Companion.json').read_text(encoding='utf-8-sig'))
    assert profile['mod_version'] == '1.5.0' and profile['mod_id'] == 'jrs.k9companion'
    assert 'public const string Version = "1.5.0";' in plugin
    assert 'private void RefreshBehaviour()' in upstream
    assert 'if (behaviourLine == null) return;' in upstream
    assert 'behaviourLine.text = Lang.T(does)' in upstream
    assert 'approachLine.text = !Plugin.Combat ? ""' in upstream
    assert 'Plugin.Approaching == DogApproach.Auto' in upstream
    assert 'Plugin.Approaching == DogApproach.Stealth' in upstream
    assert '"Runs straight at them.";' in upstream
    assert 'RefreshBehaviour();' in upstream
    assert 'if (Time.unscaledTime >= nextRefresh)' in upstream
    assert 'private TextMeshProUGUI headerLine, behaviourLine, approachLine' in upstream
    assert 'AutoRushRange = Config.Bind' in plugin

    # Each native branch maps to an existing, enabled, selected Korean rule.
    ui = profile['channels']['small_ui']
    assert len(ui) == 565 and len(profile['channels']['locale']) == 215 and len(profile['channels']['notifications']) == 9
    for english, korean in APPROACH.items():
        matches = [r for r in ui if r['source'] == english]
        assert len(matches) == 1, (english, matches)
        row = matches[0]
        assert row.get('enabled', True) and row['translation'] == korean, english
        assert row['match_mode'] == ('template' if '{0}' in english else 'exact'), english
        assert row['id'] == ('k9-132-r002-318' if '{0}' in english
                             else 'k9-132-r002-342' if english.startswith('Works')
                             else 'Runs straight at them.'), english
        if '{0}' in english:
            assert english.replace('{0}', '14') in upstream.replace('" +', '" +') or \
                'Straight at anything within {Plugin.AutoRush:0} m, and works its way in to anything further off.' in upstream
            assert korean.replace('{0}', '14') == '14m 이내의 적에게는 곧장 돌격하고, 더 먼 적에게는 은밀하게 접근합니다.'

    # Verify the existing 1.5.0 selected-rule predicate includes each row.
    assert 'r.id.StartsWith(NewRulePrefix, StringComparison.Ordinal)' in hook
    assert 'private const string NewRulePrefix = "k9-132-r002-";' in hook
    assert 'VerifiedLegacyExactIds' in hook and '"Runs straight at them."' in hook
    assert 'nameof(AfterTranslate)' in hook and 'nameof(AfterRefreshBehaviour)' in hook
    assert 'TryPatchApproachLine(assembly)' in hook
    assert 'GetMethod("RefreshBehaviour"' in hook
    assert 'GetField("approachLine"' in hook
    assert 'refresh.ReturnType != typeof(void)' in hook
    assert 'labelField.FieldType != typeof(TextMeshProUGUI)' in hook
    assert 'harmony.Patch(refresh, postfix:' in hook
    assert 'if (!UseKoreanDisplay() || __instance == null || dogApproachLineField == null) return;' in hook
    assert 'clientText.Translate(english, LocaleMode.CurrentCulture())' in hook
    assert 'distance.All(c => c >= \'0\' && c <= \'9\')' in hook
    assert 'if (!string.Equals(translated, english, StringComparison.Ordinal)) label.text = translated;' in hook
    assert 'dogApproachLineField = null;' in hook
    assert 'TryTranslateDogStatusLine(__0, culture, out var statusLine)' in hook
    assert 'TryTranslateKennelNextLine(__0, culture, out var kennelLine)' in hook
    assert 'GetField("valueLabel"' in hook and 'GetField("label"' in hook, 'existing HUD/camera hooks must remain'

    # Source-universe regression: compare every file from the previous ZIP, not
    # only newly changed code. The only permitted modification is this one hook.
    changed = []
    with zipfile.ZipFile(before) as z:
        for item in z.infolist():
            if item.is_dir():
                continue
            current = ROOT / item.filename
            assert current.is_file(), 'baseline file removed: ' + item.filename
            if hashlib.sha256(current.read_bytes()).digest() != hashlib.sha256(z.read(item)).digest():
                changed.append(item.filename)
    assert changed == ['src/K9CompanionLangHooks.cs'], f'unexpected changes: {changed}'

    # Model the *allowed input shape* (not an execution of the C# method).
    pfx = 'Straight at anything within '
    sfx = ' m, and works its way in to anything further off.'
    def valid(v):
        return v in list(APPROACH)[1:] or \
            (v.startswith(pfx) and v.endswith(sfx) and len(v) > len(pfx)+len(sfx) and
             v[len(pfx):-len(sfx)].isascii() and v[len(pfx):-len(sfx)].isdigit())
    for good in ['Straight at anything within 5' + sfx, 'Straight at anything within 14' + sfx,
                 'Straight at anything within 40' + sfx, *list(APPROACH)[1:]]:
        assert valid(good), good
    for bad in ['', 'No dog yet', 'Rex', 'K9 dog', 'Straight at anything within foo'+sfx,
                'Straight at anything within 14 m', 'Straight at anything within 14'+sfx+' hi',
                'Straight at anything within -1'+sfx]:
        assert not valid(bad), bad
    print(f'OK P002 STATIC: 3 source descriptions linked to existing selected rules; '
          f'guard + postfix + reset checked; {len(changed)} permitted modified baseline file; '
          'actual .NET build/Harmony/game NOT RUN')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--original', required=True, type=Path)
    ap.add_argument('--before', required=True, type=Path)
    args = ap.parse_args()
    main(args.original, args.before)
