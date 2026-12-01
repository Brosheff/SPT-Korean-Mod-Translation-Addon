#!/usr/bin/env python3
"""GEN-12 1.1.1 R003 static source→profile/offer/compatibility regression.

Does not execute SOCOM Core, WTT runtime, SPT or client UI. Mutations are in-memory.
"""
import argparse
import copy
import csv
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE_PATH = ROOT / 'translations/SOCOM x MSGA GEN-12 Expansion.json'
REC = ROOT / 'docs/records/work-history/SocomMSGAGen12-1.1.1'
PREFIX = 'SocomMSGAGen12-1.1.1/GEN12/source/'
SUB = 'Resources/db/'
FIELDS = [('Name','name','item_name'),('ShortName','shortName','default'),('Description','description','item_description')]
HEX24 = re.compile(r'^[a-f0-9]{24}$')

def load_zip(p):
    with zipfile.ZipFile(p) as z:
        bad=z.testzip()
        assert bad is None, f'bad ZIP member {bad}'
        items=json.loads(z.read(PREFIX+SUB+'CustomItems/gen12_socom_clones.json'))
        offers=json.loads(z.read(PREFIX+SUB+'TraderSOCOM/additional_offers.json'))
        code={Path(n).name:z.read(n).decode('utf-8-sig') for n in z.namelist() if n.startswith(PREFIX) and n.endswith('.cs') and '/Resources/' not in n}
    return items,offers,code

def check(items,offers,code,profile,other_profiles=None):
    assert len(items)==28 and all(HEX24.fullmatch(k) for k in items), '28 GEN-12 templates and IDs'
    assert (profile['schema_version'],profile['target_spt'],profile['mod_version'],profile['mod_id']) == (1,'4.1.6','1.1.1','com.socom.expansion.msga.gen12')
    assert set(profile['channels']) == {'locale'}, 'unexpected channel'
    rows=profile['channels']['locale']
    expect=[(key+' '+field,key,ename,display) for key in items for field,ename,display in FIELDS]
    assert len(rows)==84 and [r['key'] for r in rows] == [x[0] for x in expect], 'locale coverage'
    mode='exact'
    for r,(full,id,ef,display) in zip(rows,expect):
        assert r['source']==items[id]['locales']['en'][ef], 'source differs '+full
        assert isinstance(r['translation'],str) and r['translation'].strip(), 'empty translation '+full
        assert r.get('display_type', 'default')==display, 'display type '+full
        if 'match_mode' in r: mode = r['match_mode']
        assert mode=='item_decorated', 'match_mode '+full
        assert 'translation_bilingual' not in r and 'source_variants' not in r
        assert not (r['translation'].startswith('[') and ef=='description'), 'manually decorated description'
        assert '\n('+r['source']+')' not in r['translation'], 'manual bilingual'
        if ef=='description':
            assert r['translation'].endswith('니다.'), 'description form '+full
        if ef=='name':
            assert id+' ShortName' in {a['key'] for a in rows}
    assert len({r['key'] for r in rows})==84
    # Preserve R001/R002 wording and prior meaning-review decisions exactly; R003 is a data-free audit.
    with (REC/'R001/review_15_items.csv').open(encoding='utf-8-sig',newline='') as f:
        r001=list(csv.DictReader(f))
    with (REC/'R002/review_13_items.csv').open(encoding='utf-8-sig',newline='') as f:
        r002=list(csv.DictReader(f))
    assert len(r001)==45 and len(r002)==39
    r001_map={r['item_id']+' '+r['field']:(r['version_1_1_1_source'],r['r001_translation']) for r in r001}
    r002_map={r['key']:(r['source'],r['translation']) for r in r002}
    assert set(r001_map)|set(r002_map)=={r['key'] for r in rows}
    for r in rows:
        expected=(r001_map|r002_map)[r['key']]
        assert (r['source'],r['translation']) == expected, 'prior content changed '+r['key']
    assert sum(r['source']==r['translation'] for r in rows)==10
    # An individual offer must be fully joined by ID across item, barter and trader loyalty.
    assert set(offers)=={'items','barter_scheme','loyal_level_items'}
    offeritems=offers['items']; scheme=offers['barter_scheme']; loyalty=offers['loyal_level_items']
    sold=[x['_tpl'] for x in offeritems]
    assert len(sold)==26 and len(set(sold))==26, 'offer count or duplicate'
    assert all(x['_id']==x['_tpl'] and x['parentId']=='hideout' and x['slotId']=='hideout' for x in offeritems), 'offer identity/hierarchy'
    assert set(sold)==set(scheme)==set(loyalty), 'barter/loyalty missing or extra ID'
    assert set(sold).issubset(items), 'offer not defined by mod'
    unsold=set(items)-set(sold)
    assert unsold=={'6a18f1e04e75b912c237aa2c','9ceef09b3f1c4faa8b410214'}, 'intentional two unsold handguards'
    for id in sold:
        assert isinstance(loyalty[id],int) and 1 <= loyalty[id] <= 4, 'invalid loyalty '+id
        for alternative in scheme[id]:
            assert alternative and all(entry['_tpl']=='5449016a4bdc2d6f028b456f' and isinstance(entry['count'], (int,float)) and entry['count']>0 for entry in alternative), 'invalid currency/cost '+id
    # Original source calls the services: don't infer registration from JSON filename alone.
    mod=code['Mod.cs']; assert 'CreateCustomItems(Assembly.GetExecutingAssembly())' in mod
    assert 'SocomTraderOffers.Register(Assembly.GetExecutingAssembly())' in mod
    assert 'OnLoadOrder.Preload + 8' in mod and 'OnLoadOrder.TraderRegistration + 2' in mod
    assert 'Gen12StandardCompatibility' in code['Gen12StandardCompatibility.cs']
    assert 'Gen12ChevronFilterCompatibility' in code['Gen12ChevronFilterCompatibility.cs']
    assert 'Gen12PlayerResponse.Rewrite(originalJson)' in code['Gen12PlayerCompatibility.cs']
    assert 'return original;' in code['Gen12PlayerCompatibility.cs'], 'response fail-safe not present'
    assert 'Copy all non-target items and envelope fields verbatim' in code['Gen12PlayerResponse.cs']
    # Cross-mod collision: a different translation profile cannot claim GEN-12 item locale keys.
    if other_profiles is not None:
        keys={r['key'] for r in rows}
        for p in other_profiles:
            if p==PROFILE_PATH:continue
            j=json.loads(p.read_text(encoding='utf-8-sig'))
            for x in j.get('channels',{}).get('locale',[]):
                assert x['key'] not in keys, f'duplicate GEN12 locale key in {p}: {x["key"]}'
    return {'items':len(items),'fields':len(rows),'sold':len(sold),'not_sold':len(unsold),'source_kept':10,'translated':74,
            'code_files':len(code), 'external_dependency_boundary':'SocomTraderOffers.Register/WTT runtime (not executed)'}

def negative_tests(items, offers, code, profile):
    rejected=[]
    def reject(label,kind,mutation):
        inp={'items':copy.deepcopy(items),'offers':copy.deepcopy(offers),'code':copy.deepcopy(code),'profile':copy.deepcopy(profile)}
        mutation(inp[kind]);
        try:check(inp['items'],inp['offers'],inp['code'],inp['profile'])
        except AssertionError:
            rejected.append(label);return
        raise AssertionError('FAILED to detect '+label)
    reject('removed translation row','profile',lambda x:x['channels']['locale'].pop())
    reject('wrong English source','profile',lambda x:x['channels']['locale'][0].update(source='old release source'))
    reject('mutated Korean description','profile',lambda x:x['channels']['locale'][2].update(translation='임의 수정입니다.'))
    reject('broken display type','profile',lambda x:x['channels']['locale'][0].update(display_type='default'))
    reject('lost inherited match_mode','profile',lambda x:x['channels']['locale'][0].update(match_mode='exact'))
    reject('duplicate offer','offers',lambda x:x['items'].append(copy.deepcopy(x['items'][0])))
    reject('unknown offer ID','offers',lambda x:x['items'][0].update(_id='f'*24,_tpl='f'*24))
    reject('missing barter entry','offers',lambda x:x['barter_scheme'].pop(next(iter(x['barter_scheme']))))
    reject('missing loyalty entry','offers',lambda x:x['loyal_level_items'].pop(next(iter(x['loyal_level_items']))))
    reject('incorrect currency','offers',lambda x:next(iter(x['barter_scheme'].values()))[0][0].update(_tpl='f'*24))
    reject('negative price','offers',lambda x:next(iter(x['barter_scheme'].values()))[0][0].update(count=-1))
    reject('missing WTT registration','code',lambda x:x.__setitem__('Mod.cs',x['Mod.cs'].replace('CreateCustomItems(Assembly.GetExecutingAssembly())','CreateCustomItems(null)')))
    reject('missing SOCOM Core registration','code',lambda x:x.__setitem__('Mod.cs',x['Mod.cs'].replace('SocomTraderOffers.Register(Assembly.GetExecutingAssembly())','SocomTraderOffers.Register(null)')))
    reject('missing runtime fall-back','code',lambda x:x.__setitem__('Gen12PlayerCompatibility.cs',x['Gen12PlayerCompatibility.cs'].replace('return original;', 'throw;')))
    return rejected

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--original',required=True);p.add_argument('--json-report')
    args=p.parse_args(); items,offers,code=load_zip(args.original)
    profile=json.loads(PROFILE_PATH.read_text(encoding='utf-8-sig'))
    result=check(items,offers,code,profile,list((ROOT/'translations').glob('*.json')))
    bad=negative_tests(items,offers,code,profile)
    result['negative_tests']=bad
    print('PASS GEN12 1.1.1 R003 STATIC', json.dumps(result,ensure_ascii=False))
    if args.json_report:
        out=Path(args.json_report)
        assert out.is_relative_to(ROOT/'docs/records'), 'report may only reside in docs/records'
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
