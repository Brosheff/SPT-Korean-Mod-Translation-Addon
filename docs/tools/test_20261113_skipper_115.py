#!/usr/bin/env python3
"""Static negative/positive source-contract tests; not a C# or in-game test."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'docs/reference-data/Skipper-1.1.5'
ADDON = ROOT / 'src/SmallUiLiteralHooks.cs'

class SkipperSourceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plugin = (ORIGINAL/'SkipperPlugin.cs').read_text(encoding='utf-8-sig')
        cls.ui = (ORIGINAL/'QuestObjectiveViewPatch.cs').read_text(encoding='utf-8-sig')
        cls.hook = ADDON.read_text(encoding='utf-8-sig')
        cls.small = json.loads((ROOT/'translations/Skipper.json').read_text(encoding='utf-8-sig'))
        cls.f12 = json.loads((ROOT/'config-ui/com.terkoiz.skipper.json').read_text(encoding='utf-8-sig'))

    def test_identity_and_original_user_surface(self):
        self.assertIn('[BepInPlugin("com.terkoiz.skipper", "Terkoiz.Skipper", "1.1.5")]', self.plugin)
        self.assertIn('<AssemblyName>terkoiz-skipper</AssemblyName>',
                      (ROOT/'docs/reference-data/Skipper-1.1.5/Terkoiz.Skipper.csproj').read_text())
        sources = {row['source'] for row in self.small['channels']['small_ui']}
        self.assertEqual(sources, {'SKIP', 'Are you sure you want to autocomplete this quest objective?', 'Confirmation'})
        self.assertEqual(len(self.small['channels']['small_ui']), 3)
        self.assertIn('skipButton.SetRawText("SKIP", 22)', self.ui)
        self.assertRegex(self.ui, r'OnClick\.AddListener\(\(\)\s*=>\s*ItemUiContext\.Instance\.ShowMessageWindow\(')
        for text in sources:
            self.assertIn('"' + text + '"', self.ui)

    def test_captured_click_callback_has_dedicated_target(self):
        # The original callback is compiled separately from PatchPostfix.
        self.assertIn('new Target("smallui.skipper", "terkoiz-skipper", "Terkoiz.Skipper.QuestObjectiveViewPatch", "PatchPostfix", 5)',self.hook)
        self.assertRegex(self.hook, r'new Target\("smallui\.skipper", "terkoiz-skipper", "Terkoiz\.Skipper\.QuestObjectiveViewPatch",\s*"<PatchPostfix>b__", includeNestedTypes: true, generatedLambdaPrefix: true\)')
        self.assertIn('if (type == rootType || !method.Name.StartsWith(target.MethodName, StringComparison.Ordinal)) continue;', self.hook)
        self.assertIn('if (!ContainsTranslatableLiteral(method, target.ProfileId)) continue;', self.hook)
        self.assertIn('if (shouldTranslate)', self.hook)
        self.assertIn('yield return new CodeInstruction(OpCodes.Call, RuntimeTranslator);', self.hook)
        self.assertIn('if (profiles == null || !LocaleMode.IsKoreanMode()) return source;', self.hook)

    def test_late_load_and_destroy(self):
        self.assertIn('var isSkipper = string.Equals(assemblyName, "terkoiz-skipper", StringComparison.OrdinalIgnoreCase);',self.hook)
        self.assertIn('if (!isSkipper && !isDoomArcade',self.hook)
        self.assertIn('AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;',self.hook)
        self.assertIn('AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;',self.hook)
        plugin = (ROOT/'src/Plugin.cs').read_text(encoding='utf-8-sig')
        self.assertIn('SmallUiLiteralHooks.Enable(smallUiHarmony, assemblies, data)',plugin)
        self.assertIn('smallUiHarmony?.UnpatchSelf();',plugin)

    def test_f12_source_keys_and_body(self):
        self.assertEqual(self.f12['plugin_guid'],'com.terkoiz.skipper')
        self.assertEqual(self.f12['mod_version'],'1.1.5')
        self.assertEqual(len(self.f12['entries']),3)
        for row in self.f12['entries']:
            self.assertEqual(row['section'],'Main')
            self.assertIn('"' + row['key'] + '"',self.plugin)
            self.assertIn('"' + row['source_description'] + '"',self.plugin)
            self.assertTrue(row['translation_description'])
        self.assertIn('new KeyboardShortcut(KeyCode.LeftControl)',self.plugin)
        self.assertIn('if (button.name != SkipButtonName) continue;',self.plugin)
        self.assertIn('skipButton.gameObject.name = SkipperPlugin.SkipButtonName;',self.ui)
        self.assertIn('SetConditionCurrentValue(questController, quest, condition);',self.ui)

    def test_scope_negative_contract(self):
        # No GUI global interception, no PatchPostfix nested wildcard and no
        # text substitution of internal SkipButton name.
        lines = [line for line in self.hook.splitlines() if 'new Target("smallui.skipper"' in line]
        self.assertEqual(len(lines),2)
        self.assertNotIn('new Target("smallui.skipper", "terkoiz-skipper", "*"',self.hook)
        self.assertNotIn('SkipButton", "건너뛰기',self.hook)
        self.assertNotIn('new Target("com.dark.btrlightkeeperskipper"',self.hook)

if __name__ == '__main__':
    unittest.main()
