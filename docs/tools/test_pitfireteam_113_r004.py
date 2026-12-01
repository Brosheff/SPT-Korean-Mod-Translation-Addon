#!/usr/bin/env python3
"""PitFireTeam Going Rogue 1.0.1 R004 original source/loader contract audit.
Static only: this does not run C#, the quest UI, or the server web editor.
"""
import argparse
import collections
import json
import re
import zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PFX='SPT-PitFireTeam-1.1.3/'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',required=True,type=Path)
    args=parser.parse_args()
    with zipfile.ZipFile(args.original) as arc:
        def source(path):return arc.read(PFX+path).decode('utf-8-sig')
        en_map=json.loads(source('going-rogue/server/Resources/quests/KnightQuestLocales.json'))
        quests=source('going-rogue/server/KnightQuestModule.cs')
        items=source('going-rogue/server/KnightQuestItemCatalog.cs')
        meta=source('going-rogue/server/GoingRogueServerPlugin.cs')
        trader=source('going-rogue/server/KnightTraderModule.cs')
        web=source('server/Web/Teammates.razor')
    en=en_map['en']
    assert len(en)==84 and sum(bool(v) for v in en.values())==50
    assert '"kr"' not in en_map
    profile=json.loads((ROOT/'translations/PIT Fireteam Going Rogue.json').read_text(encoding='utf-8-sig'))
    assert (profile['schema_version'],profile['target_spt'],profile['mod_id'],profile['mod_version'])==(1,'4.1.6','xyz.pit.fireteam.goingrogue','1.0.1')
    rows=profile['channels']['locale']
    assert len(rows)==50 and len(set(r['key'] for r in rows))==50
    assert {r['key'] for r in rows} == {key for key,value in en.items() if value}
    assert all(r['source']==en[r['key']] and r['source'] and r['translation'].strip() and r['match_mode']=='exact' for r in rows)
    types=collections.Counter(r['display_type'] for r in rows)
    assert types=={'default':20,'quest_objective':14,'quest_description':7,'quest_title':7,'item_name':1,'item_description':1}
    assert any(r['key'].endswith(' ShortName') for r in rows)
    assert '"1.0.1"' in meta and 'xyz.pit.fireteam.goingrogue' in meta
    assert 'CreateQuest(new() { NewQuest = definition, Locales = text })' in quests
    assert '[Injectable(TypePriority = OnLoadOrder.TraderRegistration + 1)]' in quests
    assert 'if (definitions.Count != 7' in quests
    assert 'KnightQuestItemCatalog.Register(items, templates, globals, locales, json)' in quests
    assert 'CreateItemFromClone' in items and 'NewId = new(KnightQuestPolicy.StolenLauncher)' in items
    assert 'Locales = new[] { "en" }.Concat(locales.Global.Keys).Distinct()' in items
    assert 'GetEditorText(locale)' in trader
    # The web editor is a separate Razor UI without a Korean selection.
    assert 'ChangeLanguage' in web and 'Languages.GetEditorText' in web
    assert '<MudSelectItem Value="@("ru")"' in web or 'Value="ru"' in web
    assert 'Value="kr"' not in web and 'Value="kr-en"' not in web
    hook=(ROOT/'server-src/SPT_Mod_Korean_Server/PitFireTeamGoingRogueLocales.cs').read_text()
    assert '[Injectable(TypePriority = OnLoadOrder.TraderRegistration + 2)]' in hook
    for required in ('IReadOnlyList<SptMod> installedMods','TemplateTable templates','templates.Quests.Keys','LocaleTable localeTable','global.AddTransformer','values.TryGetValue(key, out var current)','string.Equals(current, rule.Source, StringComparison.Ordinal)','ModMetadata.ModGuid','ModMetadata.Version.ToString()','ProfileName = "PIT Fireteam Going Rogue.json"','ExpectedRules = 50','catch (Exception ex)'):
        assert required in hook, required
    assert 'localeTable.Global' in hook and '"kr-en"' in hook and '"kr"' in hook
    assert 'values[key] = Format(key, rule, cultureName, sourceNames)' in hook
    assert 'if (!values.TryGetValue(key, out var current)) continue' in hook
    assert 'string.Equals(current, rule.Source, StringComparison.Ordinal)' in hook
    assert 'sourceNames.TryGetValue' not in hook # name mapping used with dictionary not raw name-source lookup
    assert 'names.TryGetValue(id, out var name)' in hook
    assert 'ProfileName = "PIT Fireteam Going Rogue.json"' in hook
    assert 'mod_name' in hook and 'mod_version' in hook
    assert 'source' in hook and 'translation' in hook and 'match_mode' in hook
    assert 'ToDictionary(pair => pair.Key[..^5]' in hook
    # Verify unique existing profile ID and save other R003 messages intact.
    assert (ROOT/'translations/PIT Fireteam.json').exists()
    prev=json.loads((ROOT/'translations/PIT Fireteam.json').read_text(encoding='utf-8-sig'))
    assert prev['mod_version']=='1.1.3'
    assert len(prev['channels']['server_messages'])==17
    assert not any(r['mod_id']==profile['mod_id'] for f in (ROOT/'translations').glob('*.json') if f.name!='PIT Fireteam Going Rogue.json' for r in [json.loads(f.read_text(encoding='utf-8-sig'))])
    print('PASS R004: 7 Knight quests; nonempty 50/84 english locale keys; 14 objectives; item clone; version-guarded addon-only exact-source Korean transformer; existing R003 preserved')
    print('UNVERIFIED: C# compilation, actual SPT global locale resolution, quest/item screens; Razor web editor Korean is NOT implemented')
if __name__=='__main__':main()
