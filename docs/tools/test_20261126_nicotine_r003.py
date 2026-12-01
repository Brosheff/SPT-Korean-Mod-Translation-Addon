"""Nicotine R003 independent source/adapter contract checks (STATIC, not a C# or game execution)."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ZIP = ROOT / 'docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip'
ADAPTER = ROOT / 'server-src/SPT_Mod_Korean_Server/NicotineLocales.cs'


def main():
    with zipfile.ZipFile(ZIP) as z:
        sources = {n.split('/')[-1]: z.read(n).decode('utf-8-sig') for n in z.namelist() if n.endswith(('/NicotineDatabase.cs', '/NicotineConfig.cs', '/NicotineMetadata.cs'))}
    d, c, m = (sources[n] for n in ('NicotineDatabase.cs','NicotineConfig.cs','NicotineMetadata.cs'))
    adapter = ADAPTER.read_text(encoding='utf-8')
    assert 'ModGuid { get; init; } = "com.nicotine.server"' in m
    assert 'Version { get; init; } = new("0.1.2")' in m
    assert 'OnLoadOrder.Preload + 80100' in d
    assert 'OnLoadOrder.Preload + 80101' in adapter
    assert 'if (config.Packs.Describe)' in d and 'RegisterDescriptions(config);' in d
    assert 'if (!config.Enabled)' in d
    assert 'foreach (var language in locales.Global.Values)' in d
    assert 'language.AddTransformer(strings =>' in d
    assert 'var flavour = strings.TryGetValue(key, out var original) ? original?.Trim() : null;' in d
    assert 'strings[key] = string.IsNullOrEmpty(flavour) ? details : $"{flavour}\\n\\n{details}";' in d
    assert 'return string.Join("\\n", lines);' in d
    assert 'TypePriority = OnLoadOrder.Preload + 80101' in adapter
    assert 'IReadOnlyList<SptMod> installedMods' in adapter
    assert 'ModMetadata.ModGuid, ModGuid' in adapter and 'ModMetadata.Version.ToString(), ModVersion' in adapter
    assert 'Nicotine.Server.NicotineDatabase' in adapter
    assert 'config.json' in adapter and 'TryReadPacks(' in adapter
    assert '"enabled"' in adapter and '"describe"' in adapter and '"ids"' in adapter
    assert 'if (!IsKorean(culture)) continue;' in adapter
    assert 'id + " Description"' in adapter
    assert 'LastIndexOf(Separation + Prefix' in adapter
    assert 'if (englishSuffix.Length > 8192 || !TryTranslateDetails(englishSuffix, out var localized))' in adapter
    assert 'originalBase.EndsWith(Separation + localized' in adapter
    assert 'result = string.IsNullOrEmpty(originalBase) ? localized : originalBase + Separation + localized;' in adapter
    assert 'values[key] = korean;' in adapter
    assert 'return false; // Unrecognized custom buff' in adapter
    assert 'var warned = 0;' in adapter and 'try\n                        {' in adapter
    assert all(x in d for x in (
        'Smokable: ', 'Needs a lighter or matches in your gear.',
        'Per cigarette: ', 'Takes the edge off:', 'Nicotine rush for ',
        'Then a ', 'One rush at a time:', 'Habit-forming:'))
    assert all(x in adapter for x in (
        'Smokable: ', 'Needs a lighter or matches in your gear.',
        'Per cigarette: ', 'Takes the edge off:', 'Nicotine rush for ',
        'Then a ', 'One rush at a time:', 'Habit-forming:'))
    assert adapter.count('"573475fb24597737fb1379e1"') == 1
    default_ids = re.findall(r'"([0-9a-f]{24})"', c[c.index('public sealed class PackConfig'):c.index('public sealed class ReliefConfig')])
    for item in default_ids[:4]:
        assert item in adapter
    assert len(default_ids) >= 4
    # Independent representative .NET source expressions and their numerical inputs.
    assert 'SmokeSeconds { get; set; } = 7.4' in c
    assert 'Cigarettes { get; set; } = 20' in c
    assert 'EnergyPerCigarette { get; set; } = 3' in c
    assert 'HydrationPerCigarette { get; set; } = -0.5' in c
    assert 'PainReliefSeconds { get; set; } = 180' in c
    assert 'Rate("HealthRate", 1, 60)' in c and 'Skill("StressResistance", 15, 240)' in c
    assert 'Skill("StressResistance", -10, 60, 241)' in c
    assert 'Rate("EnergyRate", -0.08, 60, 241)' in c
    # Verify text literals used as the exact-source grammar guards.
    def joined(csharp_string):
        return ''.join(re.findall(r'"([^"\\]*(?:\\.[^"\\]*)*)"', csharp_string)).replace(r'\n', '\n')
    expected_relief = ('Takes the edge off: ends hand tremor and tunnel vision, and shortens concussion, stuns and the side effects of '
                       'stimulants and alcohol. Positive effects you already have last longer. Chain smoking works less.')
    expected_habit = ('Habit-forming: the more you smoke, the sooner you crave the next one. Go without and the restlessness, '
                      'shakes and headaches set in, and they get worse. Smoking ends them; quitting takes a while.')
    assert expected_relief in d.replace('" +\n            "', '')
    assert expected_habit in d.replace('" +\n                  "', '')
    assert 'private const string Relief = "' + expected_relief + '";' in adapter
    assert 'private const string Habit = "' + expected_habit + '";' in adapter
    # Exercise the actual C# regex literals (extracted, not retyped) against
    # independently assembled source examples, including changed config values.
    num_expr = re.search(r'private const string Num = @"([^"]+)";', adapter).group(1)
    time_expr = re.search(r'private const string TimePattern = @"([^"]+)";', adapter).group(1)
    def pattern_for(declaration):
        raw = re.search(r'\b' + re.escape(declaration) + r' = Match\(.*?;\n', adapter)
        assert raw, declaration
        expr = raw.group(0)
        chunks = re.findall(r'@"([^"]*)"|\b(Num|TimePattern)\b', expr)
        regex = ''.join(a if a else (num_expr if b == 'Num' else time_expr) for a,b in chunks)
        assert regex, declaration
        return re.compile(r'\A' + re.sub(r'\(\?<([A-Za-z]+)>', r'(?P<\1>', regex) + r'\Z')
    first_rx = pattern_for('first')
    stats_rx = pattern_for('stats')
    repeat_rx = pattern_for('repeat')
    heal_rx = pattern_for('heal')
    hp_rx = pattern_for('hp')
    basic_rx = pattern_for('basic')
    skill_rx = pattern_for('skill')
    assert first_rx.fullmatch('Smokable: 20 cigarettes per pack, one per use (7.4 s). The stats listed are for one cigarette.')
    assert first_rx.fullmatch('Smokable: 0 cigarettes per pack, one per use (0.2 s). The stats listed are for one cigarette.')
    assert not first_rx.fullmatch('Smokable: 20 cigarettes per pack, one per use (7.4 s). Broken schema.')
    for example in ('Per cigarette: +3 energy, -0.5 hydration, 180 s of pain relief.',
                    'Per cigarette: -1 energy, +2 hydration.',
                    'Per cigarette: 0 energy, 0 hydration, 0 s of pain relief.'):
        assert stats_rx.fullmatch(example), example
    assert not stats_rx.fullmatch('Per cigarette: +3 energy, modified by another mod.')
    assert repeat_rx.fullmatch('One rush at a time: smoking again within 5 min only takes the edge off.')
    assert repeat_rx.fullmatch('One rush at a time: smoking again within 45 s only takes the edge off.')
    for example, rx in [('heals 60 HP over 1 min', heal_rx), ('-9 HP over 60 s', hp_rx),
                        ('-4.8 energy', basic_rx), ('+3 hydration', basic_rx),
                        ('-20 max stamina', basic_rx), ('+15 Stress Resistance', skill_rx),
                        ('-10 Endurance', skill_rx)]:
        assert rx.fullmatch(example), (example, rx.pattern)
    assert not skill_rx.fullmatch('-10 Endurance (buff changed)')
    # Existing client profiles and game logic are not rewritten by this R003.
    for rel in ('translations/Nicotine.json', 'config-ui/com.nicotine.client.json'):
        profile = json.loads((ROOT / rel).read_text(encoding='utf-8'))
        assert profile['mod_version'] == '0.1.2'
    assert len(json.loads((ROOT / 'translations/Nicotine.json').read_text())['channels']['notifications']) == 17
    assert len(json.loads((ROOT / 'config-ui/com.nicotine.client.json').read_text())['entries']) == 4
    assert 'using SPTarkov' in adapter
    print('PASS: Nicotine upstream R003 server grammar, transformer order, version/ID guard, Korean-only description scope, known conditional branches and R001/R002 preservation (STATIC; C# uncompiled)')

if __name__ == '__main__':
    main()
