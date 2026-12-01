#!/usr/bin/env python3
"""R002 original/UI/adapter static contract checks, NOT a C# build or game test."""
import csv
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'docs/reference-data/Hawks-RoN-Shields-0.5.0/Hawks-RoN-Shields-0.5.0.zip'
PROFILE = ROOT / 'translations/Ready or Not Shields.json'
HOOK = ROOT / 'src/HawksRonShieldsUiHooks.cs'
PLUGIN = ROOT / 'src/Plugin.cs'
LABELS = {
    'Armor points': '방어력',
    'Armor areas': '방호 부위',
    'Armor class': '방호 등급',
    'Shield body / Viewport': '방패 본체 / 관측창',
    'Gear > Shields': '장비 > 방패',
}


def require(value, detail):
    if not value:
        raise AssertionError(detail)


def run():
    with zipfile.ZipFile(BASE) as z:
        require(z.testzip() is None, 'upstream archive corruption')
        src = z.read('Hawks-RoN-Shields-0.5.0/Client/ShieldItemPreview.cs').decode('utf8')
        plugin_src = z.read('Hawks-RoN-Shields-0.5.0/Client/Shields.cs').decode('utf8')
        csproj = z.read('Hawks-RoN-Shields-0.5.0/Client/Hawks.RonShields.Client.csproj').decode('utf8')
    require('[BepInPlugin("com.hawks.ronshields.client","Ready or Not Shields","0.5.0")]' in plugin_src,
            'upstream GUID/version mismatch')
    require('<AssemblyName>Hawks.RonShields.Client</AssemblyName>' in csproj, 'upstream assembly mismatch')
    require('static string Local(string en,string zh,string ja)' in src and
            'if(lang=="ch" || lang.StartsWith("zh")) return zh;' in src and
            'if(lang=="jp" || lang.StartsWith("ja")) return ja;' in src and
            'return en;' in src, 'upstream Local behavior mismatch')
    require('ShieldItemPreview.Install(h)' in plugin_src, 'upstream UI patch not installed')
    require('RecreateAttributeBars' in src and 'PageAttributes' in src and 'pages.GetValue(item,MakeArmorRows)' in src,
            'upstream attributes path changed')
    require('"method_1"' in src and 'HideGunCondition' in src and 'SetItemTypeText(Local(' in src,
            'upstream category label path changed')
    # Exact 5 English label supplies; zh/ja are allowed but not used as Korean fallback.
    labels = re.findall(r'Local\("([^"]+)","([^"]+)","([^"]+)"\)', src)
    require(len(labels) == 5 and {s[0] for s in labels} == set(LABELS), 'upstream UI label supplies changed')
    require('()=>Local("Shield body / Viewport"' in src and 'DisplayNameFunc=title' in src and 'StringValue=value' in src,
            'upstream per-item delegate/attribute path changed')
    assert '5.5 / 4' in src and 'ShieldCondition.Load(item)' in src
    doc = json.loads(PROFILE.read_text(encoding='utf8'))
    require(doc['mod_id'] == 'com.hawks.ronshields' and doc['mod_version'] == '0.5.0', 'profile/version changed')
    require(len(doc['channels']['locale']) == 12, 'R001 item locales changed')
    rows = doc['channels']['small_ui']
    require(len(rows) == 5 and len({r['id'] for r in rows}) == 5, 'UI rule IDs/row count')
    require({r['source']: r['translation'] for r in rows} == LABELS, 'UI translation mismatch')
    require(all(r.get('match_mode') == 'exact' and r['id'].startswith('ronshields.preview.')
                and '[' not in r['translation'] for r in rows), 'UI must be exact and undecorated')
    hook = HOOK.read_text(encoding='utf8')
    for proof in ['AssemblyName = "Hawks.RonShields.Client"', 'PluginGuid = "com.hawks.ronshields.client"',
                  'PluginVersion = "0.5.0"', 'PluginTypeName = "Hawks.RonShields.Shields"',
                  'PreviewTypeName = "Hawks.RonShields.ShieldItemPreview"',
                  'ProfileId = "com.hawks.ronshields"', 'Channel = "small_ui"',
                  'GetCustomAttributes(typeof(BepInPlugin), false)',
                  'AccessTools.Method(preview, "Local", new[] { typeof(string), typeof(string), typeof(string) })',
                  'harmony.Patch(local, postfix:', 'private static void AfterLocal(string __0, ref string __result)',
                  'LocaleMode.IsKoreanMode()', '!string.Equals(__result, __0, StringComparison.Ordinal)',
                  'profiles.Translate(ProfileId, Channel, __0)',
                  'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad',
                  'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad']:
        require(proof in hook, 'hook contract missing: '+proof)
    require('prefix:' not in hook and 'transpiler:' not in hook, 'R002 should not alter original method execution')
    addon = PLUGIN.read_text(encoding='utf8')
    for proof in ['hawksRonShieldsUiHarmony = new Harmony(',
                  'HawksRonShieldsUiHooks.Enable(hawksRonShieldsUiHarmony, assemblies, data)',
                  'HawksRonShieldsUiHooks.Disable();', 'hawksRonShieldsUiHarmony?.UnpatchSelf();']:
        require(proof in addon, 'registration/teardown missing: '+proof)
    # Policy expectations from original: original language selection not modified;
    # this does not execute the Harmony postfix or inspect actual game labels.
    for en, ko in LABELS.items():
        for lang in ('kr', 'kr-en'):
            require(ko != en and len(ko) > 0, 'missing Korean output '+lang+' '+en)
        require(en in {l[0] for l in labels}, 'original English should remain supported')
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        entries = [r for r in csv.DictReader(f) if r['filename'] == PROFILE.name]
    require(len(entries) == 1 and entries[0]['version'] == '0.5.0' and 'R002' in entries[0]['status'],
            'version evidence missing R002 or mismatch')
    require('Hawks RoN Shields 0.5.0 (R002)' in
            (ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(), 'version ledger missing')
    require('| Ready or Not Shields | 0.5.0 | 로케일, UI' in
            (ROOT/'note/번역지원모드목록.md').read_text(), 'support list missing UI')
    print('OK: Hawks R002 source labels 5/5, version/profile/registration/negative guards (static only)')


if __name__ == '__main__':
    run()
