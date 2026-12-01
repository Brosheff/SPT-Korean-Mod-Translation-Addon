"""R001: source-grounded F12/translation-plan checks for Better Tactical Devices Handling.

This is a static check, not a BepInEx/Unity game render or compilation test.
"""
import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUID = 'com.dmnv.bettertacticaldeviceshandling'
UPSTREAM = ROOT / 'docs/reference-data/BetterTacticalDevicesHandling-1.0.0/BetterTacticalDevicesHandling-master.zip'
F12 = ROOT / 'config-ui' / (GUID + '.json')
DRAFT = ROOT / 'docs/records/work-history/BetterTacticalDevicesHandling-1.0.0/R001/R001-ui-translation-draft.json'


def require(condition, msg):
    if not condition:
        raise AssertionError(msg)


def run():
    with zipfile.ZipFile(UPSTREAM) as z:
        p = 'BetterTacticalDevicesHandling-master/'
        plugin = z.read(p+'Client/Plugin.cs').decode('utf-8')
        device = z.read(p+'Client/Devices/DeviceAction.cs').decode('utf-8')
        inspect = z.read(p+'Client/Inspect/InspectPanel.cs').decode('utf-8')
        wheel = z.read(p+'Client/Wheel/WheelTile.cs').decode('utf-8')
        metadata = z.read(p+'Server/ModMetadata.cs').decode('utf-8')
        csproj = z.read(p+'Client/BetterTacticalDevicesHandling.Client.csproj').decode('utf-8')
    require(f'public const string Guid = "{GUID}";' in plugin, 'actual GUID')
    require('public const string Version = "1.0.0";' in plugin, 'actual client version')
    require('<Version>1.0.0</Version>' in csproj, 'client project version')
    require('new("1.0.0")' in metadata, 'server version')
    require('new("~4.1.6")' in metadata, 'SPT version')
    doc = json.loads(F12.read_text(encoding='utf-8'))
    require(doc['plugin_guid']==GUID and doc['mod_version']=='1.0.0', 'F12 header')
    require(len(doc['entries'])==3 and len(doc['categories'])==3, 'F12 row and category counts')
    # C# string literal concatenation: join quoted pieces without altering literal trailing spaces.
    joined = re.sub(r'"\s*\+\s*"', '', plugin)
    pairs = [('Wheel', 'Wheel key', 'ConfigDescriptionWheelKey'),
             ('Inspect window','Show device panel','ConfigDescriptionInspectPanel'),
             ('Debug','Log device modes','ConfigDescriptionLogModes')]
    for sect,key,name in pairs:
        row = next((r for r in doc['entries'] if r['section']==sect and r['key']==key),None)
        require(row is not None,'F12 key '+key)
        require(f'"{sect}"' in plugin and f'"{key}"' in plugin, 'actual Bind keys: '+key)
        require(name in plugin, 'original description reference: '+key)
        require(row['source_display_name']==key, 'display guard: '+key)
        require(row['source_description'] in joined, 'description exact source guard: '+key)
        require(row['translation_display_name'] and row['translation_description'], 'translation blank: '+key)
        require(not row['values'], 'unsupported option value: '+key)
    require({c['source'] for c in doc['categories']}=={p[0] for p in pairs},'F12 categories')
    draft=json.loads(DRAFT.read_text(encoding='utf-8'))
    require(draft['status']=='draft_not_active', 'independent UI is not connected yet')
    require(len(draft['items'])==20, 'UI draft count')
    require(len(set(x['id'] for x in draft['items']))==20, 'UI draft IDs')
    for item in draft['items']:
        require('"'+item['source']+'"' in device or '"'+item['source']+'"' in inspect,
                'unverified UI literal '+item['id'])
    require('_title.text = action.Title;' in wheel and '_footer.text = action.Footer;' in wheel,
            'screen title and footer consumer')
    require('chip.Label.text = chip.Action?.ChipTitle ?? ChipAllOff;' in inspect,
            'chip consumer')
    require('Dmnv-BetterTacticalDevicesHandling' in doc['plugin_name'],'original metadata name')
    rowlist = list(csv.DictReader((ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='')))
    matches=[r for r in rowlist if r['profile_id']==GUID and r['profile_type']=='F12']
    require(len(matches)==1 and matches[0]['version']=='1.0.0','version ledger registration')
    require(matches[0]['source_archive_sha256']==hashlib.sha256(UPSTREAM.read_bytes()).hexdigest(), 'archive evidence hash')
    supported=(ROOT/'note/번역지원모드목록.md').read_text(encoding='utf-8')
    require('| Better Tactical Devices Handling | 1.0.0 |' in supported, 'F12-only scope listed')
    print('OK: BTDH R001; 3 exact F12 entries, 3 categories, 20 UI draft literals, original metadata and UI consumers, version ledger and support list')


if __name__=='__main__':
    run()
