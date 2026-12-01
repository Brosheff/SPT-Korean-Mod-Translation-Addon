"""Source-scoped static contract checks for Tushonka Territories 3.0.0 R002.

Pass --original with the user-supplied source ZIP. These checks do not
compile the client or attest to in-game Harmony execution.
"""
import argparse
import json
from pathlib import Path
import re
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
NOTICES = {
    "Error loading Reputation tab button from bundle.": "번들에서 평판 탭 버튼을 불러오지 못했습니다.",
    "Error loading Reputation screen from bundle.": "번들에서 평판 화면을 불러오지 못했습니다.",
    "Error loading territory map from bundle.": "번들에서 영토 지도를 불러오지 못했습니다.",
    "Error loading territory description from bundle.": "번들에서 영토 설명을 불러오지 못했습니다.",
}

class Contract(unittest.TestCase):
    original = None

    @classmethod
    def setUpClass(cls):
        cls.profile = json.loads((ROOT / 'translations/Tushonka Territories.json').read_text(encoding='utf-8'))
        cls.display = (ROOT / 'src/DisplayHooks.cs').read_text(encoding='utf-8-sig')
        cls.z = zipfile.ZipFile(cls.original)
        roots = {name.split('/')[0] for name in cls.z.namelist() if '/' in name and not name.endswith('/')}
        if len(roots) != 1 or next(iter(roots)) not in ('TushonkaTerritories-master', 'TushonkaTerritories-3.0.0'):
            raise AssertionError('Unrecognized original source ZIP root: ' + repr(roots))
        cls.source_root = next(iter(roots))

    @classmethod
    def tearDownClass(cls):
        cls.z.close()

    def upstream(self, path):
        return self.z.read(self.source_root + '/' + path).decode('utf-8-sig')

    def test_source_calls_all_four_notifications(self):
        cs = self.upstream('Client/Patches/UI/CommonUIAwakePatch.cs') + '\n' + self.upstream('Client/Patches/UI/LocationSelectionAwakePatch.cs')
        found = re.findall(r'NotificationManager\.DisplayMessageNotification\("([^"]+)"\)', cs)
        self.assertEqual(set(found), set(NOTICES))
        self.assertEqual(len(found), 4)

    def test_caller_guid_is_exact_and_profile_is_the_same(self):
        self.assertIn('[BepInPlugin("com.minesettimi.territories", "Tushonka Territories", "3.0.0")',
                      self.upstream('Client/TerritoryPlugin.cs'))
        self.assertEqual(self.profile['mod_id'], 'com.minesettimi.territories')
        self.assertEqual(self.profile['mod_version'], '3.0.0')
        self.assertEqual(self.display.count('["com.minesettimi.territories"] = "com.minesettimi.territories"'), 1)
        self.assertIn('var profile = FindCallingPluginProfile();', self.display)
        self.assertIn('profiles.HasRules(profile, "notifications")', self.display)
        self.assertIn('profiles.Translate(profile, "notifications", input, culture)', self.display)
        self.assertIn('!LocaleMode.IsKoreanCulture(culture)', self.display)

    def test_only_exact_notification_rules(self):
        rules = self.profile['channels']['notifications']
        self.assertEqual(len(rules), 4)
        self.assertEqual({r['source']: r['translation'] for r in rules}, NOTICES)
        self.assertEqual(len({r['id'] for r in rules}), 4)
        self.assertTrue(all(r['match_mode'] == 'exact' for r in rules))
        self.assertGreaterEqual(len(self.profile['channels']['locale']), 15)  # R003 appends six newly audited source locales

    def test_originating_error_bypass_not_changed(self):
        # We change only the Addon's string input at its scoped notification prefix;
        # the source still returns after a missing prefab, exactly as before.
        cs = self.upstream('Client/Patches/UI/LocationSelectionAwakePatch.cs')
        self.assertIn('if (territoryMap is null)', cs)
        self.assertIn('if (descriptionAsset is null)', cs)
        self.assertEqual(cs.count('return;'), 2)

    def test_unreachable_screen_message_is_not_mistaken_for_runtime_proof(self):
        cs = self.upstream('Client/Patches/UI/CommonUIAwakePatch.cs')
        marker = 'GameObject? reputationScreen = TerritoryPlugin.BundleLoader.Bundle.LoadAsset<GameObject>("ReputationPanel.prefab");'
        self.assertIn(marker, cs)
        self.assertIn('if (reputationTab == null)\n        {\n            TerritoryPlugin.PluginLogger.LogError("Failed to load bundle.");\n            NotificationManager.DisplayMessageNotification("Error loading Reputation screen from bundle.");', cs)

if __name__ == '__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--original', required=True, help='original TushonkaTerritories-master.zip')
    ns = args.parse_args()
    Contract.original = ns.original
    unittest.main(argv=['test_20261113_tushonka_r002.py'], verbosity=2)
