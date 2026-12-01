"""GamblerTrader 2.0.1 R004 source-backed static regression test.

Does not compile C# or demonstrate SPT in-game output. It preserves earlier
50 boxes and simulates the odds-only branch, including an upstream typo.
"""
from __future__ import annotations
import json
import re
from pathlib import Path
from test_gambler_trader_ammo_r003 import check as prior_round_check

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'docs/records/work-history/SPT-GamblerTrader-2.0.1'
up=json.loads((ROOT/'docs/reference-data/SPT-GamblerTrader-2.0.1/lootbox-data/LootBoxInfo.json').read_text(encoding='utf-8'))['Items']
audit=json.loads((BASE/'R001/R001-OddsAudit.json').read_text(encoding='utf-8'))['items']
rows=json.loads((ROOT/'translations/SPT-GamblerTrader.json').read_text(encoding='utf-8'))['channels']['locale']
review=json.loads((BASE/'R004/R004-WeaponLoadoutRows.json').read_text(encoding='utf-8'))['items']
numline=re.compile(r'\A(?P<label>.+? - )(?P<number>[+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)(?P<unit>%?)\Z')

def render(expected, live, target):
    src, obs, ko = expected.splitlines(), live.splitlines(), target.splitlines()
    if len(src)!=len(obs) or len(src)!=len(ko): return None
    result=[];matched=0
    for s,o,t in zip(src,obs,ko):
        sm=numline.fullmatch(s)
        if sm is None:
            if s!=o:return None
            result.append(t)
            continue
        om=numline.fullmatch(o);tm=numline.fullmatch(t)
        if om is None or tm is None or sm['label']!=om['label'] or sm['unit']!=om['unit'] or sm['unit']!=tm['unit']:
            return None
        result.append(tm['label']+om['number']+om['unit']);matched+=1
    return '\n'.join(result) if matched else None

def check():
    assert len(up)==129 and len(rows)>=239 and len(review)==28
    assert len({r['key'] for r in rows})==len(rows)
    assert list(up)[50:78]==[r['config_key'] for r in review]
    assert len([r for r in review if r['source_index_1based']<=64])==14
    assert len([r for r in review if r['source_index_1based']>=65])==14
    for j,((config_key,original),r) in enumerate(zip(list(up.items())[50:78],review)):
        ref=audit[j+50]
        assert r['config_key']==ref['config_key']==config_key
        assert original['_id']==ref['id']==r['id']
        assert r['source_index_1based']==51+j
        assert ref['active_by_default']==r['active_by_default']==True
        assert original['name']==r['name_source']
        assert original['shortName']==r['short_source']
        assert original['desc']==r['description_template']==ref['description_source_template']
        triple=rows[155+j*3:155+j*3+3]
        for entry,field,source,korean,display in zip(triple,['Name','ShortName','Description'],
                ['name_source','short_source','description_default_source'],
                ['name_translation','short_translation','description_translation'],
                ['item_name','default','item_description']):
            assert entry['key']==r['id']+' '+field
            assert entry['source']==r[source] and entry['translation']==r[korean]
            assert entry['display_type']==display and entry['match_mode']=='exact' and entry['seed_missing'] is True
        default=ref['description_after_evaluation_invariant_culture_prediction']
        assert r['description_default_source']==default
        src_lines=default.split('\n');ko_lines=r['description_translation'].split('\n')
        assert len(src_lines)==len(ko_lines)
        assert src_lines.count('==============================')==ko_lines.count('==============================')
        assert '[%s]'%r['name_source'] not in r['description_translation']
        assert "(Hood's Gambler Trader)" not in r['description_translation']
        assert not ('{' in r['description_translation'] or '}' in r['description_translation'])
        assert all('충성도 '+str(x)+'단계 확률:' in ko_lines for x in range(1,5)) if ref['progressive'] and '{' in original['desc'] else True
        observed=0
        for line_no,(s,k) in enumerate(zip(src_lines,ko_lines)):
            sm=numline.fullmatch(s)
            if not sm:continue
            observed+=1
            km=numline.fullmatch(k)
            assert km and km['number']==sm['number'] and km['unit']==sm['unit'],(config_key,line_no,s,k)
            live=src_lines.copy()
            live[line_no]=sm['label']+'13.125'+sm['unit']
            rendered=render(default,'\n'.join(live),r['description_translation'])
            assert rendered and rendered.splitlines()[line_no]==km['label']+'13.125'+sm['unit']
            live[line_no]=sm['label']+'13,125'+sm['unit']
            rendered=render(default,'\n'.join(live),r['description_translation'])
            assert rendered and rendered.splitlines()[line_no]==km['label']+'13,125'+sm['unit']
            live[line_no]='Other payout - 13.125'+sm['unit']
            assert render(default,'\n'.join(live),r['description_translation']) is None
            live[line_no]=sm['label']+'13.125'+('' if sm['unit']=='%' else '%')
            assert render(default,'\n'.join(live),r['description_translation']) is None, 'unit mismatch must reject'
        assert observed==r['odds_entries']
        if observed:
            assert render(default,default,r['description_translation'])==r['description_translation']
            assert render(default,'Wrong intro\n'+'\n'.join(src_lines[1:]),r['description_translation']) is None
            assert render(default,default+'\nextra',r['description_translation']) is None
        else:
            assert '{' not in original['desc']
            assert render(default,default,r['description_translation']) is None, 'static no-odds descriptions use normal exact branch'
    assert sum(r['odds_entries'] for r in review)==286
    exceptional=[r for r in review if r['nonpercent_odds_rows']]
    assert len(exceptional)==1 and exceptional[0]['config_key']=='gambling_ar_weapon_mystery_box' and exceptional[0]['nonpercent_odds_rows']==[18]
    cpp=(ROOT/'src/GamblerTraderOddsLocale.cs').read_text(encoding='utf-8')
    assert '(?<unit>%?)' in cpp and 'source.Groups["unit"].Value, live.Groups["unit"].Value' in cpp and '.Append(live.Groups["unit"].Value)' in cpp
    prior_round_check()
    print('OK: R004 28 boxes/84 rows, 286 numeric odds, one original no-percent odds, all prior 50-box source checks (Python static model).')

if __name__=='__main__':check()
