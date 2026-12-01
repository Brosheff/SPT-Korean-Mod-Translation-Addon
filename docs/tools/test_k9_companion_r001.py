#!/usr/bin/env python3
"""K9 Companion 1.3.2 F12 / legacy-hook compatibility source check.

Pass the extracted K9Companion-1.3.2/K9Companion directory as argv[1].
Only a source-based check; it does not simulate Harmony, the game, or DLL loading.
"""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[2]
original = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if original is None or not (original / 'Plugin.cs').is_file():
    sys.exit('Usage: python -B docs/tools/test_k9_companion_r001.py /path/to/K9Companion-1.3.2/K9Companion')

code = (original / 'Plugin.cs').read_text(encoding='utf-8-sig')
assert 'public const string Version = "1.3.2";' in code
awake = code[code.index('private void Awake()'):code.index('// After every setting is bound:')]
profile = json.loads((root / 'config-ui/jrs.k9companion.json').read_text(encoding='utf-8'))
assert profile['plugin_guid'] == 'jrs.k9companion'
assert profile['mod_version'] == '1.3.2' and profile['target_spt'] == '4.1.6'

# Read calls with balanced parentheses rather than matching only one code line.
string_token = re.compile(r'"(?:\\.|[^"\\])*"')
def first_string(s):
    m = string_token.search(s)
    assert m is not None, s
    return json.loads(m.group())

def strings(s):
    return ''.join(json.loads(m.group()) for m in string_token.finditer(s))

def top_args(text):
    start = 0
    depth = 0
    quoted = escape = False
    fields = []
    for i, char in enumerate(text):
        if quoted:
            if escape: escape = False
            elif char == '\\': escape = True
            elif char == '"': quoted = False
        elif char == '"': quoted = True
        elif char in '([{': depth += 1
        elif char in ')]}': depth -= 1
        elif char == ',' and depth == 0:
            fields.append(text[start:i].strip())
            start = i + 1
    fields.append(text[start:].strip())
    return fields

def calls(text, name):
    i = 0
    while (p := text.find(name + '(', i)) >= 0:
        start = p + len(name) + 1
        depth = 1
        quoted = escape = False
        for end in range(start, len(text)):
            char = text[end]
            if quoted:
                if escape: escape = False
                elif char == '\\': escape = True
                elif char == '"': quoted = False
            elif char == '"': quoted = True
            elif char == '(': depth += 1
            elif char == ')':
                depth -= 1
                if depth == 0: break
        else: raise AssertionError('Unbalanced C# call: ' + name)
        yield top_args(text[start:end])
        i = end + 1

upstream = {}
for args in calls(awake, 'Config.Bind'):
    assert len(args) == 4
    section, key, desc = first_string(args[0]), first_string(args[1]), strings(args[3])
    assert (section, key) not in upstream
    upstream[(section, key)] = desc
for args in calls(awake, 'Key'):
    assert len(args) >= 3
    section, key, desc = 'Controls', first_string(args[0]), strings(args[2])
    assert (section, key) not in upstream
    upstream[(section, key)] = desc

assert len(upstream) == 58, len(upstream)
entries = {(e['section'], e['key']):e for e in profile['entries']}
assert len(entries) == len(profile['entries']) == 58
assert upstream.keys() == entries.keys(), (upstream.keys() - entries.keys(), entries.keys() - upstream.keys())
for k,desc in upstream.items():
    row = entries[k]
    assert row['source_display_name'] == k[1], k
    assert row['source_description'] == desc, k
    assert row['translation_display_name'].strip() and row['translation_description'].strip(), k
assert {e['source'] for e in profile['categories']} == {k[0] for k in upstream}

# Config enum declarations in upstream must match display-choice source exactly.
cam = code.split('internal enum DogCamPlace {',1)[1].split('}',1)[0]
health = code.split('internal enum HealthBarPlace {',1)[1].split('}',1)[0]
for key, value in [(('Dog camera', 'Position'), cam), (('Display','Dog health bar position'), health)]:
    actual = {t.strip() for t in value.split(',')}
    declared = {v['source'] for v in entries[key]['values']}
    assert actual == declared, (key, actual, declared)
    assert all(v['translation'] for v in entries[key]['values'])
assert 'NextToHealth' not in json.dumps(profile)
assert 'Config.Remove' not in awake  # outdated values are removed in Retire, not normal F12 entries

hook = (root / 'src/K9CompanionUiHooks.cs').read_text(encoding='utf-8')
assert 'GetRawConstantValue()' in hook
assert 'skippedModernLanguageSystem' in hook
assert 'if (!string.Equals(declaredVersion, "1.1.0", StringComparison.Ordinal))' in hook
assert 'if (!active || coreReady || skippedModernLanguageSystem) return;' in hook
assert 'skippedModernLanguageSystem = false;' in hook
assert hook.index('if (!string.Equals(declaredVersion, "1.1.0", StringComparison.Ordinal))') < hook.index('var screen = assembly.GetType("K9Companion.DogScreen", false);')
assert 'Lang.T(text)' in (original / 'DogScreen.cs').read_text(encoding='utf-8')
assert 'string path = Path.Combine(Plugin.AssetFolder, "lang", language + ".json");' in (original / 'Lang.cs').read_text(encoding='utf-8')
# R001's legacy rows remain preserved even when subsequent R002 updates the
# general profile version after independently checking K9 1.3.2 client Lang.T.
general = json.loads((root / 'translations/K9Companion.json').read_text(encoding='utf-8'))
assert general['mod_version'] in ('1.1.0', '1.3.2')
assert len(general['channels']['locale']) == 167
assert sum(not r['id'].startswith(('k9-132-r002-', 'k9-132-r003-', 'k9-132-r005-')) for r in general['channels']['small_ui']) == 162
print('PASS: K9 1.3.2 58 F12 settings, descriptions, enum choices, legacy hook guard, existing 1.1.0 general rules preserved (static only)')
