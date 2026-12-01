#!/usr/bin/env python3
"""R003: verify original warning/callback separation and scoped adapter code.

This test does NOT execute Harmony, EFT, callbacks or C# code.
"""
import csv
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/reference-data/Hawks-RoN-Shields-0.5.0/Hawks-RoN-Shields-0.5.0.zip'
PROFILE = ROOT / 'translations/Ready or Not Shields.json'
DISPLAY = ROOT / 'src/DisplayHooks.cs'
DIRECT = 'Stow the shield or remove the magazine before unloading its ammunition.'
EXPECTED_TRANSLATION = '탄창에서 탄약을 꺼내려면 먼저 방패를 수납하거나 탄창을 분리하세요.'
CALLBACKS = {
    'Shield reload is only available for detachable-magazine pistols.': 'ScheduleShieldReload',
    'Stow shield and weapon before reloading': 'Reload',
    'Shield switch interrupted': 'Select',
    'Stand up before raising the shield': 'Select',
    'Equip the shield in a primary slot': 'Select',
    'Shield-only defensive stance': 'SelectAiWeapon',
    'Shield reload interrupted before the exchange.': 'CancelQueuedMagazine',
}


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def run():
    with zipfile.ZipFile(SOURCE) as z:
        check(z.testzip() is None, 'original archive corrupt')
        src = z.read('Hawks-RoN-Shields-0.5.0/Client/Shields.cs').decode('utf8')
        proj = z.read('Hawks-RoN-Shields-0.5.0/Client/Hawks.RonShields.Client.csproj').decode('utf8')
    check('[BepInPlugin("com.hawks.ronshields.client","Ready or Not Shields","0.5.0")]' in src,
          'plugin GUID/version changed upstream')
    check('<AssemblyName>Hawks.RonShields.Client</AssemblyName>' in proj, 'upstream assembly name changed')
    check('const string ShieldAmmoUnloadMessage="'+DIRECT+'";' in src,
          'source warning constant changed')
    # Separate UI route and backend result with the *same* source: never rewrite the constant.
    menu = re.search(r'static bool BlockShieldMagazineUnloadMenu\(.*?\n    }', src, re.S)
    result = re.search(r'static bool BlockShieldMagazineUnload\(.*?\n    }', src, re.S)
    check(menu is not None and result is not None, 'original menu/result methods absent')
    check('NotificationManager.DisplayWarningNotification(ShieldAmmoUnloadMessage)' in menu.group(),
          'direct user notification route changed')
    check('__result=Task.CompletedTask;' in menu.group() and 'return false;' in menu.group(),
          'original menu blocked-operation behavior changed')
    check('new FailedResult(ShieldAmmoUnloadMessage,0)' in result.group(),
          'same message also used for FailedResult; do not change original constant')
    check('Task.FromResult<IResult>' in result.group(), 'original result Task route changed')

    # These are distinct source strings for callbacks/AI and not proven direct UI messages.
    for English, method in CALLBACKS.items():
        check('"'+English+'"' in src, 'missing original callback string: '+English)
        check(method in src, 'original callback source missing: '+method)
    check('callback?.Fail("Shield reload is only available for detachable-magazine pistols.")' in src,
          'magazine reload callback route changed')
    check('cancel?.Fail("Shield reload interrupted before the exchange.")' in src,
          'queued reload failure callback route changed')
    check('new Result<IFirearmHandsController>(null,"Shield-only defensive stance")' in src,
          'AI-only callback route changed')

    doc = json.loads(PROFILE.read_text(encoding='utf8'))
    check(doc['mod_id']=='com.hawks.ronshields' and doc['mod_version']=='0.5.0',
          'profile identity / version changed')
    check(len(doc['channels']['locale'])==12 and len(doc['channels']['small_ui'])==5,
          'previous R001/R002 profile rows lost')
    notifications = doc['channels'].get('notifications', [])
    check(len(notifications)==1, 'notifications must contain only source-supported direct warning')
    row = notifications[0]
    check(row == {
        'id': 'ronshields.unload-ammo-shield-warning',
        'source': DIRECT,
        'translation': EXPECTED_TRANSLATION,
        'match_mode': 'exact',
    }, 'notification source, translation, mode, or ID changed')
    check(all(text not in {r.get('source') for r in notifications} for text in CALLBACKS),
          'callback errors must not be treated as confirmed notification output')
    check(not {'error_screens', 'server_errors', 'server_messages'} & set(doc['channels']),
          'do not invent separate error-screen/server routes')

    glue = DISPLAY.read_text(encoding='utf8')
    check(glue.count('["com.hawks.ronshields.client"] = "com.hawks.ronshields"')==1,
          'GUID map does not link uniquely to existing profile')
    for s in ['RebuildPluginAssemblyMap();', 'ProfileByPluginGuid.TryGetValue(pair.Key, out var profile)',
              'FindCallingPluginProfile()', 'if (profile != null && profiles.HasRules(profile, "notifications"))',
              'profiles.Translate(profile, "notifications", input, culture)',
              'LocaleMode.IsKoreanCulture(culture)', 'm.Name == "DisplayWarningNotification"']:
        check(s in glue, 'existing common notification transport changed: '+s)
    # Existing common notification hook not modified; only the explicitly mapped caller is admitted.
    check('"com.hawks.ronshields"' not in glue.split('private static void BeforeNotification(', 1)[1],
          'do not add global or alternate notification routing')
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig', newline='') as f:
        evidence=[r for r in csv.DictReader(f) if r['filename']==PROFILE.name]
    check(len(evidence)==1 and evidence[0]['version']=='0.5.0' and 'R003' in evidence[0]['status'],
          'version record not current for R003')
    listing=(ROOT/'note/번역지원모드목록.md').read_text(encoding='utf8')
    check('| Ready or Not Shields | 0.5.0 | 로케일, UI, 알림·오류 |' in listing,
          'public supported channels not regenerated')
    print('OK: Hawks R003 one direct notification, seven callback-only strings segregated; scoped GUID mapping; R001/R002 rows preserved (static only)')

if __name__ == '__main__':
    run()
