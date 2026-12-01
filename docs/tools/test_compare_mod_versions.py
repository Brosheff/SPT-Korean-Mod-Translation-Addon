"""Update report regressions using independent temporary upstream inputs."""
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from contextlib import redirect_stdout, redirect_stderr
import io

from compare_mod_versions import compare, normalized_inventory, profile_index, main


class UpdateDiff(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.old = self.root / 'old'
        self.new = self.root / 'new'
        self.old.mkdir(); self.new.mkdir()

    def put(self, root, name, data):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding='utf-8')

    def report(self):
        return compare(normalized_inventory(self.old), normalized_inventory(self.new))

    def test_json_changed_added_removed_and_preserved(self):
        self.put(self.old, 'en.json', {'title': 'Old title', 'same': 'Keep', 'gone': 'Removed'})
        self.put(self.new, 'en.json', {'title': 'New title', 'same': 'Keep', 'new': 'Added'})
        r = self.report()
        self.assertEqual({'added': 1, 'removed': 1, 'changed': 1, 'unchanged': 1}, r['summary'])
        change = r['candidates']['changed'][0]
        self.assertEqual('/title', change['after']['locator'])
        self.assertEqual('Old title', change['before']['source'])
        self.assertEqual('review_required', change['action'])
        self.assertEqual('preserve_text_review_context', r['candidates']['unchanged'][0]['action'])

    def test_offset_shift_does_not_pair_unrelated_code_strings(self):
        self.put(self.old, 'Ui.cs', 'void Draw() { Label("Same"); Label("Same"); Label("Old"); }')
        self.put(self.new, 'Ui.cs', '// inserted comment\nvoid Refresh() { Label("New"); Label("Same"); Label("Same"); }')
        r = self.report()
        self.assertEqual({'added': 1, 'removed': 1, 'changed': 0, 'unchanged': 2}, r['summary'])
        self.assertEqual('Ui.cs', r['code_review_files'][0]['file'])
        self.assertTrue(all(c['action'] == 'preserve_text_review_context' for c in r['candidates']['unchanged']))

    def test_identical_literals_with_changed_method_still_require_review(self):
        self.put(self.old, 'Ui.cs', 'void Draw() { Label("Same"); }')
        self.put(self.new, 'Ui.cs', 'void Draw(int state) { OtherApi("Same"); }')
        r = self.report()
        self.assertEqual(1, r['summary']['unchanged'])
        self.assertEqual(1, len(r['code_review_files']))

    def test_numeric_json_change_and_unparsed_file_are_not_hidden(self):
        self.put(self.old, 'quest.json', {'text': 'Find items', 'count': 2})
        self.put(self.new, 'quest.json', {'text': 'Find items', 'count': 5})
        self.put(self.new, 'broken.json', '{broken')
        r = self.report()
        self.assertEqual('preserve_text_review_context', r['candidates']['unchanged'][0]['action'])
        self.assertIn('broken.json', r['unparsed_files']['after'])
        self.assertEqual('quest.json', r['files']['changed'][0]['file'])

    def test_same_input_preserves_candidates(self):
        self.put(self.old, 'en.json', {'text': 'Same'})
        inv = normalized_inventory(self.old)
        r = compare(inv, inv)
        self.assertEqual('preserve_text', r['candidates']['unchanged'][0]['action'])
        self.assertEqual([], r['files']['changed'])

    def test_zip_wrapper_prefix_is_explicit_and_exclusions_visible(self):
        oldzip, newzip = self.root / 'old.zip', self.root / 'new.zip'
        for path, prefix in [(oldzip, 'mod-1'), (newzip, 'mod-2')]:
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr(prefix + '/en.json', '{"title":"Same"}')
                z.writestr('outside.txt', 'not part of selected prefix')
        r = compare(normalized_inventory(oldzip, 'mod-1'), normalized_inventory(newzip, 'mod-2'))
        self.assertEqual(1, r['summary']['unchanged'])
        self.assertEqual(['outside.txt'], r['excluded_by_prefix']['old'])
        with self.assertRaises(ValueError): normalized_inventory(oldzip, 'not-there')

    def test_unsafe_zip_rejected(self):
        path = self.root / 'unsafe.zip'
        with zipfile.ZipFile(path, 'w') as z: z.writestr('../en.json', '{}')
        with self.assertRaises(ValueError): normalized_inventory(path)

    def test_source_reference_does_not_claim_a_route(self):
        self.put(self.old, 'en.json', {'key': 'Original'})
        self.put(self.new, 'en.json', {'key': 'Updated'})
        self.put(self.root, 'translations/example.json', {'channels': {'locale': [
            {'key': 'key', 'source': 'Original', 'translation': '번역'}]}})
        self.put(self.root, 'config-ui/example.json', {'entries': [
            {'key': 'Enabled', 'source_display_name': 'Original'}]})
        r = compare(normalized_inventory(self.old), normalized_inventory(self.new), profile_index(self.root))
        self.assertEqual(2, len(r['candidates']['changed'][0]['profile_references']))
        self.assertEqual('review_required', r['candidates']['changed'][0]['action'])
        self.assertIn('do not prove', ' '.join(r['limitations']))

    def test_cli_writes_report_without_changing_inputs(self):
        self.put(self.old, 'en.json', {'text': 'Before'})
        self.put(self.new, 'en.json', {'text': 'After'})
        before = (self.old / 'en.json').read_bytes(), (self.new / 'en.json').read_bytes()
        output = self.root / 'records/report.json'
        argv = ['compare', '--old', str(self.old), '--new', str(self.new), '--output', str(output)]
        with patch('sys.argv', argv), patch('workspace_paths.RECORDS_ROOT', self.root / 'records'), \
             patch('compare_mod_versions.PROJECT_ROOT', self.root), redirect_stdout(io.StringIO()):
            main()
        self.assertEqual(1, json.loads(output.read_text(encoding='utf-8'))['summary']['changed'])
        self.assertEqual(before, ((self.old / 'en.json').read_bytes(), (self.new / 'en.json').read_bytes()))

    def test_cli_rejects_output_outside_records_or_inside_input(self):
        self.put(self.old, 'en.json', {'text': 'Before'})
        self.put(self.new, 'en.json', {'text': 'After'})
        for record_root, output in [(self.root / 'records', self.root / 'bad.json'),
                                    (self.root, self.old / 'report.json')]:
            argv = ['compare', '--old', str(self.old), '--new', str(self.new), '--output', str(output)]
            with self.subTest(output=output), patch('sys.argv', argv), \
                 patch('workspace_paths.RECORDS_ROOT', record_root), redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error: main()
                self.assertEqual(2, error.exception.code)
                self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main(verbosity=2)
