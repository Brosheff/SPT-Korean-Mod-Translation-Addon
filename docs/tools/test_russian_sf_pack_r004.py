#!/usr/bin/env python3
"""Russian SF Pack 2.0.2 R004: PP-2000 / PLK source-grounded static regression.

This tool validates source, meanings, protected profile rows, and loader wiring.
It does NOT build C# or execute EFT/SPT/Unity and does not prove in-game display.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R004/CustomItems'
PROFILE = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
FILES = {
    'PP2000.json': '7427723ae3a8d6e4b7e304855bcce0856c0214eaf3584542a6789958e3d462d8',
    'PLK.json': '32903c939eb523987e6ad39dfe4c39720f9883a194eb3e70ed9cd15c09b0e9db',
}
FIELDS = {'name':'Name','shortName':'ShortName','description':'Description'}
FIX_KEY = '6a9b0c505499040aee890f57 Description'
FIX_TEXT = 'PP-2000 기관단총용 먼지덮개입니다.'
UNCHANGED_SHA = '2346b7f06ffbd406a11b2d1cffa892c980e8e7300060f6db32746b0da5027b98'
# R006 later revised only these three VEPR-12 descriptions. Its regression covers them.
LATER_R006_KEYS = {
    '6aa728ec8877550fb7ea7c69 Description',
    '6aa72a4a8877550fb7ea7c6d Description',
    '6aa72a998877550fb7ea7c6f Description',
}
# Independent manually-reviewed semantic anchors for all 16 item groups;
# checked against the Korean Name+Description, not computed from the profile.
ANCHORS = {
 '6a9ab5e9753eac745a4ce5ca': ('KBP','PP-2000','9x19','2001','2003','2008','2023','기관단총'),
 '6a9b067b5499040aee890f4d': ('20발','9x19','KBP','계기설계국','탄창'),
 '6a9b06ad5499040aee890f4f': ('44발','9x19','KBP','계기설계국','탄창'),
 '6a9b08015499040aee890f51': ('나사산','총구','소음기'),
 '6a9b08815499040aee890f53': ('총구제퇴기','반동','총구 앙등'),
 '6a9b0b915499040aee890f55': ('9x19','170mm','총열'),
 '6a9b0c505499040aee890f57': ('PP-2000','먼지덮개'),
 '6a9b0cc05499040aee890f59': ('접이식','개머리판'),
 '6a9b0cf75499040aee890f5b': ('고정식','개머리판'),
 '6a9bf1a6d67da98b239147e3': ('하부','레일','마운트'),
 '6a9bf1fed67da98b239147e5': ('전술 조명','저조도','시야'),
 '6a9e7c7ba77d4b62cecda25a': ('PLK','9x19','7N21','은닉','안전장치','슬라이드 멈치','탄창 분리'),
 '6a9e89a3a77d4b62cecda25b': ('PLK','슬라이드'),
 '6a9e8a31a77d4b62cecda25d': ('PLK','9x19','92mm','표준 총열'),
 '6a9e8a71a77d4b62cecda25f': ('PLK','9x19','14발','탄창'),
 '6a9ea420a77d4b62cecda261': ('PLK','도트','가늠자','Burris FastFire','Docter'),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verify(profile:Path=PROFILE):
    data = json.loads(profile.read_text(encoding='utf-8-sig'))
    assert data['mod_id']=='mod_628a0eba3644' and data['mod_version']=='2.0.2'
    assert data['mod_name']=='Russian Special Forces Pack'
    rows = data['channels']['locale']
    assert len(rows)==366 and len({x['key'] for x in rows})==366
    other=[x for x in rows if x['key']!=FIX_KEY and x['key'] not in LATER_R006_KEYS]
    assert len(other)==362 and sha(json.dumps(other,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())==UNCHANGED_SHA, 'R003 protected translations changed'
    index={r['key']:(i,r) for i,r in enumerate(rows)}
    count=0;kept=0; all_items={}
    for fname, expected in FILES.items():
        f=REF/fname
        assert f.is_file() and sha(f.read_bytes())==expected,'source fixture drift: '+fname
        obj=json.loads(f.read_text(encoding='utf-8-sig'))
        for ident,item in obj.items():
            assert ident not in all_items, 'duplicate ID in R004 source'
            all_items[ident]=item
            en=item['locales']['en'];assert all(k in en for k in FIELDS)
            for field,suffix in FIELDS.items():
                original=en[field]
                i,row=index[ident+' '+suffix]
                assert row['source']==original, 'English source mismatch: '+ident+' '+suffix
                assert isinstance(row['translation'],str) and row['translation'], 'empty translation: '+ident+' '+suffix
                assert 'translation_bilingual' not in row and 'source_alternatives' not in row, 'unaudited override'
                # Actual profile has item_decorated for names/descriptions and exact for ShortName.
                mode=None
                for a in rows[:i+1]:mode=a.get('match_mode') or mode
                assert mode==('item_decorated' if suffix!='ShortName' or ident=='6a9e89a3a77d4b62cecda25b' else 'exact'), 'unexpected match mode: '+ident+' '+suffix
                if suffix=='Description':
                    assert row['translation'].endswith(('니다.','습니다.','됩니다.')), 'description not polite: '+ident
                    assert '[%s]' % en['name'] not in row['translation'] and '(Russian Special Forces Pack)' not in row['translation'], 'manual display decoration'
                if suffix=='Name':
                    assert '\n('+original+')' not in row['translation'], 'manual bilingual'
                if row['translation']==original:
                    assert suffix=='ShortName', 'untranslated non-ShortName: '+ident
                    kept+=1
                count+=1
            name=index[ident+' Name'][1]['translation']
            desc=index[ident+' Description'][1]['translation']
            content=name+'\n'+desc
            for phrase in ANCHORS[ident]:
                assert phrase in content, 'semantic detail missing: '+ident+' / '+phrase
    assert len(all_items)==16 and count==48 and len(ANCHORS)==16
    assert index[FIX_KEY][1]['translation']==FIX_TEXT, 'dust-cover inconsistency returned'
    assert '노리쇠덮개' not in index[FIX_KEY][1]['translation']
    assert index['6a9b0c505499040aee890f57 Name'][1]['translation']=='PP-2000 먼지덮개'
    assert kept==11,(kept,'preserved short-name count changed')
    # No new hooks or independent patches: exact existing locale consumer.
    loader=(ROOT/'src/ClientLocaleModOverlay.cs').read_text(encoding='utf8')
    bridge=(ROOT/'src/AddonBridge.cs').read_text(encoding='utf8')
    registration=(ROOT/'docs/reference-data/Russian-SF-Pack-2.0.2/R001/RussianSFPack.cs').read_text(encoding='utf-8-sig')
    display=(ROOT/'src/LocaleDisplayRules.cs').read_text(encoding='utf8')
    assert 'CreateCustomItems(assembly)' in registration
    assert 'overlay.Apply(__0, raw, result, count, english)' in bridge
    assert 'var presentInRaw = target.RawKey != null && raw.TryGetValue(target.RawKey, out incoming);' in loader
    assert 'LocaleDisplayRules.Select(sourceCandidate, (string)e["translation"]' in loader
    assert 'internal static string Select(' in display
    assert 'DisplayType' not in data, 'unexpected profile schema'
    print('OK: Russian SF Pack R004; 16 items, 48 exact source fields, 11 identifiers kept, 1 dust-cover Description harmonized; 362 other rows protected; R006 changes independently audited')


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--profile',type=Path,default=PROFILE)
    args=ap.parse_args()
    try:verify(args.profile)
    except (AssertionError, KeyError, ValueError, OSError) as e:
        print('FAIL:',e,file=sys.stderr);sys.exit(1)
