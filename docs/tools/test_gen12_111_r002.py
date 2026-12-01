#!/usr/bin/env python3
"""GEN-12 1.1.1 R002 — new 13 item translation, ID/source, R001 preservation, negative tests.
Checks are static and are not proof of in-game output.
"""
import argparse
import copy
import csv
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/'translations/SOCOM x MSGA GEN-12 Expansion.json'
REVIEW=ROOT/'docs/records/work-history/SocomMSGAGen12-1.1.1/R001/review_15_items.csv'
FIELDS=(('Name','name','item_name'),('ShortName','shortName','default'),('Description','description','item_description'))


def source_items(original):
    with zipfile.ZipFile(original) as z:
        names=[x for x in z.namelist() if x.endswith('db/CustomItems/gen12_socom_clones.json')]
        assert len(names)==1,names
        return json.loads(z.read(names[0]).decode('utf-8-sig'))


def check(doc, current, old, other_profiles=None):
    assert doc['mod_id']=='com.socom.expansion.msga.gen12'
    assert doc['mod_version']=='1.1.1'
    assert doc['schema_version']==1 and doc['target_spt']=='4.1.6'
    assert set(old)==set(current).intersection(old) and len(current)==28 and len(old)==15
    rows=doc['channels']['locale']
    assert len(rows)==84
    expected=[(k+' '+f,k,attr,dt) for k in current for f,attr,dt in FIELDS]
    assert [r['key'] for r in rows]==[x[0] for x in expected], 'missing/reordered/duplicate item keys'
    assert rows[0]['match_mode']=='item_decorated'
    assert len(set(r['key'] for r in rows))==84
    for r,(_,itemid,attr,dt) in zip(rows,expected):
        en=current[itemid]['locales']['en']
        assert r['source']==en[attr], (r['key'],'wrong source')
        assert isinstance(r['translation'],str) and r['translation'].strip(),r['key']
        assert r.get('display_type','default')==dt,r['key']
        assert r.get('match_mode','item_decorated')=='item_decorated'
        assert 'source_variants' not in r and 'translation_bilingual' not in r
        if dt=='item_name': assert '\n(' not in r['translation']
        if dt=='item_description':
            assert r['translation'].endswith('니다.'),r['key']
            assert not r['translation'].startswith('[') and not r['translation'].endswith('('+doc['mod_name']+')')
    oldreview={r['item_id']+' '+r['field']:(r['version_1_1_1_source'],r['r001_translation']) for r in csv.DictReader(REVIEW.open(encoding='utf-8-sig',newline=''))}
    assert len(oldreview)==45
    assert all((x['source'],x['translation'])==oldreview[x['key']] for x in rows[:45]), 'R001 translation modified'
    assert len([x for x in rows[:45] if x['translation']==x['source']])==8
    assert len([x for x in rows[45:] if x['translation']==x['source']])==2
    idx={r['key']:r['translation'] for r in rows}
    # Numerical and compatibility descriptions; check every new barrel/rail variant
    for itemid, length, inch in [('6a18f1e04e75b912c237aa25','178mm','7인치'),('690411b8cfd2f75fd4ffb662','114mm','4.5인치')]:
        assert length in idx[itemid+' Name'] and inch in idx[itemid+' Description']
        assert '나사산' in idx[itemid+' Description'] and '산탄의 퍼짐' in idx[itemid+' Description']
    for k in current:
        if k in old: continue
        en=current[k]['locales']['en']
        name=idx[k+' Name'];desc=idx[k+' Description']
        if 'handguard' in en['name'].lower():
            assert '총열덮개' in name and '엠락' in name, k
            assert '엠락' in desc, k
        if 'M-LOK' in en['name']: assert '엠락' in name,k
        if '4"' in en['name']:
            assert '4인치' in name and '4.5인치' in desc and '나사산' in desc
        if '6"' in en['name']:
            assert '6인치' in name and '7인치' in desc and '더 긴 총열' in desc
        if '6.5"' in en['name']:
            assert '6.5인치' in name and '공유' in desc
        if 'FDE' in en['name']:assert '(사막색)' in name
        if '(Black)' in en['name']:assert '(검은색)' in name
        if 'SOCOM' not in en['name'] and 'handguard' in en['name']:
            assert not name.startswith('SOCOM'),k
        if 'Chevron' in en['name']:assert '셰브런' in name,k
    assert '소음기' in idx['6a18f1e04e75b912c237aa31 Name']
    assert '하우징' in idx['6a18f1e04e75b912c237aa31 Description']
    if other_profiles is not None:
        keys=set(idx)
        for p in other_profiles:
            if p==PROFILE:continue
            j=json.loads(p.read_text(encoding='utf-8-sig'))
            for row in j.get('channels',{}).get('locale',[]):
                assert row['key'] not in keys,('duplicate-key',p,row['key'])
    return len(rows)


def negative_test(doc,items,old):
    bad=[]
    def reject(label,fn):
        d=copy.deepcopy(doc);fn(d)
        try:check(d,items,old)
        except AssertionError:bad.append(label);return
        raise AssertionError('not detected: '+label)
    reject('missing new field',lambda p:p['channels']['locale'].pop())
    reject('wrong original source',lambda p:p['channels']['locale'][45].update(source='old 10 round'))
    reject('duplicate item ID',lambda p:p['channels']['locale'][45].update(key=p['channels']['locale'][0]['key']))
    reject('missing item description',lambda p:p['channels']['locale'][47].update(translation=''))
    reject('incorrect display type',lambda p:p['channels']['locale'][47].update(display_type='item_name'))
    reject('lost barrel length',lambda p:p['channels']['locale'][45].update(translation='GEN-12 총열'))
    reject('old translation edited',lambda p:p['channels']['locale'][0].update(translation='임의 변경'))
    reject('handguard not translated',lambda p:p['channels']['locale'][48].update(translation='handguard'))
    reject('4.5 inch compatibility dropped',lambda p:p['channels']['locale'][45+7*3+2].update(translation='아무 총열에 장착됩니다.'))
    reject('wrong color',lambda p:p['channels']['locale'][45+9*3].update(translation='GEN-12 총열덮개 (검은색)'))
    reject('source-kept count drift',lambda p:p['channels']['locale'][46].update(translation='변경'))
    return bad

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--original',required=True);p.add_argument('--previous',required=True)
    a=p.parse_args();cur=source_items(a.original);old=source_items(a.previous)
    doc=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    print('PASS: R002 items',len(cur)-len(old),'total fields',check(doc,cur,old,list((ROOT/'translations').glob('*.json'))))
    print('PASS: negative tests',negative_test(doc,cur,old))
