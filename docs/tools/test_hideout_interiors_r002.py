"""R002 source alignment / scope regression. Static tests, NOT game execution.

Source supplied with the conversation is copied unchanged to docs/reference-data.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / 'docs/reference-data/HideoutInteriors-0.1.0/HideoutInteriors-main.zip'
UI = ROOT / 'translations/Hideout Interiors.json'
F12 = ROOT / 'config-ui/jrs.hideoutinteriors.json'
HOOK = ROOT / 'src/HideoutInteriorsUiHooks.cs'
PLUGIN = ROOT / 'src/Plugin.cs'


class R002(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ui = json.loads(UI.read_text(encoding='utf-8'))
        cls.config = json.loads(F12.read_text(encoding='utf-8'))
        cls.hook = HOOK.read_text(encoding='utf-8')
        cls.plugin = PLUGIN.read_text(encoding='utf-8')
        with zipfile.ZipFile(MOD) as z:
            cls.src = {p: z.read('HideoutInteriors-main/Client/' + p).decode('utf-8-sig')
                       for p in ('Plugin.cs', 'Interiors.cs', 'Interiors.Decor.cs',
                                 'Interiors.Gizmo.cs', 'Interiors.Catalog.cs', 'Interiors.Items.cs')}

    def test_f12_exact_original_pairs(self):
        c = self.config
        self.assertEqual((c['plugin_guid'], c['mod_version']), ('jrs.hideoutinteriors', '0.1.0'))
        original = '\n'.join(self.src.values())
        self.assertEqual(len(c['entries']), 5)
        self.assertEqual({x['source'] for x in c['categories']}, {'General', 'Decorating'})
        for e in c['entries']:
            pattern = r'config.Bind\("' + re.escape(e['section']) + r'",\s*"' + re.escape(e['key']) + r'"'
            self.assertRegex(original, pattern)
            self.assertIn('"' + e['source_description'] + '"', original)
            self.assertEqual(e['source_display_name'], e['key'])
            self.assertFalse(e['values'])
            self.assertTrue(e['translation_description'])

    def test_static_ui_matches_screen_and_tags(self):
        doc = self.ui
        self.assertEqual((doc['mod_id'], doc['mod_version']), ('jrs.hideoutinteriors', '0.1.0'))
        self.assertIn('small_ui',doc['channels'])
        rows = doc['channels']['small_ui'][:17]  # R002 contract preserved after R003 extension
        self.assertEqual(len(rows), 17)
        exact = [r for r in rows if r['match_mode'] == 'exact']
        self.assertEqual(len(exact), 16)
        src = self.src['Interiors.Catalog.cs']
        self.assertIn('Text("Title", panel, "DECORATE"', src)
        self.assertIn('"Button " + label', src)
        self.assertIn('label.text = kind == "Hidden"', src)
        self.assertIn('if (query.Length > 0 && e.Name.IndexOf(query', src)
        kinds = re.search(r'string\[\] Kinds\s*=\s*\{(.+?)\};', src).group(1)
        categories = re.findall(r'"([A-Za-z]+)"', kinds)
        self.assertEqual(len(categories), 10)
        self.assertTrue(set(categories).issubset({r['source'] for r in exact}))
        self.assertEqual(len({r['source'] for r in exact}), len(exact))
        self.assertEqual([r['source'] for r in rows if r['match_mode'] == 'template'], ['Hidden ({count})'])
        # R002 prefix stays unchanged; R004 adds a separate hidden-list hint only.
        self.assertNotIn('Search...', {r['source'] for r in rows})
        self.assertNotIn('click to show', {r['source'] for r in rows})

    def test_target_scoped_and_original_values_safe(self):
        hook = self.hook
        for needle in ('AssemblyName = "HideoutInteriors"', 'TypeName = "HideoutInteriors.Interiors"',
                       '"Text"', '"FillTab"', 'Postfix', 'AfterFillTab',
                       'typeof(TextMeshProUGUI)', '"tabButtons"', 'Item2', 'Item4',
                       'RefreshLanguage()', 'AppDomain.CurrentDomain.AssemblyLoad'):
            self.assertIn(needle, hook)
        self.assertIn('if (__0 != "Title" && __0 != "Info" && __0 != "Label") return;',hook)
        self.assertNotIn('Transpiler', hook)
        self.assertNotIn('Input.inputString', hook)
        self.assertNotIn('IndexOf(query', hook)
        self.assertIn('private static void AfterSearchLook()', hook)  # R005 exact placeholder only
        self.assertIn('AfterStatus', hook)
        self.assertIn('AfterDecorTip', hook)
        self.assertIn('HideoutInteriorsUiHooks.Enable', self.plugin)
        self.assertIn('HideoutInteriorsUiHooks.RefreshLanguage', self.plugin)
        self.assertIn('HideoutInteriorsUiHooks.Disable', self.plugin)
        self.assertIn('hideoutInteriorsHarmony?.UnpatchSelf()', self.plugin)
        # Regression against accidental upstream edits to the source reference.
        self.assertIn('config.Bind("Decorating", "Enabled", true,',self.src['Interiors.Decor.cs'])
        self.assertIn('if (tab != "All" && e.Kind != tab) continue;',self.src['Interiors.Catalog.cs'])

    def test_supported_mod_mapping(self):
        config = (ROOT/'build/build_supported_mods.py').read_text(encoding='utf-8')
        self.assertIn('jrs.hideoutinteriors|jrs.hideoutinteriors',config)
        self.assertIn('Hideout Interiors', (ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
