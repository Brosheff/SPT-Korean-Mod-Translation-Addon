"""GamblerTrader 2.0.1 R008 source-origin reverse audit (static, not SPT runtime).

Independently inventories the supplied upstream files, derives the locale candidate
keys from the item/trader registration methods and source JSON, replays upstream
DescEvaluation for the default config, and compares with ALL addon rows. This
intentionally does not assert that an unavailable CustomItemService/Unity client
actually exposes those keys or that the SPT locale merge runs on them.
"""
from __future__ import annotations
import argparse
import collections
import csv
import hashlib
import json
import re
from pathlib import Path
import json5

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'translations/SPT-GamblerTrader.json'
REFERENCE = ROOT / 'docs/reference-data/SPT-GamblerTrader-2.0.1'
LEDGER = ROOT / 'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md'
CSV = ROOT / 'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv'
SOURCES = ROOT / 'src'
DESCRIPTION = 'Welcome warrior! I have many loot boxes for sale if you wish to try your luck.'
FIELDS = ['FullName','FirstName','Nickname','Location','Description']
ODDS_MARKER = re.compile(r'\{([^{}]+)\}')
NUMBER_ROW = re.compile(r'\A(.+? - )([+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)(%?)\Z')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def evaluate(item_desc: str, odds: list, progressive: bool):
    """Independent literal traversal of source's per-placeholder progressive indexing."""
    offsets = {}
    result = []
    matches = []
    cursor = 0
    while cursor < len(item_desc):
        if item_desc[cursor] != '{':
            result.append(item_desc[cursor]);cursor += 1; continue
        end = item_desc.find('}', cursor)
        if end < 0:
            result.append(item_desc[cursor]);cursor += 1;continue
        key = item_desc[cursor+1:end]
        pos = offsets.get(key, 0)
        if pos >= len(odds) or not isinstance(odds[pos], dict) or odds[pos].get(key) is None:
            result.append(item_desc[cursor:end+1]);cursor=end+1;continue
        val = odds[pos][key]
        assert isinstance(val,(float,int)) and not isinstance(val,bool)
        value = format(val,'.15g')
        result.append(value)
        matches.append(dict(placeholder=key, level=pos+1, value=value))
        if progressive: offsets[key] = (pos+1) % len(odds)
        cursor = end+1
    return ''.join(result), matches


def assert_source(code: str, *snippets):
    for snippet in snippets:
        assert snippet in code, f'Expected upstream path or addon guard missing: {snippet}'


def output_for(source,translation,name,kind,culture,mod):
    if culture == 'en':return source
    if kind=='Name':
        return translation if culture=='kr' or translation==source else translation+'\n('+source+')'
    if kind=='ShortName':return translation
    return '['+name+']\n'+translation.rstrip()+'\n('+mod+')'


def main(upstream:Path, archive:Path, report:Path):
    upstream=upstream.resolve();report=report.resolve()
    assert upstream.is_dir(), 'Original mod source folder not found'
    actual = {str(f.relative_to(upstream)):sha(f.read_bytes()) for f in upstream.rglob('*') if f.is_file()}
    assert len(actual)==24, ('Original source files changed',len(actual))
    assert len([k for k in actual if k.endswith('.cs')])==17
    mirrors={str(f.relative_to(REFERENCE)):sha(f.read_bytes()) for f in REFERENCE.rglob('*') if f.is_file()}
    assert all(actual.get(k)==v for k,v in mirrors.items()), 'Source snapshot mirror mismatch'
    assert {'config/config.jsonc','lootbox-data/LootBoxInfo.json'} <= set(mirrors)

    original_files=['ModMetadata.cs','GamblerTrader.cs','AddCustomTraderHelper.cs','LootBoxInfo.cs','ItemCreator.cs']
    source_code={f:(upstream/f).read_text(encoding='utf-8-sig') for f in original_files}
    assert_source(source_code['ModMetadata.cs'], 'new("2.0.1")','com.hood.gamblertrader', 'com.wtt.contentbackport')
    assert_source(source_code['GamblerTrader.cs'], 'AddTraderToLocales(traderBase, "Gambler", "'+DESCRIPTION+'")', 'lootBoxInfo.DescEvaluation(config, gamblerData)', 'itemCreator.BuildItems(customItemService)', 'new GamblerOpenRandomLootContainerPatch().Enable()', 'RefreshTraderAssort()')
    assert_source(source_code['AddCustomTraderHelper.cs'], 'var locales = localeTable.Global;', 'localeKvP.AddTransformer', 'lazyloadedLocaleData.Add($"{newTraderId} FullName"', 'lazyloadedLocaleData.Add($"{newTraderId} FirstName"', 'lazyloadedLocaleData.Add($"{newTraderId} Nickname"', 'lazyloadedLocaleData.Add($"{newTraderId} Location"', 'lazyloadedLocaleData.Add($"{newTraderId} Description"')
    assert_source(source_code['ItemCreator.cs'], 'if(!itemConfig.enable) continue;', 'NewId = props._id', '"en",', 'Name = props.name', 'ShortName = props.shortName', 'Description = props.desc', 'customItemService.CreateItemFromClone(newItem)')
    assert_source(source_code['LootBoxInfo.cs'], 'public void DescEvaluation', 'placeholderIndexMap', 'if (isProgressive)', 'Items[container._name].desc = result.ToString()')
    overlay=(SOURCES/'ClientLocaleModOverlay.cs').read_text(encoding='utf8')
    bridge=(SOURCES/'AddonBridge.cs').read_text(encoding='utf8')
    odds_adapter=(SOURCES/'GamblerTraderOddsLocale.cs').read_text(encoding='utf8')
    format_code=(SOURCES/'LocaleDisplayRules.cs').read_text(encoding='utf8')
    assert_source(bridge, 'var bytes = File.ReadAllBytes(Path.Combine(originalRoot, "locales/4.1.5/en.json"))', 'overlay.Apply(__0, raw, result, count, english)')
    assert_source(overlay, 'ExpandLocaleTargets(entries, raw, result)', 'candidates.Any(e => (bool)e["seed_missing"])', 'english.TryGetValue(key, out var actualEnglish)', 'GamblerTraderOddsLocale.TryRender(body, source, (string)e["translation"], out var koreanOdds)', 'if (presentInRaw && result.TryGetValue(key, out var mergedValue)', 'LocaleDisplayRules.Select(')
    assert_source(odds_adapter, 'internal static bool TryRender', 'RegexOptions.CultureInvariant', 'string.Equals(source.Groups["label"].Value, live.Groups["label"].Value', 'string.Equals(source.Groups["unit"].Value, live.Groups["unit"].Value')
    assert_source(format_code, 'if (displayType == ItemDescription', 'var header = "[" + itemNameSource.Trim() + "]\\n"', 'var credit = "\\n(" + modName.Trim() + ")"')

    base=json.loads((upstream/'db/base.json').read_text(encoding='utf8'))
    items=json.loads((upstream/'lootbox-data/LootBoxInfo.json').read_text(encoding='utf8'))['Items']
    config=json5.loads((upstream/'config/config.jsonc').read_text(encoding='utf8'))['Items']
    assert len(items)==129
    prof=json.loads(PROFILE.read_text(encoding='utf8'))
    assert prof['mod_id']=='com.hood.gamblertrader' and prof['mod_version']=='2.0.1' and prof['target_spt']=='4.1.6'
    rows=prof['channels']['locale']
    assert len(rows)==392, len(rows)
    row_index=collections.defaultdict(list)
    for row in rows:row_index[row['key']].append(row)
    assert len(row_index)==392 and all(len(x)==1 for x in row_index.values()), 'Missing/duplicate keys'
    trader=base['_id']; expected={}
    values=[base['name'],'Gambler',base['nickname'],base['location'],DESCRIPTION]
    for field,value in zip(FIELDS,values):
        expected[trader+' '+field]=(value,'trader',None)
    box_cases=[]; active=dynamic=progressive=placeholders=0
    for number,(config_id,obj) in enumerate(items.items(),1):
        assert config_id in config and obj['_name']==config_id
        settings=config[config_id]; active+=bool(settings['enable']);progressive+=bool(settings.get('progressive'))
        raw=obj['desc']; odds=settings.get('odds') or []
        body,events=evaluate(raw,odds,bool(settings.get('progressive'))) if odds else (raw,[])
        assert '{' not in body, (config_id,'unexpanded placeholder')
        tokens=ODDS_MARKER.findall(raw)
        assert len(events)==len(tokens)
        placeholders+=len(events)
        dynamic+=bool(events)
        ident=obj['_id']; assert re.fullmatch(r'[0-9a-f]{24}',ident)
        expected[ident+' Name']=(obj['name'],'Name',obj['name'])
        expected[ident+' ShortName']=(obj['shortName'],'ShortName',obj['name'])
        expected[ident+' Description']=(body,'Description',obj['name'])
        desc=rows and row_index[ident+' Description'][0]
        assert len(desc['source'].split('\n'))==len(desc['translation'].split('\n')),(config_id,'line count')
        count=0
        for en,kr in zip(desc['source'].split('\n'),desc['translation'].split('\n')):
            m=NUMBER_ROW.fullmatch(en)
            if m:
                n=NUMBER_ROW.fullmatch(kr)
                assert n and m.group(2)==n.group(2) and m.group(3)==n.group(3),(config_id,'numeric mismatch')
                count+=1
        assert count==len(events),(config_id, 'odds row mismatch')
        box_cases.append(dict(index=number, config_key=config_id, id=ident, enabled=settings['enable'], progressive=settings.get('progressive',False), origin_desc_sha256=sha(raw.encode()), source_desc_sha256=sha(body.encode()), odds_placeholders=len(events), name_source=obj['name']))
    assert set(row_index)==set(expected), 'Upstream output not fully represented or unexpected profile keys'
    check_count=0
    display_hashes={}
    for key,(source,kind,name) in expected.items():
        row=row_index[key][0]
        assert row['source']==source, ('source mismatch',key)
        assert row['translation'], ('missing translation',key)
        assert row.get('match_mode')=='exact'
        if kind=='trader':
            assert row.get('display_type')=='default' and not row.get('seed_missing',False)
            continue
        assert row['display_type']=={'Name':'item_name','ShortName':'default','Description':'item_description'}[kind],key
        assert row.get('seed_missing') is True
        assert not row.get('source_variants') and not row.get('source_alternatives')
        assert 'translation_bilingual' not in row
        if kind=='Name':assert '\n('+source+')' not in row['translation']
        if kind=='Description':
            assert not row['translation'].rstrip().endswith('\n('+prof['mod_name']+')')
            assert not row['translation'].startswith('['+name+']\n')
        for culture in ('kr','kr-en','en'):
            rendered=output_for(row['source'],row['translation'],name,kind,culture,prof['mod_name'])
            # Only the expected strings are modeled; runtime keys and formatting are not being executed.
            assert rendered
            check_count+=1
            display_hashes[f'{key}:{culture}']=sha(rendered.encode('utf8'))
    assert active==120 and progressive==46 and dynamic==119 and placeholders==785
    with open(CSV,encoding='utf-8-sig',newline='') as fh:
        matches=[r for r in csv.DictReader(fh) if r['filename']=='SPT-GamblerTrader.json' and r['profile_id']=='com.hood.gamblertrader']
    assert len(matches)==1 and matches[0]['version']=='2.0.1'
    assert matches[0]['archive']=='SPT-GamblerTrader-2.0.1.zip'
    assert matches[0]['source_archive_sha256']==sha(archive.read_bytes())
    assert 'SPT-GamblerTrader.json' in LEDGER.read_text(encoding='utf8')
    bundles=json.loads((upstream/'bundles.json').read_text(encoding='utf8'))['manifest']
    assert len(bundles)==28
    missing_bundle_files=[b['key'] for b in bundles if not (upstream/b['key']).is_file()]
    assert len(missing_bundle_files)==28
    result={
        'scope':'R008 independent original-data source reverse audit; Python models, NOT executed C# or SPT',
        'original_file_sha256':actual, 'original_file_count':len(actual), 'source_cs_files':17,
        'register_routes':{'trader':'GamblerTrader.OnLoadAsync -> AddTraderToLocales -> LocaleTable.Global transformer -> AddonBridge.AfterMerge -> ClientLocaleModOverlay.Apply',
          'item':'GamblerTrader.OnLoadAsync -> LootBoxInfo.DescEvaluation -> ItemCreator.BuildItems -> CustomItemService.CreateItemFromClone(en only) -> [external locale registration and client display unknown]',
          'odds':'LootBoxInfo.DescEvaluation -> supplied en Description -> ClientLocaleModOverlay.Apply -> GamblerTraderOddsLocale.TryRender for numeric-only changes',
          'loot':'GamblerOpenRandomLootContainerPatch -> Gamble.NewGamble -> inventory game APIs; no new user-facing text confirmed in supplied sources'},
        'counts':{'trader_rows':5,'items':len(items),'active':active,'inactive':len(items)-active,'dynamic':dynamic,'static':len(items)-dynamic,'progressive':progressive,'odds_placeholders':placeholders,'item_fields':len(items)*3,'profile_rows':len(rows),'expected_output_model_checks':check_count},
        'original_row_order':box_cases, 'expected_display_sha256':display_hashes,
        'source_only_not_user_ui':'server logger/debug/error strings and internal IDs not classified as player-facing text without evidence of UI consumption',
        'unresolved':[
          'CustomItemService implementation and its per-culture locale key creation not supplied',
          'SPT server final en/kr/kr-en locale snapshots and ClientLocaleBundle.MergeGlobal runtime inputs not supplied',
          'seed_missing route when raw key AND original 4.1.5 English parent key are absent cannot seed, per source; actual occurrence unconfirmed',
          'actual .NET language-specific Double.ToString culture and C# runtime TryRender not executed',
          '28 referenced bundles, trader avatar asset, game UI/locale consumer not supplied',
          'source inventory 1,339 broad extraction candidates still require individual classification; original file hash comparison is not complete human semantic audit',
          'SPT live behavior and installation package not tested'
        ],
        'missing_bundle_files':missing_bundle_files,
        'version_csv':{'filename':matches[0]['filename'],'profile_id':matches[0]['profile_id'],'version':matches[0]['version'],'archive':matches[0]['archive'],'checked_on':matches[0]['checked_on']}
    }
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('PASS: original',len(actual),'files (17 C#), profile',len(rows),'rows, 129 boxes, 785 odds, 1161 item display-model cases; route and version guards')
    print('NOTE: external CustomItemService, C# compile and SPT game not tested')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--original',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    a=p.parse_args();main(a.original,a.archive,a.report)
