#!/usr/bin/env python3
"""Reaudit Perk Beverages 0.1.0 output-source contracts, R003 preservation and two semantic corrections.

Source-only regression check. Does NOT compile C#, execute Harmony or inspect the game.
"""
from __future__ import annotations
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def file_in_zip(zip_path: Path, suffix: str) -> str:
    with zipfile.ZipFile(zip_path) as archive:
        found = [n for n in archive.namelist() if n.endswith(suffix)]
        assert len(found) == 1, (suffix, found)
        return archive.read(found[0]).decode('utf-8-sig')


def check(original: Path, zombies: Path, previous: Path):
    mod = file_in_zip(original, '/src/PerkPlugin.cs')
    items = file_in_zip(original, '/server/PerkItems.cs')
    server = file_in_zip(original, '/server/PerkServer.cs')
    release = file_in_zip(original, '/src/ReleaseMenu.cs')
    machine = file_in_zip(original, '/src/PerkMachine.cs')
    zsound = file_in_zip(zombies, '/src/ZombiesSoundPage.cs')
    settings = (ROOT / 'src/KennerZombiesSettingsHooks.cs').read_text(encoding='utf-8-sig')
    locale = json.loads((ROOT / 'translations/Dr Ks Perk Beverages.json').read_text(encoding='utf-8-sig'))
    f12 = json.loads((ROOT / 'config-ui/com.kennerz.perkbeverages.json').read_text(encoding='utf-8-sig'))
    old_locale = json.loads(file_in_zip(previous, 'translations/Dr Ks Perk Beverages.json'))
    old_f12 = json.loads(file_in_zip(previous, 'config-ui/com.kennerz.perkbeverages.json'))

    assert locale['mod_id'] == f12['plugin_guid'] == 'com.kennerz.perkbeverages'
    assert locale['mod_version'] == f12['mod_version'] == '0.1.0'
    assert 'PluginVersion = "0.1.0"' in mod and 'new("0.1.0")' in server
    assert 'Locales = new Dictionary<string, LocaleDetails>' in items and '["en"]' in items
    rows = locale['channels']['locale']
    assert len(rows) == 27 and len({r['key'] for r in rows}) == 27
    assert rows[0]['match_mode'] == 'exact' and all(r['seed_missing'] is True for r in rows)
    # Reconstruct runtime English from the server's generator, rather than using the previous translated data.
    matches = re.findall(r'Make\("(\d{2})", "([^"\\]+)", "([^"\\]+)", "([^"\\]+)", "([^"\\]+)", "((?:\\.|[^"\\])*)"\)', items)
    assert len(matches) == 9
    keys = {}
    for nn, id_, name, short, background, raw_slogan in matches:
        slogan = json.loads('"' + raw_slogan + '"')
        prefix = '6a7f9e4b0c0a115000000b' + nn
        keys[prefix+' Name'] = name
        keys[prefix+' ShortName'] = short
        keys[prefix+' Description'] = f"A bottle of {name} from Dr K's Perk Beverages. {slogan} Best enjoyed cold, straight from the machine."
    assert {r['key']: r['source'] for r in rows} == keys
    assert all(r['translation'] and not r['translation'].startswith('[') and '\n(Dr K\'s Perk Beverages)' not in r['translation'] for r in rows)
    assert all(r['translation'].endswith('습니다.') for r in rows if r['key'].endswith(' Description'))
    assert 'LocaleDisplayRules.Select' in (ROOT/'src/ClientLocaleModOverlay.cs').read_text(encoding='utf-8')
    assert 'ItemDescription' in (ROOT/'src/LocaleDisplayRules.cs').read_text(encoding='utf-8')

    # F12 source guard is checked from ten actual registration expressions (7 simple volumes, 3 multiline HUD).
    orig_entries = {}
    for m in re.finditer(r'Config.Bind\((audio|hud), "([^"]+)",[^;]+?\b(?:Volume|Tuning)\(\s*"((?:\\.|[^"\\])*)"', mod, re.S):
        section = {'audio':'1. Volume','hud':'2. HUD'}[m[1]]
        orig_entries[(section,m[2])] = json.loads('"'+m[3]+'"')
    assert len(orig_entries) == 10
    translated_entries = {(r['section'],r['key']):r for r in f12['entries']}
    assert set(orig_entries) == set(translated_entries)
    assert len(f12['categories']) == 2 and len(translated_entries) == 10
    for (section,key), source_desc in orig_entries.items():
        rule=translated_entries[section,key]
        assert rule['source_display_name']==key and rule['source_description']==source_desc
        assert rule['translation_display_name'] and rule['translation_description']
        assert not rule['values']
    assert 'd.Section == "1. Volume" || d.Section == "2. HUD"' in mod
    assert '#if RELEASE' in release and 'DefineConstants' in file_in_zip(original, '/src/PerkBeverages.csproj')
    assert 'private const bool HideoutTestMachines = false;' in mod
    assert 'if (HideoutTestMachines && inHideout' in mod
    assert 'yield return ("No power", null);' in machine
    assert 'AppendErrorToOutput(output, "Not enough funds.")' in server

    # The existing 7 rows are translated only at the SPZombies sound page's final display stage.
    assert '"com.kennerz.perkbeverages", "1. Volume", "PERK MACHINES"' in zsound
    assert 'r.Entry.Value = Mathf.Round(nv * 100f) / 100f' in zsound
    assert 'nameof(AfterSoundGroups)' in settings and 'rowLabelField.SetValue(row, label)' in settings and 'rowHelpField.SetValue(row, help)' in settings
    assert 'entry.Definition.Key' in settings and 'entry.Description?.Description' in settings
    assert 'string label = translated?.display_name ?? key;' in settings
    assert 'string help = translated?.description ?? description;' in settings
    assert 'if (!enabled || perkF12 == null' in settings

    # Two pinpoint semantic corrections; all original identifiers/English and other translation rows remain byte-value unchanged.
    old_rows={r['key']:r for r in old_locale['channels']['locale']}
    new_rows={r['key']:r for r in rows}
    item_changes=[]
    for key, current in new_rows.items():
        for field in set(current)|set(old_rows[key]):
            if current.get(field)!=old_rows[key].get(field): item_changes.append((key,field,old_rows[key].get(field),current.get(field)))
    assert len(item_changes)==1, item_changes
    assert item_changes[0][0].endswith('b02 Description') and item_changes[0][1]=='translation'
    assert '행동은 더 재빠르게' in item_changes[0][3]
    old_configs={(r['section'],r['key']):r for r in old_f12['entries']}
    changed=[]
    for key, rule in translated_entries.items():
        for field in set(rule)|set(old_configs[key]):
            if rule.get(field)!=old_configs[key].get(field): changed.append((key,field,old_configs[key].get(field),rule.get(field)))
    assert len(changed)==1, changed
    assert changed[0][0]==('1. Volume','Purchase') and changed[0][1]=='translation_description'
    assert '계산대 효과음' in changed[0][3]
    assert {k:v for k,v in locale.items() if k!='channels'}=={k:v for k,v in old_locale.items() if k!='channels'}
    assert {k:v for k,v in f12.items() if k!='entries'}=={k:v for k,v in old_f12.items() if k!='entries'}
    print('PASS: 9 original server item definitions -> 27 exact locale/source keys; 10 active release F12 entries; 7 shared SOUND rows')
    print('PASS: original identifiers/English and all unrelated translations preserved; exactly two semantic fixes')
    print('CONDITIONAL: RELEASE compiler flag hides tuning/debug; dev builds can expose additional settings')
    print('NOT TESTED: C# execution, server final raw locale, Harmony in SPT, fonts, actual GUI')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path,required=True)
    p.add_argument('--zombies',type=Path,required=True)
    p.add_argument('--previous',type=Path,required=True)
    args=p.parse_args()
    check(args.original,args.zombies,args.previous)
