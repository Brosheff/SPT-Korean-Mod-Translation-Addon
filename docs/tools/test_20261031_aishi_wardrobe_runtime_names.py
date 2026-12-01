#!/usr/bin/env python3
"""Regression check for two user-observed Aishi wardrobe display names.

Static checks only; this does NOT prove the running user's clothing item ID,
server locale value, Harmony installation or in-game translation.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'translations' / 'ISB Aishi.json'
HOOK = ROOT / 'src' / 'SmallUiLiteralHooks.cs'
CASES = {
    'Chaos Insurgency Red Right Hand (Multicam Black)': '카오스 인서전시 붉은 오른손 (검은색 멀티캠)',
    'Chaos Insurgency Heavy Operative (Multicam Black)': '카오스 인서전시 중장비 요원 (검은색 멀티캠)',
}


def validate(profile, hook):
    assert profile.get('mod_id') == 'com.samc137.aishi', 'Wrong profile owner'
    assert profile.get('mod_version') == '2.0.7', 'Wrong profile version'
    existing = profile['channels']['small_ui']
    for source, translation in CASES.items():
        hits = [x for x in existing if x.get('source') == source]
        assert len(hits) == 1, f'Duplicate or missing exact source: {source}'
        rule = hits[0]
        assert rule['translation'] == translation, f'Wrong translation: {source}'
        assert rule.get('match_mode') == 'exact', f'Not exact matching: {source}'
        assert not any(k in rule for k in ('source_variants', 'seed_missing', 'display_type')), 'Unexpected locale-only override'
        assert not any(x.get('source') == source for x in profile['channels']['locale']), 'Unverified item ID association'
    assert 'AishiKeys.AishiWardrobeView' in hook
    assert 'PatchAishiWardrobeLabels' in hook
    assert 'AfterAishiWardrobeRefresh' in hook
    assert 'TranslateAishiWardrobeLabel' in hook
    assert 'profiles.Translate(AishiWardrobeProfileId, Channel, source)' in hook


def main():
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    hook = HOOK.read_text(encoding='utf-8')
    validate(data, hook)
    # Demonstrate that the checker rejects a wrong source/translation/match mode.
    for mutation in ('source', 'translation', 'match_mode'):
        altered = json.loads(json.dumps(data))
        target = next(r for r in altered['channels']['small_ui'] if r.get('source') in CASES)
        target[mutation] = 'NOT THE VERIFIED VALUE'
        try:
            validate(altered, hook)
        except AssertionError:
            continue
        raise AssertionError(f'Negative test was not rejected: {mutation}')
    print('PASS: 2 exact screenshot names, Aishi wardrobe hook path, 3 negative tests (static only)')


if __name__ == '__main__':
    main()
