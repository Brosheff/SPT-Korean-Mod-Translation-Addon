#!/usr/bin/env python3
"""Achievement locale patch regression: source-audited data, guards, and fault injection.

Run with original source archive as a protected before-state. These are STATIC checks;
not a C# compiler, an in-game locale response, or a full original-mod re-survey.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / 'docs/records/work-history/20261031-achievements-patch/sf-achievement-source-mapping.tsv'
AISHI_KEYS = ROOT / 'docs/records/work-history/20261031-achievements-patch/aishi-achievement-keys.txt'
TARGETS = ('ISB Special Forces', 'ISB Aishi', 'Manimal Terminal',
           'WTT - Content Backport', 'WTT- Armory', 'Content Backport - Prestiges')


def load_json(bytes_: bytes):
    return json.loads(bytes_.decode('utf-8-sig'))


def entries(profile):
    return profile['channels']['locale']


def assert_unique(rows):
    # Existing WTT profiles intentionally retain distinct uppercase/lowercase aliases.
    keys = [r['key'] for r in rows]
    assert len(keys) == len(set(keys)), 'Duplicate locale keys inside profile'


def source_audit(rows, sf, errors):
    current = {r['key']: r for r in entries(sf)}
    original = [r for r in rows if 'Achievements/Locales/en.json' in r['file']]
    assert len(original) == 66, len(original)
    assert len({x['key'] for x in original}) == len(original)
    decisions = Counter(r['decision'] for r in original)
    assert decisions == {'existing_seed_enabled': 16, 'added': 50}, decisions
    original_keys = {x['key'] for x in original}
    actual_ac = {r['key'] for r in current.values() if r.get('display_type', '').startswith('achievement_')}
    assert actual_ac == original_keys, f'source coverage gap: {original_keys ^ actual_ac}'
    for r in original:
        actual = current.get(r['key'])
        if actual is None:
            errors.append('missing: ' + r['key'])
            continue
        if actual['source'] != r['english']:
            errors.append('source mismatch: ' + r['key'])
        if actual['translation'] != r['translation']:
            errors.append('translation mismatch: ' + r['key'])
        suffix = r['key'].rsplit(' ', 1)[-1]
        expected_type = {'name': 'achievement_title', 'description': 'achievement_description'}.get(suffix,'achievement_condition')
        if actual.get('display_type') != expected_type:
            errors.append('display_type mismatch: ' + r['key'])
        if actual.get('seed_missing') is not True:
            errors.append('seed_missing false: ' + r['key'])
        if actual.get('translation_bilingual'):
            errors.append('manually bilingual: ' + r['key'])
        if actual.get('source_variants'):
            errors.append('unverified source variants: ' + r['key'])
    # Nontrivial semantic invariants for all individual achievement counts/requirements.
    for r in original:
        ko = current[r['key']]['translation']
        en = r['english']
        for num in re.findall(r'\b(?:10|30|50|90|100|150|300)\b', en):
            if num not in ko:
                errors.append(f'lost quantity {num}: {r["key"]}')
        if 'at least once' in en and '최소 1회' not in ko:
            errors.append('at-least-once lost: ' + r['key'])
        if re.search(r'\beach\b', en) and '각각' not in ko:
            errors.append('each-member lost: ' + r['key'])
    return len(original),decisions


def preserved_before_after(old, new, is_sf=False, is_aishi=False):
    a = entries(old)
    b = entries(new)
    bmap = {r['key']:r for r in b}
    assert_unique(a)
    assert_unique(b)
    for r in a:
        key = r['key']
        assert key in bmap, f'Existing key deleted: {key}'
        rnew = bmap[key]
        changed = {k for k in rnew if rnew.get(k) != r.get(k)}
        removed = set(r) - set(rnew)
        assert not removed, f'Original fields removed in {key}: {removed}'
        if is_sf and changed:
            assert changed == {'seed_missing'}, (key,changed)
            assert rnew['seed_missing'] is True and r.get('display_type','').startswith('achievement_'), key
        elif is_aishi and changed:
            assert changed == {'display_type'}, (key,changed)
            assert rnew['display_type'] in {'achievement_title','achievement_description'}
        else:
            assert not changed, (key,changed)
    if not is_sf:
        assert len(a)==len(b), 'unexpected new profile rows'
    else:
        assert len(b)-len(a)==50
    assert {k:v for k,v in old.items() if k!='channels'} == {k:v for k,v in new.items() if k!='channels'}
    for ch in new['channels']:
        if ch!='locale':assert new['channels'][ch]==old['channels'][ch],f'changed unrelated channel {ch}'


def assess_server_guards(source):
    # Source-structure checks only; compilation and runtime are separate tests.
    required=(
        'bool SeedMissing',
        'r.TryGetProperty("seed_missing", out var seed)',
        'seed.ValueKind == JsonValueKind.True',
        'localeData.TryGetValue(row.Key, out var current)',
        'string.Equals(current, row.Value.Source, StringComparison.Ordinal)',
        '!row.Value.SeedMissing',
        '!row.Value.DisplayType.StartsWith("achievement_", StringComparison.Ordinal)',
        'localeData[row.Key] = Format(row.Key, row.Value, culture, rules);',
        'if (!IsKorean(culture)) continue;',
        'if (key.EndsWith',
    )
    for term in required:assert term in source, 'Manimal C# guard missing: ' + term
    # Model tests for the exact desired branch conditions, not execution of C#.
    def should_apply(current, source, seed, display, culture):
        if culture.casefold() not in ('kr','kr-en'):return False
        if current is not None:return current == source
        return seed and display.startswith('achievement_')
    assert should_apply(None,'Survivor',True,'achievement_title','kr')
    assert should_apply(None,'Survivor',True,'achievement_title','kr-en')
    assert should_apply('Survivor','Survivor',True,'achievement_title','kr')
    assert not should_apply('생존자','Survivor',True,'achievement_title','kr')
    assert not should_apply('Survivor v2','Survivor',True,'achievement_title','kr')
    assert not should_apply(None,'Survivor',False,'achievement_title','kr')
    assert not should_apply(None,'Survivor',True,'quest_title','kr')
    assert not should_apply(None,'Survivor',True,'achievement_title','en')
    return 8


def fault_injection(coverage, current):
    # Prove four failure cases cannot pass source audit by corrupting in memory.
    import copy
    keys = [r['key'] for r in coverage if r['decision'] == 'added']
    assert keys
    variants=[]
    for kind in ('remove','source','type','seed','translation'):
        obj=copy.deepcopy(current)
        rows=entries(obj)
        item=next(x for x in rows if x['key'] == keys[0])
        if kind=='remove':rows.remove(item)
        elif kind=='source':item['source']+=' WRONG'
        elif kind=='type':item['display_type']='default'
        elif kind=='seed':item['seed_missing']=False
        elif kind=='translation':item['translation']='MISLOCALIZED'
        try:
            failures=[]
            source_audit(coverage,obj,failures)
        except AssertionError:
            variants.append(kind)
        else:
            assert failures, f'fault injection not detected: {kind}'
            variants.append(kind)
    return variants


def check_versions(profiles):
    evidence=ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with evidence.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8-sig')
    complete=0
    for name,profile in profiles.items():
        filename=name+'.json'
        picks=[r for r in rows if r['filename']==filename and r['profile_type']=='일반 번역']
        assert len(picks)==1,(name,len(picks))
        record=picks[0]
        assert record['profile_id']==profile['mod_id']
        assert record['version']==profile['mod_version']
        assert record['source_archive_sha256']
        if record['evidence_type'] and record['checked_on']:
            complete+=1
        elif name in ('ISB Special Forces','ISB Aishi','Manimal Terminal'):
            raise AssertionError('Missing primary target source provenance: '+name)
        assert re.search(r'\|\s*'+re.escape(filename)+r'\s*\|\s*'+re.escape(profile['mod_version'])+r'\s*\|',ledger),name
    return len(profiles),complete


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--before',required=True,type=Path,help='Unmodified project ZIP to guard existing data')
    args=parser.parse_args()
    assert args.before.is_file()
    with zipfile.ZipFile(args.before) as z:
        profiles={}
        for name in TARGETS:
            path=f'translations/{name}.json'
            before=load_json(z.read(path))
            now=load_json((ROOT/path).read_bytes())
            profiles[name]=now
            preserved_before_after(before,now,is_sf=(name=='ISB Special Forces'),is_aishi=(name=='ISB Aishi'))
        src_before=z.read('server-src/SPT_Mod_Korean_Server/ManimalTerminalLocales.cs').decode('utf-8-sig')
        src_now=(ROOT/'server-src/SPT_Mod_Korean_Server/ManimalTerminalLocales.cs').read_text(encoding='utf-8-sig')
        assert src_before!=src_now
        assert 'record Rule(string Source, string Translation, string DisplayType);' in src_before
    with AUDIT.open(encoding='utf-8-sig',newline='') as f: audit=list(csv.DictReader(f,delimiter='\t'))
    errors=[]
    count,decisions=source_audit(audit,profiles['ISB Special Forces'],errors)
    assert not errors, '\n'.join(errors)
    changed_keys=AISHI_KEYS.read_text(encoding='utf-8').splitlines()
    assert len(changed_keys)==len(set(changed_keys))==24
    types={r['key']:r['display_type'] for r in entries(profiles['ISB Aishi']) if r['key'] in changed_keys}
    assert len(types)==24
    assert Counter(types.values())=={'achievement_title':12,'achievement_description':12}
    for r in entries(profiles['Manimal Terminal']):
        if r['key'] in ('68a67d00000000000000a501 name','68a67d00000000000000a501 description'):
            assert r['seed_missing'] is True and r['display_type'].startswith('achievement_')
    guard_cases=assess_server_guards(src_now)
    faults=fault_injection(audit,profiles['ISB Special Forces'])
    vers,full_provenance=check_versions(profiles)
    print('PASS: 6 profile before/after regression comparisons')
    print(f'PASS: SF {count} exact source-audit keys ({decisions["existing_seed_enabled"]} preserved/seed-enabled, {decisions["added"]} newly registered)')
    print('PASS: Aishi 24 explicit achievement display types (12 name + 12 description)')
    print(f'PASS: Manimal static guard checks + {guard_cases} branch model cases (not compiled)')
    print('PASS: 5 fault injections detected: '+', '.join(faults))
    print(f'PASS: {vers} profile versions match ledger and CSV; {full_provenance} have complete provenance fields')

if __name__=='__main__':main()
