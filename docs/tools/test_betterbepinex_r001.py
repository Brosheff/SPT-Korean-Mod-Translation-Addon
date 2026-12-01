"""Source-bound, static regression tests for BetterBepInEx 1.0.4 round one.

Usage: python -B docs/tools/test_betterbepinex_r001.py --original /path/BetterBepInEx-1.0.4.zip
Does not run Unity, Harmony, ConfigManager, or game rendering.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUID = 'com.mybutthasarash.betterbepinex'


def config_rows(source):
    rows = []
    for m in re.finditer(r'\b(\w+)\s*=\s*Config\.Bind\(', source):
        i, depth, quote, escaped = m.end(), 1, False, False
        while i < len(source) and depth:
            c = source[i]
            if quote:
                if escaped:
                    escaped = False
                elif c == '\\':
                    escaped = True
                elif c == '"':
                    quote = False
            else:
                if c == '"':
                    quote = True
                elif c == '(':
                    depth += 1
                elif c == ')':
                    depth -= 1
            i += 1
        assert depth == 0, m.group(1)
        strings = [json.loads(x) for x in re.findall(r'"(?:\\.|[^"\\])*"', source[m.end():i - 1])]
        description = ''.join(strings[2:])
        if m.group(1) == 'FontChoice':
            description = description.replace('BepInEx\\config\\.cfg.',
                                              'BepInEx\\config\\' + GUID + '.cfg.')
        rows.append((m.group(1), strings[0], strings[1], description))
    return rows


def enum_descriptions(source):
    return re.findall(r'\[(?:System\.ComponentModel\.)?Description\("([^"]+)"\)\]', source)


def test(original):
    with zipfile.ZipFile(original) as z:
        files = {n: z.read(n).decode('utf-8-sig') for n in z.namelist() if n.endswith('.cs')}
    plugin = next(v for k, v in files.items() if k.endswith('/BetterBepInExPlugin.cs'))
    skin = next(v for k, v in files.items() if k.endswith('/Skin.cs'))
    menu = next(v for k, v in files.items() if k.endswith('/MenuWindow.Mods.cs'))
    model = next(v for k, v in files.items() if k.endswith('/SettingsModel.cs'))
    rows = config_rows(plugin)
    profile = json.loads((ROOT / 'config-ui' / (GUID + '.json')).read_text(encoding='utf-8'))
    by_key = {(section, key): (var, desc) for var, section, key, desc in rows}
    assert len(rows) == 21 and len(by_key) == 21
    assert profile['plugin_guid'] == GUID and profile['mod_version'] == '1.0.4'
    assert len(profile['categories']) == 3
    assert [x['source'] for x in profile['categories']] == ['General', 'Look', 'Mods list']
    assert len(profile['entries']) == 17
    assert len({(x['section'], x['key']) for x in profile['entries']}) == 17
    hidden = {'WindowRect', 'Favorites', 'LastPage', 'RecentMods'}
    assert hidden == {r[0] for r in rows if (r[1],r[2]) not in {(x['section'],x['key']) for x in profile['entries']}}
    for x in profile['entries']:
        source_var, source_desc = by_key[(x['section'], x['key'])]
        assert x['source_display_name'] == x['key'], source_var
        assert x['source_description'] == source_desc, source_var
        assert x['translation_display_name'].strip() and x['translation_description'].strip()
        assert not any('_bilingual' in k for k in x)
    # Rendered labels from Description attributes, NOT C# enum names.
    value_maps = {x['key']: [v['source'] for v in x['values']] for x in profile['entries']}
    assert value_maps['Theme'] == enum_descriptions(skin)[:5]
    assert value_maps['Sort mods by'] == enum_descriptions(menu)[:5]
    assert value_maps['Font'] == enum_descriptions(skin)[5:7]
    assert sum(len(x['values']) for x in profile['entries']) == 12
    # Confirm original UI consumer and its separate storage/GUI copies.
    for token in ['public GUIContent Name;', 'public GUIContent NamePlain;',
                  'public string Haystack;', 'public object[] Options;',
                  'public GUIContent[] OptionLabels;', 'public void Build(',
                  'private Row MakeRow(', 'row.Haystack = SearchQuery.Haystack(']:
        assert token in model, token
    hooks = (ROOT/'src/BetterBepInExF12Hooks.cs').read_text(encoding='utf-8')
    addon = (ROOT/'src/Plugin.cs').read_text(encoding='utf-8')
    for token in ['ModelTypeName = "BetterBepInEx.SettingsModel"',
                  'SupportedVersion = "1.0.4"', 'nameof(AfterModelBuild)',
                  'LocaleMode.IsKoreanMode()', 'profiles.Resolve(source)',
                  'profiles.ResolveValue(source, options.GetValue(i), label.text)',
                  'RebuildModel', 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad',
                  'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad']:
        assert token in hooks, token
    for token in ['BetterBepInExF12Hooks.Enable(', 'BetterBepInExF12Hooks.RefreshLanguage()',
                  'BetterBepInExF12Hooks.Disable()']:
        assert token in addon, token
    # The written GUI members are read-only surfaces; underlying ConfigEntry must never change.
    for forbidden in ['ConfigEntry.Value =', 'Setting.Set(', 'Entry.Set(', 'ConfigDefinition =',
                      'Set(setting,', 'Set(entry,', 'Set(definition,', 'Set(page, "Guid"']:
        assert forbidden not in hooks, forbidden
    # The existing translation profiles must still be available to the SAME lookup.
    assert 'ConfigManagerProfiles data' in hooks and 'profiles = data;' in hooks
    assert (ROOT/'config-ui/com.sage.advancedmovement.json').is_file()
    print('OK: BetterBepInEx R001 21 upstream config bindings, 17 translated entries, 3 categories,')
    print('    12 enum/list display values, guarded model hook, original setting storage untouched (static only).')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--original', type=Path, required=True)
    test(p.parse_args().original)
