#!/usr/bin/env python3
"""Russian SF Pack R003: original VSSK/ORSIS/12.7x55 locale meaning and collision audit.

The source fixtures are independently copied from the user-supplied 2.0.2 ZIP.
Tests are static, NOT an SPT/WTT runtime registration or in-game UI test.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R003/CustomItems'
PROFILE = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
FILES = {
    'VSSK.json': '16b777f42846c4288bcd40d5b9d070789f48c6c1425280e3912b32a9955876a4',
    'ORSIS_127x99.json': '2f52f90df04e4930d394aafb418d960ec6c17aa074a9cfdccd146d8172d94de8',
    'Ammo/127x55_ST130.json': '91381dff9a68ff3ff638163c2ae25fa06cb38c297fc65aff6a1c2ab7187a824d',
    'SVCH.json': '78f3b9c0f3f21024717989d5b068ae93493f562dd51d30bda7ca5f6c305be446',
}
CONFLICT = '6aa1c6a6a10e3944e7f07fd8'
VKS_BRAKE = '6ab051dcb07a9b85e5577d0c'
# Independently reviewed anchors for Name + Description; not generated from the profile.
ANCHORS = {
 '6aac31fac35219b1cf4d2a84':('비흘롭','12.7x55','직선 당김식','FSB','일체형 소음기'),
 '6ab04d66b07a9b85e5577d0a':('비흘롭','450mm','총열'),
 '6ab052b6b07a9b85e5577d10':('비흘롭','680mm','총열'),
 VKS_BRAKE:('VKS','총구제퇴기','반동','총구 앙등'),
 '6ab05288b07a9b85e5577d0e':('TsKIB','소음기','볼트액션'),
 '6ab0539fb07a9b85e5577d12':('5발','12.7x55','폴리머','탄창'),
 '6ab053d1b07a9b85e5577d14':('비흘롭','가늠쇠'),
 '6ab05441b07a9b85e5577d16':('비흘롭','가늠자'),
 '6ab06ad9b07a9b85e5577d18':('비흘롭','양각대','VSSK'),
 '6ab8f27ddc833ad3514d65d0':('.50 BMG','대물소총','2011','2022','스테인리스','12.7×99'),
 '6ab96f3d6433b71a60be548f':('노리쇠 조립체','.50 BMG'),
 '6aba36847f9139f423daa414':('상부 총몸','어큐러시 인터내셔널','마운트'),
 '6aba371a7f9139f423daa415':('5발','.50 BMG','폴리머','탄창'),
 '6aba37937f9139f423daa417':('총구제퇴기','반동','총구 앙등'),
 '6aba380a7f9139f423daa419':('권총손잡이','인체공학','오르시스'),
 '6aba38d87f9139f423daa41b':('제식','개머리판','오르시스'),
 '6ab04b7fb07a9b85e5577d03':('STs-130PT','108~1173그레인','16mm','200m','GOST 5A','NIJ III','1 MOA','690m'),
 '6ab04c9ab07a9b85e5577d06':('STs-130VPS','108~1173그레인','16mm','200m','GOST 5A','NIJ III','1 MOA','690m'),
}
FIELDS = {'name':'Name','shortName':'ShortName','description':'Description'}


def read_ref(path):
    p = SOURCE / path
    assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == FILES[path], f'original fixture changed: {path}'
    return json.loads(p.read_text(encoding='utf-8-sig'))


def verify(profile:Path=PROFILE):
    data = json.loads(profile.read_text(encoding='utf-8-sig'))
    assert data['mod_id'] == 'mod_628a0eba3644' and data['mod_version'] == '2.0.2'
    assert data['mod_name'] == 'Russian Special Forces Pack'
    rows = data['channels']['locale']
    keyed = {r['key'] : r for r in rows}
    assert len(keyed) == len(rows), 'duplicate locale key in profile'
    assert len(rows) == 366, 'existing other item rules changed'
    root = {}
    counts = {'exact':0,'variant':0,'conflict':0,'kept':0}
    for fname in list(FILES)[:3]:
        obj = read_ref(fname)
        for ident, item in obj.items():
            assert ident not in root, 'duplicate R003 source item ID inside target files'
            root[ident] = item
            en = item['locales']['en']
            assert set(en) == set(FIELDS), 'source fields changed: '+ident
            for f, suffix in FIELDS.items():
                text = en[f]
                row = keyed.get(ident+' '+suffix)
                assert row is not None and isinstance(row['translation'],str) and row['translation'], 'missing '+ident+' '+suffix
                assert 'translation_bilingual' not in row, 'unexpected hand-written bilingual'
                if ident == CONFLICT:
                    assert row['source'] != text and text not in row.get('source_variants',[]), 'conflicting ORSIS item must not use the SVCh translation as if same item'
                    assert not row.get('source_alternatives'), 'no runtime proof for source alternatives'
                    counts['conflict'] += 1
                    continue
                if ident == VKS_BRAKE and suffix in ('Name','Description'):
                    assert text != row['source'] and text in row.get('source_variants',[]), 'VKS variant missing '+suffix
                    counts['variant'] += 1
                else:
                    assert row['source'] == text, 'exact source mismatch: '+ident+' '+suffix
                    counts['exact'] += 1
                if row['translation'] == text:
                    assert suffix in ('Name','ShortName'), 'untranslated description: '+ident
                    counts['kept'] += 1
                elif suffix == 'Description':
                    assert row['translation'].endswith('다.'), 'non-polite description: '+ident
                    assert '(Russian Special Forces Pack)' not in row['translation'], 'hardcoded source credit'
                if suffix=='Name':
                    assert '\n(' not in row['translation'], 'manual item name bilingual'
            kr = keyed[ident+' Name']['translation']+'\n'+keyed[ident+' Description']['translation']
            for anchor in ANCHORS.get(ident, ()):
                assert anchor in kr, 'translation lost meaning: '+ident+' / '+repr(anchor)
    assert len(root)==19 and len(ANCHORS)==18, 'R003 source item set drift'
    assert counts == {'exact':52,'variant':2,'conflict':3,'kept':14}, counts
    svch=read_ref('SVCH.json')
    assert CONFLICT in svch and CONFLICT in root
    assert svch[CONFLICT]['locales']['en']['name']=='SVCh 7.62x54R 450mm barrel'
    assert root[CONFLICT]['locales']['en']['name']=='ORSIS 12.7 .50 BMG 24 inch barrel'
    for f,suffix in FIELDS.items():
        assert keyed[CONFLICT+' '+suffix]['source']==svch[CONFLICT]['locales']['en'][f], 'old SVCh translation changed: '+suffix
    # The old debug build contains different English strings; never silently treat it as current.
    old = SOURCE/'legacy-debug-1.0.0-VSSK.json'
    old_obj=json.loads(old.read_text(encoding='utf-8-sig'))
    assert old_obj[VKS_BRAKE]['locales']['en']['name'].startswith('VSK ')
    assert root[VKS_BRAKE]['locales']['en']['name'].startswith('VKS ')
    # Validate actual existing addon consumer supports exact source_variants; no general fuzzy replacement.
    overlay=(ROOT/'src/ClientLocaleModOverlay.cs').read_text(encoding='utf-8')
    assert 'var variants = e["source_variants"] as JArray;' in overlay
    assert 'value = Translate(key, candidateIncoming, sourceCandidate, translation, allowDecorations);' in overlay
    assert 'string.Equals((string)v, runtimeSource, StringComparison.Ordinal)' in overlay
    assert 'source_alternatives' in overlay
    print('OK: Russian SF R003; 19 items/57 fields; 52 exact, 2 source_variants, 3 conflicting ID fields; 14 source-kept; semantic anchors/loader guards verified')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--profile',type=Path,default=PROFILE);args=p.parse_args()
    try:verify(args.profile)
    except (AssertionError,KeyError,ValueError) as e:print('FAIL:',e,file=sys.stderr);sys.exit(1)
