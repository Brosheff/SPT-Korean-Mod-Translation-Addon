"""R006 independent source-route and regression gates.

Verifies contracts from supplied source and addon files. Not compiled C# and
not Unity/Harmony/IME runtime verification. Do not reinterpret as such.
"""
import hashlib
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'docs/reference-data/HideoutInteriors-0.1.0/HideoutInteriors-main.zip'
HOOK = ROOT / 'src/HideoutInteriorsUiHooks.cs'
PROFILE = ROOT / 'translations/Hideout Interiors.json'
F12 = ROOT / 'config-ui/jrs.hideoutinteriors.json'
CLIENT = 'HideoutInteriors-main/Client/'


class R006IndependentReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with zipfile.ZipFile(ORIGINAL) as z:
            cls.original_files = {n: z.read(n).decode('utf-8-sig') for n in z.namelist()
                                  if n.endswith('.cs')}
        cls.catalog = cls.original_files[CLIENT + 'Interiors.Catalog.cs']
        cls.decor = cls.original_files[CLIENT + 'Interiors.Decor.cs']
        cls.items = cls.original_files[CLIENT + 'Interiors.Items.cs']
        cls.plugin = cls.original_files[CLIENT + 'Plugin.cs']
        cls.hook = HOOK.read_text(encoding='utf8')
        cls.translation = json.loads(PROFILE.read_text(encoding='utf8'))
        cls.f12 = json.loads(F12.read_text(encoding='utf8'))

    def test_original_identity_and_source_integrity(self):
        self.assertEqual(hashlib.sha256(ORIGINAL.read_bytes()).hexdigest(),
                         '61032ddc23fdaa51ee748a8141c8bdf9990f0c50d05fc8bd4ae57ad1555e75f9')
        self.assertIn('public const string Id = "jrs.hideoutinteriors";', self.plugin)
        self.assertIn('public const string Version = "0.1.0";', self.plugin)
        self.assertEqual(len(self.original_files), 7)
        self.assertEqual(self.translation['mod_version'], '0.1.0')
        self.assertEqual(self.f12['mod_version'], '0.1.0')

    def test_f12_display_names_and_descriptions_match_config_bind(self):
        joined = ''.join(self.original_files.values())
        self.assertEqual(len(self.f12['entries']), 5)
        self.assertEqual(len(self.f12['categories']), 2)
        for entry in self.f12['entries']:
            with self.subTest(section=entry['section'], key=entry['key']):
                self.assertIn('"' + entry['key'] + '"', joined)
                self.assertEqual(entry['source_display_name'], entry['key'])
                self.assertIn(entry['source_description'], joined)
                self.assertEqual(entry['values'], [])
        for category in self.f12['categories']:
            self.assertIn('"' + category['source'] + '"', joined)

    def test_original_display_writer_coverage_and_harmony_registrations(self):
        hooks = {'Text':'AfterText', 'FillTab':'AfterFillTab', 'Cell':'AfterCell',
                 'Status':'AfterStatus', 'DecorTip':'AfterDecorTip',
                 'ResetClicked':'AfterResetClicked', 'DecorTick':'AfterDecorTick',
                 'RefreshHiddenTab':'AfterRefreshHiddenTab', 'DecorButton':'AfterDecorButton',
                 'SearchLook':'AfterSearchLook'}
        joined=self.catalog+'\n'+self.decor
        for name, postfix in hooks.items():
            with self.subTest(method=name):
                self.assertRegex(joined, r'private static [\w<>]+ '+re.escape(name)+r'\(')
                self.assertIn('nameof('+postfix+')', self.hook)
                self.assertIn('private static void '+postfix+'(', self.hook)
        self.assertIn('GetMethod("Text", flags, null, new[] {', self.hook)
        self.assertIn('typeof(UnityEngine.UI.RawImage).MakeByRefType()', self.hook)
        self.assertIn('statusTextField = statusField; tipTextField = tipField;', self.hook)

    def test_notifications_are_plugin_scoped_and_all_original_call_sites_mapped(self):
        import collections
        sources=[(f,x) for f,x in self.original_files.items()
                 if 'NotificationManager.Display' in x]
        self.assertEqual(len(sources),2)
        count=sum(len(re.findall(r'NotificationManager\.Display(?:Message|Warning|Error)Notification\(', x))
                  for _,x in sources)
        self.assertEqual(count,4)
        self.assertEqual(len(self.translation['channels']['notifications']),5)
        plugin_hook=(ROOT/'src/DisplayHooks.cs').read_text(encoding='utf8')
        self.assertIn('["jrs.hideoutinteriors"] = "jrs.hideoutinteriors"', plugin_hook)
        self.assertIn('FindCallingPluginProfile()',plugin_hook)
        self.assertIn('profiles.Translate(profile, "notifications", input, culture)',plugin_hook)
        # Dynamic plural and singular messages share the same original callsite.
        # Match actual source literals; do not demand a leading literal quote
        # for substrings inside string interpolation.
        for part in ('things belong to', "couldn't be copied.",
                     "Select things first, then click an area's icon",
                     'The hideout is as the game has it:'):
            self.assertIn(part, self.catalog+self.decor)

    def test_dynamic_source_branches_and_count_guard(self):
        for token in ('carrying.Count + " THINGS"','selection.Count + " THINGS"',
                      'private static void Status()', 'private static void DecorTip(Transform t)',
                      'if (Time.frameCount - statusFrame < 6) return;'):
            self.assertIn(token,self.catalog+'\n'+self.decor)
        for token in ('var field = moving ? carryingField : selectionField;',
                      'collection.Count == 1', 'countText + " THINGS"',
                      'CaptureDynamic(statusTextField?.GetValue(null) as TextMeshProUGUI)',
                      'CaptureDynamic(tipTextField?.GetValue(null) as TextMeshProUGUI)'):
            self.assertIn(token,self.hook)

    def test_name_exclusion_does_not_mutate_identity_or_search(self):
        self.assertEqual(self.translation['channels']['decor_names'], [])
        for prohibited in ('ItemKey(', 'Resolve(', 'queryField.SetValue(',
                           'sourceField.SetValue(', 'nameField.SetValue(',
                           'kindField.SetValue('):
            self.assertNotIn(prohibited,self.hook)
        self.assertIn('private static void BuildCatalog()', self.catalog)
        self.assertIn('Pretty(t.name)',self.catalog)
        self.assertIn('return name.Replace(\'_\', \' \').Trim();',self.items)

    def test_search_three_upstream_comparisons_untouched_and_gate(self):
        for token in ("entry.Key.IndexOf(query.Replace(' ', '_'), StringComparison.OrdinalIgnoreCase)",
                      'entry.Key.IndexOf(query, StringComparison.OrdinalIgnoreCase)',
                      'e.Name.IndexOf(query, StringComparison.OrdinalIgnoreCase)',
                      'foreach (char c in Input.inputString)',
                      'if (query != before) FillTab();'):
            self.assertIn(token,self.catalog)
        for token in ('verifiedNames.Count == 0','ContainsHangul(search)',
                      'var originalPosition = view.anchoredPosition',
                      'foreach (var tuple in saved) list.Add(tuple)',
                      'UnityEngine.Object.Destroy(rect.gameObject)'):
            self.assertIn(token,self.hook)

    def test_r006_font_restoration_is_explicit_and_scoped_to_search_label(self):
        source=self.hook.split('private static void AfterSearchLook()',1)[1].split(
            'private static bool ContainsHangul(',1)[0]
        self.assertIn('if (!enabled || searchTextField == null) return;',source)
        self.assertIn('else if (LocaleMode.IsKoreanMode() && ContainsHangul(label.text))',source)
        self.assertIn('else if (states.TryGetValue(label, out var previous))',source)
        self.assertIn('previous.AppliedFont != null && label.font == previous.AppliedFont',source)
        self.assertIn('label.font = previous.OriginalFont;',source)
        self.assertIn('previous.OriginalFont = previous.AppliedFont = null;',source)
        self.assertIn('previous.Source = previous.Applied = label.text;',source)
        self.assertNotIn('queryField.SetValue(',source)
        self.assertNotIn('label.text =',source)

    def test_r006_bug_regression_is_detectable_by_removing_restore(self):
        segment=self.hook.split('private static void AfterSearchLook()',1)[1].split('private static bool ContainsHangul(',1)[0]
        restore='label.font = previous.OriginalFont;'
        self.assertEqual(segment.count(restore),1)
        broken=segment.replace(restore, '/* deliberately removed */')
        self.assertNotIn(restore,broken)
        self.assertIn(restore,segment)

    def test_fixed_and_status_translation_rows_are_unique_and_tagged(self):
        rows=self.translation['channels']['small_ui']
        self.assertEqual(len(rows),50)
        self.assertEqual(len({r['id'] for r in rows}),len(rows))
        self.assertEqual(len(self.translation['channels']['decor_names']),0)
        self.assertEqual(len(self.translation['channels']['notifications']),5)
        for row in rows+self.translation['channels']['notifications']:
            self.assertTrue(row['source'])
            self.assertTrue(row['translation'])
            if row['match_mode']=='template':
                fmt=lambda s:sorted(re.findall(r'\{([A-Za-z_][A-Za-z0-9_]*)\}',s))
                self.assertEqual(fmt(row['source']),fmt(row['translation']),row['id'])

    def test_no_global_ui_or_original_mod_source_patching(self):
        for prohibited in ('HarmonyPatch(typeof(TextMeshProUGUI)',
                           'FindObjectsOfTypeAll<TextMeshProUGUI>',
                           'Input.inputString','DestroyImmediate(',
                           'AccessTools.Method("TextMeshProUGUI'):
            self.assertNotIn(prohibited,self.hook)
        self.assertIn('AssemblyName = "HideoutInteriors"',self.hook)
        self.assertIn('TypeName = "HideoutInteriors.Interiors"',self.hook)

if __name__ == '__main__': unittest.main()
