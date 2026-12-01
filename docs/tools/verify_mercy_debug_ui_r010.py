#!/usr/bin/env python3
"""Mercy v1.0.0 R010 static translation/display audit (NOT a C# build/game test)."""
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = 'Mercy-main/src/Mercy/'


def need(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--original', type=Path, required=True, help='Original Mercy-main.zip')
    ap.add_argument('--previous-zip', type=Path, help='R009 cumulative addon source ZIP')
    args = ap.parse_args()
    with ZipFile(args.original) as z:
        def src(name):
            return z.read(ORIGINAL + name).decode('utf-8-sig')
        runtime = src('Runtime.cs')
        kneel = src('Kneel.cs')
        layer = src('SurrenderLayer.cs')
        plugin_src = src('MercyPlugin.cs')
        scenario = src('Scenarios/ScenarioUi.cs')
        decisions = src('Decisions.cs')
        need('public const string PluginVersion = "1.0.0"' in plugin_src, 'Mercy original version changed')
        need('public const string PluginGuid = "com.mybutthasarash.mercy"' in plugin_src, 'GUID changed')
        gui_method = runtime.split('private void Draw()', 1)[1]
        need(gui_method.count('GUI.Box(new Rect(10f, 120f, 640f, 24f + 18f * lines), _sb.ToString(), _overlay)') == 1,
             'RuntimeGui.Draw source structure changed')
        need('Mercy\\n' in gui_method and 's.Suspended ? " (asleep)"' in gui_method,
             'Runtime debug source state pattern changed')
        mark = kneel.split('private static void Mark(Camera cam, Vector3 world, string label)',1)[1]
        need('GUI.Label(new Rect(sp.x + 5f, y - 8f, 260f, 18f), label, _gizmo);' in mark,
             'Kneel gizmo source call changed')
        brain = layer.split('public override void BuildDebugText(StringBuilder sb)',1)[1]
        need('sb.AppendLine($"Mercy: {s.Phase}, order' in brain,
             'BigBrain text producer source changed')
        need('private static void Draw(Rect r, string text)' in scenario and '_style.CalcHeight' in scenario,
             'ScenarioUi final display/measurement changed')
        need('his captor looks {angle:0} deg away' in decisions,
             'OpeningKind angle source changed')
    p = json.loads((ROOT/'translations/com.mybutthasarash.mercy.json').read_text(encoding='utf-8'))
    channels = p['channels']
    dbg = channels['mercy_debug_ui']
    need(p.get('mod_version') == '1.0.0', 'profile version mismatch')
    need(len(dbg) >= 80, 'R010 missing some verified debug display rules')
    need(len(channels['small_ui']) == 107 and len(channels['scenario_ui']) >= 549,
         'previous UI channel count differs')
    keys = [x['source'] for x in dbg]
    need(len(keys) == len(set(keys)), 'duplicate debug source strings')
    need(all(x['match_mode'] == 'exact' and x['translation'].strip() and x['source'].strip() for x in dbg),
         'invalid display-only translation rules')
    for text in [' (asleep)', 'kneel spot', 'fade', ', opening: ', ', nerve ', 'HandsUp',
                 'he hears his captor reload', 'his captor looks {angle} deg away', 'you look {angle} deg away']:
        need(text in keys, 'missing original supported display source: ' + repr(text))
    data = (ROOT/'src/MercyGuiTextHooks.cs').read_text(encoding='utf-8')
    app = (ROOT/'src/Plugin.cs').read_text(encoding='utf-8')
    hooks = (ROOT/'src/MercyScenarioMenuHooks.cs').read_text(encoding='utf-8')
    for required in [
        'class MercyGuiTextHooks', 'typeof(GUI).GetMethod("Box"', 'typeof(GUI).GetMethod("Label"',
        'new HarmonyMethod(typeof(MercyGuiTextHooks), nameof(TranspileRuntime))',
        'new HarmonyMethod(typeof(MercyGuiTextHooks), nameof(TranspileMark))',
        'nameof(BeforeBrainText)', 'nameof(AfterBrainText)', 'string asleep =',
        'style.CalcHeight(new GUIContent(localized)',
        'ImguiFontCompat.CreateOSFont', 'ImguiFontCompat.HasKoreanGlyphs',
        'RestoreStyles();', 'LocaleMode.IsKoreanMode()', 'TryGetValue(style, out var old)',
        'AppDomain.CurrentDomain.AssemblyLoad -= AssemblyLoaded', 'sites.Length == 1',
        'return profiles.Translate(PluginGuid, Channel, input)',
        'LocalizeOpening(tail)', 'LocalizeKneelWithin(tail)']:
        need(required in data, 'missing R010 scoped display/font feature: ' + required)
    for key in ['mercyGuiHarmony = new Harmony(', 'MercyGuiTextHooks.Enable(mercyGuiHarmony, assemblies, data)',
                'MercyGuiTextHooks.Disable();', 'mercyGuiHarmony?.UnpatchSelf();',
                'MercyGuiTextHooks.RefreshLanguage();']:
        need(key in app, 'R010 plugin lifecycle missing ' + key)
    need('MercyGuiTextHooks.EnsureScenarioFont' in hooks and 'ui.GetField("_style", AllStatic)' in hooks,
         'Scenario style font bridge missing')
    need(not re.search(r'owner\.Patch\s*\(\s*(?:BoxMethod|LabelMethod)', data),
         'global GUI interception is forbidden')
    need('owner.Patch(draw,' in data and 'owner.Patch(mark,' in data and 'owner.Patch(brain,' in data,
         'expected exact Mercy hook targets absent')
    # Existing cumulative UI/F12 must be preserved exactly in data, not just by count.
    if args.previous_zip:
        with ZipFile(args.previous_zip) as z:
            previous = json.loads(z.read('translations/com.mybutthasarash.mercy.json'))
            need(channels['small_ui'] == previous['channels']['small_ui'], 'R007 command UI changed')
            need(channels['scenario_ui'][:len(previous['channels']['scenario_ui'])] == previous['channels']['scenario_ui'], 'R008/R009 scenario UI changed')
        print('OK: previous Mercy small_ui (107) / scenario_ui (549) preserved byte-semantically')
    print(f'OK: Mercy original 3 debug output routes + one scenario style; {len(dbg)} exact debug UI rows, scoped lifecycle & no game logic modification (static only)')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (AssertionError, KeyError, ValueError, OSError) as ex:
        print('FAIL:', ex, file=sys.stderr)
        sys.exit(1)
