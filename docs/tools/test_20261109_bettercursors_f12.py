"""Better Cursors 1.0.0: exact F12 source/label audit; no game execution.

Example: python -B docs/tools/test_20261109_bettercursors_f12.py /path/to/BetterCursors-main
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'config-ui/com.fums.bettercursors.json'


def source_bindings(plugin):
    text = plugin.read_text(encoding='utf-8')
    pairs = re.findall(r'Config\.Bind\("([^"\\]+)",\s*"([^"\\]+)"', text)
    chunks = text.split('= Config.Bind(')[1:]
    assert len(pairs) == len(chunks) == 7, 'Config.Bind count has changed'
    result = {}
    for pair, chunk in zip(pairs, chunks):
        pos = chunk.index('new ConfigDescription(') + len('new ConfigDescription(')
        pieces = []
        while pos < len(chunk):
            char = chunk[pos]
            if char == '"':
                start = pos
                pos += 1
                while pos < len(chunk):
                    if chunk[pos] == '\\':
                        pos += 2
                    elif chunk[pos] == '"':
                        pos += 1
                        break
                    else:
                        pos += 1
                pieces.append(json.loads(chunk[start:pos]))
                continue
            if char == ',':
                break
            pos += 1
        assert pieces and pair not in result, pair
        result[pair] = ''.join(pieces)
    return text, result


def verify(mod_root, profile):
    source = Path(mod_root) / 'BetterCursors' / 'Plugin.cs'
    if not source.exists():
        source = Path(mod_root) / 'Plugin.cs'
    assert source.exists(), source
    text, bindings = source_bindings(source)
    d = profile
    assert d['plugin_guid'] == 'com.fums.bettercursors'
    assert d['mod_version'] == '1.0.0' and d['target_spt'] == '4.1.6'
    assert 'public const string Guid = "com.fums.bettercursors";' in text
    assert 'public const string Version = "1.0.0";' in text
    rows = {(e['section'], e['key']): e for e in d['entries']}
    assert len(rows) == len(d['entries']) == len(bindings) == 7
    assert set(rows) == set(bindings), f'missing={set(bindings)-set(rows)}, extra={set(rows)-set(bindings)}'
    expected_categories = {'1. Cursor', '2. Colour', '3. Tools'}
    assert {c['source'] for c in d['categories']} == expected_categories
    assert len(d['categories']) == len(expected_categories)
    for key, desc in bindings.items():
        entry = rows[key]
        assert entry['source_display_name'] == key[1], key
        assert entry['source_description'] == desc, key
        assert entry['translation_display_name'] and entry['translation_description'], key
        assert '\n(' not in entry['translation_display_name']
    dirs = {p.name for p in (source.parent / 'cursors').iterdir() if p.is_dir()}
    assert len(dirs) == 10, dirs
    entries_sets = rows[('1. Cursor', 'Cursor set')]['values']
    assert {v['source'] for v in entries_sets} == dirs | {'Off','Game'}
    assert len(entries_sets) == 12 and len({v['source'] for v in entries_sets}) == 12
    assert re.search(r'public enum DrawMode\s*\{\s*Software\s*,\s*Hardware',text)
    assert re.search(r'public enum HoverStyle\s*\{\s*Normal\s*,\s*Hand',text)
    assert {v['source'] for v in rows[('1. Cursor','Draw mode')]['values']} == {'Software','Hardware'}
    assert {v['source'] for v in rows[('2. Colour','Hover style')]['values']} == {'Normal','Hand'}
    assert sum(len(e['values']) for e in d['entries']) == 16
    assert all(v['translation'].strip() for e in d['entries'] for v in e['values'])
    assert all(not e['values'] for k,e in rows.items() if k not in [('1. Cursor','Cursor set'),('1. Cursor','Draw mode'),('2. Colour','Hover style')])
    # Static-only check that the common loader does not rewrite actual ConfigEntry values.
    hooks = (ROOT / 'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
    resolver = (ROOT / 'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8')
    assert '__result.text = translated;' in hooks and 'profiles.ResolveValue(activeValueSource, __0, sourceText)' in hooks
    assert 'return LocaleText.Select(renderedSource, rule.translation, rule.translation_bilingual)' in resolver
    assert 'new AcceptableValueList<string>(choices)' in text
    assert 'Path.Combine(Plugin.CursorsFolder, Plugin.Set.Value)' in (source.parent / 'CursorSet.cs').read_text(encoding='utf-8')
    assert 'CustomDrawer = ColourField.Draw' in text and text.count('CustomDrawer = ColourField.Draw') == 2
    assert 'IsAdvanced = true' in text
    print('PASS: 7 exact Config.Bind settings, 7 descriptions, 3 categories, 16 source values')
    print('PASS: 10 source folders + Off/Game, 2 DrawMode, 2 HoverStyle; saved identities unchanged by profile')
    print('PASS: F12 display-only source path and CustomDrawer/advanced source pattern (static)')


if __name__ == '__main__':
    assert len(sys.argv) == 2, 'usage: test_20261109_bettercursors_f12.py <mod-source-root>'
    doc = json.loads(PROFILE.read_text(encoding='utf-8'))
    verify(sys.argv[1],doc)
    # Negative checks: a removed option and a corrupt original description must be caught.
    import copy
    from tempfile import TemporaryDirectory
    base = Path(sys.argv[1])
    for kind in ('missing-choice','wrong-source-description'):
        broken = copy.deepcopy(doc)
        if kind == 'missing-choice':
            broken['entries'][0]['values'].pop()
        else:
            broken['entries'][0]['source_description'] += ' WRONG'
        try:
            verify(base,broken)
        except AssertionError:
            pass
        else:
            raise AssertionError('Expected to reject bad profile: '+kind)
    print('PASS: two deliberate-corruption negative tests')
