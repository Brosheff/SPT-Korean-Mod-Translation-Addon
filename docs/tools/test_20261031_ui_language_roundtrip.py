#!/usr/bin/env python3
"""Source-backed guards for transMOGGED and BackpackGunSlot language-switch handling.

Checks precise original source entry points and regression controls. Not a C#
compiler or a substitute for a live game/Harmony language-switch test.
"""
from __future__ import annotations
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def between(source: str, start: str, end: str) -> str:
    assert start in source and end in source, (start, end)
    return source.split(start, 1)[1].split(end, 1)[0]


def check_hooks(hooks: str) -> None:
    refresh = between(hooks, 'internal static void RefreshLanguage()', 'private static void PatchCineKitCachedText(')
    trans = between(hooks, 'private static void TranslateTransmogText(', 'private static int PatchRippersCasinoLabel(')
    backpack = between(hooks, 'private static void AfterBackpackSlotRefresh(', 'private static void SetBackpackHeaderText(')

    assert 'TrackOrUpdateTextPropertyLabel(label, TransmogProfileId, source);' in trans
    assert 'profiles.CanTranslate(TransmogProfileId, Channel, source)' in trans
    assert 'IsCurrentTransmogLabelFromSource(' in trans
    for culture in ('"kr"', '"kr-en"', '"en"'):
        assert f'source, {culture}' in trans, f'missing restored source comparison {culture}'
    assert 'IsCurrentTransmogLabelFromSource(target, entry.Source, data)' in refresh
    assert 'staleText.Add(entry);' in refresh
    assert 'ApplyTextPropertyLabel(target, entry.ProfileId, entry.Source, data)' in refresh
    assert 'TrackOrUpdateTextPropertyLabel(primaryLabel, BackpackSlotProfileId, raw);' in backpack
    assert 'TrackOrUpdateTextPropertyLabel(secondaryLabel, BackpackSlotProfileId, raw);' in backpack
    assert 'string.Equals(raw, "ON PACK", StringComparison.Ordinal)' in backpack
    assert 'slotType.GetField("_headerText", flags)' in backpack
    assert 'SetBackpackHeaderText(primaryLabel, displayed);' in backpack
    assert 'SetBackpackHeaderText(secondaryLabel, displayed);' in backpack
    assert 'SlotName.Value' not in backpack and 'Caption.Value' not in backpack
    assert 'TransmogDynamicPatchedMethods.Clear();' in hooks


def check_sources(transmog: Path, backpack: Path) -> None:
    picker = (transmog/'transMOGGED/Picker.cs').read_text(encoding='utf-8-sig')
    badges = (transmog/'transMOGGED/Badges.cs').read_text(encoding='utf-8-sig')
    slot = (backpack/'src/ContainersPanelPatch.cs').read_text(encoding='utf-8-sig')
    assert 'private TextMeshProUGUI _state;' in picker
    assert 'private TextMeshProUGUI _count;' in picker
    assert 'private void UpdateState()' in picker
    assert 'private void Filter(string text)' in picker
    assert 'private static TextMeshProUGUI _title;' in badges
    assert 'private static TextMeshProUGUI _name;' in badges
    assert 'private void Refresh()' in slot
    assert '_view._headerText.text = _caption' in slot


def test_model() -> int:
    # A pure-model check of expected transitions, NOT a simulation of Harmony/Unity.
    rules = {'3 LOOKS':'외형 3개', '2 OF 5 LOOKS':'전체 외형 5개 중 2개 표시',
             'ON PACK':'배낭 총기'}
    def render(source: str, culture: str) -> str:
        return rules.get(source, source) if culture in ('kr', 'kr-en') else source
    for source in rules:
        assert render(source, 'kr') == rules[source]
        assert render(source, 'en') == source
        assert render(source, 'kr-en') == rules[source]
    # A look changed after its Korean label was displayed: old tracked source is stale.
    old_source = '3 LOOKS'
    current = '2 OF 5 LOOKS'
    assert current not in {old_source, render(old_source, 'kr'), render(old_source, 'en')}
    return 3


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--trans', type=Path, required=True)
    parser.add_argument('--backpack', type=Path, required=True)
    opts = parser.parse_args()
    hooks = (ROOT/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
    check_hooks(hooks)
    check_sources(opts.trans, opts.backpack)
    count = test_model()
    # Mutation tests: removal of either source tracker or stale-source guard must fail.
    for corrupt in (
        hooks.replace('TrackOrUpdateTextPropertyLabel(label, TransmogProfileId, source);', ''),
        hooks.replace('IsCurrentTransmogLabelFromSource(target, entry.Source, data)', 'true'),
        hooks.replace('TrackOrUpdateTextPropertyLabel(primaryLabel, BackpackSlotProfileId, raw);', ''),
    ):
        try:
            check_hooks(corrupt)
        except AssertionError:
            continue
        raise AssertionError('mutation escaped language-refresh regression guard')
    print(f'PASS: audited source methods; transMOGGED source tracking / stale guard; backpack labels; {count} model transitions; 3 mutation guards')
    print('LIMIT: source/static model only; actual DLL compilation and in-game language switching not exercised')


if __name__ == '__main__':
    main()
