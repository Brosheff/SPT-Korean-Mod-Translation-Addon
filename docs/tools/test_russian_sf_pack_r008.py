#!/usr/bin/env python3
"""R008 installed-SFT 4.1.6 source-backed item coverage and non-regression audit.

Tests static locale/assort source linkage only; does not execute the DLL, WTT or game.
"""
from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT/'docs/reference-data/Russian-SF-Pack-2.0.2/R008'
OLD = ROOT/'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
PROFILE = ROOT/'translations/Russian Special Forces Pack.json'
NEW_IDS = {
    '6ac3ca10ed92b51f69b6b97b',
    '6ad913af9ee4fbeeff282af6',
    '6ad9cb71e350ab527ce32108',
    '6ad9cccde350ab527ce32392',
    '6adb75675bc8bf824e4d83e0',
}
OLD_SHA256 = 'bec3ce9451d7a918c2e710018215913f84bd81c398ad34167c90e6b39285813f'
# Independently anchored fixed reference strings: not generated from the translation profile.
EN_ANCHORS = {
    '6ac3ca10ed92b51f69b6b97b Name': 'ORSIS 12.7 .50 BMG 24 inch barrel',
    '6ad913af9ee4fbeeff282af6 Name': 'Kalashnikov AKM Zenitco Gen.4 Bullpup 7.62x39 assault rifle',
    '6ad9cb71e350ab527ce32108 Name': 'Magpul MBUS Pro flip-up rear sight',
    '6ad9cccde350ab527ce32392 Name': 'Zenitco Gen.4 rail Extension',
    '6adb75675bc8bf824e4d83e0 Name': 'AK Zenitco Gen.4 7.62x39 Muzzle Brake',
}
KO_ANCHORS = {
    '6ac3ca10ed92b51f69b6b97b Name': '오르시스 12.7 .50 BMG 24인치 총열',
    '6ad913af9ee4fbeeff282af6 Name': '칼라시니코프 AKM 제니트코 4세대 불펍 7.62x39 돌격소총',
    '6ad9cb71e350ab527ce32108 Name': '맥풀 MBUS Pro 접이식 후방 가늠자',
    '6ad9cccde350ab527ce32392 Name': '제니트코 4세대 연장 레일',
    '6adb75675bc8bf824e4d83e0 Name': 'AK 제니트코 4세대 7.62x39 총구제퇴기',
}


def analyze(profile_path=PROFILE, ref=REF):
    assert hashlib.sha256(OLD.read_bytes()).hexdigest() == OLD_SHA256, 'R007 immutable profile snapshot changed'
    old_data = json.loads(OLD.read_text('utf-8-sig'))
    cur_data = json.loads(profile_path.read_text('utf-8-sig'))
    assert cur_data['mod_version'] == '2.0.2'
    assert {k:v for k,v in cur_data.items() if k!='channels'} == {k:v for k,v in old_data.items() if k!='channels'}
    old_rows = old_data['channels']['locale']
    rows = cur_data['channels']['locale']
    assert len(old_rows)==366 and len(rows)==381, 'expected 381 total locale rows'
    assert rows[:366] == old_rows, 'one of 366 historical translation rows changed'
    index = {r['key']:r for r in rows}
    assert len(index)==len(rows), 'duplicate locale key'
    itemfiles=sorted((ref/'db/CustomItems').rglob('*.json'))
    assert len(itemfiles)==18, 'installed item source file count changed'
    items={}
    for path in itemfiles:
        content=json.loads(path.read_text(encoding='utf-8-sig'))
        for item_id,item in content.items():
            assert re.fullmatch(r'[0-9a-f]{24}',item_id), 'invalid item ID'
            assert item_id not in items, f'duplicate installed item ID: {item_id}'
            items[item_id]=item
    assert len(items)==127, 'installed item count changed'
    expected={f'{item_id} {field}' for item_id in items for field in ('Name','ShortName','Description')}
    assert set(index)==expected, f'locale source gap/extra: missing={len(expected-set(index))} extra={len(set(index)-expected)}'
    assert {r['key'][:24] for r in rows[366:]}==NEW_IDS, 'unexpected incremental item scope'
    for item_id, item in items.items():
        en=item['locales']['en']
        for source_key,field in [('name','Name'),('shortName','ShortName'),('description','Description')]:
            key=f'{item_id} {field}'
            row=index[key]
            assert en[source_key]==row['source'] or en[source_key] in row.get('source_variants',[]), f'English source mismatch: {key}'
            assert isinstance(row['translation'],str) and row['translation'].strip(),f'empty Korean text: {key}'
            if item_id in NEW_IDS:
                assert row['source']==en[source_key], f'new item exact source mismatch: {key}'
                assert row['match_mode']==('item_decorated' if field=='Name' else 'exact'), f'wrong match mode: {key}'
                assert '[{}]'.format(en['name']) not in row['translation'],f'manual name duplication: {key}'
                assert '(Russian Special Forces Pack)' not in row['translation'],f'manual mod decoration: {key}'
        if item_id in NEW_IDS:
            assert index[f'{item_id} ShortName']['display_type']=='default'
    for key,en in EN_ANCHORS.items():
        assert index[key]['source']==en, f'fixed English anchor drift: {key}'
    for key,ko in KO_ANCHORS.items():
        assert index[key]['translation']==ko, f'fixed Korean anchor drift: {key}'
    # The former colliding ID remains the SVCh translation, not ORSIS.
    svch='6aa1c6a6a10e3944e7f07fd8'
    assert 'SVCh' in index[svch+' Name']['source']
    assert 'ORSIS' in index['6ac3ca10ed92b51f69b6b97b Name']['source']
    assort=json.loads((ref/'db/CustomAssortSchemes/prapor_assort.json').read_text('utf-8-sig'))['PRAPOR']
    parts=assort['items']
    assert len(parts)==127
    by_id={a['_id']:a for a in parts}
    assert len(by_id)==len(parts),'duplicate trader assort ID'
    roots={a['_id']:a for a in parts if a['parentId']=='hideout'}
    assert len(roots)==17,'17 installed weapon sale offers expected'
    assert set(roots)==set(assort['barter_scheme'])==set(assort['loyal_level_items']), 'sale price/loyalty missing'
    for ent in parts:
        assert ent['parentId']=='hideout' or ent['parentId'] in by_id, 'orphan attachment'
        visited=set()
        node=ent
        while node['parentId']!='hideout':
            assert node['_id'] not in visited,'cyclic attachments'
            visited.add(node['_id'])
            node=by_id[node['parentId']]
    for root_ent in roots.values():
        assert root_ent['_tpl'] in items, f'undefined top-level sale item: {root_ent["_tpl"]}'
    assert any(e['_tpl']=='6ad913af9ee4fbeeff282af6' for e in roots.values()),'AKM sale missing'
    assert any(e['_tpl']=='6ab8f27ddc833ad3514d65d0' for e in roots.values()),'ORSIS sale missing'
    for root_id in roots:
        barter=assort['barter_scheme'][root_id]
        assert len(barter)==1 and len(barter[0])==1 and barter[0][0]['count']>0, 'invalid barter price'
        assert 1<=assort['loyal_level_items'][root_id]<=4, 'invalid trader loyalty'
    return len(itemfiles),len(items),len(rows),len(roots)


if __name__=='__main__':
    fs,items,rows,offers=analyze()
    print(f'OK: R008 installed source; {fs} item JSONs, {items} distinct items, {rows} exact/matching locale fields, {offers} trader offers')
    print('OK: old 366 translation rows immutable, 5 new item IDs/15 rows connected, ORSIS/SVCh collision resolved in installed data')
    print('LIMITATION: static tests only; new DLL implementation, SPT runtime and UI not executed')
