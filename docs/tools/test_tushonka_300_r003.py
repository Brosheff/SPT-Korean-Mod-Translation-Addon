"""Tushonka Territories 3.0.0 (2026-11-25 source) R003 audit.

Source-scoped static tests only. These tests never attest to SPT in-game UI,
actual Harmony startup timing, external asset bundle contents, or C# compilation.
Usage: python -B docs/tools/test_tushonka_300_r003.py --original <latest-source.zip>
"""
import argparse
import json
from pathlib import Path
import re
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
NEW_KEYS = {
    'FactionSelect', 'FactionSelectDescription',
    'PresetName none', 'PresetName scav', 'PresetName rogue', 'PresetName raider'
}
OLD_KEYS = {
    'UI/Quests/Conditions/Reputation', 'TerritoryUpdated',
    'TerritoryControlled', 'TerritoryContested', 'HOSTILE', 'NEUTRAL', 'FRIENDLY',
    'FactionName none', 'FactionName scav', 'FactionName rogue', 'FactionName raider',
    'FactionName cultist', 'FactionName blackdiv', 'FactionName ruaf', 'FactionName untar'
}
NOTICES = {
    'Error loading Reputation tab button from bundle.',
    'Error loading Reputation screen from bundle.',
    'Error loading territory map from bundle.',
    'Error loading territory description from bundle.'
}

class CurrentSourceContract(unittest.TestCase):
    original = None

    @classmethod
    def setUpClass(cls):
        cls.archive = zipfile.ZipFile(cls.original)
        cls.all_paths = cls.archive.namelist()
        cls.profile = json.loads((ROOT/'translations/Tushonka Territories.json').read_text(encoding='utf-8'))
        cls.f12 = json.loads((ROOT/'config-ui/com.minesettimi.territories.json').read_text(encoding='utf-8'))
        cls.en = json.loads(cls.source('Server/Data/Locales/en.json'))
        cls.rows = {row['key']:row for row in cls.profile['channels']['locale']}

    @classmethod
    def tearDownClass(cls):
        cls.archive.close()

    @classmethod
    def source(cls, path):
        matches = [p for p in cls.all_paths if p.endswith('/'+path) or p == path]
        if len(matches) != 1:
            raise AssertionError(f'Expected one path for {path}; found {matches}')
        return cls.archive.read(matches[0]).decode('utf-8-sig')

    def test_exact_21_locale_source_keys(self):
        self.assertEqual(len(self.en), 21)
        self.assertEqual(set(self.en), NEW_KEYS|OLD_KEYS)
        self.assertEqual(len(self.rows), 21)
        self.assertEqual(len(self.profile['channels']['locale']), len(self.rows))
        for k, value in self.en.items():
            with self.subTest(key=k):
                row = self.rows[k]
                self.assertEqual(row['source'],value)
                self.assertEqual(row['match_mode'],'exact')
                self.assertIs(row['seed_missing'],True)
                self.assertTrue(row['translation'].strip())
        self.assertEqual(self.profile['mod_version'], '3.0.0')
        self.assertEqual(self.profile['mod_id'], 'com.minesettimi.territories')

    def test_new_user_visible_text_preserved_format(self):
        self.assertEqual(self.rows['FactionSelect']['translation'], '세력 선택')
        key = 'FactionSelectDescription'
        self.assertEqual(self.rows[key]['source'].count('\n'), 2)
        self.assertEqual(self.rows[key]['translation'].count('\n'), 2)
        self.assertIn('PMC', self.rows[key]['translation'])
        self.assertIn('스캐브', self.rows[key]['translation'])
        self.assertEqual({k:self.rows[k]['translation'] for k in NEW_KEYS if k.startswith('PresetName ')},
                         {'PresetName none':'클래식', 'PresetName scav':'스캐브',
                          'PresetName rogue':'로그', 'PresetName raider':'레이더'})
        self.assertEqual(''.join(re.findall(r'\{\d+\}', self.en['UI/Quests/Conditions/Reputation'])),
                         ''.join(re.findall(r'\{\d+\}', self.rows['UI/Quests/Conditions/Reputation']['translation'])))

    def test_source_consumption_and_selection_ids_not_localized(self):
        code = self.source('Client/UI/FactionSelectWindow.cs')
        self.assertIn('Caption.text = "FactionSelect".Localized();',code)
        self.assertIn('text.text = "FactionSelectDescription".Localized();',code)
        self.assertIn('selectionsList.Add($"PresetName {selection}".Localized());',code)
        self.assertIn('FactionName = TerritoryPlugin.StateManager.ServerData.PresetList[selectedIndex]',code)
        self.assertIn('RequestHandler.PutJsonAsync("/tt/client/faction",',code)
        self.assertIn('dropDown.Show(() => selectionsList)',code)
        self.assertIn('confirmButton.OnClick.AddListener',code)
        preset = json.loads(self.source('Server/Data/data.json'))['repPresets']
        self.assertEqual(set(preset), {'none','scav','rogue','raider'})
        for k in preset:
            self.assertIn('PresetName '+k, self.rows)
        self.assertIn('FactionSelectWindow.Show()', self.source('Client/Patches/UI/MainMenuShowPatch.cs'))

    def test_locale_registration_and_client_bridge_are_present(self):
        server = self.source('Server/Services/LocaleService.cs')
        self.assertIn('localeTable.Global',server)
        self.assertIn('AddTransformer',server)
        self.assertIn('locales.TryGetValue(locale',server)
        overlay = (ROOT/'src/ClientLocaleModOverlay.cs').read_text(encoding='utf-8-sig')
        bridge = (ROOT/'src/AddonBridge.cs').read_text(encoding='utf-8-sig')
        self.assertIn('seed_missing',overlay)
        self.assertIn('existing_merged_translation_preserved',overlay)
        self.assertIn('LocaleDisplayRules.Select',overlay)
        self.assertIn('AfterMerge',bridge)
        self.assertIn('ClientLocaleModOverlay',bridge)

    def test_errors_and_f12_are_originally_unchanged(self):
        files=['Client/Patches/UI/CommonUIAwakePatch.cs',
               'Client/Patches/UI/LocationSelectionAwakePatch.cs',
               'Client/Patches/UI/PreloaderUIAwakePatch.cs']
        contents='\n'.join(self.source(p) for p in files)
        calls=re.findall(r'NotificationManager\.DisplayMessageNotification\("([^"]+)"\)', contents)
        self.assertEqual(len(calls),5)
        self.assertEqual(set(calls),NOTICES)
        notices=self.profile['channels']['notifications']
        self.assertEqual(len(notices),4)
        self.assertEqual({x['source'] for x in notices},NOTICES)
        self.assertTrue(all(x['match_mode']=='exact' for x in notices))
        client=self.source('Client/TerritoryPlugin.cs')
        self.assertIn('[BepInPlugin("com.minesettimi.territories", "Tushonka Territories", "3.0.0")]',client)
        self.assertIn('Config.Bind("Debug", "Debug", false,',client)
        self.assertEqual(self.f12['plugin_guid'],'com.minesettimi.territories')
        self.assertEqual(self.f12['mod_version'],'3.0.0')
        self.assertIn('["com.minesettimi.territories"] = "com.minesettimi.territories"',
            (ROOT/'src/DisplayHooks.cs').read_text(encoding='utf-8-sig'))

    def test_wrong_source_pair_must_not_be_considered_verified(self):
        # Reject stale source changes independently of the seed_missing flag.
        for k in NEW_KEYS:
            with self.subTest(k=k):
                changed = self.en[k] + ' changed'
                self.assertNotEqual(self.rows[k]['source'], changed)
                self.assertEqual(self.rows[k]['match_mode'],'exact')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',required=True)
    a=parser.parse_args()
    CurrentSourceContract.original=a.original
    unittest.main(argv=['test_tushonka_300_r003.py'],verbosity=2)
