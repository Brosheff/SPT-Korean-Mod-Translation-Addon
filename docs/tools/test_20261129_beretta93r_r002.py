#!/usr/bin/env python3
"""Beretta 93R 1.1.3 R002: original preset/locale, Peacekeeper, slot-filter audit.

Run: python -B docs/tools/test_20261129_beretta93r_r002.py --original /path/93R-Migration-r4-1-6.zip --baseline /path/Beretta93R-R001.zip
Static contract test; does not prove SPT runtime behavior or that a preset title appears.
"""
import argparse
import copy
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PROFILE = 'translations/93R Migration.json'
PREFIX = '93r-migration/'
AUTO = '65f6ebe432bcdc33bef6bc13'
STOCK = '65f6ebf8be47381f6d559201'
WEAPON = '668c6ff6f33192aa270aa53a'
PLATES = {'3293f0a8287d4ab48682b517': '69bdb41d2e4518999108ae92',
          '727645411b11fbde71515ecb': '616442e4faa1272e43152193'}
DOLLARS = '5696686a4bdc2da3298b456a'
FIELDS = {'Name':'name','ShortName':'shortName','Description':'description'}


def errors(doc):
    p, old, templates, presets, trader, code, integration, metadata = (
        doc['profile'],doc['baseline'],doc['templates'],doc['presets'],
        doc['trader'],doc['code'],doc['integration'],doc['metadata'])
    err=[]
    def check(ok, message):
        if not ok: err.append(message)
    check(p == old, 'R001 translation profile altered during R002 audit')
    check(p.get('mod_version') == '1.1.3' and p.get('mod_id') == 'source3.93r_migration', 'profile version/id changed')
    loc=p.get('channels',{}).get('locale',[])
    bykey={row.get('key'):row for row in loc}
    check(len(templates)==10 and len(loc)==30 and len(bykey)==30,'10 items/30 locale keys lost or duplicated')
    for item_id, item in templates.items():
        for field, token in FIELDS.items():
            key=f'{item_id} {field}'
            check(key in bykey and bykey[key].get('source')==item['locales']['en'][token], f'locale source drift {key}')
    check('new("1.1.3")' in metadata and 'com.zincropes.beretta93r' in metadata and 'new("~4.1.6")' in metadata,
          'metadata version/GUID/SPT drift')
    check(set(presets)=={AUTO,STOCK},'preset ID set changed')
    for pid,name,mode,expected_count in ((AUTO,'M93R Auto 9',True,5),(STOCK,'M93R Stock',False,3)):
        obj=presets.get(pid,{})
        check(obj.get('_name')==name and obj.get('_changeWeaponName') is mode and len(obj.get('_items',[]))==expected_count,
              f'preset properties changed {pid}')
        items=obj.get('_items',[])
        ids={x['_id'] for x in items}
        roots=[x for x in items if 'parentId' not in x]
        check(len(roots)==1 and roots[0]['_tpl']==WEAPON and roots[0]['_id']==obj.get('_parent'),
              f'preset weapon root incorrect {pid}')
        check(len(ids)==len(items) and all(x.get('parentId') in ids for x in items if 'parentId' in x),
              f'preset parent reference incorrect {pid}')
        check(all(x['_tpl'] in templates or x['_tpl'].startswith(('5cad','676176')) for x in items),
              f'preset custom/base item reference unexpected {pid}')
    # The custom importer writes the bare Auto 9 locale ID into EN only. Do not
    # infer that the KR merged dictionaries contain that bare key or that the
    # preset _name is a public locale entry without runtime evidence.
    check('localeTable.Global.TryGetValue("en", out var english)' in code and
          'english.AddTransformer(data =>' in code and 'data[Auto9PresetId] = "Auto 9";' in code,
          'Auto 9 English-only transformer changed')
    check('RegisterPresetLocale(localeTable);' in code and 'RegisterPresets(globalTable, templateTable.Items, presets, jsonUtil)' in code,
          'preset registration or locale call changed')
    check('OnLoadOrder.Preload + 1' in code and 'OnLoadOrder.Preload + 2' in code and 'OnLoadOrder.PostLoad + 2' in code,
          'load order changed')
    check('TraderIntegration.Register(tradersTable, items, traderData, jsonUtil)' in code and
          'PeacekeeperId = new("5935c25fb3acc3127c3d8cd9")' in integration,
          'Peacekeeper registration route changed')
    entries=trader.get('items',[])
    ids=[i['_id'] for i in entries]; index={i['_id']:i for i in entries}
    roots=[i for i in entries if i.get('parentId')==i.get('slotId')=='hideout']
    rootids={i['_id'] for i in roots}
    schemes=trader.get('barter_scheme',{}); loyalties=trader.get('loyal_level_items',{})
    check(len(entries)==18 and len(ids)==len(set(ids)), '18 distinct Peacekeeper instances expected')
    check(len(roots)==10 and rootids==set(schemes)==set(loyalties),'10 offer roots/barter/loyalty mapping mismatch')
    plate_roots={i['_id']:i for i in roots if i['_tpl'] in PLATES}
    check({i['_tpl'] for i in plate_roots.values()} == set(PLATES) and len(plate_roots)==2,
          'two sight plate offers missing')
    for obj in roots:
        rid=obj['_id']; is_plate=rid in plate_roots
        check(loyalties.get(rid)==(2 if is_plate else 1),f'Peacekeeper loyalty incorrect {rid}')
        upd=obj.get('upd',{})
        check(upd.get('UnlimitedCount') is True and (upd.get('StackObjectsCount')==25 if is_plate
              else upd.get('StackObjectsCount') in (2375,5732)),f'offer stock incorrect {rid}')
        check(len(schemes.get(rid,[]))==1 and len(schemes.get(rid,[[]])[0])>0,
              f'barter scheme absent {rid}')
        if is_plate:
            check(schemes.get(rid)==[[{'_tpl':DOLLARS, 'count':55}]],f'plate $55 price changed {rid}')
    check(all(i.get('parentId') in (None,'hideout') or i['parentId'] in index for i in entries),
          'assort child refers to missing parent')
    check(all(i['_tpl'] in templates or i['_tpl'].startswith(('5cad','676176')) for i in entries),
          'assort item type undefined/unexpected')
    check('roots.Count != 10' in integration and 'conflicts with an existing or partial registration' in integration,
          'assort conflict guard missing')
    slide=templates.get('668c706c034a4d14febd9b06',{}).get('overrideProperties',{}).get('Slots',[])
    rear_slots=[x for x in slide if x.get('_name')=='mod_sight_rear']
    rf=rear_slots[0]['_props']['filters'][0]['Filter'] if rear_slots else []
    check(set(PLATES).issubset(set(rf)), 'sightless slide does not accept both plates')
    for pid,optical in PLATES.items():
        slots=templates.get(pid,{}).get('overrideProperties',{}).get('Slots',[])
        filt=slots[0]['_props']['filters'][0]['Filter'] if len(slots)==1 and slots[0].get('_name')=='mod_scope' else []
        check(optical in filt and len(filt)==4, f'optic plate filter changed {pid}')
    return err


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--original',required=True);ap.add_argument('--baseline',required=True)
    args=ap.parse_args()
    with zipfile.ZipFile(args.original) as zip_obj, zipfile.ZipFile(args.baseline) as oldzip:
        def source(path):return zip_obj.read(PREFIX+path).decode('utf-8-sig')
        doc=dict(profile=json.loads((ROOT/PROFILE).read_text('utf-8')),
                 baseline=json.loads(oldzip.read(PROFILE)),
                 templates=json.loads(source('db/CustomItems/templates.json')),
                 presets=json.loads(source('db/presets.json')),
                 trader=json.loads(source('db/trader.json')),
                 code=source('Mod.cs'),integration=source('TraderIntegration.cs'),metadata=source('Metadata.cs'))
    found=errors(doc)
    assert not found,'\n'.join(found)
    mutations=[]
    def reject(name,apply):
        mutated=copy.deepcopy(doc);apply(mutated)
        reasons=errors(mutated)
        assert reasons, f'negative test passed unexpectedly: {name}'
        mutations.append((name,reasons[0]))
    reject('drop preset',lambda d:d['presets'].pop(AUTO))
    reject('preset display name drift',lambda d:d['presets'][AUTO].update(_name='Auto 99'))
    reject('preset rename mode drift',lambda d:d['presets'][STOCK].update(_changeWeaponName=True))
    reject('Auto 9 locale overwritten',lambda d:d.update(code=d['code'].replace('data[Auto9PresetId] = "Auto 9";', 'data[Auto9PresetId] = "WRONG";')))
    reject('wrong registration order',lambda d:d.update(code=d['code'].replace('OnLoadOrder.Preload + 2','OnLoadOrder.Preload + 4')))
    reject('remove Peacekeeper offer',lambda d:d['trader']['items'].pop())
    reject('wrong plate loyalty',lambda d:d['trader']['loyal_level_items'].update({'7e5ada710000000000000002':1}))
    reject('wrong plate price',lambda d:d['trader']['barter_scheme']['7e5ada710000000000000002'][0][0].update(count=60))
    reject('stock corruption',lambda d:d['trader']['items'][-1]['upd'].update(StackObjectsCount=999))
    reject('lose plate filter',lambda d:d['templates']['668c706c034a4d14febd9b06']['overrideProperties']['Slots'][0]['_props']['filters'][0]['Filter'].remove('3293f0a8287d4ab48682b517'))
    reject('lose optic mount compatibility',lambda d:d['templates']['727645411b11fbde71515ecb']['overrideProperties']['Slots'][0]['_props']['filters'][0]['Filter'].remove('616442e4faa1272e43152193'))
    reject('lose Korean item',lambda d:d['profile']['channels']['locale'].pop())
    reject('edit old translation',lambda d:d['profile']['channels']['locale'][0].update(translation='WRONG'))
    reject('translation original drift',lambda d:d['profile']['channels']['locale'][24].update(source='WRONG'))
    print('PASS: 2 presets/locale source, Peacekeeper 10 offers/18 items, 2 plates/slot filters, 10 items/30 profile rows preserved')
    print(f'PASS: {len(mutations)} independent negative mutations rejected')
    for label,reason in mutations:print(f'  negative {label}: {reason}')

if __name__=='__main__': main()
