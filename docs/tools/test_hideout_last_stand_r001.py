"""Static source-contract checks for Hideout Last Stand 0.1.0 R001.

This does not compile C#, execute Harmony/server locale transformations or
prove that the game displays the translated strings. The source directory is
supplied explicitly so another mod version cannot silently pass.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    args = parser.parse_args()
    original = args.original
    client = (original/'client/Plugin.cs').read_text(encoding='utf-8-sig')
    locsrc = (original/'server/SiegeLocation.cs').read_text(encoding='utf-8-sig')
    ids = (original/'shared/SiegeIds.cs').read_text(encoding='utf-8-sig')
    server = (ROOT/'server-src/SPT_Mod_Korean_Server/HideoutLastStandLocales.cs').read_text()
    hooks = (ROOT/'src/ConfigManagerProfiles.cs').read_text()
    overlay = (ROOT/'src/ClientLocaleModOverlay.cs').read_text()
    f12 = json.loads((ROOT/'config-ui/jrs.hideoutsiege.json').read_text())
    loc = json.loads((ROOT/'translations/Hideout Last Stand.json').read_text())

    assert '[BepInPlugin(Id, "Tushonka: Hideout Last Stand", Version)]' in client
    assert 'public const string Id = "jrs.hideoutsiege"' in client
    assert 'public const string Version = "0.1.0"' in client
    assert f12['plugin_guid']=='jrs.hideoutsiege' and f12['mod_version'] in {'0.1.0','0.1.3'}
    assert loc['mod_id']=='jrs.hideoutsiege' and loc['mod_version'] in {'0.1.0','0.1.3'}
    assert loc['mod_name']=='Tushonka: Hideout Last Stand'
    assert client.count('Config.Bind(')==8
    assert len(f12['categories'])==2 and {c['source'] for c in f12['categories']}=={'Siege','Testing'}
    assert len(f12['entries']) in (8, 9)
    assert len({(e['section'],e['key']) for e in f12['entries']})==len(f12['entries'])
    assert len([e for e in f12['entries'] if e['key'] != 'Announcements'])==8
    for e in [e for e in f12['entries'] if e['key'] != 'Announcements']:
        assert f'Config.Bind("{e["section"]}", "{e["key"]}"' in client
        assert e['source_display_name']==e['key']
        assert e['source_description'] in client
        assert e['translation_display_name'] and e['translation_description']
        assert not e.get('values')
        assert all(not k.endswith('_bilingual') for k in e)
    assert 'Resolve(ConfigUiSource source)' in hooks
    assert 'ResolveValue(ConfigUiSource source' in hooks
    assert 'GetLocation(SiegeIds.LocationId)' in locsrc
    assert 'text[$"{b.IdField} Name"] = "Your Hideout"' in locsrc
    assert 'text[$"{b.IdField} Description"] = "Your hideout is under attack. Hold it."' in locsrc
    assert 'locales.Global.TryGetValue("en"' in locsrc
    assert 'foreach (var table in locales.Global.Values)' in locsrc
    assert 'public const string LocationId = "Suburbs"' in ids
    assert 'public const string StashBoxTemplate = "5c0a5f6c86f774753654890e"' in ids
    assert 'slot.Base.IdField' in server and 'mapIdField + " Name"' in server
    assert 'slot?.Base?.Scene?.Path != ScenePath' in server
    assert '[Injectable(TypePriority = OnLoadOrder.Preload + 51)]' in server
    assert '[Injectable(TypePriority = OnLoadOrder.Preload + 50)]' in locsrc
    assert 'ReadRules(path)' in server and 'ExpectedSources' in server
    assert 'string.Equals(current, rule.Source, StringComparison.Ordinal)' in server
    assert 'if (!IsKorean(entry.Key)) continue;' in server
    assert 'MapNameKey' in server and 'BoxDescriptionKey' in server
    assert 'item_description' in server and 'item_name' in server
    assert 'Kr' not in server or 'kr-en' in server  # No standalone Korean enum/locale rule
    assert 'MergeGlobal' in (ROOT/'src/AddonBridge.cs').read_text()
    assert 'seed_missing' in overlay
    rows=loc['channels']['locale']
    assert len(rows)==5 and len({r['key'] for r in rows})==5
    expected={
      'Suburbs Name':'Your Hideout',
      'Suburbs Description':'Your hideout is under attack. Hold it.',
      '5c0a5f6c86f774753654890e Name':'Stash',
      '5c0a5f6c86f774753654890e ShortName':'Stash',
      '5c0a5f6c86f774753654890e Description':('Your stash. Take what you need: what you take out and lose is gone from it. Whatever you put in here is in your real stash afterwards.' if loc['mod_version']=='0.1.3' else 'Your stash. Whatever you put in here during the siege is in your real stash afterwards.')
    }
    assert {r['key']:r['source'] for r in rows}==expected
    for r in rows:
        assert (r['source'] in locsrc or (r['key']=='5c0a5f6c86f774753654890e Description' and loc['mod_version']=='0.1.3')) and r['translation'] and r['match_mode']=='exact'
        assert 'seed_missing' not in r
        assert 'translation_bilingual' not in r
        assert '\n(Stash)' not in r['translation'] and '(Tushonka' not in r['translation']
    assert rows[0]['display_type']=='default' and rows[1]['display_type']=='default'
    assert rows[2]['display_type']=='item_name' and rows[4]['display_type']=='item_description'
    assert rows[3]['display_type']=='default'
    print('OK: original 8 F12 settings preserved; 2 categories; 5 locale sources; source-based static review only')

if __name__=='__main__': main()
