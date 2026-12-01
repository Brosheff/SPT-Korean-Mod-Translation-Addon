"""R006 source/consumer/regression contracts for Dr K's SPZombies 0.1.1.

Run: python -B docs/tools/test_20261113_kennerz_r006.py --mod <source-dir> --previous <R005-source.zip>
Static only; it does not compile C#, install Harmony or run the game.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--mod', type=Path, required=True)
parser.add_argument('--previous', type=Path, required=True)
parser.add_argument('--allow-perk-r002', action='store_true', help='allow audited additive R002 sound-page patch only')
a = parser.parse_args()
root = Path(__file__).resolve().parents[2]
mod = a.mod
r = lambda p: p.read_text(encoding='utf-8-sig')
profile = json.loads(r(root / 'translations/Dr Ks SPZombies.json'))
rows = profile['channels']['small_ui']
added = [x for x in rows if x['id'].startswith('zm_r006_')]
locale = profile['channels'].get('locale', [])
assert profile['mod_id'] == 'com.kennerz.zmcore'
assert profile['mod_version'] == '0.1.1'
assert profile['target_spt'] == '4.1.6'
assert len(rows) == 521 and len(added) == 63
assert rows[458:] == added
assert len({x['id'] for x in rows}) == len(rows)
assert len({x['source'] for x in rows}) == len(rows)
assert [x['id'] for x in added] == [f'zm_r006_{i:03d}' for i in range(1,64)]
assert all(x['translation'] and x['match_mode'] in ('exact','template') for x in added)
assert len(profile['channels']['server_messages']) == 2
assert len(locale) == 6
assert locale[0]['match_mode'] == 'exact'
assert all(x.get('seed_missing') is True and x['source'] and x['translation'] for x in locale)

# Baseline: nothing in R001–R005's translation data or F12 profile changed.
with zipfile.ZipFile(a.previous) as z:
    prev = json.loads(z.read('translations/Dr Ks SPZombies.json'))
    assert len(prev['channels']['small_ui']) == 458
    assert rows[:458] == prev['channels']['small_ui']
    assert profile['channels']['server_messages'] == prev['channels']['server_messages']
    assert profile['channels'].keys() == prev['channels'].keys() | {'locale'}
    assert (root/'config-ui/com.kennerz.zmcore.json').read_bytes() == z.read('config-ui/com.kennerz.zmcore.json')
    for name in ('KennerZombiesMenuHooks.cs','KennerZombiesLobbyHooks.cs','KennerZombiesGameHooks.cs','KennerZombiesResultsHooks.cs'):
        assert (root/'src'/name).read_bytes() == z.read('src/'+name), 'old hook changed: '+name
    old_settings = z.read('src/KennerZombiesSettingsHooks.cs').decode('utf-8')
    new_settings = r(root/'src/KennerZombiesSettingsHooks.cs')
    expected_settings = old_settings.replace('private static GUIStyle StyleFor(', 'internal static GUIStyle StyleFor(')
    if not a.allow_perk_r002:
        assert new_settings == expected_settings, 'R005 style helper other changes'
    else:
        # R002 changes registration, the group callback and its profile lifetime.
        # Check all unchanged pre-existing drawing/translation methods against R005
        # while the new group callback is validated from the two upstream ZIPs
        # by test_20261113_kenner_perks_r002.py.
        def body(src, method):
            import re
            m = re.search(r'\b(?:private|internal)\s+static\s+[A-Za-z0-9_<>,\[\] ]+\s+' + re.escape(method) + r'\s*\(', src)
            assert m is not None, method
            pos = src.index('{', m.end())
            depth = 0
            for ix in range(pos, len(src)):
                if src[ix] == '{': depth += 1
                elif src[ix] == '}':
                    depth -= 1
                    if depth == 0: return src[pos:ix+1]
            raise AssertionError(method)
        for name in ('HasHangul', 'DrawLabel',
                     'DrawContentLabel', 'DrawButton', 'ReadNoteLines',
                     'BeforeNoteShadow', 'NoteDisplay', 'Replace', 'Warn'):
            assert body(new_settings,name) == body(expected_settings,name), name + ' changed beyond R002 scope'
        for name in ('PageDisplay','PanelDisplay','SoundDisplay'):
            fragment = 'private static IEnumerable<CodeInstruction> ' + name
            assert expected_settings.split(fragment,1)[1].split(';',1)[0] == new_settings.split(fragment,1)[1].split(';',1)[0], name
        assert 'nameof(AfterSoundGroups)' in new_settings


# Independent producer audit: 41 tips are exact source literals with no loss/merging.
tips_src = r(mod/'src/ZombiesTips.cs')
tips_section = tips_src.split('private static readonly string[] General =',1)[1].split('};',1)[0]
tip_texts = re.findall(r'^\s*"((?:[^"\\]|\\.)*)",?\s*$', tips_section, flags=re.M)
assert len(tip_texts) == 41,(len(tip_texts),tip_texts)
assert [x['source'] for x in added[:41]] == tip_texts
assert all('가' <= x['translation'][0] <= '힣' or x['translation'][0] in ('1','P') for x in added[:41])
assert added[35]['source'].count('{use}') == added[35]['translation'].count('{use}') == 1
assert 'string tip = _deck[index].Replace("{use}", ZombiesControls.KeyName(ZombiesControls.Act.Use));' in tips_src
assert tips_src.count('GUI.Label(') == 3
assert tips_src.count('.CalcHeight(') == 1

# Server item ID + English locale values are the actual source, not fabricated keys.
server_src = r(mod/'server/ZombiesItems.cs')
for ident, itemid, english in [
    ('CymbalMonkey','6a8f0e5b0c0a116000000c01',('Cymbal Monkey','Monkey',"Wind it up and throw it. They can't resist the music.")),
    ('Pockets','6a8f0e5b0c0a116000000d01',('Pockets','Pockets','Pockets')),
]:
    assert f'const string {ident} = "{itemid}"' in server_src
    assert all(f'{itemid} {field}' in {x['key'] for x in locale} for field in ('Name','ShortName','Description'))
    for field, value in zip(('Name','ShortName','Description'),english):
        x = next(x for x in locale if x['key'] == f'{itemid} {field}')
        assert x['source'] == value
        assert f'{field} = "{value}"' in server_src
assert 'new ClientLocaleModOverlay(addonRoot, "4.1.6", profiles)' in r(root/'src/AddonBridge.cs')
assert 'seed_missing' in r(root/'src/ClientLocaleModOverlay.cs')
assert 'if (!LocaleMode.IsKoreanCulture(locale)) return;' in r(root/'src/ClientLocaleModOverlay.cs')
assert 'existing_merged_translation_preserved' in r(root/'src/ClientLocaleModOverlay.cs')

# Original render/consumer paths and controls.
match_src = r(mod/'src/ZombiesMatch.cs')
pause_src = r(mod/'src/ZombiesPause.cs')
loading = match_src.split('private void DrawFadeIn()',1)[1].split('private void HoldTimeAndWeather()',1)[0]
assert loading.count('GUI.Label(') == 2
assert '"WAITING FOR PLAYERS"' in loading
assert '"LOADING  {Mathf.RoundToInt(_shownProgress * 100f)}%"' in loading
assert 'ZombiesLoadout.Stage' in loading
assert 'ZombiesTips.Draw(alpha, s,' in loading
assert added[43]['source'] == 'LOADING  {percent}%' and added[43]['match_mode'] == 'template'
assert added[43]['translation'].count('{percent}') == 1
assert re.match(r'^LOADING  \d+%$', 'LOADING  53%')
assert 'private static void Label(Rect r, string text, GUIStyle style, Color colour)' in pause_src
assert '"PAUSED BY THE PARTY LEADER"' in pause_src and '"PAUSED BY HOST"' in pause_src
assert 'PAUSED BY HOST' in {x['source'] for x in added}
assert 'PAUSED BY THE PARTY LEADER' in {x['source'] for x in added}
assert 'TeamPauseEnabled = false' in pause_src

# Gun table patch: only per-match remembered table items, never arbitrary EFT or PaP names.
gun_src = r(mod/'src/ZombiesGunTable.cs')
assert 'public static BoxGuns.Gun Of(Item weapon)' in gun_src
assert 'ById.TryGetValue(weapon.Id' in gun_src
assert 'if (gun?.Base != null && !string.IsNullOrEmpty(gun.Name))' in gun_src
assert '__result = gun.Name;' in gun_src
assert 'if (item == null || ById.Count == 0 || !ZombiesMatch.Active)' in gun_src
box = json.loads(r(mod/'data/box_builds.json'))
guns = {x['name'] for x in box}
assert len(box) == 40
special = [x['source'] for x in added[53:]]
assert len(special) == 10 and set(special)-guns == {'Cymbal Monkey'}
assert all(x in guns for x in special if x != 'Cymbal Monkey')

# Patch entrypoints are limited to audited mod GUID/version and GUI calls. IL
# callvirt to static helper must change opcode to Call (not only operand).
hook = r(root/'src/KennerZombiesFinalHooks.cs')
plugin = r(root/'src/Plugin.cs')
settings = r(root/'src/KennerZombiesSettingsHooks.cs')
assert '"Kennerz_ZM_Core"' in hook and '"com.kennerz.zmcore"' in hook and '"0.1.1"' in hook
for method in ('TranslateTipsDisplay','TranslateLoadingDisplay','BeforePauseLabel','AfterTableGunName'):
    assert 'nameof('+method+')' in hook
for method in ('"Draw", new[] { typeof(float), typeof(float), typeof(float) }',
               '"DrawFadeIn", Type.EmptyTypes',
               '"Label", new[] { typeof(Rect), typeof(string), typeof(GUIStyle), typeof(Color) }'):
    assert method in hook
assert 'if (replaces != 1 || labels != 3 || heights != 1)' in hook
assert 'if (labels != 2)' in hook
assert 'if (c.Calls(ReplaceString)) { c.opcode = OpCodes.Call; c.operand = LocalizedReplace; }' in hook
assert 'else if (c.Calls(CalcHeight)) { c.opcode = OpCodes.Call; c.operand = LocalizedHeight; }' in hook
assert '(T(source) ?? source)?.Replace(token, key)' in hook
assert 'KennerZombiesSettingsHooks.StyleFor' in hook and 'internal static GUIStyle StyleFor(' in settings
# The reviewed TextRenderingModule-free font repair is the only permitted
# difference in HasGlyphs/StyleFor; the other drawing contracts above are exact.
assert 'HasGlyphs(object font, string value)' in settings
assert 'Resources.FindObjectsOfTypeAll(fontType)' in settings
assert 'ImguiFontCompat.SetStyleFont(copy, replacement)' in settings
assert 'private static UnityEngine.Object[] fonts;' in settings
assert 'new GUIStyle(original) { font = replacement }' not in settings
assert 'GUI.skin =' not in hook and 'GUI.skin =' not in settings
assert 'if (activeMatch == null || !(bool)activeMatch.GetValue(null)) return;' in hook
assert 'gunName?.GetValue(gun) as string, __result, StringComparison.Ordinal' in hook
assert 'priority = Priority.Last' in hook
assert 'var gun = ofGun?.Invoke(null, new[] { __0 });' in hook
assert 'GunSources.Contains(__result)' in hook
assert '"Cymbal Monkey"' not in hook, 'non-gun item must not be treated as a source gun'
assert 'KennerZombiesFinalHooks.Enable(kennerZombiesFinalHarmony, assemblies, data)' in plugin
assert 'KennerZombiesFinalHooks.Disable();' in plugin
assert 'kennerZombiesFinalHarmony?.UnpatchSelf();' in plugin
assert plugin.count('KennerZombiesFinalHooks.Disable();') == 2, 'only R006 failure path + OnDestroy'
assert 'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;' in hook
assert '.Value =' not in hook and 'Clicked =' not in hook
assert (root/'src/Plugin.cs').read_text().count('new Harmony("spt.korean.modtranslation.addon.kenner-zombies-final")') == 1
print('PASS: R006 source outputs 41 tips, 6 item locales, 12 loading/pause + 10 UI item/gun strings; previous 458 UI rows / F12 untouched')
print('PASS: exact source display paths, item seed guards, fixed IL callvirt->call, isolated gun table + language/assembly guards (static)')
print('NOTE: C# compilation / Harmony runtime / SPT-Fika and Korean font rendering NOT tested.')
