"""GamblerTrader 2.0.1 R005 item-by-item equipment/key translation regression.

Uses original mirrored LootBoxInfo.json + independent R001 probability predictions;
this is Python static inspection, NOT C# execution or SPT UI verification.
"""
from __future__ import annotations
import json
import re
from pathlib import Path
import json5
from test_gambler_trader_weapon_loadout_r004 import render, check as check_r004

ROOT=Path(__file__).resolve().parents[2]
HIST=ROOT/'docs/records/work-history/SPT-GamblerTrader-2.0.1'
REF=ROOT/'docs/reference-data/SPT-GamblerTrader-2.0.1'
SRC=json.loads((REF/'lootbox-data/LootBoxInfo.json').read_text(encoding='utf-8'))['Items']
AUDIT=json.loads((HIST/'R001/R001-OddsAudit.json').read_text(encoding='utf-8'))['items']
R005=json.loads((HIST/'R005/R005-ItemRows.json').read_text(encoding='utf-8'))['items']
ROWS=json.loads((ROOT/'translations/SPT-GamblerTrader.json').read_text(encoding='utf-8'))['channels']['locale']
CONFIG=json5.loads((REF/'config/config.jsonc').read_text(encoding='utf-8'))
NUMERIC=re.compile(r'\A(?P<label>.+? - )(?P<value>[+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)(?P<unit>%?)\Z')


def check():
    assert len(SRC)==129 and len(AUDIT)==129 and len(R005)==32 and len(ROWS)>=335
    assert len({r['key'] for r in ROWS})==len(ROWS)
    assert [x['index'] for x in R005]==list(range(79,111))
    # Existing 239 rows are mechanically frozen against the R004 reviewed data.
    legacy=[('R001/R001-TraderRows.csv',5),('R003/R003-AmmoRows.json',20),('R004/R004-WeaponLoadoutRows.json',28)]
    assert all((HIST/path).is_file() for path,_ in legacy)
    assert R005[0]['config_key']=='gambling_keys_customs'
    assert R005[-1]['config_key']=='gambling_premium_armor_mystery_box'
    odds_count=0; active_count=0; progressive_count=0
    for index,((key,item),e,audit) in enumerate(zip(list(SRC.items())[78:110], R005,AUDIT[78:110])):
        assert (e['config_key'],e['id'],e['index'])==(key,item['_id'],79+index)
        assert audit['config_key']==key and audit['id']==item['_id']
        assert e['name_en']==item['name'] and e['short_en']==item['shortName']
        assert audit['description_source_template']==item['desc']==e['description_original_template']
        assert e['description_english_after_default_odds_prediction']==audit['description_after_evaluation_invariant_culture_prediction']
        assert e['enabled_default']==audit['active_by_default']==CONFIG['Items'][key]['enable']
        assert e['progressive']==audit['progressive']==CONFIG['Items'][key]['progressive']
        active_count+=bool(e['enabled_default']);progressive_count+=bool(e['progressive'])
        triple=ROWS[239+index*3:239+(index+1)*3]
        assert [r['key'] for r in triple]==[item['_id']+' '+field for field in ('Name','ShortName','Description')]
        assert [r['source'] for r in triple]==[item['name'],item['shortName'],e['description_english_after_default_odds_prediction']]
        assert [r['translation'] for r in triple]==[e['name_ko'],e['short_ko'],e['description_ko']]
        assert [r['display_type'] for r in triple]==['item_name','default','item_description']
        assert all(r['match_mode']=='exact' and r['seed_missing'] is True for r in triple)
        assert all(r['translation'] for r in triple)
        assert '(Hood\'s Gambler Trader)' not in e['description_ko']
        assert '['+e['name_en']+']' not in e['description_ko']
        assert '{' not in e['description_ko'] and '}' not in e['description_ko']
        eng=e['description_english_after_default_odds_prediction'].splitlines()
        kor=e['description_ko'].splitlines()
        assert len(eng)==len(kor)
        assert eng.count('==============================')==kor.count('==============================')
        assert sum(x.startswith('Loyalty Level ') for x in eng)==sum(x.startswith('충성도 ') for x in kor)
        if e['progressive']:
            assert all('충성도 '+str(n)+'단계 확률:' in kor for n in range(1,5))
        count=0
        for rowno,(a,b) in enumerate(zip(eng,kor)):
            m=NUMERIC.fullmatch(a)
            if m is None:continue
            n=NUMERIC.fullmatch(b)
            assert n and m['value']==n['value'] and m['unit']==n['unit'],(key,rowno,a,b)
            count+=1
            for changed_value in ('13.125','13,125'):
                live=eng.copy(); live[rowno]=m['label']+changed_value+m['unit']
                output=render('\n'.join(eng),'\n'.join(live),'\n'.join(kor))
                assert output and output.splitlines()[rowno]==n['label']+changed_value+m['unit'],(key,rowno)
                live[rowno]='Unrelated item - '+changed_value+m['unit']
                assert render('\n'.join(eng),'\n'.join(live),'\n'.join(kor)) is None
                live[rowno]=m['label']+changed_value+('' if m['unit']=='%' else '%')
                assert render('\n'.join(eng),'\n'.join(live),'\n'.join(kor)) is None
        assert count==e['odds_lines']==audit['template_occurrences']
        odds_count+=count
        if count:
            assert render('\n'.join(eng),'\n'.join(eng),'\n'.join(kor))=='\n'.join(kor)
            assert render('\n'.join(eng),'Bad intro\n'+'\n'.join(eng[1:]),'\n'.join(kor)) is None
            assert render('\n'.join(eng),'\n'.join(eng)+'\nExtra','\n'.join(kor)) is None
        else:
            assert e['enabled_default'] is False and eng==['Test Desc'] and kor==['테스트용 설명']
            assert render('\n'.join(eng),'\n'.join(eng),'\n'.join(kor)) is None
    assert active_count==26 and progressive_count==5 and odds_count==102
    assert sum(e['enabled_default'] is False for e in R005)==6
    cpp=(ROOT/'src/GamblerTraderOddsLocale.cs').read_text(encoding='utf-8')
    assert 'source.Groups["unit"].Value' in cpp and 'live.Groups["unit"].Value' in cpp
    check_r004()  # R004 -> R003 -> R002 also check the previous 239 rows.
    print('OK: R005 32 item triples/96 rows, 26 default-active, 6 disabled, 5 progressive, 102 numeric odds and R002-R004 regression (Python static model).')

if __name__=='__main__':check()
