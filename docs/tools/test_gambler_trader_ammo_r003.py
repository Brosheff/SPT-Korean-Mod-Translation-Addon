"""R003 source-backed static contract for 20 GamblerTrader ammo mystery containers.

This test models odds replacement but DOES NOT execute C# or SPT. Source JSON/odds
predictions are separately compared with immutable reference-data and the R001 audit.
"""
from __future__ import annotations
import csv
import json
import re
from pathlib import Path
from test_gambler_trader_odds import render, check as check_r002

ROOT=Path(__file__).resolve().parents[2]
UP=json.loads((ROOT/'docs/reference-data/SPT-GamblerTrader-2.0.1/lootbox-data/LootBoxInfo.json').read_text(encoding='utf-8'))['Items']
AUDIT=json.loads((ROOT/'docs/records/work-history/SPT-GamblerTrader-2.0.1/R001/R001-OddsAudit.json').read_text(encoding='utf-8'))['items']
ROWS=json.loads((ROOT/'translations/SPT-GamblerTrader.json').read_text(encoding='utf-8'))['channels']['locale']
REVIEW=json.loads((ROOT/'docs/records/work-history/SPT-GamblerTrader-2.0.1/R003/R003-AmmoRows.json').read_text(encoding='utf-8'))['items']
ODDS=re.compile(r'(?P<before>.+? - )(?P<percentage>[+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)%\Z')

def check():
    assert len(ROWS)>=155 and len(REVIEW)==20
    keys=[row['key'] for row in ROWS]
    assert len(set(keys))==len(keys),'duplicate locale keys'
    assert all(row.get('mod_version') is None for row in ROWS)
    assert [a['config_key'] for a in AUDIT[30:50]]==list(UP)[30:50]
    assert len(UP)==129
    assert sum(1 for x in ROWS if x['key'].endswith(' Description'))>=50
    for j,(config_key,upstream) in enumerate(list(UP.items())[30:50]):
        ref=AUDIT[30+j]
        review=REVIEW[j]
        assert review['index']==30+j and review['config_key']==config_key
        assert upstream['_id']==ref['id']==review['id']
        assert ref['active_by_default'] and ref['progressive'] and ref['odds_level_count']==4
        name,short,desc=ROWS[95+j*3:95+j*3+3]
        assert [a['key'] for a in (name,short,desc)]==[
            upstream['_id']+' '+f for f in ('Name','ShortName','Description')]
        assert all(a['match_mode']=='exact' and a['seed_missing'] is True for a in (name,short,desc))
        assert name['display_type']=='item_name' and short['display_type']=='default' and desc['display_type']=='item_description'
        assert name['source']==upstream['name'] and short['source']==upstream['shortName']
        assert short['translation']==short['source'], 'ammo caliber short names must remain unchanged'
        assert desc['source']==ref['description_after_evaluation_invariant_culture_prediction']
        assert ref['description_source_template']==upstream['desc']
        assert desc['translation']==review['description_translation']
        assert '[%s]'%name['source'] not in desc['translation']
        assert "(Hood's Gambler Trader)" not in desc['translation']
        assert '{Common Rounds}' not in desc['translation']
        source_lines=desc['source'].split('\n'); korean_lines=desc['translation'].split('\n')
        assert len(source_lines)==len(korean_lines)==21
        assert [x for x in korean_lines if x=='==============================']==['==============================']*4
        assert all('충성도 '+str(level)+'단계 확률:' in korean_lines for level in range(1,5))
        count=0
        for lineno,(s,k) in enumerate(zip(source_lines,korean_lines)):
            odds=ODDS.fullmatch(s)
            if not odds:continue
            count+=1
            target=ODDS.fullmatch(k)
            assert target and odds['percentage']==target['percentage']
            live=source_lines.copy()
            live[lineno]=odds['before']+'13.125%'
            changed=render(desc['source'],'\n'.join(live),desc['translation'])
            assert changed and changed.splitlines()[lineno]==target['before']+'13.125%'
            live[lineno]=odds['before']+'13,125%'
            changed=render(desc['source'],'\n'.join(live),desc['translation'])
            assert changed and changed.splitlines()[lineno]==target['before']+'13,125%'
            live[lineno]='Wrong payout - 13.125%'
            assert render(desc['source'],'\n'.join(live),desc['translation']) is None
        assert count==12, (config_key,count)
        assert render(desc['source'],desc['source'],desc['translation'])==desc['translation']
        assert render(desc['source'],'Changed intro\n'+'\n'.join(source_lines[1:]),desc['translation']) is None
        assert render(desc['source'],desc['source']+'\nInjected extra line',desc['translation']) is None
        assert render(desc['source'],desc['source'].replace('Loyalty Level 1 Odds:','Changed chance heading:'),desc['translation']) is None
        assert '5~15발' in desc['translation'] if j in (0,1) else '5~60발' in desc['translation']
        if j==0: assert '5~60발' in desc['translation']
        if j==19: assert desc['translation'].count('5~60발')==2
    # Legacy R002 test is intentionally scoped to its first 30 items; test it again.
    check_r002()
    for token in ['internal static bool TryRender', 'OddsLine.Match(sourceLines[i])', 'string.Equals(source.Groups["label"].Value', 'oddsRows == 0']:
        assert token in (ROOT/'src/GamblerTraderOddsLocale.cs').read_text()
    for token in ['GamblerTraderOddsLocale.TryRender(body, source', 'english.TryGetValue(key, out var actualEnglish)']:
        assert token in (ROOT/'src/ClientLocaleModOverlay.cs').read_text()
    print('OK: R003 20 ammo boxes, 60 rows (20 caliber abbreviations source-kept), 240 per-level odds rows, changed odds/negative matches and R002 regression (Python static model).')

if __name__=='__main__':check()
