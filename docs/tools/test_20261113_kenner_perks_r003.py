#!/usr/bin/env python3
"""R003 source-anchored output-path audit for Perk Beverages 0.1.0 and SPZombies 0.1.1.

This is a static guard only. It does not compile C#, run Harmony, or inspect in-game text.
"""
from __future__ import annotations

import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def read_zip(path: Path, suffix: str) -> str:
    with zipfile.ZipFile(path) as archive:
        paths = [x for x in archive.namelist() if x.endswith(suffix)]
        assert len(paths) == 1, (suffix, paths)
        return archive.read(paths[0]).decode('utf-8-sig')


def test(perk_zip: Path, zombie_zip: Path) -> None:
    pplugin = read_zip(perk_zip, '/src/PerkPlugin.cs')
    pmachine = read_zip(perk_zip, '/src/PerkMachine.cs')
    pinter = read_zip(perk_zip, '/src/PerkInteraction.cs')
    phud = read_zip(perk_zip, '/src/PerkHud.cs')
    pitems = read_zip(perk_zip, '/server/PerkItems.cs')
    pserver = read_zip(perk_zip, '/server/PerkServer.cs')
    zperks = read_zip(zombie_zip, '/src/ZombiesPerks.cs')
    zhud = read_zip(zombie_zip, '/src/ZombiesHud.cs')
    zsound = read_zip(zombie_zip, '/src/ZombiesSoundPage.cs')
    zinteraction = read_zip(zombie_zip, '/src/ZombiesInteraction.cs')
    gamemode = (ROOT / 'src/KennerZombiesGameHooks.cs').read_text(encoding='utf-8')
    settings = (ROOT / 'src/KennerZombiesSettingsHooks.cs').read_text(encoding='utf-8')
    perks = json.loads((ROOT / 'translations/Dr Ks Perk Beverages.json').read_text(encoding='utf-8'))
    zombies = json.loads((ROOT / 'translations/Dr Ks SPZombies.json').read_text(encoding='utf-8'))
    f12 = json.loads((ROOT / 'config-ui/com.kennerz.perkbeverages.json').read_text(encoding='utf-8'))

    # Independent active-path audit: the Perk mod's hideout machine is NOT instantiated in this release.
    assert 'private const bool HideoutTestMachines = false;' in pplugin
    assert 'if (HideoutTestMachines && inHideout' in pplugin
    assert len(re.findall(r'\bSpawnAll\(\s*\)', pplugin)) == 2  # definition + inactive call
    assert 'go.AddComponent<PerkMachine>()' in pplugin
    assert 'PerkPlugin.Warn(!done ?' in pmachine
    assert 'PerkPlugin.Instance.StartCoroutine(BuyRoutine())' in pmachine
    assert 'options.Select(o => new InteractionAction' in pinter
    assert 'Name = o.name' in pinter
    assert 'GUI.DrawTexture(' in phud
    assert 'GUI.Label(' not in phud and 'GUILayout.' not in phud
    assert 'PerkBuy' in pserver and 'AppendErrorToOutput(output,' in pserver
    for source in [
        'That machine sells nothing.',
        'No room in your pockets, rig or backpack for the bottle.',
        'Not enough funds.',
    ]:
        assert source in pserver
    # Client PerkBuy operation originates from inactive hideout machine, not from zombie match.
    with zipfile.ZipFile(perk_zip) as archive:
        runtime_cs = [x for x in archive.namelist() if re.search(r'/(src|server)/[^/]+\.cs$', x)]
        matches = [x for x in runtime_cs if 'PerkBuy' in archive.read(x).decode('utf-8-sig')]
    assert {x.rsplit('/', 1)[1] for x in matches} == {'PerkMachine.cs', 'PerkServer.cs'}
    assert 'class PerkMachineBuy' in zperks
    assert 'ZombiesMatch.Spend(_perk.Price)' in zperks
    assert 'yield return ($"Buy {_perk.Name} ({_perk.Price})"' in zperks
    assert 'PerkBuy' not in zperks
    assert 'void Rebuild(List<(string name, Action action)> options)' in zinteraction
    assert 'ZombiesHud.DrawActions' in read_zip(zombie_zip, '/src/ZombiesMatch.cs')
    assert 'Prompt("Press", key, To(text), price,' in zhud
    assert 'Prompt(null, null, text, price,' in zhud
    assert 'var (text, price) = Split(name);' in zhud
    assert 'owner.Patch(prompt, prefix:' in gamemode
    assert 'nameof(BeforePrompt)' in gamemode
    assert '__0 = T(__0);' in gamemode and '__2 = T(__2);' in gamemode
    assert 'private const string ModId = "com.kennerz.zmcore"' in gamemode
    assert '(string)ver.GetRawConstantValue() != "0.1.1"' in gamemode

    # 8 zombie perks (Quick Revive handled separately), 5 variations each:
    # each literal is consumed at final draw-time by the existing R003 prompt hook.
    names = re.findall(r'new Perk \{ Id = "[a-z]+", Name = "([^"\n]+)", Price = \d+ \}', zperks)
    assert len(names) == 8 and len(set(names)) == 8
    rules = {r['source']: r for r in zombies['channels']['small_ui']}
    expected = 0
    for name in names:
        for source in (name, 'Buy ' + name, 'to buy ' + name,
                       name + ' (needs the power)', name + ' (you have it)',
                       name + ' ({count} perks at most)'):
            assert source in rules, f'visible zombie perk prompt missed: {source!r}'
            row = rules[source]
            assert row['translation'] and any('\uac00' <= c <= '\ud7a3' for c in row['translation'])
            assert row['match_mode'] == ('template' if '{count}' in source else 'exact')
            expected += 1
    for source in ('Quick Revive', 'Buy Quick Revive', 'to buy Quick Revive',
                   'Quick Revive (needs the power)', 'Quick Revive (you have it)',
                   'Quick Revive (none left)'):
        assert source in rules, source
    assert expected == 48

    # Item locale + both F12 and the SPZombies SOUND tab consumers remain connected.
    assert len(perks['channels']['locale']) == 27
    assert all(row.get('seed_missing') is True for row in perks['channels']['locale'])
    assert len(f12['entries']) == 10
    assert len([x for x in f12['entries'] if x['section'] == '1. Volume']) == 7
    assert '"com.kennerz.perkbeverages", "1. Volume", "PERK MACHINES"' in zsound
    assert 'Entry = e, Label = key, Help = e.Description?.Description ?? ""' in zsound
    assert 'r.Entry.Value = Mathf.Round(nv * 100f) / 100f' in zsound
    assert 'owner.Patch(soundGroups, postfix:' in settings
    assert 'nameof(AfterSoundGroups)' in settings
    assert 'string key = entry.Definition.Key;' in settings
    assert 'entry.Description?.Description ?? string.Empty' in settings
    assert 'perkF12.Resolve(' in settings
    assert 'rowLabelField.SetValue(row, label)' in settings
    assert 'rowHelpField.SetValue(row, help)' in settings
    assert '"PERK MACHINES", StringComparison.Ordinal' in settings
    # The server creates ONLY its nine bottles' English locales; no extra localization files.
    assert 'Locales = new Dictionary<string, LocaleDetails>' in pitems
    assert '["en"] = new()' in pitems
    with zipfile.ZipFile(perk_zip) as archive:
        extra = [x for x in archive.namelist() if x.lower().endswith(('.json', '.xml', '.txt')) and
                 re.search(r'/(src|server)/', x)]
    assert not extra, f'new runtime locale resource requires review: {extra}'
    print('PASS: 16 runtime C# files reviewed by source/consumer classification; active 27 locale, 10 F12, 7 shared SOUND, 48 perk prompt variants + 6 Quick Revive checked')
    print('SCOPE: inactive hideout interaction/PerkBuy errors and debug helpers excluded; runtime/font/texture text unverified')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--perk', type=Path, required=True)
    ap.add_argument('--zombies', type=Path, required=True)
    args = ap.parse_args()
    test(args.perk, args.zombies)
