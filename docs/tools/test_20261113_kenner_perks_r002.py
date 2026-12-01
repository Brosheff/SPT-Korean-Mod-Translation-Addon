#!/usr/bin/env python3
"""R002 source-anchored static guards; not a C# build or SPT runtime test."""
from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def zip_source(path: Path, suffix: str) -> str:
    with zipfile.ZipFile(path) as z:
        matches = [n for n in z.namelist() if n.endswith(suffix)]
        assert len(matches) == 1, f"Expected one {suffix}, got {matches}"
        return z.read(matches[0]).decode('utf-8-sig')


def check(perk_zip: Path, zombie_zip: Path):
    perk = zip_source(perk_zip, '/src/PerkPlugin.cs')
    zombie = zip_source(zombie_zip, '/src/ZombiesSoundPage.cs')
    f12 = json.loads((ROOT / 'config-ui/com.kennerz.perkbeverages.json').read_text(encoding='utf-8-sig'))
    settings = (ROOT / 'src/KennerZombiesSettingsHooks.cs').read_text(encoding='utf-8-sig')
    assert f12['plugin_guid'] == 'com.kennerz.perkbeverages'
    assert f12['mod_version'] == '0.1.0'
    assert '"com.kennerz.perkbeverages", "1. Volume", "PERK MACHINES"' in zombie
    assert 'private static List<Group> Groups()' in zombie
    assert 'if (_groups != null)' in zombie and 'return _groups;' in zombie
    assert 'Entry = e, Label = key, Help = e.Description?.Description ?? ""' in zombie
    assert 'foreach (Group g in groups)' in zombie
    assert 'GUI.Label(new Rect(12 * s, y + 4 * s, labelW, 26 * s), r.Label, _label);' in zombie
    assert 'new GUIContent(r.Help, r.Help)' in zombie
    assert 'r.Entry.Value = Mathf.Round(nv * 100f) / 100f' in zombie
    source = dict(re.findall(r'Config.Bind\(audio,\s*"([^"]+)",\s*[\d.]+f,\s*Volume\("([^"]+)"\)\)', perk))
    assert len(source) == 7, f'Volume source count changed: {len(source)}'
    f12rows = {entry['key']: entry for entry in f12['entries'] if entry['section'] == '1. Volume'}
    assert set(source) == set(f12rows), (set(source), set(f12rows))
    assert len({x['translation_display_name'] for x in f12rows.values()}) == 7
    assert all(any('\uac00' <= c <= '\ud7a3' for c in x['translation_display_name']) for x in f12rows.values())
    for key, desc in source.items():
        row = f12rows[key]
        assert row['source_display_name'] == key
        assert row['source_description'] == desc, key
        assert row['translation_display_name'] and row['translation_description'], key
    # Exact version and assembly guards of existing SPZombies implementation.
    assert 'AssemblyId = "Kennerz_ZM_Core"' in settings
    assert 'ModId = "com.kennerz.zmcore"' in settings
    assert '(string)ver.GetRawConstantValue() != "0.1.1"' in settings
    assert 'nameof(AfterSoundGroups)' in settings
    assert 'owner.Patch(soundGroups, postfix:' in settings
    assert 'GetNestedType("Group", BindingFlags.NonPublic)' in settings
    assert 'GetNestedType("Row", BindingFlags.NonPublic)' in settings
    assert 'typeof(ConfigEntry<float>)' in settings
    # Reconstruct from original ConfigEntry each redraw; do not overwrite config keys/values.
    assert 'entry.Definition.Section, PerkSection' in settings
    assert 'groupTitleField.GetValue(group)' in settings
    assert '"PERK MACHINES", StringComparison.Ordinal' in settings
    assert 'string key = entry.Definition.Key;' in settings
    assert 'string description = entry.Description?.Description ?? string.Empty;' in settings
    assert 'new ConfigUiSource' in settings
    assert 'plugin_guid = PerkGuid' in settings
    assert 'perkF12.Resolve(' in settings
    assert 'rowLabelField.SetValue(row, label);' in settings
    assert 'rowHelpField.SetValue(row, help);' in settings
    assert 'string label = translated?.display_name ?? key;' in settings
    assert 'string help = translated?.description ?? description;' in settings
    assert 'perkF12 = null;' in settings
    assert 'owner.Patch(sound, transpiler:' in settings  # preserve R005 Draw path
    assert 'GUI.HorizontalSlider' not in settings  # no changes to slider behavior
    # Category/source guards guarantee that unrelated mods, sections, and new upstream texts retain source.
    configloader = (ROOT / 'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8-sig')
    assert 'source.plugin_guid' in configloader
    assert 'x.section, source.section' in configloader
    assert 'x.key, source.key' in configloader
    assert 'entry.source_display_name, source.source_display_name' in configloader
    assert 'entry.source_description, source.source_description' in configloader
    assert 'LocaleText.Select(' in configloader
    # No extra general UI rows or F12 profile changes needed for this path.
    assert f12['categories'] == [
        {'source': '1. Volume', 'translation': '1. 음량'},
        {'source': '2. HUD', 'translation': '2. HUD'},
    ]
    print(f'PASS: source/consumer/guards: {len(source)} perk sound rows, display and tooltip, cached retranslate; slider untouched')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--perk', required=True, type=Path)
    ap.add_argument('--zombies', required=True, type=Path)
    args = ap.parse_args()
    check(args.perk, args.zombies)


if __name__ == '__main__':
    main()
