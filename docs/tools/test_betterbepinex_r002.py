"""BetterBepInEx v1.0.4 round-two upstream and display-route static audit.

Usage: python -B docs/tools/test_betterbepinex_r002.py --original BetterBepInEx-1.0.4.zip
This does NOT compile/execute Harmony or the SPT game.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRO = 'com.mybutthasarash.betterbepinex'


def main(source_zip):
    with zipfile.ZipFile(source_zip) as z:
        assert z.testzip() is None, 'broken upstream zip'
        source = {n.split('/')[-1]: z.read(n).decode('utf-8-sig') for n in z.namelist()
                  if n.endswith('.cs') and '/src/BetterBepInEx/' in n}
    assert 'MenuWindow.cs' in source and 'MenuWindow.Pages.cs' in source
    body = '\n'.join(source.values())
    assert 'public const string PluginGuid = "' + PRO + '";' in body
    assert 'public const string PluginVersion = "1.0.4";' in body
    data = json.loads((ROOT / 'translations/BetterBepInEx.json').read_text(encoding='utf-8'))
    assert data['schema_version'] == 1 and data['target_spt'] == '4.1.6'
    assert data['mod_id'] == PRO and data['mod_version'] == '1.0.4'
    rows = data['channels']['small_ui']
    exact = {x['source']: x['translation'] for x in rows if x['match_mode'] == 'exact'}
    templates = [x for x in rows if x['match_mode'] == 'template']
    assert len(rows) == 110 and len(exact) == 83 and len(templates) == 27
    assert len({r['id'] for r in rows}) == len(rows)
    assert len({r['source'] for r in rows}) == len(rows)
    for row in rows:
        assert row['translation'].strip(), row['id']
        assert not row.get('translation_bilingual'), row['id']
        assert set(re.findall(r'\{([a-z]+)\}', row['source'])) == set(re.findall(r'\{([a-z]+)\}', row['translation'])), row['id']
    hooks = (ROOT / 'src/BetterBepInExUiHooks.cs').read_text(encoding='utf-8')
    plugin = (ROOT / 'src/Plugin.cs').read_text(encoding='utf-8')
    names = ['OnGUI', 'Cached', 'CountedLabel', 'SetStatus', 'EmptyNote', 'SearchSummary',
             'UndoTip', 'RedoTip', 'DefaultText', 'ShortcutText', 'SnapshotValueText',
             'AddSnapText', 'AddGroup', 'DrawRow', 'DrawTags', 'AdvancedChipLabel', 'AddSnapRow']
    for name in names:
        assert 'Hook(menu, "' + name + '"' in hooks, name
        assert re.search(r'\b' + name + r'\s*\(', body), name
    for name in ['DrawRow', 'DrawTags', 'AdvancedChipLabel', 'AddSnapRow']:
        assert '{ "' + name + '",' in hooks, name
    for name in ['CloseLabel','SearchHint','ModFilterHint','TitleLabel','UndoLabel','RedoLabel',
                 'ClearLabel','AdvancedLabel','HiddenTag','HiddenNote','FavoriteLabel','AddFavoriteLabel',
                 'WebsiteLabel','ModSearchHint','ScreenshotLabel','CaptureLabel','NotBoundLabel',
                 'UnbindLabel','KeyTip','SwatchOpenLabel','SwatchCloseLabel']:
        assert re.search(r'\bGUIContent\s+' + name + r'\s*=', body), name
        assert '"' + name + '"' in hooks
    for english in ['Search results', 'Changed settings', 'Keybinds', 'HIDDEN BY THE MOD\'S AUTHOR',
                    'Nothing to undo', 'No mod matches.', 'Open the Keybinds page',
                    'Default: ', 'Back to ',
                    'This setting failed to draw. The BepInEx log has the error.']:
        assert english in body, english
        assert english in exact, english
    # Screenshot statuses are assembled from a source prefix + per-case reasons.
    assert 'No screenshot: ' in body and 'nothing was saved' in body
    assert 'No screenshot: nothing was saved.' in exact
    for anchor in ['private void DrawSearchResults(', 'private void DrawPageList(',
                   'private void SetStatus(', 'private GUIContent Cached(',
                   'private void AddSnapText(', 'private static string SnapshotValueText(']:
        assert anchor in body, anchor
    # R002's menu-specific hooks must preserve mod and game state, and restore on shutdown.
    for anchor in ['SourceVersion = "1.0.4"', 'GetRawConstantValue()',
                   'typeof(GUIContent)', 'ApplyNativeLabels(culture)', 'RestoreNativeLabels()',
                   'ClearDictionary(__instance, "_countLabels")',
                   'SetField(__instance, "_searchDirty", true)',
                   'LocaleMode.IsKoreanCulture(culture)',
                   'if (ownConflict || ownHidden) header = CopyDisplayText(header);',
                   'new GUIContent(content)', 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad',
                   'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad',
                   'TranslateDrawLiterals']:
        assert anchor in hooks, anchor
    for forbidden in ['ConfigEntry.Value =', 'Setting.Set(', 'ConfigDefinition =',
                      '_plugin.Favorites.Value =', '_plugin.LastPage.Value =',
                      '_modQuery =', '_searchText =', 'File.WriteAllBytes(',
                      'HarmonyPatch(typeof(UnityEngine.GUI))']:
        assert forbidden not in hooks, forbidden
    for anchor in ['BetterBepInExUiHooks.Enable(', 'BetterBepInExUiHooks.RefreshLanguage()',
                   'BetterBepInExUiHooks.Disable()', 'betterBepInExUiHarmony?.UnpatchSelf()']:
        assert anchor in plugin, anchor
    assert (ROOT / 'config-ui' / (PRO + '.json')).is_file()
    assert (ROOT / 'config-ui' / 'com.sage.advancedmovement.json').is_file()
    assert (ROOT / 'translations' / "vini's MAC10.json").is_file()
    # Verify representative dynamic strings assemble and match template contracts.
    def translate(text):
        if text in exact:
            return exact[text]
        for row in templates:
            src = row['source']
            pattern = re.escape(src)
            for key in re.findall(r'\{([a-z]+)\}', src):
                pattern = pattern.replace(re.escape('{' + key + '}'), '(?P<' + key + '>.*?)', 1)
            match = re.fullmatch(pattern, text, re.DOTALL)
            if match:
                value = row['translation']
                for k, v in match.groupdict().items():
                    value = value.replace('{' + k + '}', v)
                return value
        return text
    cases = [
        ('15 settings in 7 mods', '설정 15개 / 모드 7개'),
        ('Ctrl+Shift+X   used by 3 settings', 'Ctrl+Shift+X · 3개 설정에서 사용'),
        ('Undo setting  (Ctrl+Z)', 'setting 실행 취소(Ctrl+Z)'),
        ('Undid reset brightness.', 'reset brightness 작업을 실행 취소했습니다.'),
        ('Reset 4 settings. Ctrl+Z undoes it.', '설정 4개를 초기화했습니다. Ctrl+Z로 되돌릴 수 있습니다.'),
        ('Saved as 3 pictures in C:/snapshots, opened for you.', '이미지 3개를 C:/snapshots에 저장하고 폴더를 열었습니다.'),
        ('2 settings, all at their defaults.  3 advanced not shown.', '설정 2개 · 모두 기본값 · 표시하지 않은 고급 설정 3개'),
        ('Unrelated mod name', 'Unrelated mod name'),
    ]
    for original, expected in cases:
        assert translate(original) == expected, (original, translate(original), expected)
    print('OK: BetterBepInEx R002 110 rules (83 exact, 27 templates), 17 scoped GUI methods,')
    print('    original source display paths, patch lifetime and representative dynamic text (static only).')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', required=True, type=Path)
    main(parser.parse_args().original)
