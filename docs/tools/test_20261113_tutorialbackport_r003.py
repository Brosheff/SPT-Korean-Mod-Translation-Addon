"""Source-only R003 Tutorial Backport 1.1.0 contract/negative tests.

This is not a compiled C# or runtime/Unity integration test.
"""
import argparse
import io
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PREFIX = 'Tutorial-Backport-1.1.0/'


def check_config(config, plugin):
    assert config['plugin_guid'] == 'com.sage.tutorialbackport'
    assert config['plugin_name'] == 'Tutorial Backport'
    assert config['mod_version'] == '1.1.0'
    assert config['target_spt'] == '4.1.6'
    assert len(config['entries']) == 7
    assert len(config['categories']) == 3
    assert {c['source'] for c in config['categories']} == {'Tutorial', 'Intro', 'Tapes'}
    expected = {('Tutorial', 'AutoLaunch'), ('Intro', 'PlayIntro'),
                ('Intro', 'SubtitleToggleKey'), ('Intro', 'SkipKey'),
                ('Intro', 'SkipKeyAlternate'), ('Tapes', 'PlayStopKey'),
                ('Tapes', 'Subtitles')}
    found = {(row['section'], row['key']) for row in config['entries']}
    assert found == expected
    for row in config['entries']:
        section, key = row['section'], row['key']
        assert f'Config.Bind("{section}", "{key}",' in plugin
        assert row['source_display_name'] == key
        assert row['source_description'] in plugin
        assert row['translation_display_name'] != row['source_display_name']
        assert row['translation_description'] and not row.get('values')
    assert 'public const string Guid = "com.sage.tutorialbackport"' in plugin


def check_ui(edited, intro, notes, hints, tape, notification, main, native_kr):
    assert len(edited['channels']['small_ui']) == 7
    rules = {x['source']: x for x in edited['channels']['small_ui']}
    intro_labels = {'Skip', 'Subtitles: On', 'Subtitles: Off'}
    for source in intro_labels:
        assert '"' + source + '"' in intro
        assert source in rules
    expected_ids = {'691343ce4ded41ee2bea97ff', '6913452812748b69b284e206',
                    '68b6dbfae852a369ef69cff3', '68ea5554bb3c96a1b0486d78'}
    for key in expected_ids:
        assert 'tape_kr_' + key in {x['id'] for x in rules.values()}
        assert native_kr[key] in rules
        assert rules[native_kr[key]]['translation'] != native_kr[key]
        assert rules[native_kr[key]]['translation'].count('<b>') == native_kr[key].count('<b>')
        assert rules[native_kr[key]]['translation'].count('</b>') == native_kr[key].count('</b>')
        assert '"' + key + '"' in main
    for source, row in rules.items():
        assert row['translation'] and row['translation'] != source
        assert row['match_mode'] == 'exact' and 'id' in row
    assert 'Label(skip, "Skip"' in intro
    assert '_toggleLabel = Label(toggle, "Subtitles: On"' in intro
    assert '_toggleLabel.text = _subtitlesVisible ? "Subtitles: On" : "Subtitles: Off"' in intro
    assert 'private void BuildUi()' in intro and 'private void Update()' in intro
    assert 'class NoteWindow : InputNode' in notes and 'private void ShowPage(int page)' in notes
    assert 'private void Build(HintData hint)' in hints and 'UiHelpers.Text(' in hints
    assert 'private void UpdateUi()' in tape and 'Localize(line.Id' in tape
    assert 'private static string Localize(string key, string fallback)' in tape
    assert 'if (!string.IsNullOrEmpty(subtitle) && _subtitleText.text != subtitle)' in tape
    assert 'List<TextMeshProUGUI> AddLines' in notification
    # Exact assembly and method contracts: no global text setter, translated input or config value.
    assert 'private const string AssemblyName = "TutorialBackport";' in main
    assert 'private const string Profile = "com.sage.tutorialbackport";' in main
    for method in ['"BuildUi", 0', '"Update", 0', '"Build", 1',
                   '"Build", 2', '"ShowPage", 1', '"UpdateUi", 0', '"Localize", 2', '"AddLines", 3']:
        assert method in main
    for method in ['AfterIntroBuild', 'AfterIntroUpdate', 'AfterContainerBuild',
                   'AfterTapeUpdate', 'AfterTapeLocalize', 'AfterTapeLines', 'RefreshLanguage', 'Disable',
                   'EnsureFont', 'RestoreFont', 'AdjustSkipSize']:
        assert method in main
    assert 'typeof(TMP_Text).GetProperty' not in main
    assert 'set_text' not in main
    assert 'ConfigEntry.Value' not in main
    assert 'UnpatchSelf()' in main and 'AssemblyLoad -=' in main
    assert 'font.HasCharacter(c)' in main and 'fontSharedMaterial = chosen.material' in main
    assert 'label.fontSizeMin = 12f' in main
    assert '!CorrectedTapeIds.Contains(key)' in main
    assert 'ref string __result' in main
    assert 'profiles.Translate(Profile, Channel, __result)' in main


def run(original, previous):
    with zipfile.ZipFile(original) as z:
        def read(path): return z.read(PREFIX + path).decode('utf-8-sig')
        plugin = read('Client/Plugin/Plugin.cs')
        intro = read('Client/Intro/IntroPlayer.cs')
        notes = read('Client/Notes/NoteWindow.cs')
        hints = read('Client/Hints/TutorialHintView.cs')
        tape = read('Client/Tapes/TapeRecorder.cs')
        notification = read('Client/Tapes/TapeNotificationViews.cs')
        native_kr = json.loads(read('Server/db/locales/kr.json'))
    with zipfile.ZipFile(previous) as z:
        prior = json.loads(z.read('translations/Tutorial Backport.json'))
    edited = json.loads((ROOT/'translations/Tutorial Backport.json').read_text('utf-8'))
    assert len(prior['channels']['locale']) == 125
    assert edited['channels']['locale'] == prior['channels']['locale'], 'R001/R002 locale changed'
    config = json.loads((ROOT/'config-ui/com.sage.tutorialbackport.json').read_text('utf-8'))
    check_config(config, plugin)
    main = (ROOT/'src/TutorialBackportUiHooks.cs').read_text('utf-8')
    check_ui(edited, intro, notes, hints, tape, notification, main, native_kr)
    addon_plugin = (ROOT/'src/Plugin.cs').read_text('utf-8')
    for source in ['TutorialBackportUiHooks.Enable(', 'TutorialBackportUiHooks.RefreshLanguage();',
                   'TutorialBackportUiHooks.Disable();']:
        assert source in addon_plugin
    assert 'tutorialBackportUiHarmony = new Harmony(' in addon_plugin
    assert 'tutorialBackportUiHarmony?.UnpatchSelf();' in addon_plugin
    btr_start = addon_plugin.index('// BTR/Lightkeeper Skipper 1.1.0:')
    btr_end = addon_plugin.index('// Configuration Manager is optional.', btr_start)
    assert 'TutorialBackportUiHooks.Disable()' not in addon_plugin[btr_start:btr_end]
    assert 'tutorialBackportUiHarmony' not in addon_plugin[btr_start:btr_end]
    assert 'BtrLightkeeperSkipperUiHooks.Disable();' in addon_plugin[btr_start:btr_end]
    # Intentional negative checks exercise source-guard rejection.
    import copy
    mutated = copy.deepcopy(config)
    mutated['entries'][0]['source_description'] = 'Made-up upstream description'
    try:
        check_config(mutated, plugin)
    except AssertionError:
        pass
    else:
        raise AssertionError('F12 original-description guard test failed')
    mutated = copy.deepcopy(config)
    mutated['entries'][0]['key'] = 'MadeUpKey'
    try:
        check_config(mutated, plugin)
    except AssertionError:
        pass
    else:
        raise AssertionError('F12 key guard test failed')
    print('PASS: seven F12 guards, three intro labels, four source-guarded tape corrections, original UI methods,')
    print('      font scope/lifecycle, R001/R002 125 rows invariant, two negative guard tests')


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,required=True)
    p.add_argument('--previous',type=Path,required=True)
    a=p.parse_args()
    run(a.original,a.previous)
