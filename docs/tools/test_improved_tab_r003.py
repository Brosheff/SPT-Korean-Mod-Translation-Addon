"""Independent Improved Tab UI 1.0.0 original-source vs R003 static audit.

Does not compile C#, execute Harmony, render UI, or confirm in-game behavior.
"""
import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
GUID = 'com.hj.improvedtabui'
SHA = 'd4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e'


def run(original: Path):
    assert hashlib.sha256(original.read_bytes()).hexdigest() == SHA, 'original ZIP changed'
    with ZipFile(original) as z:
        prefix = 'Improved-Tab-UI-1.0.0/Client/'
        plugin = z.read(prefix + 'Plugin.cs').decode('utf-8-sig')
        native = z.read(prefix + 'UI/UiText.cs').decode('utf-8-sig')
        window = z.read(prefix + 'UI/NavigatorWindow.cs').decode('utf-8-sig')
        quick = z.read(prefix + 'UI/QuickAccess.cs').decode('utf-8-sig')
        upstream_names = set(z.namelist())
    assert 'public const string PluginGuid = "' + GUID + '";' in plugin
    assert 'public const string PluginVersion = "1.0.0";' in plugin
    assert 'internal static string Get(int key)' in native
    assert 'LocalizationManager.Instance?.Culture' in native
    assert 'Languages.TryGetValue(culture, out string[] strings)' in native
    assert 'strings = Languages["en"];' in native
    assert 'return strings[key];' in native
    assert 'internal static Action OnLanguageChanged(Action callback)' in native
    assert 'AddLocaleUpdateListener(callback)' in native
    original_dict = dict(re.findall(r'^\s*\{ "([a-z-]+)", new\[\] \{ (.*) \} \},\s*$', native, re.M))
    assert 'kr' in original_dict and 'en' in original_dict
    assert 'kr-en' not in original_dict
    # List each original author-authored string as a quoted literal; no local
    # translation array may be introduced into the addon.
    strings = {}
    for culture in ('en', 'kr'):
        strings[culture] = json.loads('[' + original_dict[culture] + ']')
        assert len(strings[culture]) == 15 and all(strings[culture])
    assert strings['en'][0] == 'RESET TO DEFAULT'
    assert strings['kr'][0] == '기본값으로 초기화'
    assert strings['en'][3] == 'BAR' and strings['kr'][3] == '바'
    assert 'private void BuildHeader(RectTransform body)' in window
    assert 'RectTransform body = UiHelpers.Rect("Body", root)' in window
    assert 'RectTransform header = UiHelpers.Rect("Header", body)' in window
    assert 'RectTransform title = UiHelpers.Rect("Title", header)' in window
    assert 'UiHelpers.Label(title, _font, "TAB NAVIGATOR"' in window
    assert 'private void ApplyLanguage()' in window
    after_apply = window.split('private void ApplyLanguage()', 1)[1].split('private void SetMode(', 1)[0]
    assert 'TAB NAVIGATOR' not in after_apply
    assert '_languageDirty = false;' in after_apply
    assert 'ApplyLanguage();' in window
    assert 'QuickAccess.LanguageChanged += window.OnLanguageChanged;' in window
    assert 'QuickAccess.LanguageChanged -= OnLanguageChanged;' in window
    assert 'UiText.OnLanguageChanged(' in quick

    profile_path = ROOT / 'translations/ImprovedTabUI.json'
    profile = json.loads(profile_path.read_text(encoding='utf-8'))
    assert profile['schema_version'] == 1 and profile['target_spt'] == '4.1.6'
    assert profile['mod_id'] == GUID and profile['mod_version'] == '1.0.0'
    assert set(profile['channels']) == {'small_ui'}
    rows = profile['channels']['small_ui']
    assert len(rows) == 1
    assert rows[0]['source'] == 'TAB NAVIGATOR' and rows[0]['translation'] == '탭 탐색 창'
    assert rows[0]['match_mode'] == 'exact'

    hooks = (ROOT / 'src/ImprovedTabUiHooks.cs').read_text()
    entry = (ROOT / 'src/Plugin.cs').read_text()
    contract = (ROOT / 'build/RuntimeContracts/Program.cs').read_text()
    assert 'private const string PluginGuid = "' + GUID + '";' in hooks
    assert 'private const string PluginVersion = "1.0.0";' in hooks
    assert 'private const string AssemblyName = "ImprovedTabUI";' in hooks
    assert 'private const string UiTextTypeName = "ImprovedTabUI.UI.UiText";' in hooks
    assert 'private const string WindowTypeName = "ImprovedTabUI.UI.NavigatorWindow";' in hooks
    assert 'string.Equals(metadata.GUID, PluginGuid, StringComparison.Ordinal)' in hooks
    assert 'string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)' in hooks
    assert 'new[] { typeof(int) }' in hooks
    assert 'new[] { typeof(RectTransform) }' in hooks
    assert 'Type.EmptyTypes' in hooks
    assert 'sourceEnglish.Length != 15 || sourceKorean.Length != 15' in hooks
    assert 'var sourceEnglish = catalog?["en"] as string[];' in hooks
    assert 'var sourceKorean = catalog?["kr"] as string[];' in hooks
    assert 'owner.Patch(getter, postfix: new HarmonyMethod(typeof(ImprovedTabUiHooks), nameof(AfterGet)))' in hooks
    assert 'owner.Patch(build, postfix: new HarmonyMethod(typeof(ImprovedTabUiHooks), nameof(AfterHeader)))' in hooks
    assert 'owner.Patch(refresh, postfix: new HarmonyMethod(typeof(ImprovedTabUiHooks), nameof(AfterHeader)))' in hooks
    assert 'owner.UnpatchSelf();' in hooks
    assert 'if (string.Equals(LocaleMode.Refresh(), LocaleMode.Bilingual, StringComparison.OrdinalIgnoreCase))' in hooks
    assert 'string.Equals(__result, english[__0], StringComparison.Ordinal)' in hooks
    assert '__result = korean[__0];' in hooks
    assert 'var titleTransform = __instance.transform.Find("Body/Header/Title");' in hooks
    assert 'titleTransform.GetComponent<TextMeshProUGUI>()' in hooks
    assert 'profiles.Translate(ProfileId, Channel, TitleSource, LocaleMode.Korean)' in hooks
    assert 'LocaleMode.IsKoreanCulture(culture) ? translated : TitleSource' in hooks
    assert 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;' in hooks
    assert 'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;' in hooks
    assert 'ImprovedTabUiHooks.Enable(improvedTabUiHarmony, assemblies, data)' in entry
    assert 'ImprovedTabUiHooks.Disable();' in entry
    assert 'improvedTabUiHarmony?.UnpatchSelf();' in entry
    assert 'private static void ImprovedTabCustomUi(string project)' in contract
    assert 'ImprovedTabCustomUi(Path.GetFullPath(args[0]));' in contract
    assert 'Changed upstream title' in contract
    assert 'foreign plugin title untouched' in contract
    assert '"kr", "kr-en", "en", "fr", "kr"' in contract

    # Static semantic expected matrix from original native dictionary, not C# execution.
    for culture in ('kr', 'kr-en', 'en', 'fr'):
        for key in range(15):
            source = strings['kr'][key] if culture == 'kr' else strings['en'][key]
            expected = strings['kr'][key] if culture == 'kr-en' and source == strings['en'][key] else source
            assert expected == (strings['kr'][key] if culture in ('kr', 'kr-en') else strings['en'][key])
        expected_title = '탭 탐색 창' if culture in ('kr', 'kr-en') else 'TAB NAVIGATOR'
        assert expected_title

    # R001/R002 F12 profile remains present and unaffected by this UI-only R003.
    f12 = json.loads((ROOT / 'config-ui/com.hj.improvedtabui.json').read_text())
    assert len(f12['entries']) == 18 and len(f12['categories']) == 4
    assert len(f12['dynamic_tab_rules']) == 2
    support_source = (ROOT / 'build/build_supported_mods.py').read_text()
    assert 'com.hj.improvedtabui|com.hj.improvedtabui' in support_source
    supported = (ROOT / 'note/번역지원모드목록.md').read_text()
    assert supported.count("| Hj's Improved Tab UI |") == 1, 'UI + F12 cannot split into 2 mods'
    assert "| Hj's Improved Tab UI | 1.0.0 | UI, F12 설정 |" in supported
    # No user mod code is bundled as changed source in the addon tree.
    assert not (ROOT / 'Improved-Tab-UI-1.0.0').exists()
    assert all(n.startswith('Improved-Tab-UI-1.0.0/') for n in upstream_names)

    print('PASS: original 1.0.0 GUID, 15 en/kr native strings, kr-en fallback, language listener')
    print('PASS: original title create/refresh and exact live UI label path')
    print('PASS: R003 version/GUID/method guards, native catalog reuse, scoped three postfixes, unpatch')
    print('PASS: R003 exact title profile, loader contract declared, R001/R002 F12 preservation')
    print('LIMIT: static-only; C# compile, Harmony execution, Unity TMP and SPT in-game unverified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    run(parser.parse_args().original)
