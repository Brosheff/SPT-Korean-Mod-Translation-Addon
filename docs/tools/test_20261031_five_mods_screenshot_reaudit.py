"""Five-mod source and screenshot regressions; STATIC CHECK ONLY, not C# execution.

Audits ORBIT 3.1.0 F12 CustomDrawer buttons and live status, and previously
translated MusicExtender / Plate Durability / Forecaster / WristAccessories.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
UP = Path('/mnt/data')
F12 = {
  'MusicExtender-1.2.0.zip': ('com.harmonyzt.MusicExtender', 3),
  'ORBIT-3.1.0.zip': ('com.chazut.orbit', 8),
  'PlateDurabilityUI-main.zip': ('com.mybutthasarash.platedurability', 21),
  'SPTForecaster-1.0.0.zip': ('com.mybutthasarash.forecaster', 20),
  'WristAccessories-1.3.0.zip': ('com.amos.wristaccessories', 35),
}

def original(archive, suffix):
    with zipfile.ZipFile(UP/archive) as z:
        names = [n for n in z.namelist() if n.endswith(suffix)]
        assert len(names) == 1, (archive, suffix, names)
        return z.read(names[0]).decode('utf-8-sig')

class FiveModReaudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.code = (ROOT/'src/F12CustomDrawerHooks.cs').read_text(encoding='utf-8')
        cls.small = (ROOT/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
        cls.orbit = original('ORBIT-3.1.0.zip','/Orbit/Plugin.cs')
        cls.debug = original('ORBIT-3.1.0.zip','/Orbit/Helpers/DebugExport.cs')
        cls.door = original('ORBIT-3.1.0.zip','/Orbit/Helpers/DoorCaptureTool.cs')
        cls.relay = original('ORBIT-3.1.0.zip','/Orbit/Helpers/DebugRelayTransfer.cs')

    def test_f12_all_five_current_prototype_and_nonempty_translation(self):
        self.assertEqual(sum(n for _,n in F12.values()),87)
        for zipname,(guid,count) in F12.items():
            profile = json.loads((ROOT/f'config-ui/{guid}.json').read_text(encoding='utf-8'))
            self.assertEqual(guid,profile['plugin_guid'])
            self.assertEqual(count,len(profile['entries']))
            self.assertEqual(count,len(set((r['section'],r['key']) for r in profile['entries'])))
            for r in profile['entries']:
                with self.subTest(zip=zipname,key=r['key']):
                    self.assertTrue(r['translation_display_name'])
                    self.assertTrue(r['translation_description'])
                    self.assertIsInstance(r['source_description'],str)

    def test_orbit_custom_drawer_three_independent_paths(self):
        for snippet in ('CustomDrawer = DrawWebConfigButton',
                        'CustomDrawer = DrawDebugExportButton',
                        'CustomDrawer = _ => GUILayout.Label(DoorCaptureTool.Status'):
            self.assertIn(snippet,self.orbit)
        for snippet in ('PatchNamed(assembly, "Orbit.Plugin", "DrawWebConfigButton")',
                        'PatchNamed(assembly, "Orbit.Plugin", "DrawDebugExportButton")',
                        'PatchOrbitStatusGetter(assembly, "Orbit.Helpers.DebugExport")',
                        'PatchOrbitStatusGetter(assembly, "Orbit.Helpers.DoorCaptureTool")'):
            self.assertIn(snippet,self.code)
        self.assertIn('<AssemblyName>ORBIT</AssemblyName>',original('ORBIT-3.1.0.zip','/Orbit/Orbit.csproj'))
        self.assertIn('case "ORBIT":',self.code)

    def test_orbit_button_texts_exist_in_upstream_and_translation(self):
        srcs=['Create debug ZIP','Creating debug ZIP...',
              'Open debug folder','Cancel host transfer (keep local ZIP)',
              'Open web config UI']
        for source in srcs:
            with self.subTest(source=source):
                self.assertIn('"'+source+'"',self.orbit)
                self.assertIn('["'+source+'"]',self.code)
        self.assertIn('Exact drawer patch failed',self.code)
        self.assertIn('Exact drawer method missing',self.code)

    def test_orbit_live_status_is_from_getter_not_config_source(self):
        self.assertIn('internal static string Status => Busy ?',self.debug)
        self.assertIn('internal static string Status => _status;',self.door)
        self.assertIn('GUILayout.Label(DebugExport.Status',self.orbit)
        self.assertIn('GUILayout.Label(DoorCaptureTool.Status',self.orbit)
        sources = (
            'Create a ZIP to attach to your bug report.',
            'Enable capture, bind the shortcut, then face a door until its interaction prompt appears.',
            'Preparing local logs, diagnostics and RR replay',
            'Contacting raid host/headless',
            'Host: preparing logs and RR replay',
            'Host to server','Server to client','Downloading cached host files',
            'Verifying host files','Adding host files to ZIP',
            'Enter a raid with your player to capture a door.',
            'Door ID copied. Saving room to the active preset...',
        )
        all_sources=self.orbit+self.debug+self.door+self.relay
        for source in sources:
            with self.subTest(source=source):
                self.assertIn(source,all_sources)
                self.assertIn('["'+source+'"]',self.code)
        self.assertIn('AfterOrbitStatus(ref string __result)',self.code)
        self.assertIn('if (string.IsNullOrEmpty(__result) || !LocaleMode.IsKoreanMode()) return;',self.code)
        self.assertIn('var marker = stage.Key + ": ";',self.code)
        for prefix in ('Saved: ', 'Could not create debug ZIP: ',
                       'Local ZIP saved; host files unavailable: ',
                       'Door ID copied. Save not confirmed: '):
            with self.subTest(prefix=prefix):
                self.assertIn('\"'+prefix+'\"', self.code)

    def test_flags_are_translated_at_anonymous_name_display_site(self):
        # ConfigurationManager's Select(x => new { name = x.ToString() })
        # compiles the ToString into a generated lambda, not DrawFlagsField.
        # The getter is invoked at the actual flag-toggle drawing site.
        hooks = (ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
        self.assertIn('called.Name == "get_name"', hooks)
        self.assertIn('called.Name == "ToString"', hooks)
        self.assertIn('yield return new CodeInstruction(OpCodes.Call, ActiveValueRuntime)', hooks)
        self.assertIn('activeValueSource == null || profiles == null || !LocaleMode.IsKoreanMode()', hooks)
        profile = json.loads((ROOT/'config-ui/com.chazut.orbit.json').read_text(encoding='utf-8'))
        log = next(x for x in profile['entries'] if x['key'] == 'Log levels')
        translations = {x['source']:x['translation'] for x in log['values']}
        self.assertEqual({'Info':'정보','Debug':'디버그','Warning':'경고','Error':'오류'},
                         {k:translations[k] for k in ('Info','Debug','Warning','Error')})

    def test_orbit_status_does_not_touch_gameserver_or_web(self):
        self.assertIn('harmony.Patch(method, postfix: OrbitStatusPostfix);',self.code)
        self.assertNotIn('harmony.Patch(typeof(GUILayout)',self.code)
        # Only the dedicated ORBIT plugin draws these getters in this source version.
        all_cs=[]
        with zipfile.ZipFile(UP/'ORBIT-3.1.0.zip') as z:
            for n in z.namelist():
                if n.endswith('.cs') and n.startswith('ORBIT-3.1.0/Orbit/'):
                    all_cs.append((n,z.read(n).decode('utf-8-sig')))
        for name in ('DebugExport.Status','DoorCaptureTool.Status'):
            sites=[n for n,text in all_cs if name in text]
            self.assertEqual(1,len(sites), (name,sites))
            self.assertTrue(sites[0].endswith('/Orbit/Plugin.cs'))

    def test_other_mods_ui_routes_and_existing_translations(self):
        for filename,guid,count in [('Plate Durability','com.mybutthasarash.platedurability',5),
                                    ('SPT Forecaster','com.mybutthasarash.forecaster',29),
                                    ('WristAccessories','com.amos.wristaccessories',159)]:
            data=json.loads((ROOT/f'translations/{filename}.json').read_text(encoding='utf-8'))
            self.assertEqual(guid,data['mod_id'])
            rows=data['channels']['small_ui']
            self.assertEqual(count,len(rows))
            self.assertEqual(count,len(set(r['id'] for r in rows)))
            self.assertEqual(count,len(set(r['source'] for r in rows)))
            self.assertTrue(all(r['translation'] for r in rows))
        for exact in ('AfterFiveModForecastShow', 'AfterFiveModRadarUpdate',
                      'AfterFiveModWristText','AfterFiveModWristTip',
                      'PlateTooltip','PlateAlerts'):
            self.assertIn(exact,self.small)

    def test_orbit_web_excluded_from_changes(self):
        # ORBIT web remains a deliberate non-target; no web translator gets installed.
        self.assertNotIn('Orbit.Server/Web/',self.code)
        self.assertNotIn('MutationObserver',self.code)

if __name__ == '__main__':
    unittest.main(verbosity=2)
