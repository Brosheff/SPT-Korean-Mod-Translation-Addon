"""Static contract audit for Dr K's SPZombies 0.1.1 R001.

Run from project root with --mod path. This validates source anchors and profile/hook
wiring, NOT C# compilation, Harmony IL installation, in-game glyphs, or clicks.
"""
import argparse
import json
import pathlib
import re
import hashlib

parser = argparse.ArgumentParser()
parser.add_argument('--mod', required=True, type=pathlib.Path)
args = parser.parse_args()
root = pathlib.Path(__file__).resolve().parents[2]
mod = args.mod
src = {n: (mod / 'src' / (n + '.cs')).read_text(encoding='utf-8-sig')
       for n in ('ZombiesPlugin','ZombiesFrontEnd','ZombiesUi','ZombiesMapSelect','ZombiesMainMenu','ZombiesMaps')}
profile = json.loads((root / 'translations/Dr Ks SPZombies.json').read_text(encoding='utf-8'))
hooks = (root / 'src/KennerZombiesMenuHooks.cs').read_text(encoding='utf-8')
plugin = (root / 'src/Plugin.cs').read_text(encoding='utf-8')
assert profile['mod_id'] == 'com.kennerz.zmcore'
assert profile['mod_version'] == '0.1.1'
assert 'PluginGuid = "com.kennerz.zmcore"' in src['ZombiesPlugin']
assert 'PluginVersion = "0.1.1"' in src['ZombiesPlugin']
assert '<AssemblyName>Kennerz_ZM_Core</AssemblyName>' in (mod / 'src/KennerZombies.csproj').read_text()
rows = [r for r in profile['channels']['small_ui'] if r['id'].startswith('zm_r001_')]
assert len(rows) == 16, len(rows)
assert len({r['source'] for r in rows}) == len(rows)
assert len({r['id'] for r in rows}) == len(rows)
assert all(r['match_mode'] == 'exact' and r['translation'] for r in rows)
expected = {
  'SOLO':('ZombiesFrontEnd','"Solo"'),
  'CREATE LOBBY':('ZombiesFrontEnd','"Create lobby"'),
  'CUSTOMISE':('ZombiesFrontEnd','"Customise"'),
  'MATCH REPORT':('ZombiesFrontEnd','"Match report"'),
  'STATISTICS':('ZombiesFrontEnd','"Statistics"'),
  'GAME SETTINGS':('ZombiesFrontEnd','"Game settings"'),
  'ZOMBIES SETTINGS':('ZombiesFrontEnd','"Zombies settings"'),
  'EXIT ZOMBIES MODE':('ZombiesFrontEnd','"Exit zombies mode"'),
  'GAME MODE':('ZombiesFrontEnd','"GAME MODE"'),
  'ZOMBIES MODE':('ZombiesMapSelect','"ZOMBIES MODE"'),
  'PLAY ZOMBIES':('ZombiesMainMenu','"PLAY ZOMBIES"'),
  'CHANGE MAP':('ZombiesFrontEnd','"CHANGE MAP"'),
  "More maps show here as they're installed.":('ZombiesFrontEnd', '"More maps show here as they\'re installed."'),
  'BACK':('ZombiesFrontEnd','"Back"'),
  'EXFIL':('ZombiesMapSelect','"EXFIL"'),
  'ROUND BASED':('ZombiesMapSelect','"ROUND BASED"'),
}
assert set(expected) == {r['source'] for r in rows}
for source, (file, code) in expected.items():
    assert code in src[file], (source, file)
assert '(label ?? "").ToUpperInvariant()' in src['ZombiesUi'], 'Button label case requires exact uppercase'
assert 'dropdown.Show(new[] { "NORMAL", "ZOMBIES" })' in src['ZombiesMapSelect'], 'legacy dropdown exists'
assert '__instance.transform.Find(DropdownName)?.gameObject.SetActive(false);' in src['ZombiesMainMenu'], 'legacy dropdown must remain hidden'
assert 'var items = new (string label, Action click)[]' in src['ZombiesFrontEnd'], 'Menu original action array exists'
for name in ('BuildMenu','BuildNormal','OpenMapWindow','SetCaption','InfoPostfix','ApplyMenu'):
    assert f'"{name}"' in hooks or f'nameof({name})' in hooks, name
assert '"MapCard"' in hooks
assert 'private static void AfterCard(' in hooks
assert 'private static void BeforeCaption(' in hooks
assert 'private static void AfterCaption(' in hooks
assert 'state.Source == "ZOMBIES MODE"' in hooks
assert 'private static void AfterInfo(object __0, object __1)' in hooks
assert 'getZombiesMap.Invoke' in hooks, 'normal EFT map must be excluded'
assert 'if (ZombiesMode()) Capture(label);' in hooks, 'only zombie-mode play caption is translated'
assert 'else if (states.TryGetValue(label, out var state)) RestoreFont(label, state);' in hooks, 'normal-mode font must be restored'
assert 'if (text != known.Source && text != known.Applied)' in hooks, 'upstream dynamic label changes must be recognized'
assert 'if (label.text == state.Source || label.text == state.Applied)' in hooks, 'language refresh only for owned values'
assert 'LocaleMode.IsKoreanMode()' in hooks, 'no forced bilingual'
assert 'RefreshLanguage();' in plugin and 'KennerZombiesMenuHooks.Enable' in plugin and 'KennerZombiesMenuHooks.Disable' in plugin
assert 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;' in hooks
assert 'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;' in hooks
assert 'ProfileId = "com.kennerz.zmcore"' in hooks
assert 'Channel = "small_ui"' in hooks
assert not re.search(r'\.Clicked\s*=|\.OnValueChanged\s*=|SetMode\(', hooks), 'no gameplay callback modifications'
assert not re.search(r'\.name\s*=(?!=)|UpdateValue\(', hooks), 'no object/selection modifications'
print('PASS: source anchors 16/16, 7 scoped source entrypoints, version+profile ID, display-only, refresh/disable/static hooks')
print('NOTE: static checks only. C# compiler and actual SPT runtime required to verify Harmony and Korean rendering.')
