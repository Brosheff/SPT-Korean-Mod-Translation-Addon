#!/usr/bin/env python3
"""Optional GPT-only verification of the 2026-10-31 nine-mod translation follow-up.

Requires user-supplied mod source trees. Static checks are not DLL compilation or in-game tests.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACEHOLDER = re.compile(r'\{([A-Za-z_][A-Za-z_0-9]*|[0-9]+)\}')


def load_rows(name):
    return json.loads((ROOT / 'translations' / name).read_text(encoding='utf-8'))['channels']


def pattern(source):
    pos = 0
    parts = []
    groups = {}
    for match in PLACEHOLDER.finditer(source):
        parts.append(re.escape(source[pos:match.start()]))
        name = match.group(1)
        if name not in groups:
            groups[name] = f'p{len(groups)}'
        parts.append(f'(?P<{groups[name]}>.+?)')
        pos = match.end()
    parts.append(re.escape(source[pos:]))
    return re.compile(r'\A' + ''.join(parts) + r'\Z', re.S), groups


def apply_template(source, translation, input_text):
    regex, groups = pattern(source)
    hit = regex.match(input_text)
    if hit is None:
        return None
    value = translation
    for name, group in groups.items():
        value = value.replace('{' + name + '}', hit.group(group))
    return value


def inspect_transmog(src, hooks):
    sources = {
        'Picker.Build': 'transMOGGED/Picker.cs',
        'Picker.Filter': 'transMOGGED/Picker.cs',
        'Picker.UpdateState': 'transMOGGED/Picker.cs',
        'LookTip.Show': 'transMOGGED/Badges.cs',
        'Card.Build': 'transMOGGED/Card.cs',
        'SpotlightCard.Header': 'transMOGGED/Spotlight.cs',
    }
    for typemethod, relative in sources.items():
        assert (src / relative).is_file(), relative
        assert 'PatchTransmogDisplayWriter' in hooks
        assert f'nameof({"AfterTransmogPicker" if typemethod.startswith("Picker.") else "AfterTransmogLookTip" if typemethod=="LookTip.Show" else "AfterTransmogCard" if typemethod=="Card.Build" else "BeforeTransmogSpotlightHeader"})' in hooks
    assert '&& !isTransmog' in hooks, 'transMOGGED late-load admission missing'
    assert 'TransmogDynamicPatchedMethods' in hooks, 'postfix and transpiler need separate patch guards'
    assert 'TransmogDynamicPatchedMethods.Clear();' in hooks, 'disable/re-enable must clear dynamic patch guard'
    rows = load_rows('transMOGGED.json')['small_ui']
    by_source = {row['source']: row for row in rows}
    assert len(by_source) == len(rows), 'duplicate rule sources'
    cases = [
        ('{count} LOOKS', '3 LOOKS', '외형 3개'),
        ('{shown} OF {total} LOOKS', '2 OF 5 LOOKS', '전체 외형 5개 중 2개 표시'),
        ('{count} PARTS', '4 PARTS', '부품 4개'),
        ('{count} PARTS  ·  SHOW', '4 PARTS  ·  SHOW', '부품 4개 · 펼치기'),
        ('LOOKS LIKE  <color=#C5C3B2>{name}</color>',
         'LOOKS LIKE  <color=#C5C3B2>AK-74</color>',
         '적용할 외형:  <color=#C5C3B2>AK-74</color>'),
    ]
    for source, sample, expected in cases:
        rule = by_source[source]
        assert rule['match_mode'] == 'template'
        assert apply_template(source, rule['translation'], sample) == expected, source
        assert apply_template(source, rule['translation'], sample + ' EXTRA') is None, source
        assert set(PLACEHOLDER.findall(rule['translation'])) == set(PLACEHOLDER.findall(source))
    # Fika messages in the present source are BepInEx logs, not localized user UI.
    fika = (src / 'transMOGGED.Fika/Module.cs').read_text(encoding='utf-8')
    assert 'Log.Log' in fika and 'FikaNetworkManagerCreatedEvent' in fika
    return len(cases)


def inspect_casino(src, hooks):
    assert 'BeforeRippersCasinoLabel(ref string __1)' in hooks
    assert 'RippersCasino.Client.CasinoPlugin' in hooks
    assert 'TranslateRippersCasinoCashLabel' in hooks
    rows = load_rows('RippersCasino.json')['small_ui']
    assert len({r['id'] for r in rows}) == len(rows)
    assert len({r['source'] for r in rows}) == len(rows)
    code = '\n'.join(p.read_text(encoding='utf-8-sig') for p in src.rglob('*.cs'))
    additional = [r for r in rows if r['id'].startswith('ripperscasino.secondpass.')]
    for row in additional:
        assert row['match_mode'] in ('exact', 'template', 'segment')
        if row['match_mode'] == 'exact':
            assert row['source'] in code or row['source'].replace('\n', r'\n') in code, row['source']
        if row['match_mode'] == 'template':
            assert set(PLACEHOLDER.findall(row['source'])) == set(PLACEHOLDER.findall(row['translation']))
    for source, text in [
        ('Turn: {player} · {seconds}s', 'Turn: PMC · 18s'),
        ('Insufficient {currency} in your stash.', 'Insufficient RUB in your stash.'),
        ('1 {currency} = {rate} RUB\nRemaining value stays in your cash reserve.',
         '1 USD = 150 RUB\nRemaining value stays in your cash reserve.')]:
        row = next(r for r in rows if r['source'] == source)
        assert apply_template(row['source'], row['translation'], text) is not None
        assert apply_template(row['source'], row['translation'], text + ' unrelated') is None
    # Casino API writes are immutable: only display gateway may be intercepted.
    assert 'method.ReturnType != typeof(void)' in hooks
    return len(additional)


def inspect_shotgun(src):
    locale_file = src / 'db/CustomLocales/en.json'
    locale = json.loads(locale_file.read_text(encoding='utf-8'))
    rows = {x['key']: x for x in load_rows('Make Shotguns Great Again!.json')['locale']}
    presets = []
    for path in (src / 'db/weaponPresets/GlobalPresets').rglob('*.json'):
        data = json.loads(path.read_text(encoding='utf-8'))
        for key, value in data.items():
            assert value.get('_type') == 'Preset', (path, key)
            presets.append((key, value))
    assert presets, 'no actual weapon presets found'
    changed = [(k, v) for k, v in presets if v.get('_changeWeaponName') is True]
    for key, _ in changed:
        assert locale.get(key), f'changed preset lacks published english locale {key}'
        assert rows.get(key, {}).get('source') == locale[key], f'changed preset locale mismatch {key}'
    # Non-rename presets contain internal _name but no published English locale string.
    return len(presets), len(changed)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--trans',type=Path,required=True)
    p.add_argument('--casino',type=Path,required=True)
    p.add_argument('--shotgun',type=Path,required=True,help='SPT_Runtime/user/mods/makeshotgunsgreatagain directory')
    a=p.parse_args()
    hooks=(ROOT / 'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
    t=inspect_transmog(a.trans,hooks)
    c=inspect_casino(a.casino,hooks)
    total, renamed=inspect_shotgun(a.shotgun)
    print(f'PASS: transMOGGED scoped dynamic UI {t} examples; RippersCasino {c} new entries; shotgun {renamed}/{total} named presets')
    print('NOTE: static structural/translation checks only; no C# build, SPT runtime or game UI verification')

if __name__=='__main__':main()
