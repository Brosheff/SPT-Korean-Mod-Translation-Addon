#!/usr/bin/env python3
"""R006 independent display/refresh boundary contracts (static source inspection only).

This is deliberately NOT a BepInEx/Unity execution harness. It fails when the
examined upstream/overlay contract changes, and records runtime unknowns.
"""
import argparse
import collections
import csv
import hashlib
import json
import pathlib
import re
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
GUID = 'com.hj.improvedtabui'
ORIGINAL_SHA = 'd4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e'


def check(predicate, message):
    if not predicate:
        raise AssertionError(message)


def extract_block(text, first, last):
    start = text.find(first)
    check(start != -1, f'missing source marker: {first}')
    end = text.find(last, start + len(first))
    check(end != -1, f'missing ending marker: {last}')
    return text[start:end]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', required=True)
    args = parser.parse_args()
    raw = pathlib.Path(args.original)
    check(hashlib.sha256(raw.read_bytes()).hexdigest() == ORIGINAL_SHA,
          'source original ZIP differs from previously verified 1.0.0')
    with zipfile.ZipFile(raw) as z:
        members = [n for n in z.namelist() if n.startswith('Improved-Tab-UI-1.0.0/') and not n.endswith('/')]
        check(len(members) == 39, f'expected complete upstream file set, got {len(members)}')
        def upstream(filename):
            return z.read('Improved-Tab-UI-1.0.0/Client/' + filename).decode('utf-8-sig')
        inventory = upstream('Eft/InventoryTabs.cs')
        registry = upstream('Eft/TabRegistry.cs')
        settings = upstream('Config/TabSettings.cs')
        tab = upstream('Eft/InventoryTab.cs')
        quick = upstream('UI/QuickAccess.cs')
        navigator = upstream('UI/NavigatorRow.cs')
        radial = upstream('UI/RadialMenu.cs')
        wheel = upstream('UI/WheelEditor.cs')
        plugin = upstream('Plugin.cs')

    addon_profiles = (ROOT / 'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8-sig')
    addon_gui = (ROOT / 'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8-sig')
    addon_itu = (ROOT / 'src/ImprovedTabUiHooks.cs').read_text(encoding='utf-8-sig')
    profile = json.loads((ROOT / 'config-ui/com.hj.improvedtabui.json').read_text(encoding='utf-8-sig'))

    # Source → field consumer chain, not merely a search for familiar English.
    stable = extract_block(inventory, 'internal static string StableId(', 'internal static bool IsVanilla(')
    display = extract_block(inventory, 'internal static string DisplayName(', 'private static string Clean(')
    check('key.Value == EInventoryTab.Notes ? "Tasks" : key.Value.ToString()' in stable,
          'vanilla stable identity changed')
    check('return ModPrefix + CleanKey(tab.gameObject.name);' in stable,
          'foreign stable identity changed')
    check(display.index('LocalizedText localized =') < display.index('TextMeshProUGUI label =') < display.index('return text.Length == 0 ? fallback : text;'),
          'locale → TMP → stable-id fallback order changed')
    check('translated != localized.localizationKey' in display and
          'clean.Length > 0' in display, 'localized key guard missing')
    check('return "Unnamed";' in inventory, 'empty upstream name ID behavior changed')
    check('InventoryTabs.DisplayName(tab, id)' in registry and
          'InventoryTabs.DisplayName(tab.Tab, tab.Id)' in registry,
          'registry initial+refresh display lookups differ')
    check('TabSettings.Rename(tab.Id, tab.DisplayName)' in registry,
          'refresh no longer changes F12 display metadata')
    check('_name.text = _tab.DisplayName' in navigator and
          '.DisplayName' in radial and '.DisplayName' in wheel,
          'downstream UI output consumers changed')
    check('internal string DisplayName' in tab or 'public string DisplayName' in tab,
          'tab display name property no longer available')

    # F12: the two verified sections and descriptions are exact, not guessed.
    check(profile['plugin_guid'] == GUID and profile['mod_version'] == '1.0.0',
          'profile identity/version changed')
    check(len(profile['entries']) == 18 and len(profile['categories']) == 4,
          'fixed UI translation layout changed')
    dynamic = {row['section']: row for row in profile['dynamic_tab_rules']}
    required = {
        '2. Tab Visibility': ('Shows this tab on the tab bar.', '탭 바에 이 탭을 표시합니다.'),
        '3. Tab Keys': ('Opens this tab. Empty = no key.', '이 탭을 엽니다. 비워 두면 단축키를 사용하지 않습니다.'),
    }
    check(set(dynamic) == set(required), 'dynamic F12 section coverage changed')
    for section, (english, korean) in required.items():
        row = dynamic[section]
        check(row['source_description'] == english and
              row['translation_description'] == korean and
              row['source_mod_suffix'] == ' (mod)' and
              row['translation_mod_suffix'] == ' (모드)',
              f'dynamic contract altered: {section}')
        check(english in settings, f'upstream Bind description changed: {section}')
    check('entry = _config.Bind(_visibilitySection, id,' in settings and
          'entry = _config.Bind(_keysSection, id,' in settings,
          'upstream persists dynamic ID differently')
    check('DispName = Label(id, name)' in settings and
          'InventoryTabs.IsVanilla(id) ? name : name + " (mod)"' in settings,
          'source display label building changed')
    check('entry.Description.Tags[0]' in settings,
          'upstream rename metadata access changed')

    dynamic_source = extract_block(addon_profiles,
          'private static void ResolveImprovedTabDynamic(', 'internal string ResolveValue(')
    check('string.Equals(source.plugin_guid, ImprovedTabGuid, StringComparison.OrdinalIgnoreCase)' in dynamic_source,
          'addon plugin identity guard missing')
    check('source.key.StartsWith(ImprovedTabModIdPrefix, StringComparison.Ordinal)' in dynamic_source,
          'addon external tab ID guard missing')
    check('ImprovedTabVanillaIds.Contains(source.key)' in dynamic_source,
          'addon vanilla stable ID guard missing')
    check('string.Equals(row.section, source.section, StringComparison.Ordinal)' in dynamic_source and
          'string.Equals(row.source_description, source.source_description, StringComparison.Ordinal)' in dynamic_source,
          'addon exact source section/description guards missing')
    check('source.source_display_name.EndsWith(row.source_mod_suffix, StringComparison.Ordinal)' in dynamic_source,
          'addon external suffix guard missing')
    check('result.display_name = LocaleText.Select(source.source_display_name,' in dynamic_source and
          'result.description = LocaleText.Select(source.source_description,' in dynamic_source,
          'addon must change only display result, preserving ID/value')

    # Explicit boundary: original UI objects are cached at the first inspection.
    check('UiText.OnLanguageChanged(OnLanguageChanged)' in quick and
          'Registry.RefreshNames()' in quick and
          'LanguageChanged?.Invoke()' in quick,
          'source locale refresh callback path changed')
    check('RefreshLanguage()' in addon_gui and
          'GetMethod("BuildSettingList"' in addon_gui,
          'addon manager locale refresh rebuild missing')
    check('ConditionalWeakTable<object, OriginalDisplayState>' in addon_gui and
          'originals.GetValue(setting, CaptureOriginalDisplayState)' in addon_gui,
          'addon first-capture cache identity changed; runtime risks must be reassessed')
    check('if (!korean)' in addon_gui and
          'SetStringMember(setting, "DispName", original.displayName)' in addon_gui and
          'SetStringMember(setting, "Description", original.description)' in addon_gui,
          'English source restoration path changed')
    check('ReadMember(entry, "Definition")' in addon_gui and
          'ReadMember(definition, "Key")' in addon_gui,
          'addon F12 identification must read stable config key')
    check('Translated' not in settings and 'ConfigFile' in settings,
          'upstream source looks unexpectedly modified')
    check('AfterHeader' in addon_itu and 'AfterGet' in addon_itu,
          'existing R003 own-UI coverage changed')

    # Verify previous R005 audit retained all eleven source occurrence IDs.
    with (ROOT / 'docs/records/work-history/Improved-Tab-UI-1.0.0/R005/R005-candidate-resolution.csv').open(
        encoding='utf-8-sig', newline='') as handle:
        eleven = list(csv.DictReader(handle))
    check(len(eleven) == 11 and len({r['id'] for r in eleven}) == 11,
          'R005 unresolved candidate occurrence audit changed')
    counts = collections.Counter(r['r005_status'] for r in eleven)
    check(counts == {'non_target': 8, 'blocked': 3},
          'R005 fallback/non-output classification unexpectedly changed')
    check('public const string PluginVersion = "1.0.0"' in plugin or
          'private const string PluginVersion = "1.0.0"' in plugin,
          'source plugin version changed')

    print('PASS: original 39 files and immutable 1.0.0 hash; initial/refresh display supply to UI consumers')
    print('PASS: 18 fixed + 2 dynamic F12 configurations, scoped GUID/section/exact English/ID/suffix guards')
    print('PASS: language-refresh and metadata-capture/English-restoration source paths; R005 8+3 classification')
    print('LIMIT: no external Configuration Manager DLL matched to game build, C# compilation, or SPT runtime')


if __name__ == '__main__':
    main()
