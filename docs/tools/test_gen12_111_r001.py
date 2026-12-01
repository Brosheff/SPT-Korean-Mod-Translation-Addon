#!/usr/bin/env python3
"""GEN-12 1.1.1 R001: existing 15 ID / 45 locale-field regression (static only)."""
import argparse
import csv
import copy
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
FILENAME = "SOCOM x MSGA GEN-12 Expansion.json"
PROFILE_PATH = ROOT / "translations" / FILENAME
FIELDS = (('Name','name'),('ShortName','shortName'),('Description','description'))
KEY_12 = '69a3fcb7d52cb670bd1a9d80'
KEY_17 = 'ecb2420b6aef87a42c2407b6'
KEY_GUN = 'a1568593681c8f8b8ea61d2a'


def load_zip_item_data(path, suffix):
    with zipfile.ZipFile(path) as z:
        matches=[n for n in z.namelist() if n.endswith(suffix)]
        assert len(matches)==1, f"ambiguous source JSON: {matches}"
        return json.loads(z.read(matches[0]).decode('utf-8-sig'))


def validate(profile, current, older, all_profiles=None):
    assert profile['schema_version']==1 and profile['target_spt']=='4.1.6'
    assert profile['mod_id']=='com.socom.expansion.msga.gen12'
    assert profile['mod_version']=='1.1.1'
    assert profile['mod_name']=='SOCOM x MSGA GEN-12 Expansion'
    assert len(current)==28 and len(older)==15
    ids=[id for id in current if id in older]
    assert len(ids)==15 and set(ids)==set(older)
    assert all(current[id]['locales']['en'] != older[id]['locales']['en'] for id in ids)
    rows=profile['channels']['locale']
    assert len(rows) in (45,84), 'R001 or R002 profile expected'
    original_rows=rows[:45]
    expected=[id+' '+field for id in ids for field,_ in FIELDS]
    assert [r['key'] for r in original_rows]==expected, 'wrong R001 IDs, fields or order'
    assert len(set(expected))==45
    assert rows[0].get('match_mode')=='item_decorated'
    match=''
    for i,id in enumerate(ids):
        en=current[id]['locales']['en']
        for j,(field,enfield) in enumerate(FIELDS):
            row=rows[i*3+j]
            match=row.get('match_mode',match)
            assert match=='item_decorated'
            assert row['source']==en[enfield],f"source changed: {id}/{field}"
            assert isinstance(row['translation'],str) and row['translation'].strip(),f"empty translation {id}/{field}"
            if field in ('Name','Description'):
                assert row.get('display_type')==('item_name' if field=='Name' else 'item_description')
            if field=='ShortName':
                assert row.get('display_type','default')=='default'
            # avoid manual text duplication of automatic name/credit
            if field=='Name': assert '\n(' not in row['translation']
            if field=='Description':
                assert not row['translation'].startswith('[')
                assert not row['translation'].endswith('(SOCOM x MSGA GEN-12 Expansion)')
                assert row['translation'].endswith('니다.')
            assert 'translation_bilingual' not in row and 'source_variants' not in row
    names={r['key']:r for r in rows}
    assert '12발,' in names[KEY_12+' Name']['translation'] and '10발' not in names[KEY_12+' Name']['translation']
    assert '17발,' in names[KEY_17+' Name']['translation'] and '15발' not in names[KEY_17+' Name']['translation']
    assert '12발' in names[KEY_12+' Description']['translation'] and '17발' in names[KEY_17+' Description']['translation']
    assert '선택사격식 산탄총' in names[KEY_GUN+' Name']['translation']
    assert '반자동과 완전자동' in names[KEY_GUN+' Description']['translation']
    assert len([r for r in original_rows if r['translation']==r['source']])==8
    if all_profiles is not None:
        for p in all_profiles:
            if p.name == FILENAME: continue
            src=json.loads(p.read_text(encoding='utf-8-sig'))
            otherkeys={r.get('key') for r in src.get('channels',{}).get('locale',[]) if isinstance(r,dict)}
            assert not otherkeys.intersection(expected),f"duplicate translation keys in {p.name}"
    return len(ids),len(original_rows)


def expect_failure(fn, label):
    try: fn()
    except AssertionError: return
    raise AssertionError('negative test did not fail: '+label)


def run(original, previous):
    cur=load_zip_item_data(original,'gen12_socom_clones.json')
    old=load_zip_item_data(previous,'gen12_socom_clones.json')
    p=json.loads(PROFILE_PATH.read_text(encoding='utf-8'))
    validate(p,cur,old, list((ROOT/'translations').glob('*.json')))
    negatives=[]
    def inj(label, change):
        c=copy.deepcopy(p)
        change(c)
        expect_failure(lambda: validate(c,cur,old),label)
        negatives.append(label)
    inj('removed row',lambda x: x['channels']['locale'].pop())
    inj('wrong item ID',lambda x: x['channels']['locale'][0].update(key='000000000000000000000000 Name'))
    inj('old 10-round number',lambda x: x['channels']['locale'][3].update(translation='10발, 드라카리스 탄창'))
    inj('old 15-round number',lambda x: x['channels']['locale'][6].update(translation='15발, 드라카리스 탄창'))
    inj('wrong English source',lambda x: x['channels']['locale'][0].update(source='SOCOM GENESIS-12'))
    inj('wrong display type',lambda x: x['channels']['locale'][0].update(display_type='default'))
    inj('removed match_mode',lambda x: x['channels']['locale'][0].pop('match_mode'))
    inj('bad mod version',lambda x: x.update(mod_version='1.0.0-rc2'))
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        entries=[r for r in csv.DictReader(f) if r['filename']==FILENAME]
    assert len(entries)==1 and entries[0]['profile_id']==p['mod_id'] and entries[0]['version']=='1.1.1'
    assert 'SocomMSGAGen12-1.1.1.zip' in entries[0]['archive']
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8')
    assert 'SOCOM x MSGA GEN-12 Expansion 1.1.1 신규 번역 R001' in ledger
    print(f'PASS: R001 legacy subset: {len(old)} existing IDs, 45 fields; 8 source-kept shorts (R002 suffix tested separately)')
    print(f'PASS: old source and R001 version records; negative cases detected ({len(negatives)}): '+', '.join(negatives))

if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--original',required=True)
    ap.add_argument('--previous',required=True)
    a=ap.parse_args()
    run(a.original,a.previous)
