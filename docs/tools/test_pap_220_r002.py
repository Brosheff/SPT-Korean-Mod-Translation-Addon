"""Pack-a-Punch 2.2.0 R002 verified renderer/notification source contract.

Checks source semantics and translation rows against the actual supplied original.
This is static analysis, not a compiled Harmony/Unity integration test.
"""
import argparse
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
PAP = 'com.kennerz.paphideoutmodule'
class Contract(unittest.TestCase):
    original = None
    @classmethod
    def setUpClass(cls):
        cls.p = json.loads((ROOT/'translations/Pack-a-Punch.json').read_text(encoding='utf8'))
        cls.ray = json.loads((ROOT/'translations/Ray Gun.json').read_text(encoding='utf8'))
        cls.thunder = json.loads((ROOT/'translations/Thundergun.json').read_text(encoding='utf8'))
        cls.hooks = (ROOT/'src/PaPHideoutUiHooks.cs').read_text(encoding='utf8')
        cls.shared = (ROOT/'src/KennerzPromptText.cs').read_text(encoding='utf8')
        cls.display = (ROOT/'src/DisplayHooks.cs').read_text(encoding='utf8')
        cls.normal = (cls.original/'src/PaPNormalGame.cs').read_text(encoding='utf8')
        cls.menu = (cls.original/'src/PaPInteractionMenu.cs').read_text(encoding='utf8')
        cls.client = (cls.original/'src/PaPHideoutModule.cs').read_text(encoding='utf8')
        cls.rock = (cls.original/'src/PaPHideoutRocks.cs').read_text(encoding='utf8')
        cls.patches = (cls.original/'src/PaPPatches.cs').read_text(encoding='utf8')

    def test_three_owner_version_selection_and_display(self):
        self.assertIn('return (string)owner["route"] == Route;',self.normal)
        self.assertIn('Prompt.Draw();',self.normal)
        self.assertIn('GUI.Label(new Rect(x, y, w, 40f * s), "YOUR NORMAL GAMEPLAY"',self.normal)
        self.assertIn('GUI.Button(',self.normal)
        self.assertIn('var note =', self.normal.replace('string note =', 'var note ='))
        self.assertIn('"PaPHideoutModule.PaPNormalGame+Prompt"',self.hooks)
        self.assertIn('"PaPHideoutModule.PaPNormalGame+Look"',self.hooks)
        for filename, marker in [('RaygunUiHooks.cs','Raygun.RaygunNormalGame+Prompt'),('ThundergunUiHooks.cs','Thundergun.ThundergunNormalGame+Prompt')]:
            source=(ROOT/'src'/filename).read_text()
            self.assertIn(marker,source)
            self.assertIn('KennerzPromptText.Translate(profiles, source, culture)',source)
            self.assertIn('GuiTranspiler',source)
        self.assertIn('GuiTranspiler',self.hooks)
        self.assertIn('typeof(GUI).GetMethod("Label"',self.hooks)
        self.assertIn('typeof(GUI).GetMethod("Button"',self.hooks)

    def test_note_pre_render_height_and_scroll_share_translation(self):
        self.assertIn('count += TryPatch(height, nameof(BeforeNoteHeight)',self.hooks)
        self.assertIn('count += TryPatch(scroll, nameof(BeforeScrollNote)',self.hooks)
        self.assertIn('BeforeNoteHeight(ref string __0) => __0 = TranslatePrompt(__0);',self.hooks)
        self.assertIn('BeforeScrollNote(ref string __1) => __1 = TranslatePrompt(__1);',self.hooks)
        self.assertIn('text.Split(\'\\n\')',self.shared)
        self.assertIn('source.Substring(2)',self.shared)
        self.assertIn('NewHeading',self.shared)
        self.assertIn('data.Translate(Pap, "small_ui"',self.shared)
        self.assertIn('data.Translate(Ray, "raygun_ui"',self.shared)
        self.assertIn('data.Translate(Thunder, "thundergun_ui"',self.shared)

    def test_pap_ui_rows_source_and_siblings_present(self):
        rows=self.p['channels']['small_ui'][1:]
        self.assertEqual(len(rows),23)
        self.assertEqual(len(set(x['id'] for x in rows)),23)
        for item in rows:
            self.assertEqual(item['match_mode'],'exact')
            self.assertTrue(item['translation'])
            # Original C# often concatenates long UI strings: verify distinguishing source portions.
            s=item['source']
            if '• ' == s[:2]:
                self.assertIn(s.split('</b>')[0][:20],self.normal)
            elif s == 'NEW':
                self.assertIn('>NEW</size></color>', self.normal)
            elif s in ['OFF','ON','CONFIRM','REMOVE IT','KEEP IT','YOUR NORMAL GAMEPLAY']:
                self.assertIn('"'+s+'"',self.normal)
        for ch,name in [('raygun_ui',self.ray),('thundergun_ui',self.thunder)]:
            entries=name['channels'][ch]
            self.assertTrue(any(x['source']=='YOUR NORMAL GAMEPLAY' for x in entries))
            self.assertTrue(any('turning it off in F12' in x['source'] for x in entries))

    def test_menu_presentation_only_and_callbacks_preserved(self):
        self.assertIn('private void Rebuild(List<(string name, Action action)> options)', self.menu)
        self.assertIn('Name = o.name',self.menu)
        self.assertIn('Action = o.action ?? (() => { })',self.menu)
        self.assertIn('new ValueTuple<string, Action>',self.hooks)
        self.assertIn('option.Item2',self.hooks)
        self.assertIn('"interactions", option.Item1',self.hooks)
        self.assertIn('typeof(List<ValueTuple<string, Action>>)',self.hooks)
        rows=self.p['channels']['interactions']
        self.assertEqual(len(rows),12)
        self.assertEqual(len(set(x['id'] for x in rows)),12)
        sources=self.client+'\n'+self.rock
        for row in rows:
            # Static fragments of interpolated expressions are verified by literal pieces.
            lit=row['source'].split('{')[0]
            self.assertIn(lit,sources, row['id'])
        self.assertIn('PaPRegistry.IsInfused(weapon.Id)',self.client)

    def test_scoped_notifications_and_variable_retention(self):
        self.assertIn('["'+PAP+'"] = "'+PAP+'"',self.display)
        self.assertIn('var profile = FindCallingPluginProfile();',self.display)
        self.assertIn('profiles.HasRules(profile, "notifications")',self.display)
        self.assertIn('profiles.Translate(profile, "notifications", input, culture)',self.display)
        rows=self.p['channels']['notifications']
        self.assertEqual(len(rows),23)
        self.assertEqual(len({x['id'] for x in rows}),23)
        for row in rows:
            self.assertEqual(set(re.findall(r'\{([^{}]+)\}',row['source'])),set(re.findall(r'\{([^{}]+)\}',row['translation'])))
            self.assertIn(row['match_mode'],('exact','template'))
        self.assertIn('private static void Warn(string message)',self.client)
        self.assertIn('NotificationManager.DisplayWarningNotification(message',self.client)
        self.assertIn('private static void Notify(string message)',self.client)
        self.assertIn('NotificationManager.DisplayMessageNotification(n)',self.normal)
        self.assertIn('NotificationManager.DisplayMessageNotification($"{name}: the 115 fades."',self.patches)

    def test_current_round_does_not_translate_identity_keys(self):
        code=self.hooks+'\n'+self.shared
        for literal in ['Kennerz.NormalGame.Mods','STRIP 115 POWERS','PaPRestartQuest']:
            self.assertNotIn('Replace("'+literal,code)
        self.assertIn('option.Item2',self.hooks)
        self.assertIn('GUI.Button(rect, TranslatePrompt(source), style)',self.hooks)
        self.assertIn('GUI.Label(rect, TranslatePrompt(source), style)',self.hooks)
        self.assertNotIn('return false;',self.hooks)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--original', type=pathlib.Path, required=True)
    opts=ap.parse_args()
    Contract.original=opts.original
    unittest.main(argv=['test_pap_220_r002.py'],verbosity=2)
