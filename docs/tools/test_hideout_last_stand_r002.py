#!/usr/bin/env python3
"""Source-based audit for Hideout Last Stand 0.1.0 R002 menu/HUD translation.

A static regression check only: does not compile C# or prove in-game rendering.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

def require(test, message):
    if not test:
        raise AssertionError(message)

def template_render(source, translated, value):
    parts = re.split(r'(\{[a-z]+\})', source)
    expression = r'\A'
    for part in parts:
        if re.fullmatch(r'\{[a-z]+\}', part):
            expression += r'(?P<' + part[1:-1] + r'>.*?)'
        else:
            expression += re.escape(part)
    matched = re.fullmatch(expression + r'\Z', value)
    if not matched:
        return None
    result = translated
    for k, v in matched.groupdict().items():
        result = result.replace('{' + k + '}', v)
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--original', required=True, type=Path)
    args = p.parse_args()
    original = args.original
    client = original / 'client'
    for name in ('Plugin.cs', 'SiegeHud.cs', 'SiegeSession.cs', 'SiegeDirector.cs', 'Net.cs'):
        require((client / name).is_file(), f'original missing {name}')
    plugin = (client / 'Plugin.cs').read_text(encoding='utf8')
    hud = (client / 'SiegeHud.cs').read_text(encoding='utf8')
    menu = (client / 'SiegeSession.cs').read_text(encoding='utf8')
    director = (client / 'SiegeDirector.cs').read_text(encoding='utf8')
    net = (client / 'Net.cs').read_text(encoding='utf8')
    require('public const string Id = "jrs.hideoutsiege"' in plugin, 'GUID guard incompatible')
    require('public const string Version = "0.1.0"' in plugin, 'version guard incompatible')
    require('internal static void Text(Rect rect, string text, GUIStyle style, float size, Color colour)' in hud, 'IMGUI method signature changed')
    require('private static void Readout(float w, float unit, string top, string number, string under, Color numberColour)' in hud, 'readout method signature changed')
    require('new GUIContent(SiegeState.Banner)' in hud and 'title.CalcSize' in hud, 'banner underline layout changed')
    require('SiegeUi.Text(' in menu and 'SiegeUi.Text(' in hud, 'expected display consumer gone')
    require('GUI.Button(start, GUIContent.none' in menu and 'GUI.Button(later, GUIContent.none' in menu, 'menu button path changed')
    require('SiegeState.Banner = banner;' in net, 'Fika receives a banner string')
    require('Banner = text;' in director, 'banner source changed')
    require('Net.Broadcast()' in director, 'broadcast path changed')

    profile = json.loads((ROOT / 'translations/Hideout Last Stand.json').read_text(encoding='utf8'))
    require(profile.get('mod_id') == 'jrs.hideoutsiege' and profile.get('mod_version') in {'0.1.0','0.1.3'}, 'profile identity/version mismatch')
    require(len(profile['channels']['locale']) == 5, 'R001 locale changed unexpectedly')
    all_rows = profile['channels']['small_ui']
    rows = [row for row in all_rows if row['id'].startswith('hls_r002_')]
    require(len(rows) == 28, 'R002 28-row subset changed without review')
    require(all_rows[:28] == rows, 'R002 source rule order/data changed')
    sources = {row['source']: row for row in rows}
    require(len(sources) == len(rows) and len({r['id'] for r in rows}) == len(rows), 'duplicate rule source/id')
    for row in rows:
        require(row['translation'] and row['match_mode'] in ('exact', 'template'), 'invalid rule')
        src = row['source']; tr = row['translation']
        require(set(re.findall(r'\{([a-z]+)\}', src)) == set(re.findall(r'\{([a-z]+)\}', tr)), 'placeholder mismatch')

    # Each whole fixed string must be present in the actual source, not just in our list.
    for source in sources:
        if '{' in source or source in ('FINAL WAVE - RAIDERS', 'FINAL WAVE - BLACK DIVISION'): continue
        require(source in menu or source in hud or source in director, 'orphan fixed rule ' + source)
    for source in ('HIDEOUT IS BEING INVADED', 'START THE DEFENSE', 'LATER', 'NEXT INVASION'):
        require(source in menu, 'menu caption missing ' + source)
    for source in ('CAM 03   FRONT ENTRANCE', 'REC', 'HOSTILES', 'LEAVING IN'):
        require(source in hud, 'HUD caption missing ' + source)
    for source in ('THE DOOR HELD', 'HIDEOUT HELD', "THEY'VE CUT THE POWER", 'BREACH STOPPED'):
        require(source in director, 'wave banner missing ' + source)
    require(template_render('WAVE {wave}/{total} IN', sources['WAVE {wave}/{total} IN']['translation'], 'WAVE 2/5 IN') == '2/5차 공세 시작까지', 'intermission numbers altered')
    require(template_render('WAVE {wave}/{total}', sources['WAVE {wave}/{total}']['translation'], 'WAVE 2/5') == '2/5차 공세', 'wave counts altered')
    require(template_render('{key}  LEAVE NOW', sources['{key}  LEAVE NOW']['translation'], 'F10  LEAVE NOW') == 'F10  즉시 나가기', 'leave key altered')
    require(template_render('WAVE {wave} - BLACK DIVISION', sources['WAVE {wave} - BLACK DIVISION']['translation'], 'WAVE 3 - BLACK DIVISION') == '3차 공세 - 블랙 디비전', 'wave elite altered')
    require(sources['BREACH']['translation'] != '정문 폭파까지', 'active breach and countdown are different contexts')

    hook = (ROOT / 'src/HideoutLastStandUiHooks.cs').read_text(encoding='utf8')
    addon = (ROOT / 'src/Plugin.cs').read_text(encoding='utf8')
    for symbol in ('HideoutSiege.Plugin', 'HideoutSiege.SiegeUi', 'HideoutSiege.SiegeHud', 'BeforeText', 'BeforeReadout', 'ToDisplay', 'MeasureBannerTranspiler', 'OnAssemblyLoad', 'Disable', 'StyleFonts'):
        require(symbol in hook, f'missing implementation {symbol}')
    require('ref string __1' in hook and 'ref string __2' in hook, 'display-only parameter patches missing')
    # No assignment to the network/send state, which remains English until render.
    require(not re.search(r'\b(?:SiegeState|Net)\.Banner\s*=', hook), 'network state mutated')
    require('patcher.Patch(text, prefix:' in hook and 'patcher.Patch(readout, prefix:' in hook, 'localized method patches not installed')
    for symbol in ('HideoutLastStandUiHooks.Enable(', 'HideoutLastStandUiHooks.Disable()', 'hideoutLastStandHarmony?.UnpatchSelf()', 'HideoutLastStandUiHooks.RefreshLanguage()'):
        require(symbol in addon, 'missing lifecycle: ' + symbol)
    print('OK: Hideout Last Stand R002 28-rule source/route/placeholder/English-state static checks')

if __name__ == '__main__':
    main()
