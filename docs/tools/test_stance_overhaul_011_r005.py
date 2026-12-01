#!/usr/bin/env python3
"""Stance Overhaul 0.1.1 R005 exact-source and scoped-hook static regression.

No attempt to substitute for a compiled DLL or in-game interaction.
"""
from pathlib import Path
import hashlib, json, re, sys
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = ROOT/'docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip'
PROFILE = ROOT/'translations/Stance Overhaul.json'
F12 = ROOT/'config-ui/com.fontaine.spt-stance-overhaul.json'
HOOK = ROOT/'src/StanceOverhaulWheelHooks.cs'
PLUGIN = ROOT/'src/Plugin.cs'
BASE = ROOT/'docs/records/work-history/Stance-Overhaul-0.1.1/R005/baseline.json'

EXPECTED = {
    'HIGH READY':'상향 대기', 'HIGH\nREADY':'상향\n대기',
    'LOW READY':'하향 대기', 'LOW\nREADY':'하향\n대기',
    'ACTIVE AIM':'능동 조준', 'ACTIVE\nAIM':'능동\n조준',
    'SHORT STOCK':'단축 견착', 'SHORT\nSTOCK':'단축\n견착',
    'LEFT SHOULDER':'왼쪽 어깨 견착', 'LEFT\nSHOULDER':'왼쪽 어깨\n견착',
    'PATROL':'순찰 자세',
}

def require(expr, description):
    if not expr: raise AssertionError(description)

def run():
    import zipfile
    with zipfile.ZipFile(UPSTREAM) as archive:
        source = archive.read('spt-stance-overhaul-0.1.1/src/SubSystem/Input/StanceSelectionWheel.cs').decode('utf-8-sig')
        plugin = archive.read('spt-stance-overhaul-0.1.1/src/Plugin.cs').decode('utf-8-sig')
        csproj = archive.read('spt-stance-overhaul-0.1.1/spt-stance-overhaul.csproj').decode('utf-8-sig')
    require('MOD_VERSION = "0.1.1"' in plugin, 'upstream plugin version changed')
    require('MOD_GUID = "com.fontaine.spt-stance-overhaul"' in plugin,'upstream GUID changed')
    require('<AssemblyName>spt-stance-overhaul</AssemblyName>' in csproj, 'upstream assembly name changed')
    for expression in ['private bool ApplyLayout()', 'private void UpdateVisuals()', 'slice.Text.text = slice.Label',
                       'if (!ApplyLayout())','UpdateVisuals();', 'public void RunOnAwake()', 'public void RunOnDestroy()',
                       'public void RunOnUpdate(float deltaTime)', 'FindHudFont()']:
        require(expression in source, 'upstream life cycle/label path changed: '+expression)
    labels = set()
    for match in re.finditer(r'slice\.Label\s*=\s*(narrow\s*\?\s*"(?:[^"\\]|\\.)*"\s*:\s*"(?:[^"\\]|\\.)*"|"(?:[^"\\]|\\.)*")',source):
        for literal in re.findall(r'"((?:[^"\\]|\\.)*)"', match.group(1)):
            labels.add(json.loads('"'+literal+'"'))
    require(labels==set(EXPECTED),f'upstream wheel literal mismatch: missing={set(EXPECTED)-labels}, new={labels-set(EXPECTED)}')
    doc=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    require(doc['mod_id']=='com.fontaine.spt-stance-overhaul' and doc['mod_version']=='0.1.1','profile version/ID mismatch')
    require(set(doc['channels'])=={'small_ui'},'unexpected translation channel')
    rows=doc['channels']['small_ui']
    require(len(rows)==11 and len({r['id'] for r in rows})==11,'wheel row count/id')
    require({r['source']:r['translation'] for r in rows}==EXPECTED,'wheel Korean translation mismatch')
    require(all(r['match_mode']=='exact' and r['source'] != r['translation'] for r in rows),'exact source guards')
    existing=json.loads(F12.read_text(encoding='utf-8-sig'))
    require(len(existing['entries'])==250 and len(existing['categories'])==17,'R001-R004 F12 settings changed')
    before=json.loads(BASE.read_text(encoding='utf-8-sig'))
    require(hashlib.sha256(F12.read_bytes()).hexdigest()==before['config-ui/com.fontaine.spt-stance-overhaul.json'], 'F12 profile no longer byte-identical')
    hook=HOOK.read_text(encoding='utf-8-sig')
    entry=PLUGIN.read_text(encoding='utf-8-sig')
    for guarded in ['AssemblyName = "spt-stance-overhaul"','PluginTypeName = "StanceOverhaul.Plugin"',
                    'PluginVersion = "0.1.1"','PluginGuid = "com.fontaine.spt-stance-overhaul"',
                    'WheelTypeName = "StanceOverhaul.SubSystem.StanceInput.StanceSelectionWheel"',
                    'GetMethod("ApplyLayout"','GetMethod("UpdateVisuals"','GetField("_slices"',
                    'GetField("Label"','GetField("Text"','owner.Patch(layout, postfix:',
                    'owner.Patch(visuals, postfix:', 'if (!__result','LocaleMode.IsKoreanCulture(culture)',
                    'string.Equals(target.text, source','string.Equals(target.text, translated',
                    'profiles?.Translate(ProfileId, Channel, source, LocaleMode.Korean)',
                    'HasGlyphs(', 'Resources.FindObjectsOfTypeAll<TMP_FontAsset>()', 'RestoreFont(target)',
                    'ApplyLabels(__instance, culture, false)', 'ApplyLabels(wheel, null, true)',
                    'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad',
                    'AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad',
                    'owner.UnpatchSelf()']:
        require(guarded in hook,'missing scoped safeguard '+guarded)
    for name in ['slice.StanceType =','slice.Toggle =','slice.Label =','slice.Width =','slice.StartAngle =','slice.InUse =']:
        require(name not in hook,'attempt to modify original wheel input/layout '+name)
    for guarded in ['StanceOverhaulWheelHooks.Enable(stanceOverhaulWheelHarmony, assemblies, data)',
                    'StanceOverhaulWheelHooks.Disable()', 'stanceOverhaulWheelHarmony?.UnpatchSelf();']:
        require(guarded in entry,'missing addon lifecycle connection: '+guarded)
    print('OK: R005 original 11 source labels, 11 matching translations; scope, language and font guards; R004 F12 250/17 unchanged')

if __name__=='__main__': run()
