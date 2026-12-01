#!/usr/bin/env python3
"""BodyCamera 1.0.0 R004: independent source inventory and F8 UI path audit.

STATIC ONLY. Deliberately does not claim to run Unity, Harmony, fonts, or game input.
"""
from __future__ import annotations
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ROUND = ROOT / 'docs/records/work-history/BodyCamera-1.0.0/R004'
SOURCE = ROOT / 'docs/reference-data/BodyCamera-1.0.0/BodyCamera-1.0.0.zip'

def require(condition, message):
    if not condition: raise AssertionError(message)
def digest(data): return hashlib.sha256(data).hexdigest()
def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def main():
    with zipfile.ZipFile(SOURCE) as z:
        filenames={n for n in z.namelist() if not n.endswith('/')}
        bodymenu=z.read('BodyCamera-1.0.0/BodyCamMenu.cs').decode('utf-8-sig')
        menuwords=z.read('BodyCamera-1.0.0/BodyCamMenuText.cs').decode('utf-8-sig')
        upstream_plugin=z.read('BodyCamera-1.0.0/Plugin.cs').decode('utf-8-sig')
        files={n: z.read(n) for n in filenames}
    inv=json.loads((ROUND/'inventory.json').read_text(encoding='utf-8'))
    require(len(filenames)==len(inv['files'])==31 and set(inv['files'])==filenames,'source archive file inventory differs')
    for filename,info in inv['files'].items():
        require(digest(files[filename])==info['sha256'],'changed original file: '+filename)
    require(len(inv['candidates'])==1452, 'candidate count changed')
    require(len({c['id'] for c in inv['candidates']})==1452,'duplicate candidate IDs')
    candidates={c['id']:c for c in inv['candidates']}
    audit=read_csv(ROUND/'R004-candidate-audit.csv')
    require(len(audit)==1452 and {r['candidate_id'] for r in audit}==set(candidates),'audit does not cover all 1452 candidates')
    counts=collections.Counter()
    byfile=collections.defaultdict(list)
    for row in audit:
        item=candidates[row['candidate_id']]
        for col,key in [('original_path','file'),('locator','locator'),('source','source'),('kind','kind')]:
            require(row[col]==item[key],'candidate source differs: '+row['candidate_id'])
        require(row['review_reason'] and row['original_code_excerpt'], 'candidate lacks code excerpt and classification reason')
        require(row['status'] in ('translated_static','translated_composed','source_kept','excluded_by_request','non_target'),
                'unresolved candidate: '+row['candidate_id'])
        counts[row['status']]+=1
        byfile[row['original_path']].append(row)
    require(counts=={'translated_static':449,'translated_composed':156,'source_kept':26,
                     'excluded_by_request':55,'non_target':766},'candidate classification totals changed: '+str(counts))
    filesaudit=read_csv(ROUND/'R004-file-audit.csv')
    require(len(filesaudit)==31 and {row['original_path'] for row in filesaudit}==filenames,'file audit incomplete')
    for row in filesaudit:
        name=row['original_path']
        require(row['sha256']==inv['files'][name]['sha256'] and row['file_mode']==inv['files'][name]['mode'],'file provenance mismatch')
        require(int(row['candidate_count'])==len(byfile[name]),'file coverage count mismatch: '+name)
        for field in ('translated_static','translated_composed','source_kept','excluded_by_request','non_target','review_required'):
            require(int(row[field])==sum(r['status']==field for r in byfile[name]),'file category mismatch: '+name+' '+field)
    profile=json.loads((ROOT/'translations/BodyCamera.json').read_text(encoding='utf-8'))
    require(profile['mod_id']=='BodyCamera' and profile['mod_version']=='1.0.0','profile version/ID mismatch')
    entries=profile['channels']['small_ui']
    require(len(entries)==413 and all(r['match_mode']=='exact' for r in entries),'translation rows/modes changed')
    mapping={r['source']:r['translation'] for r in entries}
    require(len(mapping)==413,'duplicate translation source')
    groups=menuwords.split('Dictionary<string, string[][]> Groups',1)[1].split('internal static readonly string[] Close',1)[0]
    pairs=lambda s: re.findall(r'new\[\]\s*\{\s*"([^"\n]*)"\s*,\s*"([^"\n]*)"',s)
    tabs=pairs(menuwords.split('Dictionary<string, string[]> Tabs',1)[1].split('Dictionary<string, string[][]> Groups',1)[0])
    group_pairs=pairs(groups)
    require(len(tabs)==10 and len(group_pairs)==37, 'menu tab/group definitions changed')
    settings=set()
    for block in re.findall(r'new\[\]\s*\{([^{}]*)\}',groups,re.S):
        values=re.findall(r'"([^"\n]*)"', block)
        require(len(values)>2,'menu group lost setting keys')
        settings.update(values[2:])
    require(len(settings)==121 and settings<=set(mapping),'untranslated F8 setting name')
    for ru,en in tabs+group_pairs:
        if en:
            require(ru in mapping and en in mapping and mapping[ru]==mapping[en],'missing bilingual tab/group: '+en)
    descriptions=re.findall(r'\{ "([^"\n]*)", new\[\] \{ "([^"\n]*)", "([^"\n]*)" \} \}',
        menuwords.split('Dictionary<string, string[]> Desc',1)[1])
    require(len(descriptions)==77 and all(key in settings for key,_,__ in descriptions), 'hover description key coverage')
    for key,ru,en in descriptions:
        require(' — '+ru in mapping and ' — '+en in mapping,'missing hover description: '+key)
        require(mapping[' — '+ru]==mapping[' — '+en],'RU/EN hover meaning differs: '+key)
    require('BodyCamMenuText.Slot[lang] + " " + slot' in bodymenu,'dynamic profile slot flow changed')
    require('BodyCamMenuText.Default[lang]' in bodymenu and 'FooterInfo(he, lang)' in bodymenu,'default info flow changed')
    for i in range(1,11):
        require(mapping.get('Profile '+str(i))==mapping.get('Профиль '+str(i))=='프로필 '+str(i), 'slot display missing')
    for s in ('RED','SURE?'):
        pass  # no additional display invention; exact sources tested above
    require('[BepInPlugin("BodyCamera", "BodyCamera", "1.0.0")]' in upstream_plugin,'original BepIn plugin changed')
    # Independent display-path scan: only the F8 menu and explicitly excluded overlay
    # use Unity GUI labels; other gameplay sources must not introduce a forgotten UI sink.
    consumers=[]
    for n,raw in files.items():
        if not n.endswith('.cs'):continue
        code=raw.decode('utf-8-sig')
        if re.search(r'GUI\.(?:Label|TextField|Button)\s*\(|GUILayout\.|TextMeshPro|\.text\s*=',code):
            consumers.append(n.rsplit('/',1)[-1])
    require(set(consumers)=={'BodyCamMenu.cs','BodyCamOverlay.cs'},'additional text consumer needs manual review: '+str(consumers))
    hook=(ROOT/'src/BodyCameraMenuHooks.cs').read_text(encoding='utf-8')
    for text in ('menu.GetMethod("Text"','menu.GetMethod("TextW"','owner.Patch(text, prefix:',
                 'owner.Patch(width, prefix:', 'owner.Patch(style, postfix:',
                 'private static string TranslateFooterValue', 'ImguiFontCompat.SetStyleFont',
                 'LocaleMode.IsKoreanCulture(LocaleMode.CurrentCulture())'):
        require(text in hook,'missing menu-only implementation path: '+text)
    require('owner.Patch(overlay' not in hook and 'CfgLanguage.Value =' not in hook,
            'translation must not affect camera overlay/language storage')
    # R002 Better Tactical Devices Handling: allow only four verified optional
    # Plugin.cs insertion blocks. The pre-R002 BodyCamera byte baseline remains
    # authoritative; arbitrary changes continue to fail this regression.
    btdh_plugin_insertions = (
        '        private Harmony betterTacticalDevicesUiHarmony;\n',
        '            }\n\n            // Better Tactical Devices Handling 1.0.0: scope translation strictly\n            // to the wheel tiles and inspect-panel labels after the mod writes them.\n            try\n            {\n                betterTacticalDevicesUiHarmony = new Harmony("spt.korean.modtranslation.addon.btdh-ui");\n                var count = BetterTacticalDevicesHandlingUiHooks.Enable(betterTacticalDevicesUiHarmony, assemblies, data);\n                Logger.LogInfo("Better Tactical Devices Handling 1.0.0 wheel/inspect UI hooks: " + count +\n                    " installed (optional, pending source/version/profile match when zero).");\n            }\n            catch (Exception ex)\n            {\n                partial = true;\n                BetterTacticalDevicesHandlingUiHooks.Disable();\n                betterTacticalDevicesUiHarmony?.UnpatchSelf();\n                Logger.LogWarning("Better Tactical Devices Handling optional UI translation skipped: " + ex.Message);\n',
        '            try { BetterTacticalDevicesHandlingUiHooks.RefreshLanguage(); }\n            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("btdh-r002-refresh", () => "Better Tactical Devices Handling language refresh skipped: " + ex.Message); }\n',
        '            BetterTacticalDevicesHandlingUiHooks.Disable();\n            betterTacticalDevicesUiHarmony?.UnpatchSelf();\n',
    )
    # The Judge R002 adds exactly four independently guarded extension sites.
    # Strip only these known blocks before comparing against the older
    # BodyCamera/BTDH baseline; any other mutation must keep failing.
    judge_plugin_insertions = (
        '        private Harmony hawksTheJudgeUiHarmony;\n',
        "            // Hawks's The Judge 0.1.0: F9 pose editor and the same F12 custom drawer.\n"
        '            try\n            {\n'
        '                hawksTheJudgeUiHarmony = new Harmony("spt.korean.modtranslation.addon.hawks-the-judge-ui");\n'
        '                var count = HawksTheJudgeUiHooks.Enable(hawksTheJudgeUiHarmony, assemblies, data);\n'
        '                Logger.LogInfo("The Judge F9/F12 optional IMGUI hooks: " + count + " installed.");\n'
        '            }\n            catch (Exception ex)\n            {\n'
        '                partial = true;\n                HawksTheJudgeUiHooks.Disable();\n'
        '                hawksTheJudgeUiHarmony?.UnpatchSelf();\n'
        '                Logger.LogWarning("The Judge optional F9/F12 translation skipped: " + ex.Message);\n'
        '            }\n\n',
        '            try { HawksTheJudgeUiHooks.RefreshLanguage(); }\n'
        '            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("judge-r002-refresh", () => "The Judge F9/F12 refresh skipped: " + ex.Message); }\n',
        '            HawksTheJudgeUiHooks.Disable();\n'
        '            hawksTheJudgeUiHarmony?.UnpatchSelf();\n',
    )
    baseline=json.loads((ROUND/'baseline_before.json').read_text(encoding='utf-8'))
    for name in ('src/BodyCameraMenuHooks.cs','src/Plugin.cs','translations/BodyCamera.json',
                 'build/RuntimeContracts/Program.cs'):
        current = (ROOT/name).read_bytes()
        if name == 'src/BodyCameraMenuHooks.cs':
            # November 26 build fix: preserve the old R004 byte baseline after
            # reversing only the known System.Version -> string conversion.
            # Any other source change still fails this historical regression.
            fixed = b'!string.Equals(metadata.Version.ToString(), PluginVersion, StringComparison.Ordinal)'
            previous = b'!string.Equals(metadata.Version, PluginVersion, StringComparison.Ordinal)'
            require(current.count(fixed) == 1 and previous not in current,
                    'BepInPlugin version guard must use compilable string value')
            current = current.replace(fixed, previous)
        if name == 'src/Plugin.cs':
            for insertion in judge_plugin_insertions:
                raw = insertion.encode('utf-8')
                require(current.count(raw)==1, 'missing or duplicated Judge R002 insertion')
                current = current.replace(raw, b'', 1)
            for insertion in btdh_plugin_insertions:
                raw = insertion.encode('utf-8')
                require(current.count(raw)==1, 'missing or duplicated BTDH R002 plugin insertion')
                current = current.replace(raw, b'', 1)
        require(baseline.get(name)==digest(current), 'regression of working UI hook/profile: '+name)
    versions=read_csv(ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv')
    require(len(versions)>=314 and all(None not in r for r in versions),'version CSV has shifted columns')
    own=[r for r in versions if r.get('filename')=='BodyCamera.json' and r.get('profile_id')=='BodyCamera']
    require(len(own)==1,'BodyCamera version row missing')
    own=own[0]
    require(own['version']=='1.0.0' and own['source_archive_sha256']==digest(SOURCE.read_bytes()),'version provenance mismatch')
    require(own['evidence_type'] and re.fullmatch(r'\d{4}-\d{2}-\d{2}',own['checked_on']), 'version evidence fields corrupt')
    print('PASS: 31 original files, 1452 string occurrences, 31 file-by-file audit rows')
    print('PASS: classification '+str(dict(counts)))
    print('PASS: 10 F8 tabs, 37 groups, 121 setting names, 77 bilingual help entries, 10 profile slots')
    print('PASS: 413 existing exact rules, display/width path, previous runtime and translation files preserved')
    print(f'PASS: BodyCamera version evidence CSV corrected and {len(versions)} records column-aligned')
    print('NOT RUN: C# compile, Harmony runtime, live Korean fonts, menu layout, profile saves or game controls')

if __name__=='__main__':main()
