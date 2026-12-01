#!/usr/bin/env python3
"""Source-grounded Judge R002 static/negative checks, NOT C# or gameplay tests."""
from __future__ import annotations
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'docs/reference-data/Hawks-The-Judge-Shotgun-0.1.0/Hawks-The-Judge-Shotgun-main.zip'
PROFILE = ROOT / 'translations/Hawks The Judge Shotgun.json'
CONFIG = ROOT / 'config-ui/team.aminus.thejudge.client.json'
HOOK = ROOT / 'src/HawksTheJudgeUiHooks.cs'
MAIN = ROOT / 'src/Plugin.cs'


def check():
    with zipfile.ZipFile(ORIGINAL) as z:
        code = z.read('Hawks-The-Judge-Shotgun-main/Client/JudgeIronSights.cs').decode('utf-8-sig')
        plugin_code = z.read('Hawks-The-Judge-Shotgun-main/Client/JudgeReload.cs').decode('utf-8-sig')
    assert '[BepInPlugin("team.aminus.thejudge.client", "Hawks\'s The Judge Shotgun", "0.1.0")]' in plugin_code
    profile = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    f12 = json.loads(CONFIG.read_text(encoding='utf-8-sig'))
    assert profile['mod_id'] == 'team.aminus.thejudge'
    assert profile['mod_version'] == f12['mod_version'] == '0.1.0'
    assert f12['plugin_guid'] == 'team.aminus.thejudge.client'
    assert len(profile['channels']['locale']) == 57
    assert len(f12['categories']) == 1 and len(f12['entries']) == 1
    assert f12['categories'][0]['source'] == 'Judge Viewmodel'
    setting = f12['entries'][0]
    assert (setting['section'], setting['key']) == ('Judge Viewmodel', 'Move arms with weapon')
    assert setting['source_description'] == 'Move both arms with the weapon model.'
    assert 'new ConfigurationManagerAttributes { CustomDrawer = _ => DrawControls() }' in code
    # Independent call-site census: the Harmony transpiler must replace every
    # relevant source GUILayout call or decline installation (no partial edits).
    method_windows = {
        'OnGUI': code.split('void OnGUI()', 1)[1].split('void DrawWindow(', 1)[0],
        'DrawWindow': code.split('void DrawWindow(', 1)[1].split('void DrawControls(', 1)[0],
        'DrawControls': code.split('void DrawControls(', 1)[1].split('void OnDisable(', 1)[0],
        'Axis.Draw': code.split('public void Draw()', 1)[1].split('void Adjust(', 1)[0]
    }
    expected = {'OnGUI': 1, 'DrawWindow': 1, 'DrawControls': 9, 'Axis.Draw': 4}
    for method, window in method_windows.items():
        count = len(re.findall(r'GUILayout\.(?:Label|Button|Toggle|Window)\s*\(', window))
        assert count == expected[method], (method, count)
    assert 'new ConfigurationManagerAttributes { Browsable = false }' in code
    assert 'config.Bind(' in code
    rows = profile['channels']['small_ui']
    assert len(rows) == 47
    assert len({r['id'] for r in rows}) == len(rows)
    assert len({r['source'] for r in rows}) == len(rows)
    trans = {r['source']: r for r in rows}
    # The original source owns 19 dynamic pose keys, and two transient reload statuses.
    block = re.search(r'static readonly string\[\] PoseNames\s*=\s*\{(.*?)\};', code, re.S)
    assert block
    poses = set(re.findall(r'"([^"\r\n]+)"', block.group(1)))
    assert len(poses) == 19
    poses |= {'Full reload', 'Single reload'}
    for pose in poses:
        assert pose in trans and trans[pose]['match_mode'] == 'exact', pose
    # The following original strings are confirmed to flow into GUILayout renderers,
    # either directly or through Axis.Draw fields or the Setting.Definition.Key.
    gui_sources = ['Judge Viewmodel','Close','Step','Move arms with weapon',
        'Equip The Judge to edit its current pose.','Use custom action offset',
        'Using the current stance offset throughout this action.',
        'Reset this pose','Save offsets','Vertical (cm)','Horizontal (cm)',
        'Depth (cm)','Pitch (deg)','Yaw (deg)',
        'Down','Up','Left','Right','Back','Forward',
        'Muzzle down','Muzzle up','Turn left','Turn right']
    for src in gui_sources:
        assert '"'+src+'"' in code and src in trans and trans[src]['translation'] != src, src
    for pattern in ['"Current pose: " + pose', 'saveStatus = "Saved " + pose']:
        assert pattern in code, pattern
    for dyn in ('Current pose: {pose}','Saved {pose}'):
        assert dyn in trans and trans[dyn]['match_mode'] == 'template'
        assert trans[dyn]['translation'].count('{pose}') == 1
    for r in rows:
        assert r['match_mode'] in ('exact','template')
        assert r['translation'].strip() and r['translation'] != r['source']
    hook = HOOK.read_text(encoding='utf-8')
    main = MAIN.read_text(encoding='utf-8')
    for marker in ['Hawks.TheJudge.Client', 'Hawks.TheJudge.TheJudgePlugin',
                   'Hawks.TheJudge.JudgeViewmodel+Axis','team.aminus.thejudge.client',
                   'metadata.Version.ToString()',
                   'typeof(GUILayout)','nameof(DrawLabel)','nameof(DrawButton)',
                   'nameof(DrawToggle)','nameof(DrawWindowCaption)',
                   'TranslateOnGui','TranslateDrawWindow','TranslateDrawControls',
                   'TranslateAxis','owner.UnpatchSelf()','AssemblyLoad += OnAssemblyLoad',
                   'AssemblyLoad -= OnAssemblyLoad','ImguiFontCompat.HasKoreanGlyphs',
                   'finally { Restore(style, originalFont, changed); }',
                   'current + TranslateRaw(original.Substring(current.Length))',
                   'saved + TranslateRaw(original.Substring(saved.Length))']:
        assert marker in hook, marker
    for marker in ('HawksTheJudgeUiHooks.Enable(', 'HawksTheJudgeUiHooks.Disable()',
                   'HawksTheJudgeUiHooks.RefreshLanguage()', 'hawksTheJudgeUiHarmony?.UnpatchSelf();'):
        assert marker in main
    assert 'private const string ProfileId = "team.aminus.thejudge"' in hook
    assert 'new Version(0, 1, 0)' not in hook
    assert 'ConfigEntry.Value =' not in hook
    assert 'GUILayout.Toolbar(' not in hook # numbers are original, not translated
    # Guarded fallback and dynamic case labels: simulate the source's intended
    # display-only formatting, not a Harmony execution.
    ui = {r['source']: r['translation'] for r in rows}
    assert ui['Current pose: {pose}'].replace('{pose}',ui['Standing ADS']) == '현재 자세: 서서 조준'
    assert ui['Saved {pose}'].replace('{pose}',ui['Prone']) == '엎드린 자세 보정값 저장됨'
    assert ui['Move arms with weapon'] == setting['translation_display_name']
    # Negatives: new unknown strings/IDs cannot be looked up as known translations.
    assert 'Unknown new action' not in ui
    assert 'Judge Pose - Standing' not in ui
    assert 'Standing ADS' in poses and 'Standing ADS' not in f12['entries'][0]['key']
    assert 'team.aminus.thejudge.client|team.aminus.thejudge' in (ROOT/'build/build_supported_mods.py').read_text(encoding='utf-8')
    assert 'Hawks\'s The Judge Shotgun' in (ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    print('OK: Judge R002 – source 19+2 pose labels, 24 fixed labels, 2 dynamic templates; F12 source and scoped IMGUI hook paths (static only)')

if __name__ == '__main__': check()
