"""Independent source-vs-R002 dynamic-F12 static audit; does not execute C# or SPT."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
GUID = 'com.hj.improvedtabui'


def run(original: Path) -> None:
    with ZipFile(original) as z:
        files = {n: z.read(n).decode('utf-8-sig') for n in (
            'Improved-Tab-UI-1.0.0/Client/Plugin.cs',
            'Improved-Tab-UI-1.0.0/Client/Config/TabSettings.cs',
            'Improved-Tab-UI-1.0.0/Client/Eft/InventoryTabs.cs',
            'Improved-Tab-UI-1.0.0/Client/Eft/TabRegistry.cs',
        )}
    plugin, cfg, tabs, reg = files.values()
    profile = json.loads((ROOT / 'config-ui/com.hj.improvedtabui.json').read_text())
    csharp = (ROOT / 'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8-sig')
    contract = (ROOT / 'build/RuntimeContracts/Program.cs').read_text()

    assert 'public const string PluginGuid = "' + GUID + '";' in plugin
    assert 'public const string PluginVersion = "1.0.0";' in plugin
    assert profile['plugin_guid'] == GUID and profile['mod_version'] == '1.0.0'
    assert len(profile['entries']) == 18 and len(profile['categories']) == 4
    assert len(profile['dynamic_tab_rules']) == 2
    sections = dict(re.findall(r'private const string (\w+_SECTION) = "([^"]+)"', plugin))
    expected = {}
    for field, section, raw in (
        ('Visible', 'VISIBILITY_SECTION', 'Shows this tab on the tab bar.'),
        ('Key', 'KEYS_SECTION', 'Opens this tab. Empty = no key.'),
    ):
        # These input texts/identities are extracted independently from the source.
        match = re.search(r'internal static ConfigEntry<[^>]+>\s+' + field +
                          r'\(string id, string name, int order\)\s*\{(.+?)\n        \}', cfg, re.S)
        assert match, field
        body = match.group(1)
        assert ('_config.Bind(_' + ('visibility' if field == 'Visible' else 'keys') +
                'Section, id,') in body
        assert 'Named("' + raw + '", id, name, order)' in body
        expected[sections[section]] = raw
    assert {row['section']: row['source_description'] for row in profile['dynamic_tab_rules']} == expected
    assert all(row['translation_description'].strip() for row in profile['dynamic_tab_rules'])
    assert all(row['source_mod_suffix'] == ' (mod)' and row['translation_mod_suffix'] == ' (모드)'
               for row in profile['dynamic_tab_rules'])

    # Non-translated internal identity, stock tab names, and dynamic label formation.
    assert 'return ModPrefix + CleanKey(tab.gameObject.name);' in tabs
    assert 'case "Gear":' in tabs and 'case "Tasks":' in tabs
    assert 'return InventoryTabs.IsVanilla(id) ? name : name + " (mod)";' in cfg
    assert 'TabSettings.Visible(id, name, sequence)' in reg
    assert 'TabSettings.Key(id, name, sequence)' in reg
    assert 'TabSettings.Rename(tab.Id, tab.DisplayName)' in reg
    assert '((ConfigurationManagerAttributes)entry.Description.Tags[0]).DispName = Label(id, name);' in cfg

    # Verify the production C# path, not just the JSON data. These are static
    # structural assertions and do not imply run-time Harmony/GUI success.
    assert 'ResolveImprovedTabDynamic(source, profile, result);' in csharp
    assert 'string.Equals(source.plugin_guid, ImprovedTabGuid, StringComparison.OrdinalIgnoreCase)' in csharp
    assert 'ImprovedTabVanillaIds.Contains(source.key)' in csharp
    assert 'source.key.StartsWith(ImprovedTabModIdPrefix, StringComparison.Ordinal)' in csharp
    assert 'string.Equals(row.section, source.section, StringComparison.Ordinal)' in csharp
    assert 'string.Equals(row.source_description, source.source_description, StringComparison.Ordinal)' in csharp
    assert 'source.source_display_name.EndsWith(row.source_mod_suffix, StringComparison.Ordinal)' in csharp
    assert 'result.description = LocaleText.Select(source.source_description, row.translation_description);' in csharp
    assert 'result.display_name = LocaleText.Select(source.source_display_name,' in csharp
    assert 'public List<ConfigUiDynamicTabRule> dynamic_tab_rules' in csharp
    assert 'profile.dynamic_tab_rules.Count > 2' in csharp
    assert 'private static void ImprovedTabDynamicF12(string project)' in contract
    assert 'ImprovedTabDynamicF12(Path.GetFullPath(args[0]));' in contract
    assert 'Changed upstream description' in contract
    assert 'foreign plugin cannot receive dynamic translation' in contract
    assert 'foreign tab internal key unmodified' in contract
    assert all('translation_display_name_bilingual' not in r for r in profile['entries'])
    assert all('source_description' in r and 'source_display_name' in r for r in profile['entries'])
    print('PASS: original TabSettings.Bind/Label/Rename and InventoryTabs IDs matched to 2 config-ui dynamic rules')
    print('PASS: static C# scoped GUID/section/description/tab ID/suffix guards, exact-entry priority, runtime contracts declared')
    print('LIMIT: C# contract tests are not executed by this Python test; F12 UI/game behavior unverified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    run(parser.parse_args().original)
