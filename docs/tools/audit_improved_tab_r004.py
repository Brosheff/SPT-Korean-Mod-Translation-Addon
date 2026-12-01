#!/usr/bin/env python3
"""R004: conservative source-location audit for Improved Tab UI 1.0.0.

This builds a review *index*, not proof that a text renders in game.
Source candidates come from an independently preserved inventory; output
locations and exclusions are checked against the original source archive.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile
from collections import Counter, defaultdict

PREFIX = 'Improved-Tab-UI-1.0.0/'
ORIGINAL_SHA = 'd4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e'
LANGS = ['en','ru','ge','fr','es','es-mx','it','pl','cz','sk','hu','ro','po','tu','jp','kr','ch']

UI_ROUTES = {
 'Client/Config/TabSettings.cs': 'TabSettings.Visible/Key -> Config.Bind -> F12; Label -> DispName',
 'Client/Eft/InventoryOpener.cs': 'game input/state inspection; reflection enum names (not rendered)',
 'Client/Eft/InventoryTab.cs': 'tab object and source display data (name externally supplied)',
 'Client/Eft/InventoryTabs.cs': 'StableId -> TabRegistry/TabSettings keys; DisplayName -> EFT localized label or tab TMP',
 'Client/Eft/TabOwners.cs': 'foreign tab owner detection (names from plugins)',
 'Client/Eft/TabRegistry.cs': 'tab registration/selection/saved order; RefreshNames -> TabSettings.Rename',
 'Client/Eft/WheelLayout.cs': 'wheel slot save/parse and internal delimiters',
 'Client/Logging/TabLog.cs': 'Plugin.Log warning/error only',
 'Client/Plugin.cs': 'BepInEx plugin/Config.Bind -> F12 manager; warnings only via Plugin.Log',
 'Client/UI/UiText.cs': 'UiText.Get dictionary -> NavigatorWindow/WheelEditor/RadialMenu/tooltips; kr-en R003 postfix',
 'Client/UI/NavigatorWindow.cs': 'BuildHeader direct title -> TMP; ApplyLanguage refresh; other labels -> UiText.Get',
 'Client/UI/OptionToggle.cs': 'label/tooltip delegate from UiText.Get',
 'Client/UI/QuickAccess.cs': 'OnLanguageChanged dispatch; OpenRadial warnings -> TabLog only',
 'Client/UI/RadialMenu.cs': 'tab DisplayName and ModName/UiText.Mod -> TMP; object names/symbols',
 'Client/UI/TabBar.cs': 'bar construction, tab label/key rendering; warnings -> TabLog',
 'Client/UI/TabBarScrollCatcher.cs': 'scroll event handling; no fixed text literals',
 'Client/UI/TabKeyButton.cs': 'button gameobject name; key label <- UiInput.KeyText',
 'Client/UI/TabLabel.cs': 'tab label and keyboard badge <- upstream data/UiInput',
 'Client/UI/UiButton.cs': 'tooltip supplied via delegates; warning -> TabLog',
 'Client/UI/UiHelpers.cs': 'TMP label creation and SimpleTooltip dispatch; name-only literals',
 'Client/UI/UiInput.cs': 'KeyText -> keyboard shortcut UI; canonical key notation preserved',
 'Client/UI/UiSounds.cs': 'sound effect helper only',
 'Client/UI/WheelEditor.cs': 'OffWheel label <- UiText.Get; tab display name/letters and numeric page indicator',
 'Client/UI/NavigatorRow.cs': 'row name <- DisplayName; key <- UiInput.KeyText; mod tooltip <- ModName/UiText.Get',
 'Client/UI/IconNudge.cs': 'icon transform only',
 'Client/UI/WindowDragHandle.cs': 'drag event handling only',
}
LOG_FILES = {'Client/Patches/InputTreeTranslatePatch.cs','Client/Patches/InventoryScreenShowPatch.cs',
             'Client/Patches/TabGroupSelectTabPatch.cs','Client/Patches/TabGroupShowPatch.cs'}
KEEP_KEY_TEXT = {'Ctrl','Alt','Shift','MMB','M4','M5','Alpha','Keypad','Num'}
POTENTIAL_FALLBACK = {'Mod: ','Unnamed','Overall','Gear','Health','Skills','Map','Tasks','Achievements','Prestige'}


def digest(data): return hashlib.sha256(data).hexdigest()

def classify(c, native_index, f12_names, f12_descriptions, categories):
    rel = c['file'][len(PREFIX):]
    source = c['source']
    if rel == 'Client/UI/UiText.cs':
        lang, slot = native_index[c['id']]
        if slot == 'language_code':
            return ('non_target', 'Dictionary language key; must not translate identifiers', 'UiText.Languages initialization')
        if slot == 'fallback':
            return ('non_target', 'Dictionary fallback lookup key; control code', 'UiText.Get')
        if lang == 'en':
            return ('native_kr_reused', 'Original English dictionary entry maps to existing 15 Korean strings via UiText.Get; kr-en handled by R003 postfix', 'UiText.Get -> after Get postfix')
        return ('native_language_preserved', f'Existing upstream {lang} translation, not an English-only untranslated UI string', 'UiText.Get dictionary')
    if rel == 'Client/Plugin.cs':
        if source in f12_names or source in f12_descriptions or source in categories:
            return ('translated_f12_fixed','Source section/display name/description in Config.Bind; mapped to R001 config-ui profile', 'Plugin.Awake -> Config.Bind -> ConfigManagerProfiles.Resolve')
        if source in {'com.hj.improvedtabui', "Hj's Improved Tab UI",'1.0.0','EscapeFromTarkov.exe'}:
            return ('non_target','Plugin GUID/name/version or process executable, not translatable UI body', 'BepInPlugin/BepInProcess attributes')
        if source in {'Enabled'}: # guarded above by f12_names
            raise AssertionError('unexpected F12 classification')
        return ('non_target','log/error label, Harmony patch identifier, or internal separator; does not feed game text renderer', 'Plugin.TryEnable/compat/Log')
    if rel == 'Client/Config/TabSettings.cs':
        if source in {'Shows this tab on the tab bar.','Opens this tab. Empty = no key.',' (mod)'}:
            return ('translated_f12_dynamic','R002 dynamically resolves the exact description and display suffix; stable Config.Bind ID preserved', 'TabSettings.Visible/Key/Label -> ConfigManagerProfiles.ResolveImprovedTabDynamic')
    if rel == 'Client/UI/NavigatorWindow.cs':
        if source == 'TAB NAVIGATOR':
            return ('translated_ui_title','Only hard-coded title; R003 BuildHeader and ApplyLanguage postfix', 'NavigatorWindow.BuildHeader/ApplyLanguage -> ImprovedTabUiHooks.AfterHeader')
        if source in {'X','+','-',' / ','</color>'}:
            return ('source_kept','Visual control/number separator or formatting markup; semantics preserved', 'NavigatorWindow title controls/count/slots')
        return ('non_target','Unity UI hierarchy identifier, layout or rich-text color code; not displayed text', 'NavigatorWindow UI object creation')
    if rel == 'Client/Eft/InventoryTabs.cs':
        if source in POTENTIAL_FALLBACK:
            return ('held_external_label','Stable tab key/fallback may reach DisplayName if EFT/tab label missing; do not translate saved IDs without runtime evidence', 'InventoryTabs.StableId/DisplayName -> TabRegistry.GetOrCreate')
        if source in {'▾','▼'}:
            return ('source_kept','Decorative arrow glyph removed by Clean, not text to translate', 'InventoryTabs.Clean')
        return ('non_target','Regex, GameObject child name, reserved internal field/ID used to identify tabs or clean text', 'InventoryTabs.Clean/IconOf/GroupOf')
    if rel == 'Client/UI/UiInput.cs':
        if source in KEEP_KEY_TEXT or source == '+':
            return ('source_kept','Keyboard shortcut abbreviation/composition; must preserve recognisable binding notation', 'UiInput.KeyText/Name -> tab key labels')
        return ('non_target','Native DLL import name for input/keyboard API', 'UiInput DllImport')
    if rel == 'Client/UI/RadialMenu.cs':
        if source == '?' or source == 'ABCDEFGHJKLMNPRSTUVWXYZ0123456789#/<>' :
            return ('source_kept','Glyph fallback or scramble character set, not linguistic text', 'RadialMenu label/animation')
        return ('non_target','Object/animator/axis label or internal type string, not a UI paragraph', 'RadialMenu creation/input')
    if rel == 'Client/UI/WheelEditor.cs':
        if source in {'?', ' / '}:
            return ('source_kept','Missing icon indicator or current/total page separator', 'WheelEditor.Letter/Update')
        return ('non_target','Object name or hierarchy address; visible page/labels come from UiText.Get or upstream tab names', 'WheelEditor.Create/ApplyLanguage')
    if rel == 'Client/UI/NavigatorRow.cs':
        if source in {'?', '+'}:
            return ('source_kept','Unbound shortcut icon or add control glyph', 'NavigatorRow.RefreshKey')
        return ('non_target','Child GameObject names; actual text is DisplayName/KeyText/UiText.Get', 'NavigatorRow.Create')
    if rel == 'Client/UI/QuickAccess.cs':
        return ('non_target','WarnOnce log key and warning message; not a popup, notification, or tooltip', 'QuickAccess.OpenRadial -> TabLog.WarnOnce')
    if rel == 'Client/UI/TabBar.cs':
        return ('non_target','Log message/key or UI GameObject name, not rendered caption', 'TabBar.Prepare/CreateKeys -> TabKeyButton.Create')
    if rel == 'Client/UI/UiButton.cs':
        return ('non_target','Debug warning emitted by TabLog.Warn, not button caption', 'UiButton.UseGameStyle')
    if rel.startswith('Client/Patches/') or rel == 'Client/Logging/TabLog.cs':
        return ('non_target','Harmony debug message/internal method ID or log separator, not UI display', rel)
    if rel == 'Client/Eft/InventoryOpener.cs':
        return ('non_target','State-enum name checked with string comparison to control input', 'InventoryOpener input scanning')
    if rel == 'Client/Eft/TabOwners.cs':
        return ('non_target','Reflection field name for foreign tab ownership', 'TabOwners.Resolve')
    if rel in {'Client/Eft/TabRegistry.cs','Client/Eft/WheelLayout.cs'}:
        return ('non_target','Stable ID suffix or serialized slot separator, not text displayed in UI', rel)
    if rel == 'Client/UI/TabLabel.cs':
        return ('non_target','Child widget name; actual key badge uses UiInput.KeyText', 'TabLabel initialization')
    if rel == 'Client/UI/TabKeyButton.cs':
        return ('non_target','GameObject child name, not key text', 'TabKeyButton.Create')
    if rel in {'Client/UI/OptionToggle.cs', 'Client/UI/UiHelpers.cs'}:
        return ('non_target','Child GameObject name; rendered text supplied as delegate/argument', rel)
    return ('review_hold','Unclassified literal requires manual source/display verification',rel)


def audit(original, inventory, targetdir):
    if digest(original.read_bytes()) != ORIGINAL_SHA: raise ValueError('Unexpected upstream ZIP hash/version')
    inv = json.loads(inventory.read_text(encoding='utf-8'))
    if len(inv['candidates']) != 498 or len(inv['files']) != 39:
        raise AssertionError(f"Unexpected original inventory coverage: {len(inv['candidates'])} candidates, {len(inv['files'])} files")
    archive = zipfile.ZipFile(original)
    filedata = {i.filename:archive.read(i) for i in archive.infolist() if not i.is_dir()}
    assert set(filedata)==set(inv['files']), 'File set changed'
    for f,v in inv['files'].items():
        expected = v if isinstance(v,str) else v.get('sha256')
        assert digest(filedata[f]) == expected,(f, expected)
    native = [c for c in inv['candidates'] if c['file'].endswith('/Client/UI/UiText.cs')]
    assert len(native)==273
    native_index={}
    for j,lang in enumerate(LANGS):
        group=native[j*16:j*16+16]
        assert group[0]['source']==lang,(j,group[0])
        native_index[group[0]['id']] = (lang,'language_code')
        for x in group[1:]:native_index[x['id']]=(lang,'text')
    assert native[-1]['source']=='en'
    native_index[native[-1]['id']]=('en','fallback')
    return inv, filedata, native_index


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--original',required=True,type=Path)
    ap.add_argument('--project',default='.',type=Path)
    ap.add_argument('--output',required=True,type=Path)
    a=ap.parse_args()
    root=a.project.resolve()
    inv,filedata,native=audit(a.original,root/'docs/records/work-history/Improved-Tab-UI-1.0.0/R003/inventory.json',a.output)
    cfg=json.loads((root/'config-ui/com.hj.improvedtabui.json').read_text(encoding='utf-8'))
    f12_names={e['source_display_name'] for e in cfg['entries']}
    f12_desc={e['source_description'] for e in cfg['entries']}
    cats={e['source'] for e in cfg['categories']}
    assert len(cfg['entries'])==18 and len(cfg['categories'])==4
    # Verify all 18 registered options + 4 section literals are still present in upstream source.
    plugin_text=filedata[PREFIX+'Client/Plugin.cs'].decode('utf-8-sig')
    for val in f12_names|f12_desc|cats:
        assert val in plugin_text, ('F12 source no longer present',val)
    fixed={}
    for entry in cfg['entries']:
        fixed[entry['source_display_name']]=entry['translation_display_name']
        fixed[entry['source_description']]=entry['translation_description']
    fixed.update({e['source']:e['translation'] for e in cfg['categories']})
    dynamic={e['source_description']:e['translation_description'] for e in cfg['dynamic_tab_rules']}
    dynamic[' (mod)']=' (모드)'
    profile=json.loads((root/'translations/ImprovedTabUI.json').read_text(encoding='utf-8'))
    titles={e['source']:e['translation'] for e in profile['channels']['small_ui']}
    native_source=[c for c in inv['candidates'] if c['file'].endswith('/Client/UI/UiText.cs')]
    assert len(native_source)==273
    native_korean={native_source[i+1]['id']:native_source[15*16+i+1]['source'] for i in range(15)}
    rows=[]
    for c in inv['candidates']:
        rel=c['file'][len(PREFIX):]
        code=filedata[c['file']].decode('utf-8-sig')
        offset=int(c['locator'].split(':')[1])
        original_span=code[max(0,offset-8):min(len(code),offset+len(c['source'])+30)]
        escaped=c['source'].encode('unicode_escape').decode('ascii')
        assert c['source'] in original_span or escaped.lower() in original_span.lower(),(rel,c['source'],offset,original_span)
        line=code.count('\n',0,offset)+1
        label, reason, route=classify(c,native,f12_names,f12_desc,cats)
        expected = (fixed.get(c['source']) if label=='translated_f12_fixed'
                    else dynamic.get(c['source']) if label=='translated_f12_dynamic'
                    else titles.get(c['source']) if label=='translated_ui_title'
                    else native_korean.get(c['id']) if label=='native_kr_reused'
                    else '')
        assert label not in {'translated_f12_fixed','translated_f12_dynamic','translated_ui_title','native_kr_reused'} or bool(expected), (c['id'],label)
        rows.append({'id':c['id'],'file':rel,'line_approx':line,'locator':c['locator'],
                     'source':c['source'],'expected_korean':expected,'decision':label,'reason':reason,'source_route':route,
                     'original_file_sha256':digest(filedata[c['file']]),'verification_level':'source_static_only'})
    a.output.mkdir(parents=True,exist_ok=True)
    with (a.output/'R004-candidate-audit.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
    byfile=defaultdict(list)
    for r in rows:byfile[PREFIX+r['file']].append(r)
    survey=[]
    for f,content in filedata.items():
        rel=f[len(PREFIX):]
        counts=Counter(r['decision'] for r in byfile[f])
        text=content.decode('utf-8-sig',errors='replace')
        if rel.endswith('.cs'):
            anchors = [x for x in ['Config.Bind','_config.Bind','UiText.Get',r'\.text =','ShowTooltip','TabLog.Warn','TryEnable','TabSettings','OnLanguageChanged','DisplayName','RefreshNames','KeyText','BuildHeader'] if re.search(x,text)]
            purpose=UI_ROUTES.get(rel,'Harmony/Unity glue; source reviewed for user text assignments')
            evidence='; '.join(anchors) if anchors else 'No direct new user-display string literal detected'
            status='source_reviewed'
        else:
            purpose={'Client/ImprovedTabUI.csproj':'C# build project and DLL references',
                     'Client/ImprovedTabUI.slnx':'Solution manifest',
                     '.gitignore':'Git exclusion rules',
                     'LICENSE.md':'License (not game UI)'} .get(rel,'Non-C# resource, no runtime display dictionary')
            evidence='not a runtime UI resource';status='non_runtime_file_reviewed'
        survey.append({'file':rel,'sha256':digest(content),'size_bytes':len(content),'literal_candidates':len(byfile[f]),
                       'decision_counts':json.dumps(counts,ensure_ascii=False,sort_keys=True),
                       'source_purpose':purpose,'source_checks':evidence,'review_status':status})
    with (a.output/'R004-file-audit.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,survey[0].keys());w.writeheader();w.writerows(survey)
    counts=Counter(r['decision'] for r in rows)
    print('ORIGINAL_SHA256',ORIGINAL_SHA)
    print('FILES',len(filedata),'CANDIDATES',len(rows))
    print('COUNTS',json.dumps(counts,ensure_ascii=False,sort_keys=True))
    print('OUTPUT',a.output)
    if counts.get('review_hold'):
        print('WARNING: newly unclassified candidate present',file=sys.stderr)
        raise SystemExit(2)

if __name__=='__main__':main()
