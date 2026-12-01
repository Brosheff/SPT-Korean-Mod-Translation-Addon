#!/usr/bin/env python3
"""Improved Tab UI R005 upstream source branch audit (static evidence only)."""
import argparse, csv, pathlib, re, zipfile

PROJECT = pathlib.Path(__file__).resolve().parents[2]
AUDIT = PROJECT / 'docs/records/work-history/Improved-Tab-UI-1.0.0/R005/R005-candidate-resolution.csv'

def require(cond, reason):
    if not cond: raise AssertionError(reason)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',required=True)
    args=parser.parse_args()
    with zipfile.ZipFile(args.original) as z:
        def source(rel): return z.read('Improved-Tab-UI-1.0.0/'+rel).decode('utf-8-sig')
        tabs=source('Client/Eft/InventoryTabs.cs')
        reg=source('Client/Eft/TabRegistry.cs')
        dynamic=source('Client/Config/TabSettings.cs')
        navigator=source('Client/UI/NavigatorRow.cs')
        wheel=source('Client/UI/WheelEditor.cs')
        radial=source('Client/UI/RadialMenu.cs')
        quick=source('Client/UI/QuickAccess.cs')
    vanilla=re.search(r'internal static bool IsVanilla\(string id\).*?switch \(id\)\s*\{(.*?)default:',tabs,re.S)
    require(vanilla is not None,'IsVanilla switch missing')
    cases=re.findall(r'case "([^"]+)":',vanilla.group(1))
    require(cases==['Overall','Gear','Health','Skills','Map','Tasks','Achievements','Prestige'],f'classification cases changed: {cases}')
    require('return true;' in vanilla.group(1),'IsVanilla must return bool')
    require('key.Value == EInventoryTab.Notes ? "Tasks" : key.Value.ToString()' in tabs,'Tasks ID branch changed')
    require('return ModPrefix + CleanKey(tab.gameObject.name);' in tabs,'Mod prefix stable ID changed')
    require('return "Unnamed";' in tabs,'Unnamed ID fallback changed')
    require('translated != localized.localizationKey' in tabs,'locale fallback guard changed')
    require('return text.Length == 0 ? fallback : text;' in tabs,'DisplayName fallback changed')
    require('InventoryTabs.DisplayName(tab, id)' in reg,'registry name source changed')
    require('TabSettings.Rename(tab.Id, tab.DisplayName)' in reg,'dynamic rename changed')
    require('TabSettings.Visible(id, name, sequence)' in reg,'dynamic key branch changed')
    require('TabSettings.Key(id, name, sequence)' in reg,'dynamic key branch changed')
    require('entry.Description.Tags[0]' in dynamic and '.DispName = Label(id, name)' in dynamic,'original dynamic metadata change missing')
    require('_name.text = _tab.DisplayName' in navigator,'NavigatorRow output changed')
    require('.DisplayName' in wheel and '.DisplayName' in radial,'other UI display name references missing')
    require('UiText.OnLanguageChanged(OnLanguageChanged)' in quick and 'Registry.RefreshNames()' in quick,'language renewal changed')
    addon=(PROJECT/'src/ConfigManagerProfiles.cs').read_text(encoding='utf-8')
    manager=(PROJECT/'src/ConfigurationManagerHooks.cs').read_text(encoding='utf-8')
    require('ResolveImprovedTabDynamic' in addon and 'source.key.StartsWith(ImprovedTabModIdPrefix' in addon,'addon dynamic ID guard changed')
    require('ConditionalWeakTable' in manager and 'CaptureOriginalDisplayState' in manager,'F12 UI original state cache changed')
    with AUDIT.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    require(len(rows)==11 and len({r['id'] for r in rows})==11,'expected 11 individual R004 candidate IDs')
    byline={int(r['line']):r for r in rows}
    require(sorted(byline)==[15,31,41,42,43,44,45,46,47,48,130],'source literal locations changed')
    require([byline[n]['literal'] for n in range(41,49)]==cases,'case/source mismatch')
    require(all(byline[n]['r005_status']=='non_target' for n in range(41,49)),'classification status mismatch')
    require(all(byline[n]['r005_status']=='blocked' for n in [15,31,130]),'fallback status mismatch')
    print('PASS: 8 IsVanilla classification-only source literals vs 3 StableId/CleanKey fallback literals')
    print('PASS: upstream DisplayName/localization/TMP fallback and consumers, F12 dynamic Rename, addon ID guard/cache')
    print('LIMIT: static source audit only; no live game display, GUI refresh, or C# compiler execution')
if __name__=='__main__': main()
