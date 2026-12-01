#!/usr/bin/env python3
"""Static source/consumer regression for Hideout Last Stand 0.1.1-0.1.3.

Checks the user-reported unlocalized runtime paths against a documented
snapshot of the upstream release. Does NOT compile Harmony or run SPT.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OLD = Path(__file__).resolve().parents[2] / 'docs/reference-data/HideoutLastStand-0.1.0'
UPSTREAM = ROOT / 'docs/reference-data/HideoutLastStand-0.1.3/verified_public_source_contract.json'


class HideoutLastStandRuntimeRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.contract = json.loads(UPSTREAM.read_text('utf-8'))
        cls.profile = json.loads((ROOT / 'translations/Hideout Last Stand.json').read_text('utf-8'))
        cls.f12 = json.loads((ROOT / 'config-ui/jrs.hideoutsiege.json').read_text('utf-8'))
        cls.ui = (ROOT / 'src/HideoutLastStandUiHooks.cs').read_text('utf-8')
        cls.interaction = (ROOT / 'src/HideoutLastStandInteractionHooks.cs').read_text('utf-8')
        cls.defeat = (ROOT / 'src/HideoutLastStandDefeatHooks.cs').read_text('utf-8')
        cls.interiors = (ROOT / 'src/HideoutInteriorsUiHooks.cs').read_text('utf-8')
        cls.server = (ROOT / 'server-src/SPT_Mod_Korean_Server/HideoutLastStandLocales.cs').read_text('utf-8')

    def test_release_contract_is_explicit_and_future_closed(self):
        self.assertEqual(self.contract['client_identifier'], 'jrs.hideoutsiege')
        self.assertEqual(self.contract['main_commit_short'], '8177abf6cf26')
        guard = self.ui[self.ui.index('internal static class HideoutLastStandVersionGuard'):]
        matches = re.findall(r'string\.Equals\(version, "(\d+\.\d+\.\d+)"', guard)
        self.assertEqual(matches, ['0.1.0', '0.1.1', '0.1.2', '0.1.3'])
        self.assertNotIn('0.1.4', matches)
        self.assertNotIn('Version.Parse', guard)
        self.assertNotIn('>=', guard)

    def test_all_five_consumer_gates_use_the_same_release_guard(self):
        for name, content in [('HUD',self.ui), ('interactions',self.interaction),
                              ('defeat',self.defeat), ('decor',self.interiors)]:
            self.assertIn('HideoutLastStandVersionGuard.IsSupported(version.GetRawConstantValue() as string)', content, name)
        self.assertIn('KnownSourceVersion(root.GetProperty("mod_version").GetString())', self.server)
        for version in ('0.1.0', '0.1.1', '0.1.2', '0.1.3'):
            self.assertIn('"'+version+'"', self.server)
        self.assertNotIn('0.1.4', self.server)
        self.assertEqual(self.profile['mod_version'], '0.1.3')
        self.assertEqual(self.f12['mod_version'], '0.1.3')

    def test_real_menu_text_and_hud_are_render_only(self):
        c = self.contract
        self.assertEqual(c['screen_consumer']['type'], 'HideoutSiege.SiegeUi')
        self.assertIn('void Text(Rect rect, string text, GUIStyle style, float size, Color colour)', c['screen_consumer']['signature'])
        self.assertIn('void Readout(float w, float unit', c['screen_consumer']['readout'])
        self.assertIn('Plugin.Announcements.Value', c['screen_consumer']['additional_banner_option'])
        for token in ('AccessTools.Method(textType, "Text", new[] { typeof(Rect), typeof(string), typeof(GUIStyle), typeof(float), typeof(Color) })',
                      'patcher.Patch(text, prefix:', 'patcher.Patch(readout, prefix:',
                      'MeasureBannerTranspiler', 'private static void BeforeText(ref string __1, GUIStyle __2)',
                      'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad'):
            self.assertIn(token, self.ui)
        translations={r['source']:r['translation'] for r in self.profile['channels']['small_ui']}
        for english in c['menu_consumer']['english']:
            self.assertIn(english, translations)
            self.assertTrue(translations[english])
        self.assertNotIn('SiegeState.Banner =',self.ui)
        self.assertNotIn('SiegeLauncher.Launch(',self.ui)

    def test_f12_added_announcement_is_source_guarded_and_preserves_old_settings(self):
        key = self.contract['f12']['key']
        entries = {(e['section'],e['key']):e for e in self.f12['entries']}
        self.assertEqual(len(entries), 9)
        self.assertIn(('Siege',key), entries)
        e=entries[('Siege',key)]
        self.assertEqual(e['source_description'], self.contract['f12']['description'])
        self.assertEqual(e['source_display_name'],key)
        self.assertIn('웨이브', e['translation_description'])
        self.assertIn('타이머', e['translation_description'])
        self.assertEqual(e['values'], [])
        legacy=(OLD / 'Plugin.cs').read_text('utf-8')
        for e in self.f12['entries']:
            if e['key'] == key: continue
            self.assertIn(f'Config.Bind("{e["section"]}", "{e["key"]}"', legacy)
            self.assertIn(e['source_description'], legacy)

    def test_stash_updated_source_and_original_locale_route(self):
        description='5c0a5f6c86f774753654890e Description'
        data={r['key']:r for r in self.profile['channels']['locale']}
        self.assertEqual(len(data),5)
        self.assertEqual(data[description]['source'],self.contract['location']['stash_description'])
        self.assertIn('꺼낸 뒤 잃어버린 물품',data[description]['translation'])
        self.assertIn(self.contract['location']['stash_description'],self.server)
        self.assertIn('LegacyBoxDescriptionSource', self.server)
        self.assertIn('LegacyBoxDescriptionTranslation', self.server)
        self.assertIn('key == BoxDescriptionKey', self.server)
        self.assertIn('if (!string.Equals(current, rule.Source, StringComparison.Ordinal))',self.server)
        self.assertIn('if (!IsKorean(entry.Key)) continue;',self.server)
        self.assertIn('slot?.Base?.Scene?.Path != ScenePath',self.server)
        self.assertIn('TypePriority = OnLoadOrder.Preload + 51',self.server)
        self.assertEqual(data['Suburbs Name']['source'],self.contract['location']['source_name'])

    def test_registry_and_cleanup_survive(self):
        plugin = (ROOT/'src/Plugin.cs').read_text('utf-8')
        for name in ('HideoutLastStandUiHooks', 'HideoutLastStandInteractionHooks','HideoutLastStandDefeatHooks'):
            self.assertIn(name+'.Enable(',plugin)
            self.assertIn(name+'.Disable()',plugin)
            self.assertIn(name+'.RefreshLanguage()',plugin)
        for name, text in [('hud',self.ui), ('interactions',self.interaction), ('defeat',self.defeat)]:
            self.assertIn('OnAssemblyLoad',text,name)
            self.assertIn('Patched.Clear()',text,name)


if __name__ == '__main__':
    unittest.main()
