"""SPT GamblerTrader 2.0.1 R006 source-traced static test.

Only tests data, source-alignment and Python model of the C# odds-only branch;
no claims of actual .NET execution or SPT rendering.
"""
from __future__ import annotations
import csv
import hashlib
import json
import re
from pathlib import Path
import json5
from test_gambler_trader_equipment_r005 import check as check_r005, render, NUMERIC

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'docs/records/work-history/SPT-GamblerTrader-2.0.1'
REF=ROOT/'docs/reference-data/SPT-GamblerTrader-2.0.1'
UP=json.loads((REF/'lootbox-data/LootBoxInfo.json').read_text(encoding='utf8'))['Items']
AUDIT=json.loads((BASE/'R001/R001-OddsAudit.json').read_text(encoding='utf8'))['items']
CFG=json5.loads((REF/'config/config.jsonc').read_text(encoding='utf8'))['Items']
INFO=json.loads((BASE/'R006/R006-ItemRows.json').read_text(encoding='utf8'))
PROFILE=json.loads((ROOT/'translations/SPT-GamblerTrader.json').read_text(encoding='utf8'))
ROWS=PROFILE['channels']['locale']
# Frozen R005 predecessor locale-row checksum, independently taken from the provided R005 ZIP.
R005_DIGEST='5ab6cc134d0370835cd6e87e0c87b1c8123ba77d0b82c676792f221d811151c8'


def checksum(rows):
    return hashlib.sha256(json.dumps(rows,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def check():
    assert PROFILE['mod_id']=='com.hood.gamblertrader' and PROFILE['mod_version']=='2.0.1'
    assert len(UP)==129 and len(AUDIT)==129 and len(ROWS)==392 and len(INFO['items'])==19
    assert checksum(ROWS[:335])==R005_DIGEST, 'Prior R005 locale rows must be untouched'
    assert len({r['key'] for r in ROWS})==len(ROWS)
    assert list(UP)[110:]==[e['config_key'] for e in INFO['items']]
    assert [e['index'] for e in INFO['items']]==list(range(111,130))
    active=0; prog=0; odds=0; static=0
    for i,((key,up),e,ref) in enumerate(zip(list(UP.items())[110:],INFO['items'],AUDIT[110:])):
        assert e['config_key']==ref['config_key']==key
        assert e['id']==ref['id']==up['_id']
        assert (e['name_en'],e['short_en'],e['description_original_template'])==(up['name'],up['shortName'],up['desc'])
        assert (e['enabled_default'],e['progressive'])==(ref['active_by_default'],ref['progressive'])==(CFG[key]['enable'],CFG[key]['progressive'])
        assert e['description_english_after_default_odds_prediction']==ref['description_after_evaluation_invariant_culture_prediction']
        triple=ROWS[335+3*i:335+3*(i+1)]
        assert [r['key'] for r in triple]==[up['_id']+' '+suffix for suffix in ('Name','ShortName','Description')]
        assert [r['source'] for r in triple]==[up['name'],up['shortName'],e['description_english_after_default_odds_prediction']]
        assert [r['translation'] for r in triple]==[e['name_ko'],e['short_ko'],e['description_ko']]
        assert [r['display_type'] for r in triple]==['item_name','default','item_description']
        assert all(r['match_mode']=='exact' and r['seed_missing'] is True and r['translation'] for r in triple)
        assert '[%s]'%up['name'] not in triple[-1]['translation']
        assert "(Hood's Gambler Trader)" not in triple[-1]['translation']
        assert '{' not in triple[-1]['translation'] and '}' not in triple[-1]['translation']
        src=triple[-1]['source'].splitlines();ko=triple[-1]['translation'].splitlines()
        assert len(src)==len(ko)
        assert src.count('==============================')==ko.count('==============================')
        assert sum(s.startswith('Loyalty Level ') for s in src)==sum(s.startswith('충성도 ') for s in ko)
        if e['progressive']:assert all('충성도 %d단계 확률:'%n in ko for n in (1,2,3,4))
        assert (e['description_ko'].count(' - ')==e['description_english_after_default_odds_prediction'].count(' - ')) if key!='gambling_50/50_mystery_box' else True
        current=0
        for lineno,(a,b) in enumerate(zip(src,ko)):
            am=NUMERIC.fullmatch(a)
            if am is None:continue
            bm=NUMERIC.fullmatch(b)
            assert bm and am['value']==bm['value'] and am['unit']==bm['unit'],(key,lineno,a,b)
            current+=1
            for numeric in ('13.125','13,125'):
                live=src.copy();live[lineno]=am['label']+numeric+am['unit']
                out=render('\n'.join(src),'\n'.join(live),'\n'.join(ko))
                assert out and out.splitlines()[lineno]==bm['label']+numeric+am['unit']
                live[lineno]='Unrelated reward - '+numeric+am['unit']
                assert render('\n'.join(src),'\n'.join(live),'\n'.join(ko)) is None
                live[lineno]=am['label']+numeric+('' if am['unit']=='%' else '%')
                assert render('\n'.join(src),'\n'.join(live),'\n'.join(ko)) is None
        assert current==e['odds_lines']==ref['template_occurrences'],(key,current)
        odds+=current;active+=bool(e['enabled_default']);prog+=bool(e['progressive'])
        if current:
            assert render('\n'.join(src),'\n'.join(src),'\n'.join(ko))=='\n'.join(ko)
            assert render('\n'.join(src),'Changed intro\n'+'\n'.join(src[1:]),'\n'.join(ko)) is None
            assert render('\n'.join(src),'\n'.join(src)+'\nInjected text','\n'.join(ko)) is None
        else:
            static+=1
            assert e['enabled_default'] is False and up['desc']=='Test Desc' and e['description_ko']=='테스트용 설명'
            assert render('\n'.join(src),'\n'.join(src),'\n'.join(ko)) is None
    assert (active,prog,odds,static)==(16,3,79,2)
    assert sum(not e['enabled_default'] for e in INFO['items'])==3
    assert '연구소' in INFO['items'][3]['description_ko']
    assert INFO['items'][3]['enabled_default'] is False
    assert INFO['items'][2]['description_ko'].splitlines().count('흔한 주사제 - 60%')==1
    assert ('르샬라' in INFO['items'][-1]['description_ko'] and '-YG' in INFO['items'][-1]['description_ko'])
    # Preserve odd upstream L2 sum=90%, do not auto-correct original numeric odds.
    assert sum(float(NUMERIC.fullmatch(s)['value']) for s in INFO['items'][2]['description_english_after_default_odds_prediction'].splitlines()[8:12] if NUMERIC.fullmatch(s))==90.0
    with (BASE/'R006/R006-ItemRows.csv').open(encoding='utf-8-sig',newline='') as f:
        csvrows=list(csv.DictReader(f))
    assert len(csvrows)==19 and [x['config_key'] for x in csvrows]==[x['config_key'] for x in INFO['items']]
    check_r005()
    print('OK: R006 19 boxes/57 rows; 16 active, 3 disabled, 3 progressive; 79 numeric odds; original+R005 preserved (Python static).')

if __name__=='__main__':check()
