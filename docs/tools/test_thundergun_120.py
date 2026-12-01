#!/usr/bin/env python3
"""ThunderGunSPT 1.2.0 static source/registration/display-route audit.

Never a substitute for a C# compilation or SPT gameplay test.
"""
import argparse
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
GUID = 'com.kennerz.thundergun'


def check(original):
    with zipfile.ZipFile(original) as z:
        def upstream(suffix):
            names = [n for n in z.namelist() if n.endswith('/' + suffix)]
            assert len(names) == 1, (suffix, names)
            return z.read(names[0]).decode('utf-8-sig')
        server, normal, blast, fit, stations = [upstream(a) for a in (
            'server/ThundergunServer.cs', 'src/ThundergunNormalGame.cs',
            'src/ThundergunBlast.cs', 'src/ThundergunFit.cs', 'src/ThundergunStations.cs')]
        plugin = upstream('src/ThundergunPlugin.cs')
        ammo = upstream('src/ThundergunAmmoCheck.cs')
        handling = upstream('src/ThundergunHandling.cs')
        pap = upstream('src/ThundergunPaP.cs')
        assert '[BepInPlugin(PluginGuid, "Kenner-Thundergun", "1.2.0")]' in plugin
        assert 'const string PluginGuid = "' + GUID + '"' in plugin
        assert 'Version { get; init; } = new("1.2.0")' in server
        profile = json.loads((ROOT/'translations/Thundergun.json').read_text())
        conf = json.loads((ROOT/'config-ui/com.kennerz.thundergun.json').read_text())
        assert profile['mod_id'] == conf['plugin_guid'] == GUID
        assert profile['mod_version'] == conf['mod_version'] == '1.2.0'
        assert len(profile['channels']['locale']) == 11
        assert len(conf['entries']) == 7
        ids = ('6a7e5a71d9a1150000000001','6a7e5a71d9a1150000000002','6a7e5a71d9a1150000000004')
        assert all(k in [r['key'][:24] for r in profile['channels']['locale']] for k in ids)
        for row in profile['channels']['locale']:
            key = row['key']
            assert row['translation']
            if key.endswith((' Name',' ShortName',' Description')):
                assert row['seed_missing'] is True
                # Confirm original item language supply comes from the server code.
                assert row['source'] in server or any(
                    fragment in server for fragment in row['source'].split('. ') if len(fragment)>18), key
            else:
                assert key in ('CaliberPressure','Pressure')
                assert 'AddCaliberName' in server
        assert len([r for r in conf['entries'] if r['section']=='Volume']) == 5
        assert 'ReleaseMenu.Install(this, d => d.Section == "1. Normal gameplay" || d.Section == "Size" || d.Section == "Volume")' in plugin
        assert 'new ConfigFile(' in fit and 'TuningMenu ? settings' in fit
        for row in conf['entries']:
            assert '"'+row['key']+'"' in normal+blast+fit
            assert row['translation_display_name'] and row['translation_description']
        assert 'yield return ($"Buy Thundergun (' in stations
        assert 'GUI.Label(' in normal and 'GUI.Button(' in normal
        assert 'Kennerz.NormalGame.Mods' in normal and 'WindowVersion = 4' in normal
        assert 'private static void TextPostfix(ref string __result)' in ammo
        assert 'if (_charges < 0)' in ammo
        assert 'DisplayNameFunc = () => name' in handling
        assert 'StringValue = () => $"<color=#c94a4a>' in handling
        assert 'PaPApi.RegisterName(' in pap
        hooks = (ROOT/'src/ThundergunUiHooks.cs').read_text()
        assert 'SourceAssembly = "Thundergun"' in hooks
        assert 'CheckingThundergun()' in hooks and '_charges' in hooks
        assert 'AfterAmmoText(ref string __0)' in hooks
        assert 'AfterStatRow(object __0, string __1)' in hooks
        assert 'WrappedStats.TryGetValue' in hooks
        assert 'BeforeRebuild(ref List<ValueTuple<string, Action>> __0)' in hooks
        assert 'nameof(GuiTranspiler)' in hooks
        assert 'if (called == label)' in hooks and 'else if (called == button)' in hooks
        assert 'BeforeNoteHeight(ref string __0)' in hooks and 'BeforeScrollNote(ref string __1)' in hooks
        raygun = (ROOT/'src/RaygunUiHooks.cs').read_text()
        assert 'profiles.Translate("com.kennerz.thundergun", "thundergun_ui", translated, culture)' in raygun
        display = (ROOT/'src/DisplayHooks.cs').read_text()
        assert '["com.kennerz.thundergun"] = "com.kennerz.thundergun"' in display
        startup = (ROOT/'src/Plugin.cs').read_text()
        assert 'ThundergunUiHooks.Enable(' in startup and 'ThundergunUiHooks.Disable();' in startup
        for name in ('thundergun_ui','ammo_ui','interactions','notifications','stats_ui'):
            rows = profile['channels'][name]
            assert len(rows) == len({r['id'] for r in rows})
            assert all(r['translation'] and r['source'] for r in rows)
        assert any(r['source']==' while held' and r['match_mode']=='segment' for r in profile['channels']['stats_ui'])
        assert any(r['source']=='{count} charges left' and r['match_mode']=='template' for r in profile['channels']['ammo_ui'])
        assert all(r['source'] != 'Zeus Cannon' for ch in profile['channels'].values() for r in ch)
        assert (ROOT/'note/번역지원모드목록.md').read_text().count('Thundergun | 1.2.0') == 1
        print('OK: ThunderGunSPT 1.2.0 static source/profile/hook/metadata checks (no C# compile or game run)')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',required=True)
    check(parser.parse_args().original)
