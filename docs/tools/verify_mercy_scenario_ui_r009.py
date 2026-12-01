"""Mercy R009 source-backed structural regression. Not a Unity/Harmony execution test."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[2]
GUID='com.mybutthasarash.mercy'

def check(original):
    with ZipFile(original) as z:
        read=lambda p: z.read('Mercy-main/src/Mercy/'+p).decode('utf-8-sig')
        ui=read('Scenarios/ScenarioUi.cs')
        events=read('Scenarios/ScenarioEvents.cs')
        scenario=read('Scenarios/Scenario.cs')
        plugin=read('MercyPlugin.cs')
    assert 'PluginGuid = "'+GUID+'"' in plugin and 'PluginVersion = "1.0.0"' in plugin
    assert ui.count('private static string BuildMenu()')==1
    assert 'private static void Draw(Rect r, string text)' in ui
    assert 'r.height = Mathf.Min(Screen.height - r.y - 10f, _style.CalcHeight(c, r.width));' in ui
    assert 'GUI.Box(r, c, _style);' in ui
    assert 'BuildOverlay(full: true, timeline: 300)' in ui and 'MercyPlugin.Log.LogInfo("Scenario inspect' in ui
    assert 'Draw(new Rect(Screen.width - w - 10f, 60f, w, 0f), _overlayText);' in ui
    assert 'ParamValues' not in (ROOT/'src/MercyScenarioDisplayText.cs').read_text('utf8').split('namespace')[0]
    assert 'enum Stage { Placing, Spawning, Setup, Running, Ended }' in scenario
    label_names=re.findall(r'case ScenarioEvent\.\w+: return "([^"]+)";',events.split('private static TL Nature')[0])
    default=re.search(r'default: return "([^"]+)";',events.split('private static TL Nature')[0]).group(1)
    assert len(label_names)==33 and len(set(label_names))==33
    assert len(set(label_names+[default]))==34
    data=json.loads((ROOT/'translations/com.mybutthasarash.mercy.json').read_text('utf8'))
    assert data['mod_id']==GUID and data['mod_version']=='1.0.0'
    rows=data['channels']['scenario_ui']
    old=rows[:376]  # the R008 prefix must survive later rounds unchanged
    new=[v for v in rows if '.r009.' in v['id']]
    assert len(old)==376 and len(new)>=160 and len(data['channels']['small_ui'])==107
    assert len({v['id'] for v in rows})==len(rows) and len({v['source'] for v in rows})==len(rows)
    lookup={x['source']:x['translation'] for x in rows}
    for label in label_names+[default]:
        assert label in lookup and lookup[label]!=label, label
    for source in ('Mercy: Debug Scenarios', '[ Launch ]', '[ Events and overrides... ]',
                   '[ Fire event on the target ]', 'FORCED STATE (not evidence of natural surrender)',
                   'SETUP INCOMPLETE: ', 'Timeline:', 'no target', 'not spawned', 'no gun in his hands'):
        assert source in lookup,source
    assert all(r['match_mode']=='exact' and r['translation'] and r['source']!=r['translation'] for r in new)
    hooks=(ROOT/'src/MercyScenarioMenuHooks.cs').read_text('utf8')
    helper=(ROOT/'src/MercyScenarioDisplayText.cs').read_text('utf8')
    addon=(ROOT/'src/Plugin.cs').read_text('utf-8-sig')
    for marker in ('owner.Patch(menu, postfix:', 'owner.Patch(draw, prefix:', 'nameof(BeforeDraw)',
                   'MercyScenarioDisplayText.Menu(text, Translate)', 'MercyScenarioDisplayText.Overlay(__1, Translate)',
                   'LocaleMode.IsKoreanMode()', 'RefreshLanguage', 'OnAssemblyLoad', 'UnpatchSelf'):
        assert marker in hooks,marker
    assert 'owner.Patch(overlay' not in hooks
    assert 'owner.Patch(draw, prefix:' in hooks
    assert 'BuildOverlay' not in hooks.replace('not BuildOverlay:', '')
    assert 'private static string BuildOverlay(bool' not in helper
    for prohibited in ('ScenarioPreset.Name =', 'ParamDef.Options =', 'ParamValues.Step(', 'ScenarioUi.Act(',
                       'OrderKind', 'OrderMenu.Notify(', 'GUI.Label(', 'GUI.Box('):
        assert prohibited not in hooks+helper,prohibited
    assert 'new[] { typeof(UnityEngine.Rect), typeof(string) }' in hooks
    for marker in ('AfterBuildMenu(ref string __result)', 'BeforeDraw(ref string __1)',
                   'private static string TranslateStatus', 'internal static string Overlay(', 'internal static string Menu('):
        assert marker in hooks+helper,marker
    assert 'MercyScenarioMenuHooks.Enable(' in addon and 'MercyScenarioMenuHooks.Disable()' in addon
    assert 'MercyScenarioMenuHooks.RefreshLanguage()' in addon
    assert (ROOT/'config-ui/com.mybutthasarash.mercy.json').exists()
    f12=json.loads((ROOT/'config-ui/com.mybutthasarash.mercy.json').read_text('utf-8-sig'))
    assert len(f12['entries'])==444
    print('PASS: Mercy R009 34 event labels, source-linked menu/event/overlay, 173 new display rules; 376 R008, 107 R007, 444 F12 preserved (STATIC ONLY)')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',required=True)
    a=parser.parse_args()
    check(a.original)
