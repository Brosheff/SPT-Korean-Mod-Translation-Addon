"""BetterBepInEx 1.0.4 R003 source-path regression audit.

Run: python -B docs/tools/test_betterbepinex_r003.py --original /path/BetterBepInEx-1.0.4.zip
C# Harmony execution, actual font rendering, game search, screenshots and build are NOT tested.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def body(code, start, end):
    begin = code.index(start)
    return code[begin:code.index(end, begin)]


def audit(original):
    with zipfile.ZipFile(original) as z:
        assert z.testzip() is None
        upstream = {k.split('/')[-1]: z.read(k).decode('utf-8-sig') for k in z.namelist()
                    if k.endswith('.cs') and '/src/BetterBepInEx/' in k}
    settings = upstream['SettingsModel.cs']
    plugin = upstream['BetterBepInExPlugin.cs']
    menu = upstream['MenuWindow.cs']
    pages = upstream['MenuWindow.Pages.cs']
    snapshot = upstream['MenuWindow.Snapshot.cs']
    search = upstream['SearchQuery.cs']
    addon = (ROOT / 'src/BetterBepInExF12Hooks.cs').read_text(encoding='utf-8')
    ui = (ROOT / 'src/BetterBepInExUiHooks.cs').read_text(encoding='utf-8')
    integration = (ROOT / 'src/Plugin.cs').read_text(encoding='utf-8')
    config = json.loads((ROOT/'config-ui/com.mybutthasarash.betterbepinex.json').read_text(encoding='utf-8'))

    # Verify the historic cause against the original code, not a stale report.
    assert 'History.Clear();' in body(settings, 'public void Build(', 'private Page PageFor(')
    assert '_model.Build(settings, extra, withoutSettings);' in plugin
    assert '_menu.OnModelRebuilt();' in plugin
    assert 'EndSlide();' in body(menu, 'public void OnModelRebuilt()', 'public bool Passive')
    assert 'CancelCapture();' in body(menu, 'public void OnModelRebuilt()', 'public bool Passive')
    refresh = body(addon, 'internal static void RefreshLanguage()', 'private static void OnAssemblyLoad(')
    assert 'ApplyLanguage(model, original)' in refresh
    assert 'RebuildModel(' not in refresh and 'History.Clear(' not in refresh
    assert 'ConditionalWeakTable<object, ModelOriginals>' in addon
    assert 'CaptureModel(__instance)' in addon and 'RestoreModel(original);' in addon
    assert 'modelOriginals.Remove(__instance);' in addon
    assert 'modelReference = new WeakReference(__instance);' in addon
    assert 'AfterModelBuild' in addon
    assert 'TranslateModel(' not in body(addon, 'private static ModelOriginals CaptureModel(', 'private static void RestoreModel(')
    for label in ['Name', 'NamePlain', 'Description', 'DescriptionContent', 'Haystack', 'OptionLabels']:
        assert 'Set(row.Row, "' + label + '"' in addon, label
    assert 'Set(section.Section, "Label"' in addon
    assert 'if (profiles == null || !LocaleMode.IsKoreanMode()) return;' in addon
    assert 'new GUIContent(label) { text = translated }' in addon
    assert 'profiles.ResolveValue(source, options.GetValue(i), label.text)' in addon
    assert 'profiles.Resolve(source)' in addon

    # Korean/English option labels, descriptions and aliases are display-only.
    assert 'SearchQuery.Haystack' in settings
    assert 'row.Haystack' in menu and 'row.Haystack' in pages
    assert 'Text.ToLowerInvariant()' in search
    assert 'originalHaystack + "\\n" + string.Join("\\n", aliases).ToLowerInvariant()' in addon
    example = config['entries']
    assert config['plugin_guid'] == 'com.mybutthasarash.betterbepinex'
    assert config['mod_version'] == '1.0.4'
    assert len(example) == 17 and len(config['categories']) == 3
    assert sum(len(row['values']) for row in example) == 12
    source = next(row for row in example if row['key'] == 'Theme')
    assert source['source_display_name'] == 'Theme' and source['translation_display_name'] == '메뉴 테마'
    # A representative source-only search string must match both input languages in Korean.
    english_haystack = 'look\ntheme\nthe menu colours'.lower()
    korean_haystack = english_haystack + '\n' + source['translation_display_name'].lower() + '\n' + source['translation_description'].lower()
    assert '테마' in korean_haystack and 'theme' in korean_haystack
    assert '테마' not in english_haystack and 'theme' in english_haystack

    # Requery and invalidate per-page cached lists without destroying the UI model.
    assert '_listStamp' in menu and 'last.Stamp == _listStamp' in pages
    assert 'if (_searchDirty)' in menu and 'FindSearchResults()' in menu
    assert 'SetField(__instance, "_searchDirty", true)' in ui
    assert 'stamp.SetValue(__instance, unchecked((int)stamp.GetValue(__instance) + 1))' in ui
    assert 'ClearDictionary(__instance, "_countLabels")' in ui
    assert 'ClearDictionary(__instance, "_conflictLabels")' in ui
    assert 'SetField(__instance, "_status", null)' not in ui
    assert 'statusLastRendered = Translate(statusSource, culture);' in ui
    assert 'BeforeStatus(object __instance, ref string text)' in ui
    assert 'statusSource = text;' in ui

    # Screenshots go through the source's dedicated value path, not Row.OptionLabels.
    assert 'return SettingsModel.OptionText(value)' in snapshot
    assert 'new GUIContent("Default: " + DefaultText(row))' in snapshot
    assert 'Hook(menu, "DefaultText", 1, postfix: nameof(AfterOptionValueText))' in ui
    assert 'Hook(menu, "SnapshotValueText", 1, postfix: nameof(AfterOptionValueText))' in ui
    assert 'BetterBepInExF12Hooks.TranslateRenderedValue(row, __result)' in ui
    assert 'profiles.ResolveValue(source, null, rendered)' in addon
    assert 'kind != "List" && kind != "Enum"' in addon
    assert 'row.Setting.Set(' not in addon and 'ConfigEntry.Value =' not in addon

    # Font fallback remains scoped to the source menu, but the runtime Font
    # type is resolved reflectively because the compile-only references lack
    # UnityEngine.TextRenderingModule.dll.
    font_compat = (ROOT / 'src/ImguiFontCompat.cs').read_text(encoding='utf-8')
    assert 'internal Font MenuFontAsset()' in plugin
    assert 'Font font = _plugin.MenuFontAsset();' in menu
    assert 'Hook(pluginType, "MenuFontAsset", 0, transpiler: nameof(TranslateMenuFontResult));' in ui
    assert 'TranslateMenuFontResult(' in ui and 'OpCodes.Castclass, method.ReturnType' in ui
    assert 'if (!enabled || !LocaleMode.IsKoreanMode()) return original;' in ui
    assert 'ImguiFontCompat.HasKoreanGlyphs(original)' in ui
    assert 'ImguiFontCompat.InstalledFontNames()' in ui
    assert 'ImguiFontCompat.CreateOSFont(family, 16, true)' in ui
    assert '"GetOSInstalledFontNames"' in font_compat
    assert '"CreateDynamicFontFromOSFont"' in font_compat
    assert 'Font.GetOSInstalledFontNames()' in plugin
    assert 'HarmonyPatch(typeof(UnityEngine.GUI))' not in ui
    assert 'MenuFontAsset' not in addon
    assert 'return 18;' in ui
    # Lifecycle safety and prior round's hooks are still registered.
    for hook in ['BetterBepInExF12Hooks.Enable(', 'BetterBepInExF12Hooks.RefreshLanguage()',
                 'BetterBepInExF12Hooks.Disable()', 'BetterBepInExUiHooks.Enable(',
                 'BetterBepInExUiHooks.RefreshLanguage()', 'BetterBepInExUiHooks.Disable()']:
        assert hook in integration, hook
    assert 'src/BetterBepInExF12Hooks.cs' not in upstream
    print('OK: BetterBepInEx R003 undo-preserving language refresh, Korean/English search aliases,')
    print('    status/list cache maintenance, per-plugin screenshot value translation, conditional IMGUI font (static only).')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--original', type=Path, required=True)
    audit(ap.parse_args().original)
