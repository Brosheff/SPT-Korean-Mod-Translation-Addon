"""Nicotine 0.1.2 R001 source-to-profile static checks; not an in-game test."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
ORIG = ROOT / 'docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip'
PLUGIN = ROOT / 'src/DisplayHooks.cs'
PROFILE = ROOT / 'translations/Nicotine.json'


def main():
    import zipfile
    with zipfile.ZipFile(ORIG) as z:
        original = {n.split('/')[-1]:z.read(n).decode('utf-8-sig') for n in z.namelist()
                    if n.endswith(('/Addiction.cs', '/LighterRule.cs', '/NicotineConfig.cs','/NicotinePlugin.cs'))}
    assert len(original) == 4
    assert 'public const string Guid = "com.nicotine.client";' in original['NicotinePlugin.cs']
    assert 'public const string Version = "0.1.2";' in original['NicotinePlugin.cs']
    profile = json.loads(PROFILE.read_text(encoding='utf-8'))
    rows = profile['channels']['notifications']
    assert profile['mod_id'] == 'Nicotine' and profile['mod_version'] == '0.1.2'
    assert len(rows) == 17
    assert len({x['id'] for x in rows}) == 17
    exact = [r for r in rows if r['match_mode'] == 'exact']
    dynamic = [r for r in rows if r['match_mode'] == 'regex_segment']
    assert len(exact) == 16 and len(dynamic) == 1
    assert len({r['source'] for r in exact}) == 16
    source_text = original['Addiction.cs'] + original['LighterRule.cs'] + original['NicotineConfig.cs']
    for r in exact:
        # All exact source phrases must appear verbatim in the actual origin code.
        assert '"' + r['source'] + '"' in source_text, r['id']
        assert r['translation'] != r['source']
        assert r['translation'].strip()
    assert 'DisplayMessageNotification(message,' in original['Addiction.cs']
    assert 'DisplayMessageNotification("You need a lighter or matches to smoke."' in original['LighterRule.cs']
    assert 'Result<IMedsController>(null, "No lighter")' in original['LighterRule.cs']
    assert '"{left} left in the pack · addiction {_state.Addiction:0}%"' in original['Addiction.cs']
    pattern = dynamic[0]['source']
    # Python uses \Z, .NET uses \z; only test the exact equivalent of the C# regex.
    assert pattern == r'\A(?<left>\d+) left in the pack · addiction (?<addiction>\d+)%\z'
    pattern_py = pattern.replace('(?<left>', '(?P<left>').replace('(?<addiction>', '(?P<addiction>').replace(r'\z', r'\Z')
    for source, expected in [('12 left in the pack · addiction 37%', '담배 12개비 남음 · 중독도 37%'),
                             ('0 left in the pack · addiction 100%', '담배 0개비 남음 · 중독도 100%')]:
        match = re.fullmatch(pattern_py, source)
        assert match
        translated = dynamic[0]['translation']
        for k, v in match.groupdict().items(): translated = translated.replace('{' + k + '}', v)
        assert translated == expected
    for source in ['3.5 left in the pack · addiction 20%',
                   '11 left in the pack - addiction 50%',
                   '8 left in the pack · addiction 12.5%',
                   'unknown left in the pack · addiction 4%']:
        assert re.fullmatch(pattern_py, source) is None
    display = PLUGIN.read_text(encoding='utf-8')
    assert display.count('["com.nicotine.client"] = "Nicotine"') == 1
    assert 'ProfileByPluginGuid.TryGetValue(pair.Key, out var profile)' in display
    assert 'ProfileByAssembly[instance.GetType().Assembly] = profile;' in display
    assert 'profile = FindCallingPluginProfile();' in display
    assert 'profiles.Translate(profile, "notifications", input, culture)' in display
    assert 'LocaleMode.IsKoreanCulture(culture)' in display
    assert 'm.Name == "DisplayWarningNotification" || m.Name == "DisplayMessageNotification"' in display
    # Preserve all previously registered module GUIDs.
    assert 'jrs.k9companion' in display and 'com.harmonyzt.winteroutbreak' in display
    print('PASS: original 0.1.2 16 fixed + 1 numeric notification rule; GUID/loader path and negative inputs static checked')


if __name__ == '__main__':
    main()
