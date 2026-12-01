#!/usr/bin/env python3
"""Russian SF Pack AM-17/AMB-17 R002 independent source/translation static check.

This checks the two exact source files, 21 item keys, 63 fields and manually
selected name/description meaning anchors. It is not a WTT runtime or game test.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
REF=ROOT/'docs/reference-data/Russian-SF-Pack-2.0.2/R002/CustomItems'
DEFAULT_PROFILE=ROOT/'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
FILE_SHA={
    'AM17.json':'7bb489333842fbc8e4cfaee9a9ec6a28d81f4587308a66334ab0f390e3bd24fa',
    'AMB17.json':'caa1fa2ccc7b99c3e8ea2d6288ca3c8f26cf4f99b145e38038a938a6125f8286',
}
# Independent, manually considered item-specific anchor phrases. Description
# anchors reflect the exact English meaning in the source, not test generation.
ANCHORS={
 '6a9417f9e097b0c6ce414793':('AM-17','3세대','5.45x39','AKS-74U','6P74','2024년 11월','2025년 9월 1일','M4 방식'),
 '6a9497c3e097b0c6ce414794':('AM17','6인치','총열덮개','레일','인체공학'),
 '6a94a2cee097b0c6ce4147a0':('AM17','6인치','소음기용','총열덮개','레일'),
 '6a94a31ae097b0c6ce4147a2':('AM17','5.8인치','소음기용','총열덮개','레일'),
 '6a94a31ae097b0c6ce4147a4':('AM17','5.7인치','소음기용','총열덮개','레일'),
 '6a94984fe097b0c6ce414796':('AM-17','3세대','5.45x39','8.5인치','총열'),
 '6a958051fb598539cc275e5c':('AM-17','3세대','5.45x39','10인치','총열'),
 '6a94a37ee097b0c6ce4147a6':('AM-17','3세대','5.45x39','8인치','총열'),
 '6a94a37ee097b0c6ce4147a8':('AM-17','3세대','5.45x39','6.3인치','총열'),
 '6a9498b9e097b0c6ce414798':('AM-17','개머리판 베이스'),
 '6a949939e097b0c6ce41479a':('AM-17','개머리판'),
 '6a94a3dfe097b0c6ce4147aa':('AM-17','피카티니','개머리판 어댑터','인체공학'),
 '6a94a460e097b0c6ce4147ac':('AM-17','완충관','개머리판 어댑터','피카티니'),
 '6a9499ede097b0c6ce41479c':('AM-17','3세대','권총손잡이','인체공학'),
 '6a949adce097b0c6ce41479e':('AM-17','총구제퇴기','반동','총구 앙등'),
 '6a94a492e097b0c6ce4147ae':('AM-17','소음기','반동','총구 앙등'),
 '6a8ada430d43213c92dbe371':('AMB-17','9x39','아음속','일체형 소음기','2017','AS Val','VSS 빈토레즈'),
 '6a95b199fb598539cc275e5d':('AMB-17','9x39','일체형','총열-소음기'),
 '6a95b2eefb598539cc275e5f':('AMB-17','폴리머','총열덮개'),
 '6a95e5adfb598539cc275e61':('MBUS Pro','가늠쇠','올스틸','상하','시인성','정밀 사격'),
 '6a95e5d5fb598539cc275e63':('MBUS Pro','가늠자','올스틸','좌우','저조도','장거리'),
}
FIELDS={'name':'Name','shortName':'ShortName','description':'Description'}

def verify(profile_path:Path)->None:
    doc=json.loads(profile_path.read_text(encoding='utf-8-sig'))
    assert doc['mod_version']=='2.0.2' and doc['mod_name']=='Russian Special Forces Pack', 'profile identity/version drift'
    rows=doc['channels']['locale']
    pairs={x['key']:x for x in rows}
    assert len(pairs)==len(rows), 'duplicate translation key'
    ids=[]; keep=0;count=0
    for filename,expected in FILE_SHA.items():
        source=REF/filename
        assert hashlib.sha256(source.read_bytes()).hexdigest()==expected, 'source ref drift: '+filename
        data=json.loads(source.read_text(encoding='utf-8-sig'))
        for ident,obj in data.items():
            assert ident not in ids,'duplicate item ID'
            ids.append(ident)
            en=obj['locales']['en']
            assert set(en)==set(FIELDS),'field change: '+ident
            for key,suffix in FIELDS.items():
                row=pairs.get(ident+' '+suffix)
                assert row is not None,'missing row: '+ident+' '+suffix
                assert row['source']==en[key],'source mismatch: '+ident+' '+suffix
                text=row.get('translation','')
                assert isinstance(text,str) and text.strip(),'missing translated text: '+ident+' '+suffix
                assert 'translation_bilingual' not in row,'manual bilingual override'
                if text==row['source']:
                    assert suffix=='ShortName','unexpected untranslated text: '+ident+' '+suffix
                    keep+=1
                if suffix=='Description':
                    assert text.endswith(('니다.','습니다.')),'description not polite: '+ident
                    assert '(Russian Special Forces Pack)' not in text and not text.startswith('['+en['name']+']'),'manual description decoration: '+ident
                count+=1
            kr=pairs[ident+' Name']['translation']+'\n'+pairs[ident+' Description']['translation']
            for anchor in ANCHORS[ident]:
                assert anchor in kr, 'missing manual meaning anchor '+repr(anchor)+' for '+ident
    assert len(ids)==21 and set(ids)==set(ANCHORS), 'item set drift'
    assert count==63 and keep==10,'field/source-kept count drift'
    print('OK: Russian SF R002; 2 original JSON files, 21 items, 63 exact source matches, 10 intentional ShortName retains; manually selected meaning anchors passed')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--profile',type=Path,default=DEFAULT_PROFILE)
    args=parser.parse_args()
    try:verify(args.profile)
    except (AssertionError,KeyError,ValueError) as e:
        print('FAIL:',e,file=sys.stderr);sys.exit(1)
