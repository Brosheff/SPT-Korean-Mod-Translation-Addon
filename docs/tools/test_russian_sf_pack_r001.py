#!/usr/bin/env python3
"""Independent, bounded R001 source/translation audit for Russian SF Pack 2.0.2.
This is a static data check, not a WTT runtime or in-game test.
"""
from __future__ import annotations
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REF = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R001/CustomItems'
PROFILE = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
HASHES = {
    'AK15_SERIES.json': '0cb8a0ee3e6e3d023b4afdd64c4a4b5af5bb4b95ecb9301e10ab5c44bfc7a381',
    'AK200.json': '33b9919a6aae9887efc86b23c30f5b76b2162ca8d91e929d8c092cb30109af90',
    'AK205.json': 'c34c4dc16f6c5186af38fd295b278eaf5843e468e52cf70c51701532c3d18b48',
    'A762.json': '004cec13efb450431471a76baad587ab20a509aee0ac9ddbb111c8a6f92ae590',
    'ADS.json': '2f9cfb6679bf4bc80ab5031650201c58e10f5a9fce583e88096572143bcbfe79',
}
# Independent manually reviewed KR meaning anchors, not calculated from the translation rows.
# Each check keeps the main model, ammunition, role, equipment type or historical meaning.
ANCHORS = {
 '6abb08d60eccb8eb7ef88678': ('AK-15', '2021년형', '7.62x39', '라트니크', '차량화'),
 '6abc1ad7b6dfdacdd9a7bf8b': ('AK-15', 'M-1', '먼지덮개'),
 '6abc1b24b6dfdacdd9a7bf8d': ('AK-15', 'M-1', '가늠자'),
 '6a9888aa03930f8d769fde27': ('AK-200', '5.45x39', 'AK-74M', 'AK-20x'),
 '6a98a87303930f8d769fde29': ('AK-200', '가늠자', '이즈마쉬'),
 '6a98a91603930f8d769fde2b': ('AK-200', '가스관'),
 '6a98a9d503930f8d769fde2d': ('AK-200', '폴리머', '총열덮개'),
 '6a98aa1a03930f8d769fde2f': ('AK-200', '노리쇠덮개', '피카티니', '이즈마쉬'),
 '6a98aafb03930f8d769fde31': ('AK-200', '5.45x39', '총구제퇴기', '반동'),
 '6a9954b397425139faf657d3': ('AK-205', '5.45x39', 'AK-74M', 'AK-20x'),
 '6a9d77d61b88e55ada72f237': ('A-762', '7.62x39', '6P67', '6P68', 'AEK-971', 'AEK-973', '라트니크'),
 '6a9da3be1b88e55ada72f239': ('A-762', '접이식 개머리판'),
 '6a9da44e1b88e55ada72f23b': ('A-762', '소염기', '7.62x39'),
 '6a9da6591b88e55ada72f23d': ('A-762', '폴리머', '총열덮개'),
 '6ab7f19d7d8b4cb653c33d19': ('A-762', '레일', '총열덮개', 'A-545'),
 '6ab7f2e57d8b4cb653c33d1a': ('A-762', '엠락', '총열덮개', '스포츠용', '군용'),
 '6ab823df7d8b4cb653c33d1c': ('A762', '7.62x39', '로터 43', '총구제퇴기', '소음기'),
 '6a968b0a910dd21fbe9e374b': ('ADS', '5.45x39', '수륙양용', '불펍', '잠수부', 'M74'),
 '6a96a059910dd21fbe9e374c': ('ADS', '총열하부', '유탄발사기', '40mm'),
 '6a973c937313325840144bd1': ('ADS', '5.45x39', '총구제퇴기', '반동'),
}
FIELD = {'name':'Name', 'shortName':'ShortName', 'description':'Description'}

def check() -> None:
    profile = json.loads(PROFILE.read_text('utf-8'))
    assert profile['mod_version']=='2.0.2', 'Profile version drift'
    assert profile['mod_name']=='Russian Special Forces Pack'
    rows = profile['channels']['locale']
    by_key = {r['key']: r for r in rows}
    assert len(by_key)==len(rows), 'Duplicate locale key in profile'
    assert rows[0]['match_mode'] in ('exact','item_decorated')
    all_ids=set()
    source_kept=0
    for filename, expected_hash in HASHES.items():
        raw=(REF/filename).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==expected_hash, filename+' reference changed'
        items=json.loads(raw)
        for item_id, obj in items.items():
            assert item_id not in all_ids, 'duplicate item in R001 sources'
            all_ids.add(item_id)
            assert list(obj['locales'])==['en'], 'unexpected multi-language source: '+item_id
            en=obj['locales']['en']
            for src_name, suffix in FIELD.items():
                row=by_key.get(item_id+' '+suffix)
                assert row is not None, 'Missing locale: '+item_id+' '+suffix
                assert row['source']==en[src_name], 'Source mismatch: '+item_id+' '+suffix
                assert row['translation'].strip(), 'Empty translation: '+item_id+' '+suffix
                assert 'translation_bilingual' not in row, 'Forbidden bilingual override'
                assert 'source_alternatives' not in row, 'Unexpected alternative'
                assert 'source_variants' not in row, 'Unexpected variant'
                if suffix=='Description':
                    assert row['translation'].endswith(('니다.', '습니다.')), 'Description must be polite: '+item_id
                    assert '(Russian Special Forces Pack)' not in row['translation'], 'Manual mod credit'
                    assert not row['translation'].startswith('['+en['name']+']'), 'Manual item header'
                if row['translation']==row['source']:
                    assert suffix=='ShortName', 'Unexpected untranslated text: '+item_id+' '+suffix
                    source_kept+=1
            combined=by_key[item_id+' Name']['translation']+'\n'+by_key[item_id+' Description']['translation']
            for anchor in ANCHORS[item_id]:
                assert anchor in combined, 'Missing reviewed meaning anchor '+repr(anchor)+' for '+item_id
    assert len(all_ids)==20 and set(ANCHORS)==all_ids, 'R001 item set changed'
    assert source_kept==15, 'Unexpected source-kept count'
    print('OK: Russian SF R001; 5 sources, 20 items, 60 exact source matches, 15 intentional ShortName retains; static semantic anchors passed')

if __name__=='__main__':
    try:check()
    except (AssertionError,KeyError,ValueError) as error:
        print('FAIL:',error,file=sys.stderr)
        sys.exit(1)
