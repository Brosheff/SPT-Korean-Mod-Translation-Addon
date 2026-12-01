"""R003 original 78-candidate reverse audit (static only, not C#/Unity execution)."""
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'docs/records/work-history/BetterTacticalDevicesHandling-1.0.0/R003'
PREVIOUS = ROOT / 'docs/records/work-history/BetterTacticalDevicesHandling-1.0.0/R002/inventory.json'
ARCHIVE = ROOT / 'docs/reference-data/BetterTacticalDevicesHandling-1.0.0/BetterTacticalDevicesHandling-master.zip'
SNAPSHOTS = ROOT / 'docs/reference-data/BetterTacticalDevicesHandling-1.0.0'


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def translate_sample(source, rows):
    """Python reference samples, not the actual C# TextRules engine."""
    for row in rows:
        if row['match_mode'] == 'exact' and row['source'] == source:
            return row['translation']
        if row['match_mode'] != 'template':
            continue
        parts = re.split(r'\{([A-Za-z_][A-Za-z0-9_]*)\}', row['source'])
        pattern = '^' + ''.join(re.escape(part) if i % 2 == 0 else '(.+?)'
                                for i, part in enumerate(parts)) + '$'
        m = re.fullmatch(pattern, source, re.DOTALL)
        if not m:
            continue
        result = row['translation']
        for key, value in zip(parts[1::2], m.groups()):
            result = result.replace('{' + key + '}', value)
        return result
    return source


def run():
    inventory = json.loads(PREVIOUS.read_text(encoding='utf-8'))
    candidates = inventory['candidates']
    require(len(inventory['files']) == 22 and len(candidates) == 78, 'original source inventory cardinality')
    audit = list(csv.DictReader((BASE/'R003-78-candidates.csv').open(encoding='utf-8-sig', newline='')))
    require(len(audit) == 78 and {x['id'] for x in audit} == {x['id'] for x in candidates}, 'full 78 candidate ID coverage')
    require(all(str(i) == r['index'] and c['id'] == r['id'] and c['source'] == r['source'] and c['file'] == r['upstream_file']
                and c['locator'] == r['locator'] for i, (r, c) in enumerate(zip(audit, candidates), 1)),
            'candidate mapping or individual original identity altered')
    require(sum(x['status']=='translated' for x in audit)==27, '27 directly translated literals')
    require(sum(x['status']=='non_target' for x in audit)==51, '51 separately classified fragments/internal fields')
    require(all(x['reason_and_output_path'].strip() for x in audit), 'candidate-level explanation required')
    with zipfile.ZipFile(ARCHIVE) as z:
        require({n for n in z.namelist() if not n.endswith('/')} == set(inventory['files']), '22 original ZIP files')
        for src, meta in inventory['files'].items():
            require(hashlib.sha256(z.read(src)).hexdigest() == meta['sha256'], 'source hash mismatch: ' + src)
        for path in ['Client/Devices/DeviceAction.cs','Client/Wheel/WheelTile.cs',
                     'Client/Inspect/InspectPanel.cs','Client/Plugin.cs']:
            text=z.read('BetterTacticalDevicesHandling-master/'+path)
            require((SNAPSHOTS/path).read_bytes()==text, 'route snapshot drift: '+path)
        action=z.read('BetterTacticalDevicesHandling-master/Client/Devices/DeviceAction.cs').decode('utf-8')
        wheel=z.read('BetterTacticalDevicesHandling-master/Client/Wheel/WheelTile.cs').decode('utf-8')
        panel=z.read('BetterTacticalDevicesHandling-master/Client/Inspect/InspectPanel.cs').decode('utf-8')
        plugin=z.read('BetterTacticalDevicesHandling-master/Client/Plugin.cs').decode('utf-8')
        device=z.read('BetterTacticalDevicesHandling-master/Client/Devices/TacticalDevice.cs').decode('utf-8')
        router=z.read('BetterTacticalDevicesHandling-master/Server/LightStateRouter.cs').decode('utf-8')
    profile=json.loads((ROOT/'translations/BetterTacticalDevicesHandling.json').read_text('utf-8'))
    f12=json.loads((ROOT/'config-ui/com.dmnv.bettertacticaldeviceshandling.json').read_text('utf-8'))
    rules=profile['channels']['small_ui']
    require(len(rules)==22 and sum(x['match_mode']=='template' for x in rules)==4, 'UI 18 exact + 4 template')
    mapped={x['source'] for x in audit if x['status']=='translated' and x['mapping'].startswith('UI ')}
    require(mapped=={x['source'] for x in rules if x['match_mode']=='exact'}, 'every static UI source has an independently reviewed origin')
    # The original strings are generated in DeviceAction and only rendered in WheelTile and InspectPanel.
    require(all(s in action for s in ('public string Title =>', 'public string Footer =>', 'public string ChipTitle =>',
                                     '"NEXT: MODE"', '"ON"', '"OFF"')), 'original source constructors')
    require('_title.text = action.Title;' in wheel and '_footer.text = action.Footer;' in wheel,
            'two wheel output destinations')
    require('chip.Label.text = chip.Action?.ChipTitle ?? ChipAllOff;' in panel and
            'Text(Row(), LabelLockedHint, 11f, TextOff);' in panel, 'inspect outputs including conditional locked hint')
    require('Name = light.Item.ShortName.Localized(EStringCase.None);' in device, 'device names belong to EFT locale')
    require('public const string RouteLights' in router and 'JsonFailed' in router, 'protocol fields should not be translated')
    desc=re.sub(r'"\s*\+\s*"', '', plugin)
    require(f12['entries'][0]['source_description'] in desc, 'split F12 description joined before matching')
    require(all(f12['entries'][i]['source_description'] in desc for i in (1,2)), 'all F12 descriptions exact')
    require(all(f12['categories'][i]['source'] in plugin for i in range(3)), 'F12 category source')
    require(all(len(x['translation_display_name'])>0 and len(x['translation_description'])>0 for x in f12['entries']),
            'F12 translations present')
    hook=(ROOT/'src/BetterTacticalDevicesHandlingUiHooks.cs').read_text('utf-8')
    registration=(ROOT/'src/Plugin.cs').read_text('utf-8')
    require('meta.Version.ToString()' in hook and 'AssemblyName = "BetterTacticalDevicesHandling.Client"' in hook,
            'exact plugin/version gating before patches')
    for origin,patch in [('wheelRefresh','AfterWheelRefresh'),('panelRebuild','AfterPanelRebuild'),('panelRefresh','AfterChipRefresh')]:
        require('owner.Patch('+origin in hook and 'nameof('+patch+')' in hook, 'UI Postfix: '+patch)
    require('ApplyOriginal(titleField?.GetValue(__instance) as TMP_Text, false)' in hook and
            'ApplyOriginal(footerField?.GetValue(__instance) as TMP_Text, true)' in hook,
            'wheel fields are translated after rendering')
    require('foreach (var chip in chips)' in hook and 'ApplyOriginal(chipLabelField?.GetValue(chip) as TMP_Text, false)' in hook,
            'inspect chip fields are translated after rendering')
    require('string.Equals(label.text, LockedHint, StringComparison.Ordinal)' in hook and
            'GetComponentsInChildren<TMP_Text>(true)' in hook, 'locked label exact containment')
    require('suffix == "ON" || suffix == "OFF"' in hook and
            'source.LastIndexOf(Separator, StringComparison.Ordinal)' in hook, 'model name and separator retained')
    require('BetterTacticalDevicesHandlingUiHooks.Enable(' in registration and
            'BetterTacticalDevicesHandlingUiHooks.RefreshLanguage()' in registration and
            'BetterTacticalDevicesHandlingUiHooks.Disable()' in registration,
            'initial load / culture refresh / unload all registered')
    check={
        'VIS LASER':'가시광 레이저', 'TAC LIGHT':'전술 조명', 'IR ILLUMINATOR':'적외선 조사기',
        'IR LASER':'적외선 레이저','OFF':'꺼짐','ON':'켜짐',
        'MODE 2':'모드 2','VAR 2/3':'변형 2/3','POWER M4':'전원 모드 4',
        'NEXT: MODE 3':'다음: 모드 3',
        'ALL OFF':'모두 끄기', 'Take the weapon in hands to switch':'전환하려면 무기를 손에 들어야 합니다.'}
    for src, expected in check.items():
        require(translate_sample(src,rules)==expected, 'static Korean sample: '+src)
    for src in ('LA-5B/PEQ','GTL 21','MODEX 2','NEXT: MODE','VAR 2/','POWER M','VIS LASERX'):
        require(translate_sample(src,rules)==src, 'negative/foreign string preserved: '+src)
    for name in ('GTL 21','LA-5B/PEQ','Sample · Vendor'):
        for state in ('ON','OFF'):
            translated=name+' · '+translate_sample(state,rules)
            require(translated.startswith(name+' · ') and translated.endswith('켜짐' if state=='ON' else '꺼짐'),
                    'device name with state suffix protected: '+name)
    print('OK: BTDH R003 22 original files + 78 exact candidates (27 UI/F12 direct, 51 non-target/parts);')
    print('OK: 4 dynamic templates, joined F12 description, screenshot labels, all 3 TMP output routes,')
    print('OK: language/teardown & exact mod gate, model names/state separator and protocol preserved.')
    print('NOTE: This was a Python static/reference-output test, not a C# compile/Harmony installation/Unity render.')

if __name__=='__main__':
    run()
