"""Independent source-to-data checks for SWAG + Donuts (source-only; not in-game)."""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SETTING_PATTERN = re.compile(
    r'new\s+Setting<[^>]+>\s*\(\s*"((?:\\.|[^"\\])*)"\s*,\s*'
    r'(?:"((?:\\.|[^"\\])*)"|(tooltipText))', re.S
)


def unescape(text):
    return text.replace('\\n', '\n').replace('\\"', '"').replace('\\t', '\t')


def wrap_description(text, width=50):
    if not text or len(text) <= width:
        return text
    result = []
    start = 0
    while start < len(text):
        end = min(start + width, len(text))
        if end < len(text) and text[end] != ' ':
            last_space = text.rfind(' ', start, end + 1)
            if last_space > start:
                end = last_space
        result.append(text[start:end].strip())
        start = end + 1
    return '\n'.join(result).strip()


def check(donuts: Path, swag: Path):
    ui = json.loads((ROOT / 'translations/SWAG + Donuts.json').read_text(encoding='utf-8-sig'))
    f12 = json.loads((ROOT / 'config-ui/com.dvize.Donuts.json').read_text(encoding='utf-8-sig'))
    assert ui['mod_name'] == 'SWAG + Donuts' and ui['mod_version'] == '4.0.4'
    assert f12['mod_version'] == '4.0.4' and f12['plugin_guid'] == 'com.dvize.Donuts'
    entries = ui['channels']['small_ui']
    assert len(entries) == len({row['source'] for row in entries})
    assert len(entries) == len({row['id'] for row in entries})
    sources = {row['source'] for row in entries}
    setting_source = (donuts / 'DefaultPluginVars.cs').read_text(encoding='utf-8-sig')
    settings = SETTING_PATTERN.findall(setting_source)
    assert len(settings) == 87, f'Unexpected upstream static Setting count: {len(settings)}'
    tooltips = [
        'Minimum distance (in meters) that bots should spawn away from the player (you).',
        'Maximum distance (in meters) that bots should spawn away from the player (you).\nIf set to 0 (zero), the maximum spawn distance is infinite.',
        'Distance (in meters) that bots should spawn away from other alive bots.',
    ]
    for i, (name, description, shared) in enumerate(settings):
        name = unescape(name)
        assert name in sources, f'Missing F9 setting name at index {i}: {name!r}'
        if shared:
            description = tooltips[0 if 29 <= i <= 38 else 1 if 40 <= i <= 49 else 2]
        else:
            description = unescape(description)
        description = wrap_description(description)
        assert description in sources, f'Missing wrapped tooltip for {name!r}: {description!r}'
    dynamic = (donuts / 'DonutsPlugin.cs').read_text(encoding='utf-8-sig')
    for label in ('PMC Raid Spawn Preset Selection', 'SCAV Raid Spawn Preset Selection',
                  'Select a preset to use when spawning as PMC', 'Select a preset to use when spawning as SCAV'):
        assert label in dynamic and label in sources
    assert '[BepInPlugin("com.dvize.Donuts", "Donuts", "4.0.4")]' in dynamic
    for file, key in [('ScenarioConfig.json', 'Name'), ('RandomScenarioConfig.json', 'RandomScenarioConfig')]:
        options = json.loads((donuts / file).read_text(encoding='utf-8-sig'))
        assert len(options) == (12 if key == 'Name' else 4)
        missing = [item[key] for item in options if item[key] not in sources]
        assert not missing, f'Unmapped display-only presets {missing}'
    wild_block = setting_source.split('private static readonly string[] _wildSpawnTypes =', 1)[1].split('];', 1)[0]
    wild = re.findall(r'"([^"]+)"', wild_block)
    assert len(wild) == 36
    missing_wild = [name for name in wild if name not in sources]
    assert not missing_wild, f'Unmapped wild spawn type display labels: {missing_wild}'
    for label in ('None', 'Default', 'Low', 'High', 'Max', 'Random', 'AsOnline', 'Disabled', 'SCAV'):
        assert label in sources
    assert (swag / 'ModMetadata.cs').read_text(encoding='utf-8-sig').find('new("5.0.1")') >= 0
    assert 'Key To Enable/Disable Config Interface' in dynamic
    assert f12['entries'][0]['key'] == 'Key To Enable/Disable Config Interface'
    hook = (ROOT / 'src/SwagDonutsUiHooks.cs').read_text(encoding='utf-8-sig')
    plugin = (ROOT / 'src/Plugin.cs').read_text(encoding='utf-8-sig')
    for required in ['PatchAssembly', 'DrawTranspiler', 'Content(string source, string tooltip)',
                     'nameof(BeforeNotification)', '"Donuts.PluginGUI.ImGUIToolkit"',
                     '"Donuts.Tools.DependencyCheckerPlugin"']:
        assert required in hook, required
    assert 'SwagDonutsUiHooks.Enable' in plugin and 'SwagDonutsUiHooks.Disable' in plugin
    # Literal-only transpilations cannot safely replace persistent option arrays.
    for forbidden in ('setting.Options[i] =', 'setting.Value = Display(', 'SettingOptions = Display('):
        assert forbidden not in hook
    print(f'PASS: {len(settings)} source static settings, 2 dynamic settings, 16 scenarios, '
          f'{len(wild)} spawn type values, {len(entries)} UI rules, F12 registration, source hook wiring')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--donuts', type=Path, required=True)
    parser.add_argument('--swag', type=Path, required=True)
    args = parser.parse_args()
    check(args.donuts, args.swag)
