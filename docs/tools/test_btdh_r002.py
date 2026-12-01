"""BTDH R002 static consumer/guard/translation regression checks.

No C# compilation or Unity display is inferred from this Python check.
"""
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = 'BetterTacticalDevicesHandling-master/'
ARCHIVE = ROOT / 'docs/reference-data/BetterTacticalDevicesHandling-1.0.0/BetterTacticalDevicesHandling-master.zip'
HOOK = ROOT / 'src/BetterTacticalDevicesHandlingUiHooks.cs'
PLUGIN = ROOT / 'src/Plugin.cs'
PROFILE = ROOT / 'translations/BetterTacticalDevicesHandling.json'
GUID = 'com.dmnv.bettertacticaldeviceshandling'
PROFILE_ID = 'Better Tactical Devices Handling'


def check(test, label):
    if not test:
        raise AssertionError(label)


def translate(text, rules):
    """Isolated representative .NET template shapes; no claim to execute C# rules."""
    for row in rules:
        if row['match_mode'] == 'exact' and text == row['source']:
            return row['translation']
        if row['match_mode'] != 'template':
            continue
        template = row['source']
        keys = re.findall(r'\{([a-z]+)\}', template)
        chunks = re.split(r'\{[a-z]+\}', template)
        pattern = ''.join(re.escape(chunk) + (r'(.+?)' if i < len(keys) else '')
                          for i, chunk in enumerate(chunks))
        match = re.fullmatch(pattern, text, re.DOTALL)
        if match:
            value = row['translation']
            for key, group in zip(keys, match.groups()):
                value = value.replace('{' + key + '}', group)
            return value
    return text


def run():
    with zipfile.ZipFile(ARCHIVE) as archive:
        source = {part: archive.read(P + part).decode('utf-8') for part in (
            'Client/Plugin.cs', 'Client/Devices/DeviceAction.cs',
            'Client/Wheel/WheelTile.cs', 'Client/Inspect/InspectPanel.cs',
            'Client/UiFont.cs')}
    check('public const string Guid = "' + GUID + '";' in source['Client/Plugin.cs'], 'GUID')
    check('public const string Version = "1.0.0";' in source['Client/Plugin.cs'], 'version')
    wheel = source['Client/Wheel/WheelTile.cs']
    panel = source['Client/Inspect/InspectPanel.cs']
    action = source['Client/Devices/DeviceAction.cs']
    check('_title.text = action.Title;' in wheel and '_footer.text = action.Footer;' in wheel,
          'wheel text consumers')
    check('chip.Label.text = chip.Action?.ChipTitle ?? ChipAllOff;' in panel,
          'chip text consumer')
    check('Text(Row(), LabelLockedHint, 11f, TextOff);' in panel, 'locked hint text consumer')
    for expected in ('VIS LASER', 'IR LASER', 'TAC LIGHT', 'IR ILLUMINATOR',
                     'VARIANT', 'ON / OFF', 'CHANGE MODE', 'NEXT: MODE',
                     'ON', 'OFF', 'VIS', 'IR', 'LIGHT', 'ILLUM', 'VAR',
                     'MODE', 'POWER'):
        check('"' + expected + '"' in action, 'missing source literal: ' + expected)

    profile = json.loads(PROFILE.read_text(encoding='utf-8'))
    check(profile['mod_id'] == PROFILE_ID and profile['mod_version'] == '1.0.0' and
          profile['target_spt'] == '4.1.6', 'profile identity/version')
    rules = profile['channels']['small_ui']
    check(len(rules) == 22 and len({r['id'] for r in rules}) == 22 and
          len({r['source'] for r in rules}) == 22, 'source/id uniqueness')
    for row in rules:
        check(row['translation'] and row['match_mode'] in ('exact', 'template'), 'valid row: ' + row['id'])
    expected = {
        'VIS LASER': '가시광 레이저',
        'TAC LIGHT': '전술 조명',
        'IR LASER': '적외선 레이저',
        'IR ILLUMINATOR': '적외선 조사기',
        'OFF': '꺼짐',
        'ON': '켜짐',
        'ALL OFF': '모두 끄기',
        'MODE 2': '모드 2',
        'VAR 2/3': '변형 2/3',
        'POWER M4': '전원 모드 4',
        'NEXT: MODE 3': '다음: 모드 3',
        'Take the weapon in hands to switch': '전환하려면 무기를 손에 들어야 합니다.'
    }
    for original, korean in expected.items():
        check(translate(original, rules) == korean, 'English->Korean sample: ' + original)
    for negative in ('GTL 21', 'LA-5B/PEQ', 'MODE', 'TARGET LOCKED', 'VIS LASERX',
                     'NEXT: MODE', 'VAR 2/', 'POWER M'):
        if negative == 'MODE':
            check(translate(negative, rules) == '모드', 'MODE exact')
        else:
            check(translate(negative, rules) == negative, 'foreign text preserved: ' + negative)
    # Footer is only decomposed on a final explicit ON/OFF token; model names are never processed.
    for device in ('GTL 21', 'LA-5B/PEQ', 'Sample · Vendor'):
        for state in ('ON', 'OFF'):
            original = device + ' · ' + state
            result = device + ' · ' + translate(state, rules)
            check(result.startswith(device + ' · ') and result != original,
                  'device model untouched / state translated')

    hook = HOOK.read_text(encoding='utf-8')
    main = PLUGIN.read_text(encoding='utf-8')
    check('AssemblyName = "BetterTacticalDevicesHandling.Client"' in hook, 'assembly gate')
    check('PluginGuid = "' + GUID + '"' in hook, 'GUID gate')
    check('metadata.Version' not in hook and 'meta.Version.ToString()' in hook,
          'BepInPlugin System.Version correct conversion')
    for method in ('Refresh', 'RefreshChips', 'Rebuild'):
        check('GetMethod("' + method + '", InstanceFlags, null, Type.EmptyTypes, null)' in hook,
              'exact no-parameter method gate: '+method)
    check('owner.Patch(wheelRefresh' in hook and 'owner.Patch(panelRebuild' in hook and
          'owner.Patch(panelRefresh' in hook, 'all three patch registration calls')
    check('source.LastIndexOf(Separator, StringComparison.Ordinal)' in hook and
          'suffix == "ON" || suffix == "OFF"' in hook and 'return source;' in hook,
          'no model name replacements')
    check('GetComponentsInChildren<TMP_Text>(true)' in hook and
          'string.Equals(label.text, LockedHint, StringComparison.Ordinal)' in hook,
          'exact panel locked hint guard')
    check('HasAllGlyphs' in hook and 'RestoreFont' in hook and 'state.Original' in hook,
          'font glyph/English restoration')
    for label in ('Enable(', 'RefreshLanguage()', 'Disable()'):
        check('BetterTacticalDevicesHandlingUiHooks.'+label in main,
              'registration/refresh/cleanup: '+label)
    check('new Harmony("spt.korean.modtranslation.addon.btdh-ui")' in main,
          'dedicated unpatch owner')
    check('BetterTacticalDevicesHandlingUiHooks.Disable();\n            betterTacticalDevicesUiHarmony?.UnpatchSelf();' in main,
          'dedicated uninstall')
    check('BetterTacticalDevicesHandlingUiHooks.Enable(' in main,
          'profile-driven enable')
    check('public bool TryGetTarget(out LightsState state)' in action and
          'bool lit = chip.Action?.IsLit ?? false;' in panel and 'if (_access == InspectAccess.Locked)' in panel,
          'original interactive path reference')

    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(
            encoding='utf-8-sig', newline='') as fp:
        rows=list(csv.DictReader(fp))
    record=[x for x in rows if x['filename']=='BetterTacticalDevicesHandling.json']
    check(len(record)==1 and record[0]['version']=='1.0.0', 'translation version record')
    check(record[0]['source_archive_sha256']==hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),
          'original archive hash record')
    support=(ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    check('| Better Tactical Devices Handling | 1.0.0 | UI, F12 설정 |' in support,
          'UI+F12 support list')
    print('OK: BTDH R002 static source-path/metadata, 22 rules, 12 sample outputs, '
          'non-target preservation, 3 Harmony postfixes, font/locale lifecycle, version records')


if __name__ == '__main__':
    run()
