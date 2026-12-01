"""Scope Handjob 1.0.3 R001: original -> F12 profile static guard and version evidence.
Does not claim live ConfigurationManager rendering or C# compilation.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'docs/reference-data/Scope-Handjob-1.0.3'
PROFILE = ROOT / 'config-ui/scopehandjob.spt416.json'
ZIP_SHA = '3505b5394aefd8dbd3758ea648561a3f11611e6ad8adfa438954966453301c64'
CATEGORIES = {'general': '1. General', 'timing': '2. Timing', 'stance': '3. Stance Overhaul', 'shake': '4. Gun Shake'}


def reconstruct(src):
    """Rebuild first ConfigDescription expression from current Settings.Bind source."""
    out = {}
    for m in re.finditer(r'\bconfig\.Bind\(\s*(general|timing|stance|shake)\s*,\s*"([^"]+)"\s*,', src):
        section, key = CATEGORIES[m.group(1)], m.group(2)
        rest = src[m.end():]
        start = rest.find('new ConfigDescription(')
        assert 0 <= start < 160, key
        rest = rest[start + len('new ConfigDescription('):]
        quote = escape = False
        parens = 0
        end = None
        for i, char in enumerate(rest):
            if quote:
                if escape: escape = False
                elif char == '\\': escape = True
                elif char == '"': quote = False
            elif char == '"': quote = True
            elif char == '(': parens += 1
            elif char == ')': parens -= 1
            elif char == ',' and parens == 0:
                end = i
                break
        assert end is not None, key
        expression = rest[:end]
        values = re.findall(r'"((?:\\.|[^"\\])*)"|\b(DefCoverSpeed|DefShake)\b', expression)
        residual = re.sub(r'"(?:\\.|[^"\\])*"|\bDefCoverSpeed\b|\bDefShake\b|[\s+]', '', expression)
        assert not residual, (key, residual)
        desc = ''.join(json.loads('"' + lit + '"') if lit else {'DefCoverSpeed': '2.5', 'DefShake': '1'}[var] for lit, var in values)
        assert (section, key) not in out
        out[(section, key)] = desc
    return out


def run(original=None):
    src = (REF/'Settings.cs').read_text(encoding='utf-8-sig')
    plugin = (REF/'Plugin.cs').read_text(encoding='utf-8-sig')
    csproj = (REF/'ScopeHandjob.csproj').read_text(encoding='utf-8-sig')
    if original:
        assert hashlib.sha256(original.read_bytes()).hexdigest() == ZIP_SHA
        with ZipFile(original) as z:
            for arc, snapshot in [('source/src/Settings.cs', 'Settings.cs'), ('source/src/Plugin.cs', 'Plugin.cs'), ('source/ScopeHandjob.csproj', 'ScopeHandjob.csproj')]:
                assert z.read('Scope-Handjob-1.0.3/' + arc) == (REF / snapshot).read_bytes(), arc
    assert 'public const string Guid = "scopehandjob.spt416";' in plugin
    assert 'public const string Version = "1.0.3";' in plugin
    assert '<Version>1.0.3</Version>' in csproj
    data = json.loads(PROFILE.read_text(encoding='utf-8'))
    assert data['plugin_guid'] == 'scopehandjob.spt416'
    assert data['plugin_name'] == 'Scope Handjob'
    assert data['mod_version'] == '1.0.3' and data['target_spt'] == '4.1.6'
    actual = {(row['section'], row['key']): row for row in data['entries']}
    expected = reconstruct(src)
    assert len(expected) == len(actual) == 16
    assert set(actual) == set(expected), (set(expected)-set(actual),set(actual)-set(expected))
    for (section, key), source_description in expected.items():
        row = actual[(section, key)]
        assert row['source_display_name'] == key and row['source_description'] == source_description, key
        assert row['translation_display_name'].strip() and row['translation_description'].strip()
        assert row['translation_display_name'] != key and row['translation_description'] != source_description
        assert not row['values']
        # Source guards prove a different source is not a positive match.
        assert row['source_display_name'] != key + ' (updated)'
        assert row['source_description'] != source_description + ' (updated)'
        assert not any(field.endswith('_bilingual') for field in row)
    cats = {x['source']:x['translation'] for x in data['categories']}
    assert len(cats)==4 and set(cats)==set(CATEGORIES.values()) and all(cats.values())
    assert 'Default 2.5.' in expected[('2. Timing','Lens Cover Speed')]
    assert 'Default 1.' in expected[('4. Gun Shake','Shake Strength')]
    assert '0.5 = 절반' in actual[('2. Timing','Lens Cover Speed')]['translation_description']
    assert 'HHS-1' in actual[('3. Stance Overhaul','Short Stock: Lower To Change Zoom')]['translation_description']
    loader = (ROOT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8')
    renderer = (ROOT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
    builder = (ROOT/'build/build_supported_mods.py').read_text(encoding='utf-8')
    assert 'profiles.TryGetValue(source.plugin_guid, out var profile)' in loader
    assert 'string.Equals(x.section, source.section, StringComparison.Ordinal)' in loader
    assert 'string.Equals(x.key, source.key, StringComparison.Ordinal)' in loader
    assert 'string.Equals(entry.source_description, source.source_description, StringComparison.Ordinal)' in loader
    assert 'AfterBuildSettingList' in renderer and 'profiles.Resolve(' in renderer
    assert 'scopehandjob.spt416|Scope Handjob' in builder
    ledger = (ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8')
    assert '| scopehandjob.spt416.json | 1.0.3 | Scope-Handjob-1.0.3.zip |' in ledger
    csv_path = ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with csv_path.open(encoding='utf-8-sig',newline='') as fp:
        rows = [r for r in csv.DictReader(fp) if r['filename']=='scopehandjob.spt416.json']
    assert len(rows)==1
    row=rows[0]
    assert row['profile_id']==data['plugin_guid'] and row['version']==data['mod_version']
    assert row['archive']=='Scope-Handjob-1.0.3.zip' and row['source_archive_sha256']==ZIP_SHA
    assert row['checked_on']=='2026-11-26' and row['evidence_type']
    support = (ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    assert '| Scope Handjob | 1.0.3 |' in support
    assert re.search(r'## F12 설정만 번역하는 모드(?s:.*?)\| Scope Handjob \| 1\.0\.3 \|',support)
    print('PASS: 16 original Config.Bind section+key and full English descriptions match F12 profile')
    print('PASS: 4 categories; 1:1 version ledger/CSV/profile; loader conditions; source snapshot')
    print('PASS: source numeric constants, translation edge cases and F12-only support scope')
    print('LIMIT: no actual C# runtime execution, SPT F12 rendering or culture-specific generated source proof')

if __name__ == '__main__':
    args=argparse.ArgumentParser();args.add_argument('--original',type=Path)
    run(args.parse_args().original)
