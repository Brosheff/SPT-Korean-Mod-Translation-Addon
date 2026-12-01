#!/usr/bin/env python3
"""BodyCamera 1.0.0 R003 source-level contract (not Unity runtime execution)."""
import argparse
import json
from pathlib import Path
import re
import zipfile


def require(value, msg):
    if not value:
        raise AssertionError(msg)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', required=True)
    parser.add_argument('--baseline', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    with zipfile.ZipFile(args.original) as original, zipfile.ZipFile(args.baseline) as earlier:
        source = original.read('BodyCamera-1.0.0/BodyCamMenu.cs').decode('utf-8-sig')
        textsource = original.read('BodyCamera-1.0.0/BodyCamMenuText.cs').decode('utf-8-sig')
        plugin = original.read('BodyCamera-1.0.0/Plugin.cs').decode('utf-8-sig')
        overlay = original.read('BodyCamera-1.0.0/BodyCamOverlay.cs').decode('utf-8-sig')
        previous = json.loads(earlier.read('translations/BodyCamera.json'))['channels']['small_ui']
        previous_hook = earlier.read('src/BodyCameraMenuHooks.cs').decode('utf-8-sig')
    profile = json.loads((root / 'translations/BodyCamera.json').read_text(encoding='utf-8'))
    rows = profile['channels']['small_ui']
    hook = (root / 'src/BodyCameraMenuHooks.cs').read_text(encoding='utf-8')
    require(profile['mod_id'] == 'BodyCamera' and profile['mod_version'] == '1.0.0', 'profile metadata')
    require(len(previous) == 385 and rows[:len(previous)] == previous, 'R001/R002 translations changed')
    require(len(rows) == 413, 'R003 row count')
    expected = {}
    require('private const int ProfileCount = 10;' in source, 'profile count changed')
    require('BodyCamMenuText.Slot[lang] + " " + slot' in source, 'dynamic slot output changed')
    require('"Profile " + slot + " Key"' in source, 'profile key identity changed')
    require('KeyBox(CfgProfileKeys[i], sx - 6f, cy, lang)' in source, 'key input path changed')
    for i in range(1, 11):
        expected[f'Profile {i}'] = f'프로필 {i}'
        expected[f'Профиль {i}'] = f'프로필 {i}'
    require('internal enum MenuColor' in source and all(x in source for x in ('Red,', 'Yellow,', 'Green')), 'color enum changed')
    require('internal enum DeadZoneMode' in plugin and all(x in plugin for x in ('Off,', 'Camera,', 'Weapon')), 'dead-zone enum changed')
    require('internal enum OverlayStyle' in overlay and all(x in overlay for x in ('Action_cam_v1,', 'Action_cam_v2')), 'overlay style changed')
    require('entry.BoxedValue.ToString().Replace(\'_\', \' \')' in source, 'enum displayed-value format changed')
    expected.update({'Red':'빨간색','Yellow':'노란색','Green':'초록색',
                     'Off':'끄기','Camera':'카메라',
                     'Action cam v1':'액션캠 v1','Action cam v2':'액션캠 v2',
                     'None':'없음'})
    new_rows = rows[len(previous):]
    require({r['source']:r['translation'] for r in new_rows} == expected, 'R003 source/translation mismatch')
    require(len(new_rows) == len(expected) == 28, 'duplicate R003 rows')
    require(all(r['match_mode'] == 'exact' for r in new_rows), 'unexpected match_mode')
    sources = [r['source'] for r in rows]
    require(len(sources) == len(set(sources)), 'duplicate source string')
    require(all(r['id'].startswith('bodycam_menu_r003_') for r in new_rows), 'R003 ID prefix')
    # The slot key and enum identity must NOT be modified; the addon's original
    # Text/TextW render arguments are the only translated values.
    for stmt in ('owner.Patch(text, prefix:', 'owner.Patch(width, prefix:',
                 'private static void BeforeText(ref string s)',
                 'LocaleMode.IsKoreanCulture(LocaleMode.CurrentCulture())',
                 'if (EnsureKoreanFont())', 's = translated;'):
        require(stmt in hook, 'missing display-only path: ' + stmt)
    for stmt in ('TranslateFooterValue(s)', '"default", "по умолчанию"',
                 'var scalar = original + ": ";',
                 'var range = "  ·  " + original + " ";',
                 'source.StartsWith(scalar, StringComparison.Ordinal)',
                 'source.IndexOf(range, StringComparison.Ordinal)',
                 'TranslateFooterScalar(source.Substring(scalar.Length))',
                 'source.Substring(0, at)', 'source.Substring(at + range.Length)'):
        require(stmt in hook, 'missing dynamic footer guard: ' + stmt)
    require('FooterInfo(he, lang)' in source and 'private static string FooterInfo' in source,
            'footer output path changed')
    require('BodyCamMenuText.Default[lang]' in source, 'default source changed')
    require('return def + ": "' in source and '"  ·  " + def + " "' in source,
            'footer compositing changed')
    # Ensure the only C# change to previous hook is in the menu-only translator;
    # the Patch target registration, font path, cleanup and input are unchanged.
    require('private static string TranslateFooterValue' not in previous_hook, 'unexpected old hook')
    require('owner.Patch(overlay' not in hook and 'BodyCamOverlay.cs' not in hook, 'overlay rendered by menu hook')
    for r in rows[:len(previous)]:
        require(r['source'] not in expected, 'overwrites historical source')
    print('OK: BodyCamera R003 static source contract; 10 slots x 2 languages, 8 new enum/key labels, footer formats, R001/R002 preserved')
    print('NOT RUN: C# compile, Harmony installation, in-game font/layout and input behavior')


if __name__ == '__main__':
    main()
