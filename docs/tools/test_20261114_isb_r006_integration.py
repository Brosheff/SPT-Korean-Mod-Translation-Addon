#!/usr/bin/env python3
"""ISB Aishi 2.0.7 + Special Forces 2.0.4 R006 source/data integration audit.

Reads the user-provided upstream ZIPs independently of prior round reports.
No C# compilation, SPT execution, or in-game output is asserted.
Server web settings are explicitly out of scope; their files are never edited.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILES = {
    'translations/ISB Aishi.json': ('2.0.7', 'com.samc137.aishi', 'aishi'),
    'config-ui/com.samc137.aishi.json': ('2.0.7', 'com.samc137.aishi', 'aishi'),
    'translations/ISB Special Forces.json': ('2.0.4', 'com.samc137.isbspecialforces', 'sof'),
    'config-ui/com.samc137.isbspecialforces.json': ('2.0.4', 'com.samc137.isbspecialforces', 'sof'),
    'config-ui/com.samc137.isbsofextras.json': ('2.0.4', 'com.samc137.isbsofextras', 'sof'),
    'config-ui/com.samc137.ISBinfo.json': ('2.0.4', 'com.samc137.ISBinfo', 'sof'),
}
EXPECTED_SHARED_CONFLICTS = {
    f'{id} description' for id in (
        '6941763c6b2e0c64d04ef254', '69417646c9c13c9353996c4e',
        '6941764b021c3b1630cf28d5')
}
FORMAT_ONLY = {
    'isb_notifier_separator', 'isb_notifier_operator_line',
    'isb_notifier_remaining_member', 'isb_notifier_list_separator',
}


def read_json_from_zip(z: zipfile.ZipFile, suffix: str) -> dict:
    matching = [n for n in z.namelist() if n.endswith('/'+suffix)]
    assert len(matching) == 1, (suffix, matching)
    result = json.loads(z.read(matching[0]))
    assert isinstance(result, dict), suffix
    return result


def check(az: zipfile.ZipFile, sz: zipfile.ZipFile) -> dict:
    aishi = json.loads((ROOT/'translations/ISB Aishi.json').read_text(encoding='utf-8'))
    sof = json.loads((ROOT/'translations/ISB Special Forces.json').read_text(encoding='utf-8'))
    ai = {r['key']: r for r in aishi['channels']['locale']}
    si = {r['key']: r for r in sof['channels']['locale']}
    assert len(ai) == len(aishi['channels']['locale'])
    assert len(si) == len(sof['channels']['locale'])
    aen = read_json_from_zip(az, 'db/CustomLocales/en.json')
    se = {}
    sf_origins = {}
    for n in sz.namelist():
        if '/Server/db/' not in n or not n.endswith('/en.json'):
            continue
        payload = json.loads(sz.read(n))
        if not isinstance(payload, dict):
            continue
        for k, v in payload.items():
            if not isinstance(v, str) or not v.strip():
                continue
            if k in se:
                assert se[k] == v, (k,n,sf_origins[k])
            se[k] = v
            sf_origins[k] = n
    aishi_valid_missing = set(FORMAT_ONLY) | set(si)
    missing_aishi = {k for k,v in aen.items() if isinstance(v, str) and v.strip() and k not in ai and k not in aishi_valid_missing}
    assert not missing_aishi, sorted(missing_aishi)
    missing_sf = {k for k in se if k not in si}
    assert missing_sf == {'isb_subtitle_locale_code'}, sorted(missing_sf)
    sf_mismatches = {k: (se[k],si[k]['source']) for k in set(se)&set(si) if se[k] != si[k]['source']}
    assert not sf_mismatches, sf_mismatches

    item_raw = {}
    examined_files = []
    for n in az.namelist():
        if '/db/CustomItems/' not in n or not n.endswith('.json'):
            continue
        payload = json.loads(az.read(n))
        if not isinstance(payload, dict): continue
        examined_files.append(n)
        for id, info in payload.items():
            if not isinstance(info, dict) or not isinstance(info.get('locales'), dict): continue
            en = info['locales'].get('en')
            if not isinstance(en, dict): continue
            for field, suffix in [('name','Name'),('shortName','ShortName'),('description','Description')]:
                v = en.get(field)
                if not isinstance(v,str) or not v.strip():continue
                k = f'{id} {suffix}'
                if k in item_raw: assert item_raw[k] == v, (k, n)
                item_raw[k] = v
    assert len(item_raw) == 3091, len(item_raw)
    bad_items = {k:('missing' if k not in ai else ai[k]['source']) for k,v in item_raw.items() if k not in ai or ai[k]['source'] != v}
    assert not bad_items, bad_items

    notifier = {k:v for k,v in aen.items() if k.startswith('isb_notifier_')}
    assert len(notifier) == 58, len(notifier)
    assert FORMAT_ONLY <= notifier.keys()
    notified = {k:v for k,v in notifier.items() if k not in FORMAT_ONLY}
    assert len(notified) == 54
    for key, text in notified.items():
        row = si[key]
        assert row['source'] == text and row['translation'].strip() and row.get('seed_missing') is True, key
        ph = lambda x: sorted(re.findall(r'\{\d+\}', x))
        assert ph(text) == ph(row['translation']), key
    lab = 'ISB/Labs/UnlockRequirement'
    assert si[lab]['source'] == aen[lab] and si[lab]['seed_missing'] is True

    shared = set(ai)&set(si)
    conflicts = {k for k in shared if (ai[k]['source'],ai[k]['translation']) != (si[k]['source'],si[k]['translation'])}
    assert conflicts == EXPECTED_SHARED_CONFLICTS, (conflicts,EXPECTED_SHARED_CONFLICTS)
    a_achievement = read_json_from_zip(az, 'db/CustomAchievements/Locales/en.json')
    s_achievement = read_json_from_zip(sz, 'Server/db/CustomAchievements/Locales/en.json')
    for key in conflicts:
        assert ai[key]['source'] == a_achievement[key]
        assert si[key]['source'] == s_achievement[key]
        assert ai[key]['source'] != si[key]['source']

    subtitle = read_json_from_zip(sz,'ISBSOFExtras/ISBSpecialForces_Audios/Subtitles/locales/en.json')
    assert isinstance(subtitle.get('entries'),list)
    en_sub = [e['text'] for e in subtitle['entries'] if isinstance(e,dict) and isinstance(e.get('text'),str) and e['text'].strip()]
    assert len(en_sub) == 222
    subtitle_sources = {r['source'] for r in sof['channels']['small_ui'] if r.get('source')}
    assert set(en_sub) <= subtitle_sources

    csv_file = ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
    with csv_file.open(encoding='utf-8-sig',newline='') as f:
        evidence = list(csv.DictReader(f))
    ledger = (ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8')
    version_result = {}
    for rel, (version, owner, upstream) in PROFILES.items():
        obj = json.loads((ROOT/rel).read_text(encoding='utf-8'))
        assert obj['mod_version'] == version and obj['target_spt'] == '4.1.6',rel
        assert obj.get('mod_id',obj.get('plugin_guid')) == owner,rel
        candidates=[row for row in evidence if row['filename'] == Path(rel).name and row['profile_id'] == owner and row['version'] == version]
        assert len(candidates)==1, (rel, candidates)
        ev=candidates[0]
        expected_archive='ISB-Aishi-v.2.0.7.zip' if upstream=='aishi' else 'ISB-Special-Forces-2.0.4.zip'
        assert ev['archive'] == expected_archive and ev['source_archive_sha256'] == hashlib.sha256(Path((az if upstream=='aishi' else sz).filename).read_bytes()).hexdigest(),rel
        assert ev['checked_on'] and ev['evidence_type'] and ev['basis']
        assert Path(rel).name in ledger and version in ledger
        version_result[rel] = {'version':version,'source_archive':expected_archive,'evidence_date':ev['checked_on'],'verified':'source-record-only'}

    sfserver=(ROOT/'server-src/SPT_Mod_Korean_Server/IsbSpecialForcesLocales.cs').read_text(encoding='utf-8')
    upstream_amnesty=next(n for n in sz.namelist() if n.endswith('Server/Patches/ISBAmnestyQuestPatch.cs'))
    amnesty_code=sz.read(upstream_amnesty).decode('utf-8-sig')
    assert 'SourceVersion = "2.0.4"' in sfserver
    assert 'OnLoadOrder.TraderRegistration + 2' in sfserver
    assert 'OnLoadOrder.PostLoad + 1101' in sfserver and 'OnLoadOrder.PostLoad + 1100' in amnesty_code
    assert 'includeDynamicAmnesty: true' in sfserver
    assert 'if (!localeData.TryGetValue(pair.Key, out var current)) continue;' in sfserver
    assert 'if (!IsKorean(locale.Key)) continue;' in sfserver
    assert 'return Task.CompletedTask' in sfserver
    for suffix in ('name','description','startedMessageText','handover','successMessageText'):
        key='ISB/Amnesty/'+suffix
        assert key in si and si[key]['source'] in amnesty_code
    original_aishi=(ROOT/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
    assert 'AfterAishiWardrobeRefresh' in original_aishi and 'AfterIsbSubtitleResolveText' in original_aishi
    assert 'PatchIsbLabsMenuNotification' in original_aishi

    readme=(ROOT/'note/README.md').read_text(encoding='utf-8')
    update=(ROOT/'note/update.md').read_text(encoding='utf-8')
    supported=(ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    assert 'Aishi 2.0.7' in readme and 'Special Forces 2.0.4' in readme
    # Release notes describe the *current* release only. ISB support must
    # remain in the supported-mod list, not be repeated as a v1.0.7 addition.
    assert 'ISB Aishi' in supported and 'ISB Special Forces' in supported
    assert '관리 웹 화면' not in update
    import re
    release_version = re.search(r'<Version>([^<]+)</Version>', (ROOT/'SPT_Mod_Korean_Addon.csproj').read_text(encoding='utf-8')).group(1)
    assert update.startswith(f'# SPT Mod Korean Addon v{release_version}\n')
    assert [x for x in update.splitlines() if x.startswith('### ')] == ['### 설치 및 업데이트','### 신규 번역 지원','### 기존 번역 개선']

    return {
       'scope':'original server & in-game source paths only; web setting translation excluded',
       'aishi_en_default_keys':len(aen), 'aishi_custom_items_files':len(examined_files),
       'aishi_custom_items_locale_keys':len(item_raw), 'aishi_custom_items_mismatches':len(bad_items),
       'sof_original_server_en_nonempty_keys':len(se),'sof_original_server_display_mismatch':len(sf_mismatches),
       'sof_non_translation_language_keys':sorted(missing_sf),
       'aishi_notifier_original':len(notifier),'sof_notifier_translated':len(notified),
       'notifier_format_only':sorted(FORMAT_ONLY),'sf_subtitle_en_entries':len(en_sub),
       'shared_locale_keys':len(shared),'different_source_shared_achievement_keys':sorted(conflicts),
       'shared_final_server_values':'not_run: registration ordering and runtime locale dump unavailable',
       'version_profile_matches':version_result,'version_profile_count':len(version_result),
       'server_adapter_static':'2.0.4 version match and late-amnesty transformer guard present',
       'client_ui_static':'wardrobe/subtitle/labs targeted hooks present',
       'build':'not_run; dotnet SDK missing', 'runtime':'not_run; SPT 4.1.6 server/client missing',
       'web_translation':'not_changed/not_tested (user excluded)',
    }


def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--aishi',type=Path,required=True)
    ap.add_argument('--sof',type=Path,required=True)
    ap.add_argument('--report',type=Path,required=True)
    args=ap.parse_args()
    with zipfile.ZipFile(args.aishi) as az, zipfile.ZipFile(args.sof) as sz:
        result=check(az,sz)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
