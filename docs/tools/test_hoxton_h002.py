#!/usr/bin/env python3
"""H002 source-based audit for three Hoxton BepInEx settings and the shared F12 display path.
This checks the source/config connection and display-only expectations, not actual Unity UI.
"""
from pathlib import Path
import csv
import json
import re
import hashlib

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT/'config-ui/team.aminus.hoxton.client.json'
SOURCE = ROOT/'docs/reference-data/Hoxton-the-British-Gentleman-0.3.1/Hoxton GitHub Source 153921'
DATA = json.loads(PROFILE.read_text('utf-8-sig'))
VOICE = (SOURCE/'Client/VoiceEvents.cs').read_text('utf-8-sig')
PLUGIN = (SOURCE/'Client/Plugin.cs').read_text('utf-8-sig')
HOOKS = (ROOT/'src/ConfigurationManagerHooks.cs').read_text('utf-8-sig')
RESOLVER = (ROOT/'src/ConfigManagerProfiles.cs').read_text('utf-8-sig')
VERSION = ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
LOCALE = json.loads((ROOT/'translations/Hoxton the British Gentleman.json').read_text('utf-8-sig'))

assert (DATA['schema_version'], DATA['target_spt'], DATA['plugin_guid'],DATA['mod_version']) == (1, '4.1.6', 'team.aminus.hoxton.client', '0.3.1')
assert LOCALE['mod_id']=='team.aminus.hoxton' and LOCALE['mod_version']==DATA['mod_version']
assert 'BepInPlugin("team.aminus.hoxton.client", "Hoxton the British Gentleman", "0.3.1")' in PLUGIN
assert len(DATA['categories'])==1 and DATA['categories'][0]=={'source':'Voice','translation':'음성'}
expected={'Upstairs':'위층','Downstairs':'아래층','Go downstairs':'아래층으로 이동'}
settings = re.findall(r'config\.Bind\("([^"\n]*)",\s*"([^"\n]*)",\s*KeyboardShortcut\.Empty\s*\)', VOICE)
assert len(settings)==3 and settings==[('Voice',k) for k in expected], settings
rows=DATA['entries']
assert len(rows)==len(expected) and len({(x['section'],x['key']) for x in rows})==3
assert {r['key']:r['translation_display_name'] for r in rows}==expected
for r in rows:
    assert r['section']=='Voice' and r['source_display_name']==r['key']
    assert 'source_description' not in r and 'translation_description' not in r, 'No description supplied by upstream'
    assert 'translation_display_name_bilingual' not in r and 'values' in r and r['values']==[]
assert not re.search(r'ConfigurationManagerAttributes|CustomDrawer|Browsable|ConfigDescription',VOICE)
# Real existing source callbacks and lookup contract, as opposed to merely matching a sample JSON shape.
for token in ('new ConfigManagerProfiles(', 'ConfigurationManagerHooks.Enable('):
    assert token in (ROOT/'src/Plugin.cs').read_text('utf-8-sig'),token
for token in ('AfterBuildSettingList','InspectSetting(setting, original)', 'profiles.Resolve(source)',
              'SetStringMember(setting, "Category", translation.category)',
              'SetStringMember(setting, "DispName", translation.display_name)',
              'SetStringMember(setting, "DispName", original.displayName)',
              'BuildFilteredSettingList','RefreshLanguage'):
    assert token in HOOKS,token
for token in ('source.plugin_guid','source.section','source.key','source.source_display_name',
              'source.source_category','string.Equals(x.section, source.section, StringComparison.Ordinal)',
              'string.Equals(x.key, source.key, StringComparison.Ordinal)',
              'LocaleText.Select(', 'return result.HasAny ? result : null'):
    assert token in RESOLVER,token

# Independent display expectation table (Korean and bilingual are both Korean for ordinary F12 text).
def translate(guid,section,key,source_display,category,locale):
    if locale not in ('kr','kr-en') or guid!=DATA['plugin_guid']:
        return category,source_display
    source_category=DATA['categories'][0]
    displayed_category=source_category['translation'] if category==source_category['source'] else category
    row=next((x for x in rows if x['section']==section and x['key']==key), None)
    if row and row['source_display_name']==source_display:
        return displayed_category,row['translation_display_name']
    return displayed_category,source_display
for key,kor in expected.items():
    for locale in ('kr','kr-en'):
        assert translate(DATA['plugin_guid'],'Voice',key,key,'Voice',locale)==('음성',kor)
    assert translate(DATA['plugin_guid'],'Voice',key,key,'Voice','en')==('Voice',key)
    assert translate(DATA['plugin_guid'],'Voice',key,key+'!', 'Voice','kr')==('음성',key+'!')
    assert translate('not.hoxton','Voice',key,key,'Voice','kr')==('Voice',key)
    assert translate(DATA['plugin_guid'],'Wrong',key,key,'Voice','kr')==('음성',key)
# The returned strings here model documented expected values. They are not obtained by running C#.
assert 'Entry' in HOOKS and 'Definition' in HOOKS and 'Section' in HOOKS and 'Key' in HOOKS
assert '.Value =' not in '\n'.join(r['translation_display_name'] for r in rows)
with VERSION.open(encoding='utf-8-sig',newline='') as f: versions=list(csv.DictReader(f))
matches=[r for r in versions if r['filename']==PROFILE.name and r['profile_type']=='F12']
assert len(matches)==1 and matches[0]['version']=='0.3.1' and matches[0]['profile_id']==DATA['plugin_guid']
assert matches[0]['source_archive_sha256']=='e4138fe8cbfd6c9a07964e47ec25328ccbc132b59a84d23e8fb2bb92c6290b6d'
assert 'Hoxton the British Gentleman | 0.3.1 | 로케일, F12 설정' in (ROOT/'note/번역지원모드목록.md').read_text('utf-8')
print('PASS H002 source-based F12: 3 settings, section/category, GUID, version registry, display-only guards, 18 positive/negative display expectation cases')
print('NOT TESTED: actual C# runtime, Unity ConfigurationManager rendering, in-game hotkey behavior, source-UI template direct-name consumption')
