"""Source-only verification for the *fresh* Hideout Extensions 1.1.0 panel patch.

Not a Harmony, .NET, TMP rendering, or in-game test. Requires original source ZIP.
Usage: python -B docs/tools/test_20261116_hideout_extensions_rebuild_r004.py --original /path/to/HideoutExtensions-1.1.0.zip
"""
import argparse
import json
import re
import unittest
import zipfile
from pathlib import Path


def input_from_zip(z, suffix):
    candidates = [n for n in z.namelist() if n.endswith(suffix)]
    assert len(candidates) == 1, (suffix, candidates)
    return z.read(candidates[0]).decode('utf-8-sig')


def template_pattern(source):
    parts, end, names = [], 0, []
    for m in re.finditer(r'\{([A-Za-z_][A-Za-z_0-9]*|[0-9]+)\}', source):
        parts.append(re.escape(source[end:m.start()]))
        name = m.group(1)
        if name not in names:
            names.append(name)
            parts.append(r'(?P<%s>.+?)' % name)
        else:
            parts.append(r'(?P=%s)' % name)
        end = m.end()
    parts.append(re.escape(source[end:]))
    return ''.join(parts)


def replace_fields(translation, captures):
    for name, value in captures.items():
        translation = translation.replace('{' + name + '}', value)
    return translation


def simulate_text_rules(text, rows):
    """Independently model one TextRules pass against a fixed literal sample.

    This checks *data patterns*, not the C# runtime's actual implementation.
    """
    for row in rows:
        mode, source, target = row['match_mode'], row['source'], row['translation']
        if mode == 'exact':
            if text == source: text = target
        elif mode == 'segment':
            text = text.replace(source, target)
        elif mode in ('template', 'segment_template'):
            pattern = template_pattern(source)
            pattern = r'\A' + pattern + r'\Z' if mode == 'template' else pattern
            m = re.search(pattern, text, re.S)
            if m:
                rendered = replace_fields(target, m.groupdict())
                text = text[:m.start()] + rendered + text[m.end():]
        elif mode == 'regex_segment':
            # .NET named capture -> Python capture for the simple patterns in this profile.
            pattern = source.replace('(?<', '(?P<')
            m = re.search(pattern, text, re.S)
            if m:
                rendered = replace_fields(target, m.groupdict())
                text = text[:m.start()] + rendered + text[m.end():]
        else:
            raise AssertionError(mode)
    return text


class FreshPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2]
        with zipfile.ZipFile(ARGS.original) as original:
            cls.panel = input_from_zip(original, '/Client/OverviewIcons.cs')
            cls.spots = [json.loads(original.read(n).decode('utf-8-sig')) for n in original.namelist()
                         if '/spots/' in n and n.endswith('.json')]
            cls.original_plugin = input_from_zip(original, '/Client/Plugin.cs')
        cls.hooks = (cls.root / 'src/HideoutExtensionsBuildPanelHooks.cs').read_text(encoding='utf-8')
        cls.plugin = (cls.root / 'src/Plugin.cs').read_text(encoding='utf-8')
        cls.profile = json.loads((cls.root / 'translations/Hideout Extensions.json').read_text(encoding='utf-8'))
        cls.rows = cls.profile['channels']['small_ui']

    def test_version_and_original_definition(self):
        self.assertIn('public const string Version = "1.1.0";', self.original_plugin)
        self.assertIn('public const string Id = "jrs.hideoutextensions";', self.original_plugin)
        self.assertEqual((self.profile['target_spt'], self.profile['mod_version'], self.profile['mod_id']),
                         ('4.1.6', '1.1.0', 'jrs.hideoutextensions'))
        self.assertEqual(len(self.spots), 3)

    def test_original_writer_consumer_and_actions(self):
        for statement in ('body.text = string.Join("\\n", lines);', 'buildLabel.text = "BUILD";',
                          'buildLabel.text = "BUILDING";', 'Button("Close"',
                          '() => site?.Build()', 'build.interactable = locked == null && cost.All(r => r.Fulfilled);'):
            self.assertIn(statement, self.panel)
        self.assertIn('if (panel != null && text) panel.Refresh();', self.panel)
        self.assertIn('rect.gameObject.SetActive(true);', self.panel)
        self.assertIn('label.text = name.ToUpperInvariant();', self.panel)

    def test_name_descriptions_are_exactly_sourced(self):
        sources = {row['source'] for row in self.rows}
        for spot in self.spots:
            self.assertIn(spot['name'].upper(), sources)
            self.assertIn(spot['description'], sources)
        self.assertNotIn('WEST HALL', sources)  # External supplier not provided.

    def test_exact_buttons_and_unknown_names(self):
        for raw, expected in [('BUILD', '건설'), ('BUILDING', '건설 중'), ('CLOSE', '닫기')]:
            self.assertEqual(simulate_text_rules(raw, self.rows), expected)
        for raw in ('WEST HALL', 'UNSEEN ANNEX', 'Some other mod button', ''):
            self.assertEqual(simulate_text_rules(raw, self.rows), raw)

    def test_dynamic_status_and_units(self):
        samples = {
            'Build time: 4 h 00 min': '건설 시간: 4시간 00분',
            'Build time: 1 h 30 min': '건설 시간: 1시간 30분',
            'Build time: 59 min': '건설 시간: 59분',
            'Build time: 6 s': '건설 시간: 6초',
            'Being built': '건설 중',
            'Being built: 11 min left': '건설 중: 11분 남음',
            'Locked: Build the Annex south room first': '잠금: 먼저 별관 남쪽 방 건설을 완료해야 합니다.',
            'Locked: Requires EmergencyWall level 6': '잠금: 비상벽 시설 6레벨이 필요합니다.',
            'Locked: Tidy up the room behind the emergency wall first (Emergency Wall level 6)':
                '잠금: 먼저 비상벽 뒤쪽 공간을 정리해야 합니다(비상벽 6레벨).',
        }
        for raw, expected in samples.items():
            with self.subTest(raw=raw):
                self.assertEqual(simulate_text_rules(raw, self.rows), expected)

    def test_unmodified_material_color_quantity_and_tags(self):
        for raw in ('<color=#9fc27a>루블: 498,703,642 / 150,000</color>',
                    '<color=#c9705f>볼트: 0 / 4</color>',
                    '<size=110%>Unrelated English</size>'):
            self.assertEqual(simulate_text_rules(raw, self.rows), raw)
        for tag in ('<b><size=120%>', '</size></b>', '<color=#a8a69a>', '</color>'):
            self.assertIn(tag, self.hooks)

    def test_exact_narrow_harmony_registration(self):
        for method in ('AfterConstructor', 'AfterRefresh', 'PatchAssembly', 'Disable', 'RefreshLanguage'):
            self.assertIn(method, self.hooks)
        for datum in ('HideoutExtensions.OverviewIcons+Panel', '"Refresh"', '"rect"', '"body"', '"buildLabel"'):
            self.assertIn(datum, self.hooks)
        self.assertIn('Patched.Add(assembly);', self.hooks)
        self.assertLess(self.hooks.index('owner.Patch(refresh'), self.hooks.index('Patched.Add(assembly);'))
        self.assertIn('OnAssemblyLoad', self.hooks)
        self.assertIn('HideoutExtensionsBuildPanelHooks.Enable(', self.plugin)
        self.assertIn('HideoutExtensionsBuildPanelHooks.RefreshLanguage();', self.plugin)
        self.assertIn('HideoutExtensionsBuildPanelHooks.Disable();', self.plugin)
        self.assertNotIn('PatchAll(', self.hooks)
        self.assertNotIn('HideoutExtensionsUiHooks', self.hooks)

    def test_no_mod_source_edit_and_preserve_logic(self):
        # Source and settings are only read through the ZIP; patch is addon-side only.
        self.assertIn('owner.Patch(refresh, postfix:', self.hooks)
        self.assertNotIn('Prefix(object __instance)', self.hooks)
        self.assertNotIn('SetValue(__instance', self.hooks)
        self.assertNotIn('return false; // skip original', self.hooks)
        self.assertIn('body.GetPreferredValues(', self.hooks)
        self.assertIn('rect.sizeDelta', self.hooks)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', required=True)
    ARGS = parser.parse_args()
    unittest.main(argv=['static-panel-contract-test'], verbosity=2)
