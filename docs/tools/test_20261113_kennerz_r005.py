"""SPZombies R005 independent source/translation/GUI-path regression check.

Run: python -B docs/tools/test_20261113_kennerz_r005.py --mod /path/to/KennerZombiesSPT-0.1.1-alpha --previous /path/to/R004.zip
Does not compile C#, execute Harmony, or render an EFT/SPT/Fika UI.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--mod', type=Path, required=True)
parser.add_argument('--previous', type=Path, required=True)
a = parser.parse_args()
root = Path(__file__).resolve().parents[2]
mod = a.mod / 'src'
source = {n: (mod / (n + '.cs')).read_text(encoding='utf-8-sig') for n in
          ('ZombiesPlugin', 'ReleaseMenu', 'ZombiesControls', 'ZombiesSoundPage',
           'ZombiesReport', 'ZombiesSounds', 'ZombiesMenu', 'ZombiesUi')}
hooks = (root / 'src/KennerZombiesSettingsHooks.cs').read_text()
plugin = (root / 'src/Plugin.cs').read_text()
profile = json.loads((root / 'translations/Dr Ks SPZombies.json').read_text())
settings = json.loads((root / 'config-ui/com.kennerz.zmcore.json').read_text())
rows = profile['channels']['small_ui']
added = [x for x in rows if x['id'].startswith('zm_r005_')]
assert profile['mod_id'] == 'com.kennerz.zmcore' and profile['mod_version'] == '0.1.1'
assert settings['plugin_guid'] == profile['mod_id'] and settings['mod_version'] == profile['mod_version']
assert settings['target_spt'] == profile['target_spt'] == '4.1.6'
assert len(added) == 112 and len(rows) >= 458, (len(added), len(rows))
assert [x['id'] for x in added] == [f'zm_r005_{i:03d}' for i in range(1, 113)]
assert rows[346:458] == added
assert all(r['match_mode'] == 'exact' and r['translation'] and 'translation_bilingual' not in r for r in added)
assert len({r['id'] for r in rows}) == len({r['source'] for r in rows}) == len(rows)
assert any(any('\uac00' <= ch <= '\ud7a3' for ch in r['translation']) for r in added)
assert len(profile['channels']['server_messages']) == 2
assert 'PluginGuid = "com.kennerz.zmcore"' in source['ZombiesPlugin']
assert 'PluginVersion = "0.1.1"' in source['ZombiesPlugin']
assert '<AssemblyName>Kennerz_ZM_Core</AssemblyName>' in (mod / 'KennerZombies.csproj').read_text()

# R004 ZIP is the exact cumulative baseline. Changes in earlier rows/hook files
# and mail should fail even if a newly added R005 datum looks valid.
with zipfile.ZipFile(a.previous) as z:
    old = json.loads(z.read('translations/Dr Ks SPZombies.json'))
    assert len(old['channels']['small_ui']) == 346
    assert rows[:346] == old['channels']['small_ui']
    assert profile['channels']['server_messages'] == old['channels']['server_messages']
    for file in ('KennerZombiesMenuHooks.cs', 'KennerZombiesLobbyHooks.cs',
                 'KennerZombiesGameHooks.cs', 'KennerZombiesResultsHooks.cs'):
        assert (root / 'src' / file).read_bytes() == z.read('src/' + file), 'old hook altered: ' + file

public = [
 '0. Main menu', '2. Zombies sounds', '2b. Zombies music',
 '3. Mystery box volume', '3. Zombies controls', '6. Scores on screen',
 '10. Zombies menu sounds',
]
assert len(settings['categories']) == 7
assert [c['source'] for c in settings['categories']] == public
assert len(settings['entries']) == 59
assert len({(x['section'], x['key']) for x in settings['entries']}) == 59
assert all(x['section'] in public for x in settings['entries'])
assert all(x['key'] == x['source_display_name'] and x['source_description'] and
           x['translation_display_name'] and x['translation_description'] and
           x['values'] == [] for x in settings['entries'])
assert 'ReleaseMenu.Install(this,' in source['ZombiesPlugin']
assert 'd.Key == "Show zombies left" || d.Key == "Player photos"' in source['ZombiesPlugin']
assert 'if (keep(def))' in source['ReleaseMenu']
assert 'hidden = new ConfigurationManagerAttributes { Browsable = false }' in source['ReleaseMenu']
assert {e['key'] for e in settings['entries'] if e['section'] == '6. Scores on screen'} == {'Show zombies left','Player photos'}
assert not any('Debug' in e['section'] or 'Dev' in e['section'] for e in settings['entries'])

# Verify the entire generated controls list against actual source tuples rather
# than against another generated JSON file or the previous session's prose.
defaults_src = source['ZombiesControls'].split('private static readonly (Act act, string label, KeyCode key)[] Defaults =', 1)[1].split('private static readonly Dictionary<Act', 1)[0]
labels = re.findall(r'\(Act\.\w+,\s*"([^"]+)",\s*KeyCode\.\w+\)', defaults_src)
assert len(labels) == 19,labels
actual_keys = {l.replace('/','or').replace('(', '').replace(')', '') for l in labels}
actual_keys.update(('Sprint held', 'Crouch held', 'Reload reminder'))
assert actual_keys == {e['key'] for e in settings['entries'] if e['section'] == '3. Zombies controls'}
for label in labels:
    key = label.replace('/','or').replace('(', '').replace(')', '')
    row = next(x for x in settings['entries'] if x['section'] == '3. Zombies controls' and x['key'] == key)
    assert row['source_description'] == f"{label} in a zombies match (also on the Esc menu's ZOMBIES CONTROLS page)."
assert 'Keys[d.act] = config.Bind(section, d.label.Replace("/", "or")' in source['ZombiesControls']
assert 'Hold[p.act] = config.Bind(section, label + " held"' in source['ZombiesControls']
assert 'if (key.Contains("(m)") || key.Contains("(s)")' in source['ZombiesSoundPage'], 'volume settings exclude distance/time controls'

# Verify standard F12 key + original description anchors per listed section
# against the actual registration source, including the dynamically migrated music.
section_origins = {
 '0. Main menu': ('ZombiesParty', 'ZombiesReport'),
 '2. Zombies sounds': ('ZombiesSounds',),
 '2b. Zombies music': ('ZombiesSounds','ZombiesMenu'),
 '3. Mystery box volume': ('ZombiesPlugin',),
 '10. Zombies menu sounds': ('ZombiesMenu','ZombiesUi','ZombiesMenuBackground'),
 '6. Scores on screen': ('ZombiesRounds', 'ScoresHud'),
}
for e in settings['entries']:
    if e['section'] == '3. Zombies controls': continue
    origins = section_origins[e['section']]
    texts = [(mod / (n + '.cs')).read_text(encoding='utf-8-sig') for n in origins]
    assert any('"'+e['key']+'"' in t for t in texts), (e['section'],e['key'],'key is not registered')
    assert any(json.dumps(e['source_description'], ensure_ascii=False)[1:-1] in t for t in texts), (e['section'], e['key'], 'source description mismatch')

# Source method-body inspection (not yet an IL check): each targeted method's
# GUI.Label/Button call sites must still equal the transpiler's expectations.
def body(text, name):
    hits = list(re.finditer(r'(?m)^\s*(?:public|private|internal)\s+(?:static\s+)?void\s+'+re.escape(name)+r'\(', text))
    assert len(hits) == 1, (name, len(hits))
    start=text.find('{',hits[0].end()); n=0
    for pos in range(start,len(text)):
        if text[pos]=='{': n+=1
        if text[pos]=='}':
            n-=1
            if not n:return text[start:pos+1]
    raise AssertionError(name)
for filename, name, lbl, btn, content, trans in [
 ('ZombiesControls','DrawPage',1,2,0,'PageDisplay'),
 ('ZombiesControls','DrawPanel',6,5,0,'PanelDisplay'),
 ('ZombiesSoundPage','Draw',5,0,1,'SoundDisplay'),
 ('ZombiesReport','DrawNote',1,2,0,'NoteDisplay'),
]:
    b=body(source[filename],name)
    assert b.count('GUI.Label(') == lbl,(filename,name,'labels',b.count('GUI.Label('),lbl)
    assert b.count('GUI.Button(') == btn,(filename,name,'buttons',b.count('GUI.Button('),btn)
    if content: assert b.count('new GUIContent(r.Help, r.Help)') == content
    assert 'nameof('+trans+')' in hooks
assert 'Replace(instructions, 1, 0, 2, "settings-page")' in hooks
assert 'Replace(instructions, 6, 0, 5, "settings-keybinds")' in hooks
assert 'Replace(instructions, 4, 1, 0, "settings-sound")' in hooks
assert 'if (arrayLoads != 2 || l != 1 || b != 1' in hooks
assert 'new GUIStyle(original)' in hooks and 'ImguiFontCompat.SetStyleFont(copy, replacement)' in hooks
assert 'private static UnityEngine.Object[] fonts;' in hooks
assert 'HasGlyphs(object font, string value)' in hooks
assert 'Resources.FindObjectsOfTypeAll(fontType)' in hooks
assert 'Font replacement' not in hooks and 'FindObjectsOfTypeAll<Font>' not in hooks
assert 'GUI.skin =' not in hooks, 'do not modify global IMGUI skin'
assert 'new GUIContent(source) { text = text, tooltip = tooltip }' in hooks, 'preserve GUIContent metadata'
assert 'return GUI.Button(rect, text, StyleFor(style, text));' in hooks, 'button result must be preserved'
assert 'GUI.Label(rect, text, StyleFor(style, text));' in hooks
assert 'GUI.HorizontalSlider(' not in hooks and not re.search(r'\b(?:entry|r\.Entry)\.Value\s*=', hooks), 'must not intercept settings values'
assert 'code.opcode == OpCodes.Ldsfld && Equals(code.operand, sourceField)' in hooks
assert 'var original = noteLines?.GetValue(null) as string[];' in hooks
assert 'for (int i = 0; i < original.Length; i++) localized[i] = T(original[i]);' in hooks
assert 'new string[original.Length]' in hooks and not re.search(r'\b(?:noteLines|noteField|sourceField)\.SetValue\(', hooks), 'do not mutate source NoteLines'
assert 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;' in hooks
assert 'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;' in hooks
assert 'KennerZombiesSettingsHooks.Enable(kennerZombiesSettingsHarmony, assemblies, data)' in plugin
assert 'KennerZombiesSettingsHooks.Disable();' in plugin
assert 'kennerZombiesSettingsHarmony?.UnpatchSelf();' in plugin
assert not re.search(r'\.Value\s*=|\.name\s*=|\.Clicked\s*=|\.OnClick\s*=',hooks), 'control values and actions cannot be modified'
assert 'KeyCode.Escape' in source['ZombiesControls'] and 'Keys[d.act].Value = d.key' in source['ZombiesControls']
assert 'r.Entry.Value = Mathf.Round(nv * 100f) / 100f' in source['ZombiesSoundPage']
assert 'if (_dontShow && _noteOn != null)' in source['ZombiesReport'], 'note setting remains unchanged'

note = next(x for x in rows if x['source'] == 'NOTE:')
assert note['translation'] == '안내:'
notes = re.findall(r'"(You can enter CHARACTER[^\"]+|You will not lose any items[^\"]+|Guns will not be brought in though[^\"]+)"', source['ZombiesReport'])
assert len(notes) == 3
assert all(any(r['source'] == n and r['translation'] for r in added) for n in notes)
for string in ('KEYBINDS','SOUND','EXIT','HOLD','TOGGLE','Invites from other players','Back to defaults',"Don't show me again"):
    assert any(r['source']==string and r['translation'] for r in added),string
for string in ('MUSIC','MENUS AND NOTIFICATIONS','ZOMBIES MATCH','MYSTERY BOX','PACK-A-PUNCH','PERK MACHINES','RAY GUN','THUNDERGUN'):
    assert '"'+string+'"' in source['ZombiesSoundPage']
    assert any(r['source']==string for r in rows),string

# Static display-mode simulation: the existing text pipeline shows original
# English in en mode; it must not change codes, player names, or amounts.
translations = {x['source']:x['translation'] for x in rows if x['match_mode']=='exact'}
for en, ko in {
 'KEYBINDS':'키 설정', 'SOUND':'소리', 'HOLD':'길게 누르기',
 'Back to defaults':'기본값으로 복원', 'NOTE:':'안내:',
 "Don't show me again":'다시 표시하지 않음',
}.items():assert translations.get(en)==ko,(en,translations.get(en),ko)
for unchanged in ('KeyCode.F1','com.kennerz.zmcore','5300','Player One'):
    assert unchanged not in translations
print('PASS: R005 settings 59/7 F12, UI 112 (cumulative first 458), source GUI 3 pages + menu note, old R001–R004 unchanged')
print('NOTE: this is a source/static check only, NOT a build or a running Unity/Harmony rendering test.')
