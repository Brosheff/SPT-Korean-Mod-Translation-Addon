#!/usr/bin/env python3
"""93R Auto 9 opt-in seeding guard: source-contract checks, not C# runtime proof.

Usage: python -B docs/tools/test_20261130_93r_auto9_presence_r002.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
C_SHARP = ROOT / 'src/ClientLocaleModOverlay.cs'
PROFILE = ROOT / 'translations/93R Migration.json'
PRESET = '65f6ebe432bcdc33bef6bc13'
ITEM_NAME = '668c6ff6f33192aa270aa53a Name'
ITEM_SHORT = '668c6ff6f33192aa270aa53a ShortName'

code = C_SHARP.read_text(encoding='utf-8')
profile = json.loads(PROFILE.read_text(encoding='utf-8'))
rows = profile['channels']['locale']
preset_row = [r for r in rows if r['key'] == PRESET]
assert len(preset_row) == 1
assert preset_row[0]['source'] == 'Auto 9'
assert preset_row[0]['translation'] == '오토 9'
assert preset_row[0].get('seed_missing') is True
assert profile['mod_id'] == 'source3.93r_migration'
assert len([r for r in rows if r['key'].endswith((' Name', ' ShortName', ' Description'))]) == 30
assert any(r['key'] == ITEM_NAME for r in rows)
assert any(r['key'] == ITEM_SHORT for r in rows)

start = code.index('// Beretta 93R registers the Auto 9 preset name only in EN.')
end = code.index('// Gambler Trader can register only an English item locale.', start)
block = code[start:end]
assert 'string.Equals(key, "' + PRESET + '"' in block
assert '"source3.93r_migration"' in block
assert '(bool)e["seed_missing"]' in block
assert '!raw.ContainsKey("' + ITEM_NAME + '")' in block
assert '!raw.ContainsKey("' + ITEM_SHORT + '")' in block
assert 'continue;' in block
assert block.index('continue;') < block.index('result.TryGetValue(key, out incoming);')
assert code.count('// Beretta 93R registers the Auto 9 preset name only in EN.') == 1
assert '"com.hood.gamblertrader"' in code[end:end + 1600]
assert 'if (!presentInRaw && !(bool)e["seed_missing"]) continue;' in code

# Reference truth table of the explicitly scoped prerequisite; these values do
# not execute C# or simulate the entire Apply/parent merge pipeline.
for has_item_name, has_item_short, expected_pass in [
    (False, False, False),
    (True, False, True),
    (False, True, True),
    (True, True, True),
]:
    prerequisite = has_item_name or has_item_short
    assert prerequisite == expected_pass

print('PASS: 93R Auto 9 live-item anchor, exact scope, 30 old item rows, Gambler path preserved (static)')
print('NOT TESTED: C# execution, WTT runtime locale merges, in-game preset display')
