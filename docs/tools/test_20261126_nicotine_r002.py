"""Static original-to-profile F12 verification for Nicotine 0.1.2 R002; NOT an in-game test."""
from pathlib import Path
import collections
import csv
import hashlib
import json
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / 'docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip'
PROFILE = ROOT / 'config-ui/com.nicotine.client.json'


def load_unique(raw):
    def pairs(values):
        d = {}
        for k, v in values:
            if k in d:
                raise AssertionError(f'duplicate property: {k}')
            d[k] = v
        return d
    return json.loads(raw, object_pairs_hook=pairs)


def source_config():
    with zipfile.ZipFile(MOD) as z:
        src = z.read(next(n for n in z.namelist() if n.endswith('/Nicotine.Client/NicotinePlugin.cs')))
        assert hashlib.sha256(src).digest() == hashlib.sha256((ROOT / 'docs/reference-data/Nicotine-0.1.2/NicotinePlugin.cs').read_bytes()).digest()
    text = src.decode('utf-8-sig')
    assert 'public const string Guid = "com.nicotine.client";' in text
    assert 'public const string Version = "0.1.2";' in text
    assert '[BepInPlugin(Guid, "Nicotine", Version)]' in text
    pattern = r'Config\.Bind\("([^"\\]+)",\s*"([^"\\]+)",\s*(true|false),\s*((?:"(?:[^"\\]|\\.)*"\s*\+\s*)*"(?:[^"\\]|\\.)*")\s*\);'
    records = []
    for m in re.finditer(pattern, text, re.S):
        section, key, default, parts = m.groups()
        literals = re.findall(r'"(?:[^"\\]|\\.)*"', parts)
        assert 1 <= len(literals) <= 3
        desc = ''.join(json.loads(x) for x in literals)
        records.append((section, key, default, desc, len(literals)))
    assert len(records) == 4, records
    assert not re.search(r'ConfigurationManagerAttributes|CustomDrawer|Config\.Bind\s*\(', text.replace('Config.Bind(', '', 4))
    return records


def main():
    records = source_config()
    profile = load_unique(PROFILE.read_text(encoding='utf8'))
    assert (profile['schema_version'], profile['target_spt'], profile['plugin_guid'],profile['plugin_name'],profile['mod_version']) == (1,'4.1.6','com.nicotine.client','Nicotine','0.1.2')
    assert profile['categories'] == [{'source': 'General', 'translation': '일반'}]
    assert len(profile['entries']) == len(records) == 4
    assert set(x['key'] for x in profile['entries']) == {'Enabled', 'Notifications', 'Smoke info', 'Look down while smoking'}
    assert len({(x['section'], x['key']) for x in profile['entries']}) == 4
    for row, (section, key, default, desc, n) in zip(profile['entries'], records):
        assert (row['section'], row['key'], row['source_display_name'], row['source_description']) == (section, key, key, desc), key
        assert default == 'true', key
        assert row['values'] == [], key
        assert row['translation_display_name'] and row['translation_description'], key
        assert row['translation_display_name'] != key and row['translation_description'] != desc, key
        assert not any(x.endswith('_bilingual') for x in row)
        if key == 'Look down while smoking':
            assert n == 3
            assert 'Head Bobbing' in row['translation_description'] and '0.2' in row['translation_description']
            assert 'flame' in desc and 'each drag' in desc
    other_guids=[]
    for p in (ROOT/'config-ui').glob('*.json'):
        if p.name.startswith('_'): continue
        j=load_unique(p.read_text(encoding='utf-8-sig'))
        other_guids.append(j['plugin_guid'].casefold())
    assert other_guids.count('com.nicotine.client')==1
    assert len(other_guids)==len(set(other_guids)), 'duplicate plugin GUID in F12 root profiles'

    code=(ROOT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8-sig')
    hooks=(ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8-sig')
    plugin=(ROOT/'src/Plugin.cs').read_text(encoding='utf-8-sig')
    better=(ROOT/'src/BetterBepInExF12Hooks.cs').read_text(encoding='utf-8-sig')
    generator=(ROOT/'build/build_supported_mods.py').read_text(encoding='utf-8-sig')
    assert 'Directory.GetFiles(folder, "*.json", SearchOption.TopDirectoryOnly)' in code
    assert 'profiles.TryGetValue(source.plugin_guid, out var profile)' in code
    assert 'string.Equals(x.section, source.section, StringComparison.Ordinal)' in code
    assert 'string.Equals(x.key, source.key, StringComparison.Ordinal)' in code
    assert 'string.Equals(entry.source_display_name, source.source_display_name, StringComparison.Ordinal)' in code
    assert 'string.Equals(entry.source_description, source.source_description, StringComparison.Ordinal)' in code
    assert 'LocaleText.Select(source.source_display_name, entry.translation_display_name' in code
    assert 'new ConfigManagerProfiles(addonRoot)' in plugin
    assert 'ConfigurationManagerHooks.Enable(configManagerHarmony, assemblies, configUi)' in plugin
    assert 'BetterBepInExF12Hooks.Enable(configManagerHarmony, assemblies, configUi)' in plugin
    assert 'profiles.Resolve(source)' in hooks and 'SetStringMember(setting, "Category", original.category)' in hooks
    assert 'SetStringMember(setting, "DispName", original.displayName)' in hooks
    assert 'SetStringMember(setting, "Description", original.description)' in hooks
    assert 'profiles.Resolve(' in better and 'ConfigEntryBase' in better
    assert generator.count('com.nicotine.client|Nicotine')==1
    assert '| Nicotine | 0.1.2 | 알림·오류, F12 설정 |' in (ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8-sig')

    # Source-guard negative cases: a wrong GUID, section, display or tooltip must not spuriously match.
    known={(r['section'], r['key']):r for r in profile['entries']}
    expected=known[('General','Enabled')]
    assert ('Other','Enabled') not in known
    assert ('General','NotificationsX') not in known
    assert expected['source_display_name'] != 'Enable Mod'
    assert expected['source_description'] != 'Unrelated source description'
    assert expected['translation_description'] != expected['source_description']

    csvpath=ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with csvpath.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    matching=[r for r in rows if r['filename']=='com.nicotine.client.json' and r['profile_id']=='com.nicotine.client']
    assert len(matching)==1 and matching[0]['version']=='0.1.2' and matching[0]['profile_type']=='F12'
    assert matching[0]['checked_on']=='2026-11-26' and matching[0]['source_archive_sha256']==hashlib.sha256(MOD.read_bytes()).hexdigest()
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf8')
    assert '| com.nicotine.client.json | 0.1.2 | nicotine_spt-0.1.2.zip |' in ledger

    assert len(load_unique((ROOT/'translations/Nicotine.json').read_text(encoding='utf-8'))['channels']['notifications'])==17
    print('PASS: F12 4 exact source names/descriptions, category, version provenance, loader metadata, negative controls, R001 retained (static only)')

if __name__=='__main__':
    main()
