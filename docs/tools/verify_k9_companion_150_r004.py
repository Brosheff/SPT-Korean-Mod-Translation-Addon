#!/usr/bin/env python3
"""K9 Companion 1.5.0 R004 F12 source/baseline and scoped wiring contract.

Static source evidence only. Does NOT compile C#, run SPT or prove the F12 GUI rendered.
Usage: python docs/tools/verify_k9_companion_150_r004.py --original K9Companion-1.5.0.zip --before R003-Source.zip
"""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]

def require(condition, explanation):
    if not condition: raise AssertionError(explanation)

def read_zip(path, suffix):
    with ZipFile(path) as archive:
        matches = [n for n in archive.namelist() if n.endswith(suffix) and not n.endswith('/')]
        require(len(matches) == 1, f'Not exactly one {suffix}: {matches}')
        return archive.read(matches[0]).decode('utf-8-sig')

def split_args(text, start):
    """Split C# call arguments without treating nested parentheses or commas in quotes as separators."""
    require(text[start] == '(', 'missing invocation parenthesis')
    args = []; depth = 0; i = start + 1; last = i; state = 'normal'
    while i < len(text):
        ch = text[i]; nxt = text[i + 1] if i + 1 < len(text) else ''
        if state == 'line':
            if ch == '\n': state = 'normal'
        elif state == 'block':
            if ch == '*' and nxt == '/': state = 'normal'; i += 1
        elif state == 'string':
            if ch == '\\': i += 1
            elif ch == '"': state = 'normal'
        elif state == 'char':
            if ch == '\\': i += 1
            elif ch == "'": state = 'normal'
        elif ch == '/' and nxt == '/': state = 'line'; i += 1
        elif ch == '/' and nxt == '*': state = 'block'; i += 1
        elif ch == '"': state = 'string'
        elif ch == "'": state = 'char'
        elif ch == '(': depth += 1
        elif ch == ')':
            if depth == 0: return args + [text[last:i]], i
            depth -= 1
        elif ch == ',' and depth == 0:
            args.append(text[last:i]); last = i + 1
        i += 1
    raise AssertionError('unterminated C# args')

def csharp_literals(expr):
    return ''.join(json.loads(s) for s in re.findall(r'"(?:\\.|[^"\\])*"', expr))

def source_entries(plugin):
    # Intentionally excludes plugin's Retire() (hidden migration value and removed legacy options).
    part = plugin[plugin.index('private void Awake()'):plugin.index('private void PatchFeature(')]
    result = []
    for match in re.finditer(r'\b(Config\.Bind|AdvKey|Key)\s*\(', part):
        args, _ = split_args(part, match.end() - 1)
        if match.group(1) == 'Config.Bind':
            require(len(args) >= 4 and args[0].lstrip().startswith('"'), 'unexpected F12 Config.Bind')
            section, key = csharp_literals(args[0]), csharp_literals(args[1])
            description = csharp_literals(args[3])
            advanced = 'Adv(' in args[3]
        else:
            section, key = 'Controls', csharp_literals(args[0])
            description = csharp_literals(args[2]); advanced = match.group(1) == 'AdvKey'
        result.append({'section': section, 'key': key, 'display': key, 'description': description,
                       'advanced': advanced, 'line': part[:match.start()].count('\n') + 74})
    return result

def validate(original, before):
    plugin = read_zip(original, 'K9Companion/Plugin.cs')
    project = read_zip(original, 'K9Companion/K9Companion.csproj')
    require('public const string Id = "jrs.k9companion";' in plugin and
            'public const string Version = "1.5.0";' in plugin and '<Version>1.5.0</Version>' in project,
            'GUID/version not proven by original')
    require('new ConfigurationManagerAttributes { Browsable = false }' in plugin and
            'Config.Remove(legacy.Definition)' in plugin, 'hidden and retired setting exclusion not verified')
    require('CustomDrawer' not in plugin and 'DispName' not in plugin,
            'mod-specific F12 custom drawer/display-name override needs investigation')
    src = source_entries(plugin)
    current = json.loads((ROOT/'config-ui/jrs.k9companion.json').read_text(encoding='utf-8-sig'))
    prior = json.loads(read_zip(before,'config-ui/jrs.k9companion.json'))
    require(len(src) == len(current['entries']) == 66 and len(prior['entries']) == 58, 'F12 66/58 count mismatch')
    src_keys = [(x['section'], x['key']) for x in src]
    cur_keys = [(x['section'], x['key']) for x in current['entries']]
    require(set(src_keys) == set(cur_keys) and len(set(cur_keys)) == 66, 'F12 source identity mismatch or duplicate')
    require(current['schema_version'] == 1 and current['target_spt'] == '4.1.6' and
            current['plugin_guid'] == 'jrs.k9companion' and current['mod_version'] == '1.5.0', 'profile metadata wrong')
    prior_map = {(r['section'],r['key']):r for r in prior['entries']}
    changed = []; added = []
    current_map = {(r['section'],r['key']):r for r in current['entries']}
    for source in src:
        row = current_map[(source['section'],source['key'])]
        key=(source['section'],source['key'])
        require(row['source_display_name'] == source['display'], 'source display guard differs: '+str(key))
        require(row['source_description'] == source['description'], 'source description guard differs: '+str(key))
        for field in ('translation_display_name','translation_description'):
            require(row.get(field) and re.search('[가-힣]',row[field]), 'untranslated '+field+': '+str(key))
        require(not any(x.endswith('_bilingual') for x in row), 'manual bilingual property: '+str(key))
        if key not in prior_map:
            added.append(key)
            require(row.get('values') == [], 'new unexpected enum/display values: '+str(key))
        else:
            old=prior_map[key]
            if old != row:
                changed.append(key)
                require(key == ('Audio','Breathing volume'), 'legacy setting changed: '+str(key))
                require({k:v for k,v in old.items() if k not in ('source_description','translation_description')} ==
                        {k:v for k,v in row.items() if k not in ('source_description','translation_description')},
                        'breathing description fix modified other fields')
                require(old['source_description'] != row['source_description'] and
                        old['translation_description'] != row['translation_description'], 'breathing actual fix missing')
    require(len(added) == 8 and len(changed) == 1, 'expected exactly 8 added / 1 corrected')
    require(set(added) == {
        ('Combat','God mode'),('Combat','Control the dog when you die'),
        ('Controls','Stop controlling the dog'),('Controls','Dog jump'),('Controls','Dog: open door'),
        ('Appearance','Snow on the dog'),('Display','Scrolling tab bar'),
        ('Hideout','Found-in-raid kennel materials')}, '8 new settings not exact')
    oldseq=[k for k in cur_keys if k in prior_map]
    require(oldseq == [(r['section'],r['key']) for r in prior['entries']], 'legacy setting ordering lost')
    categories = {r['source'] for r in current['categories']}
    require(categories == {x['section'] for x in src}, 'category source mismatch')
    for row in current['categories']:
        require(row.get('translation') and re.search('[가-힣]',row['translation']), 'missing category translation')
    enums = {('Combat','Dog aggression'):'Aggression',('Combat','Approach'):'DogApproach',
             ('Display','Dog health bar position'):'HealthBarPlace',('Dog camera','Position'):'DogCamPlace',
             ('Dog camera','Resolution'):'DogCamQuality'}
    for section_key, enum in enums.items():
        match = re.search(r'\benum\s+' + enum + r'\s*\{([^}]*)\}',plugin)
        require(bool(match),'enum source not found: '+enum)
        source_values = set(re.findall(r'\b[A-Za-z_]\w*\b',match.group(1)))
        rule = next(row for row in current['entries'] if (row['section'],row['key']) == section_key)
        require({x['source'] for x in rule['values']} == source_values and
                all(x['translation'] for x in rule['values']), 'enum choices mismatch: '+enum)
    for row in current['entries']:
        if (row['section'],row['key']) not in enums:
            require(not row['values'], 'unexpected translated raw-value choices: '+row['key'])
    # Verify common display-only path, without claiming an actual Manager DLL is present.
    profiles=(ROOT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8-sig')
    manager=(ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8-sig')
    hook=(ROOT/'src/Plugin.cs').read_text(encoding='utf-8-sig')
    locale=(ROOT/'src/LocaleText.cs').read_text(encoding='utf-8-sig')
    for s in ('profiles.TryGetValue(source.plugin_guid', 'source.section','source.key','entry.source_display_name',
              'entry.source_description','ResolveValue(ConfigUiSource source','rawValue?.ToString()'):
        require(s in profiles, 'loader guard missing: '+s)
    for s in ('TryPatchAssembly','BuildSettingList','AfterBuildSettingList', 'InspectSetting(setting, original)',
              'ReadMember(entry, "Definition")','SetStringMember(setting, "DispName"',
              'SetStringMember(setting, "Description"','BuildFilteredSettingList',
              'ResolveValue(activeValueSource','RefreshLanguage()','activeValueSource = null'):
        require(s in manager,'F12 display-only wiring missing: '+s)
    require('new ConfigManagerProfiles(addonRoot)' in hook and 'ConfigurationManagerHooks.Enable(configManagerHarmony' in hook,
            'common F12 installation not connected')
    require('LocaleMode.IsKoreanCulture(culture)' in locale and 'return source;' in locale,
            'non-Korean source restoration path missing')
    # R001~R003 protected code & translation remain byte-identical to previous cumulative source.
    with ZipFile(before) as archive:
        protected=['translations/K9Companion.json','src/K9CompanionLangHooks.cs','src/K9CompanionUiHooks.cs',
                   'server-src/SPT_Mod_Korean_Server/K9CompanionLocales.cs','src/Plugin.cs']
        for name in protected:
            require(archive.read(name) == (ROOT/name).read_bytes(), 'previous cumulative file changed: '+name)
    general=json.loads((ROOT/'translations/K9Companion.json').read_text(encoding='utf-8-sig'))
    require(general['mod_version']=='1.5.0' and
            [len(general['channels'][k]) for k in ('locale','small_ui','notifications')]==[215,565,9],
            'K9 R003 cumulative data counts changed')
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8-sig')
    require('| jrs.k9companion.json | 1.5.0 | K9Companion-1.5.0.zip |' in ledger,'ledger not synced')
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        version_rows=[r for r in csv.DictReader(f) if r['filename'] == 'jrs.k9companion.json' and r['profile_type'] == 'F12']
    require(len(version_rows)==1 and version_rows[0]['version']=='1.5.0' and
            version_rows[0]['archive']=='K9Companion-1.5.0.zip' and
            version_rows[0]['source_archive_sha256']=='4a5132dc5a1f597409e7676ddf2dbec9df14774f8cd6af762eca3f99a9919210',
            'F12 CSV version proof mismatch')
    return added,changed

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original',type=Path,required=True);ap.add_argument('--before',type=Path,required=True)
    args=ap.parse_args(); added,changed=validate(args.original,args.before)
    print(f'OK R004 STATIC: 66 F12 active, {len(added)} new, {len(changed)} source-description correction, 5 enum lists source-matched, R003 runtime/data preserved, version ledger/CSV synced. C# build/game NOT RUN.')
