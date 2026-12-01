#!/usr/bin/env python3
"""PitFireTeam 1.1.0 exact-source font lifecycle regression.

Static source/branch check. NOT a Harmony install, TMPro glyph atlas or gameplay test.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOOK = ROOT / 'src/PitFireTeamButtonFontHooks.cs'
PLUGIN = ROOT / 'src/Plugin.cs'
LOCALE = ROOT / 'native-locales/pitfireteam/krx.json'


def check(original):
    src = original / 'client/Components'
    ui = (src / 'SquadControlMenuUi.cs').read_text('utf-8-sig')
    roster = (src / 'SquadControlMenuUi.Roster.cs').read_text('utf-8-sig')
    settings = (src / 'SquadControlMenuUi.Settings.cs').read_text('utf-8-sig')
    assets = (src / 'SquadControlMenuUi.Assets.cs').read_text('utf-8-sig')
    h = HOOK.read_text('utf-8-sig')
    plugin = PLUGIN.read_text('utf-8-sig')
    ko = json.loads(LOCALE.read_text('utf-8-sig'))
    assert ko['socialUi']['AddTeammate'] == '+ 분대원 추가'
    assert len([c for c in ko['socialUi']['AddTeammate'] if '\uac00' <= c <= '\ud7a3']) == 5

    # Confirm the exact original constructors, replacement and subsequent writes.
    assert 'HeaderLabelField = AccessTools.Field(typeof(DefaultUIButton), "_headerLabel")' in ui
    assert 'CreateAddTeammateButton(rosterRect);' in ui
    assert 'CreateAddTeammateButton(rosterPanelRect, sideSelectionBackButton);' in ui
    assert 'Destroy(addTeammateButton.gameObject);' in roster
    assert 'buttonTemplate ??= playerButton;' in roster
    assert 'addTeammateButton = Instantiate(buttonTemplate, rosterRect, false);' in roster
    assert 'addTeammateButton.SetRawText(GetSocialUiText("AddTeammate"), playerButton.HeaderSize);' in roster
    assert 'addTeammateButton.SetRawText(GetSocialUiText("AddTeammate"), addTeammateButton.HeaderSize);' in settings
    assert 'DefaultUIButton buttonTemplate = ResolveSideSelectionBackButton(parent)' in assets
    assert 'TextMeshProUGUI templateLabel = ResolveTemplateLabel();' in ui
    assert 'textLabel.font = templateLabel.font;' in ui
    assert 'TextMeshProUGUI templateLabel = ResolveTemplateLabel();' in assets

    def contract(code):
        required = [
            'type.GetField("_headerLabel", InstanceFlags)',
            'header.GetValue(button) as TMP_Text',
            'TrackButton(addButtonField?.GetValue(__instance))',
            'Canvas.preWillRenderCanvases += BeforeCanvasRender;',
            'Canvas.preWillRenderCanvases -= BeforeCanvasRender;',
            'if (!font.HasCharacter(letter)) return false;',
            'TMP_FontAsset font = FindCompleteFont(label, text);',
            'knownFonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();',
            'if (HasAllGlyphs(font, label, text))',
            'if (complete && CompatibleMaterial(label)) return;',
            'label.font = font;',
            'label.fontSharedMaterial = material;',
            'state.OriginalFont = label.font;',
            'state.OriginalMaterial = label.fontSharedMaterial;',
            'state.AppliedFont = font;',
            'if (!korean) Restore(label, state);',
            'RestoreAll();',
            'private static void AfterRefresh(object __instance)',
            '"CreateAddTeammateButton", InstanceFlags',
            '"RefreshLocalizedText", InstanceFlags',
            '"CreateOverlayActionButton", 3',
            '"ResolveOverlayBackButtonTemplate", 0',
            '"CreateText", 4',
            '"CreateWindowCloseButton", 2',
            'if (knownFonts == null || Time.frameCount - lastFontSearchFrame >= FontRefreshFrames)',
            'if (addButtonField == null || create == null || refresh == null',
            'harmony.Patch(create, postfix:',
            'harmony.Patch(refresh, postfix:',
        ]
        for needle in required:
            assert needle in code, f'font/target/refresh contract missing: {needle}'
        forbidden = ['GetComponentsInChildren<TMP_Text>(true);\n            return labels.FirstOrDefault',
                     'label.text =', 'SetRawText(', 'OnClick',
                     'TMP_Text.set_text', 'Resources.Load<Font>', 'FontAsset.CreateFontAsset',
                     'gameObject.SetActive(', 'SetParent(', 'RemoveAllListeners()']
        for needle in forbidden:
            assert needle not in code, f'illegal text, input, prefab or broad font modification: {needle}'

    contract(h)
    assert 'PitFireTeamButtonFontHooks.Enable(pitFireTeamFontHarmony, assemblies)' in plugin
    assert 'pitFireTeamFontPending = count == 0;' in plugin
    assert 'if (pitFireTeamFontPending && pitFireTeamFontHarmony != null)' in plugin
    assert 'PitFireTeamButtonFontHooks.Disable();' in plugin
    assert 'pitFireTeamFontHarmony?.UnpatchSelf();' in plugin

    broken_changes = [
        'type.GetField("_headerLabel", InstanceFlags)',
        'Canvas.preWillRenderCanvases += BeforeCanvasRender;',
        'if (!font.HasCharacter(letter)) return false;',
        'TMP_FontAsset font = FindCompleteFont(label, text);',
        'knownFonts = Resources.FindObjectsOfTypeAll<TMP_FontAsset>();',
        'label.fontSharedMaterial = material;',
        'if (!korean) Restore(label, state);',
        '"RefreshLocalizedText", InstanceFlags',
    ]
    for needle in broken_changes:
        mutated = h.replace(needle, '', 1)
        assert mutated != h
        try:
            contract(mutated)
        except AssertionError:
            pass
        else:
            raise AssertionError('regression checker missed injected failure: ' + needle)

    print('PASS: 1.1.0 source button creation, reinjection, refresh and exact _headerLabel binding traced')
    print('PASS: full-text TMP glyph coverage, font-material pair, pre-render check and English restoration checked')
    print('PASS: optional factory failures isolated, deferred assembly loading handled; text/click/layout untouched')
    print('PASS: 8 altered-source contract violations rejected')
    print('LIMIT: source-only regression; installed font availability, DLL compilation and in-game rendering untested')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    check(parser.parse_args().original)
