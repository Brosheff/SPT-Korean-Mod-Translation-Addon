#!/usr/bin/env python3
"""Static source checks for UnityEngine.TextRenderingModule-free client compilation.

Does not claim that dotnet compiled or that a Harmony patch was installed in SPT.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


def check():
    csproj = ET.parse(ROOT / 'SPT_Mod_Korean_Addon.csproj').getroot()
    references = {ref.get('Include') for ref in csproj.iter('Reference')}
    assert 'UnityEngine.IMGUIModule' in references
    assert 'UnityEngine.TextRenderingModule' not in references
    assert not (ROOT / 'references/client/UnityEngine.TextRenderingModule.dll').exists()

    helper = (ROOT / 'src/ImguiFontCompat.cs').read_text('utf-8')
    bb = (ROOT / 'src/BetterBepInExUiHooks.cs').read_text('utf-8')
    hls = (ROOT / 'src/HideoutLastStandUiHooks.cs').read_text('utf-8')
    kenner = (ROOT / 'src/KennerZombiesSettingsHooks.cs').read_text('utf-8')
    for name, code in [('BetterBepInExUiHooks.cs', bb), ('HideoutLastStandUiHooks.cs', hls),
                       ('ImguiFontCompat.cs', helper), ('KennerZombiesSettingsHooks.cs', kenner)]:
        # No statically typed UnityEngine.Font references, including private
        # fields, helper signatures or Harmony result arguments.
        code = re.sub(r'//[^\n]*|/\*[\s\S]*?\*/', '', code)
        assert not re.search(r'\b(?:UnityEngine\.)?Font\s*\??\s+[A-Za-z_]', code), name
        assert not re.search(r'\b(?:ref|out|in)\s+(?:UnityEngine\.)?Font\b', code), name
        assert not re.search(r'\bFont\.(?:HasCharacter|CreateDynamicFontFromOSFont|GetOSInstalledFontNames)', code), name
        assert not re.search(r'\bstyle\.font\b|\bKey\.font\b', code), name
        assert not re.search(r'FindObjectsOfTypeAll\s*<\s*Font\s*>', code), name

    # The missing TextRenderingModule compile reference must not be reintroduced
    # by the SPZombies screen even if older R005 assertions expect direct Font.
    assert 'private static UnityEngine.Object[] fonts;' in kenner
    assert 'HasGlyphs(object font, string value)' in kenner
    assert 'GetProperty("font"' in kenner
    assert 'Resources.FindObjectsOfTypeAll(fontType)' in kenner
    assert 'ImguiFontCompat.GetStyleFont(original)' in kenner
    assert 'ImguiFontCompat.SetStyleFont(copy, replacement)' in kenner
    assert 'new GUIStyle(original)' in kenner
    assert 'if (!Equals(ImguiFontCompat.GetStyleFont(copy), replacement)) return original;' in kenner

    assert 'GetProperty("font"' in helper and 'SetValue(style, font, null)' in helper
    assert '"HasCharacter"' in helper
    assert '"GetOSInstalledFontNames"' in helper
    assert '"CreateDynamicFontFromOSFont"' in helper
    assert "'한'" in helper and "'글'" in helper
    assert 'HideFlags.HideAndDontSave' in helper

    assert 'Hook(pluginType, "MenuFontAsset", 0, transpiler: nameof(TranslateMenuFontResult));' in bb
    assert 'if (method?.ReturnType.FullName != "UnityEngine.Font")' in bb
    assert 'OpCodes.Call, helper' in bb and 'OpCodes.Castclass, method.ReturnType' in bb
    assert 'call.labels.AddRange(instruction.labels)' in bb and 'instruction.labels.Clear()' in bb
    assert 'return GetKoreanFont() ?? original;' in bb
    assert 'if (!enabled || !LocaleMode.IsKoreanMode()) return original;' in bb
    assert 'ImguiFontCompat.InstalledFontNames()' in bb
    assert 'ImguiFontCompat.CreateOSFont(family, 16, true)' in bb
    assert 'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad' in bb

    assert 'new FontState { Original = current }' in hls
    assert 'ImguiFontCompat.SetStyleFont(style, fallback)' in hls
    assert 'ImguiFontCompat.SetStyleFont(style, original.Original)' in hls
    assert 'ImguiFontCompat.SetStyleFont(pair.Key, pair.Value.Original)' in hls
    assert 'ImguiFontCompat.CreateOSFont(family, 16, false)' in hls
    assert 'StyleFonts.Clear()' in hls and 'Patched.Clear()' in hls
    assert 'SiegeState.Banner =' not in hls and 'Net.Broadcast()' not in hls
    print('OK: scoped IMGUI Korean font fallback (including SPZombies) has no direct Font compile dependency (static only)')


if __name__ == '__main__':
    check()
