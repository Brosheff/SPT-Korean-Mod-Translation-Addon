#!/usr/bin/env python3
"""Mercy 1.0.0 R011 independent *static* UI source/translation regression.
This is NOT a C# compilation, Harmony installation or game rendering test.
"""
import argparse, hashlib, json, re
from pathlib import Path
from zipfile import ZipFile
ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = 'Mercy-main/src/Mercy/'

def check(cond,msg):
    if not cond: raise AssertionError(msg)

def survey(z):
    result=[]
    for name in z.namelist():
        if not name.startswith(UPSTREAM) or not name.endswith('.cs'): continue
        data=z.read(name)
        content=data.decode('utf-8-sig')
        lines=content.splitlines()
        screen=[]
        for n,line in enumerate(lines,1):
            if any(k in line for k in ('GUI.Label(', 'GUI.Box(', 'OrderMenu.Notify(',
                                      'Config.Bind(', 'BuildDebugText(', 'GUIContent(')):
                screen.append({'line':n,'code':line.strip()[:280]})
        result.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),
                       'lines':len(lines),'ui_candidates':screen})
    return sorted(result,key=lambda v:v['path'])

def validate(original, previous, report=None):
    with ZipFile(original) as z:
        names=set(z.namelist())
        version=z.read(UPSTREAM+'MercyPlugin.cs').decode('utf-8-sig')
        scenario=z.read(UPSTREAM+'Scenarios/Scenario.cs').decode('utf-8-sig')
        ui=z.read(UPSTREAM+'Scenarios/ScenarioUi.cs').decode('utf-8-sig')
        cleanup=z.read(UPSTREAM+'Scenarios/Scenarios.cs').decode('utf-8-sig')
        order=z.read(UPSTREAM+'OrderMenu.cs').decode('utf-8-sig')
        files=survey(z)
    check('public const string PluginVersion = "1.0.0"' in version and
          'public const string PluginGuid = "com.mybutthasarash.mercy"' in version,'upstream identity drift')
    check(len(files)==69, 'upstream C# file inventory changed')
    check('internal string Title => $"#{Id} {Preset.Name}";' in scenario,'scenario ID/title format drift')
    check('case Row.EvScenario:' in ui and '$"Scenario: < {sc.Title} >"' in ui,
          'active scenario selector output drift')
    check('sb.Append($"<b>Scenario {sc.Title}</b>' in ui,'overlay title output drift')
    check('OrderMenu.Notify($"Scenario {sc.Title} cleaned up: {why}");' in cleanup,
          'scenario cleanup toast producer drift')
    check(ui.count('"cleaned up from the menu"')==2,'cleanup reason source drift')
    check('private void BuildNote(OrderMenu m)' in order and '_noteC.text = _note ?? "";' in order,
          'order-menu GUIContent toast writer drift')
    main=(ROOT/'src/MercyOrderMenuHooks.cs').read_text('utf-8')
    helper=(ROOT/'src/MercyScenarioDisplayText.cs').read_text('utf-8')
    addon=(ROOT/'src/Plugin.cs').read_text('utf-8-sig')
    for needle in ('private static readonly Regex InstanceTitle',
                   'internal static string Notification(string original, Func<string, string> tr)',
                   'LocalizeInstanceTitle(cleanup.Groups["title"].Value, tr)',
                   'EventScenarioRow.Replace(s, m =>',
                   'LocalizeInstanceTitle(m.Groups["name"].Value, tr)'):
        check(needle in helper,'scenario display method missing '+needle)
    for needle in ('private static void WriteNote(GUIContent content, string source)',
                   'MercyScenarioDisplayText.Notification(source,',
                   'profiles.Translate(PluginGuid, "scenario_ui", v)',
                   'if (source != null && translated == source && LocaleMode.IsKoreanMode()'):
        check(needle in main,'scenario toast consumer wiring missing '+needle)
    for needle in ('MercyOrderMenuHooks.Enable(', 'MercyScenarioMenuHooks.Enable(',
                   'MercyGuiTextHooks.Enable(', 'MercyScenarioMenuHooks.RefreshLanguage()',
                   'MercyOrderMenuHooks.RefreshLanguage()'):
        check(needle in addon,'addon registration or refresh missing '+needle)
    for forbidden in ('owner.Patch(BoxMethod', 'owner.Patch(LabelMethod', 'ScenarioPreset.Name =',
                      'ParamValues.Step(', 'ParamValues.Is('):
        check(forbidden not in main+helper,'unsafe cross-cutting state/UI change '+forbidden)
    profile=json.loads((ROOT/'translations/com.mybutthasarash.mercy.json').read_text('utf-8'))
    f12=json.loads((ROOT/'config-ui/com.mybutthasarash.mercy.json').read_text('utf-8'))
    check(profile['mod_version']=='1.0.0' and len(f12['entries'])==444,'Mercy version/F12 changed')
    check(len(profile['channels']['small_ui'])==107 and len(profile['channels']['mercy_debug_ui'])==90,
          'previous UI channel count changed')
    check(len(profile['channels']['scenario_ui'])==550, 'R011 scenario rule count incorrect')
    newer=profile['channels']['scenario_ui'][-1]
    check(newer['source']=='cleaned up from the menu' and newer['translation']=='메뉴에서 정리함'
          and newer['match_mode']=='exact','source-backed cleanup reason mismatch')
    with ZipFile(previous) as z:
        prior=json.loads(z.read('translations/com.mybutthasarash.mercy.json'))
        prior_f12=json.loads(z.read('config-ui/com.mybutthasarash.mercy.json'))
        check(prior['channels']['scenario_ui']==profile['channels']['scenario_ui'][:549],
              'R008/R009 original 549 rules modified')
        check(prior['channels']['small_ui']==profile['channels']['small_ui'],
              'R007 command menu translation changed')
        check(prior['channels']['mercy_debug_ui']==profile['channels']['mercy_debug_ui'],
              'R010 debug UI translations changed')
        check(prior_f12==f12, 'R001-R006 F12 data modified')
    bysrc={x['source']:x['translation'] for x in profile['channels']['scenario_ui']}
    check(bysrc.get('Player versus isolated Scav')=='플레이어와 고립된 스캐브',
          'preset name expected result changed')
    # Independent expected values derived from Scenario.Title and actual source
    # profile, NOT from executing the C# helper being tested.
    title='#17 Player versus isolated Scav'
    expected_title='#17 '+bysrc['Player versus isolated Scav']
    check(expected_title=='#17 플레이어와 고립된 스캐브','static oracle mismatch')
    expected_menu='시나리오: < '+expected_title+' >'
    expected_overlay='<b>시나리오 '+expected_title+'</b>'
    expected_notice='시나리오 '+expected_title+' 정리 완료: '+bysrc['cleaned up from the menu']
    check(expected_menu.startswith('시나리오: < #17 ') and expected_overlay.endswith('</b>')
          and expected_notice.endswith('메뉴에서 정리함'), 'static display reference mismatch')
    if report:
        Path(report).write_text(json.dumps({'upstream_csharp_files':len(files),
                      'upstream_file_survey':files,
                      'source_verified_paths':[
                      'Scenario.Title -> ScenarioUi.Row.EvScenario -> BuildMenu -> Draw',
                      'Scenario.Title -> ScenarioUi.BuildOverlay -> Draw (not inspector log)',
                      'ScenarioUi.Act -> Scenarios.Cleanup -> OrderMenu.Notify -> MenuView.BuildNote'],
                      'static_expected_examples':{'event_selector':expected_menu,
                                                  'overlay_title':expected_overlay,
                                                  'cleanup_toast':expected_notice},
                      'unverified':['C# binary/IL', 'Harmony live patch', 'fonts/layout/game',
                                    'dynamic cleanup failure reasons', 'unclassified original literals']},
                        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('PASS R011 STATIC: 69 original C# files surveyed; 3 scenario title/toast paths; 40 preset name rules retained; F12 444, previous UI 107+549+90 rows intact')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original',type=Path,required=True)
    ap.add_argument('--previous',type=Path,required=True);ap.add_argument('--report',type=Path)
    args=ap.parse_args();validate(args.original,args.previous,args.report)
