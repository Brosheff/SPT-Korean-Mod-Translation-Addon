"""Static contract checks for 30 SPT-GamblerTrader v2.0.1 currency containers.
These checks do not execute the C# addon or confirm the SPT runtime.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = json.loads((ROOT / "translations/SPT-GamblerTrader.json").read_text(encoding="utf-8"))
ROWS = DATA["channels"]["locale"]
PERCENT = re.compile(r"\A(?P<label>.+? - )(?P<number>[+-]?\d+(?:[.,]\d+)?(?:[eE][+-]?\d+)?)%\Z")

def render(source, incoming, translation):
    s, i, t = source.splitlines(), incoming.splitlines(), translation.splitlines()
    if len(s) != len(i) or len(s) != len(t): return None
    result=[]; odds=0
    for a,b,c in zip(s,i,t):
        am,bm,cm=PERCENT.fullmatch(a),PERCENT.fullmatch(b),PERCENT.fullmatch(c)
        if not am:
            if a != b:return None
            result.append(c);continue
        if not bm or not cm or am['label'] != bm['label']:return None
        result.append(cm['label']+bm['number']+'%');odds+=1
    return '\n'.join(result) if odds else None

def check():
    assert DATA['mod_id']=='com.hood.gamblertrader' and DATA['mod_version']=='2.0.1'
    assert len(ROWS)>=95 and (len(ROWS)-5)%3==0  # Validate this round's initial 30 independently
    for index in range(30):
        name,short,desc=ROWS[5+3*index:8+3*index]
        ident=name['key'].rsplit(' ',1)[0]
        assert short['key']==ident+' ShortName' and desc['key']==ident+' Description'
        assert len(ident)==24
        assert name['display_type']=='item_name' and desc['display_type']=='item_description'
        assert all(x['match_mode']=='exact' and x['seed_missing'] is True for x in (name,short,desc))
        src=desc['source'];ko=desc['translation']
        assert '['+name['source']+']' not in ko and "(Hood's Gambler Trader)" not in ko
        assert render(src,src,ko)==ko
        lines=src.splitlines()
        for n,line in enumerate(lines):
            m=PERCENT.fullmatch(line)
            if not m:continue
            changed=lines.copy();changed[n]=m['label']+'13.125%'
            assert '13.125%' in render(src,'\n'.join(changed),ko)
            changed[n]=m['label']+'13,125%'
            assert '13,125%' in render(src,'\n'.join(changed),ko)
            bad=lines.copy();bad[n]='Changed payout - 20%'
            assert render(src,'\n'.join(bad),ko) is None
        assert render(src,'NOT AN ITEM DESCRIPTION',ko) is None
        assert render(src,src+'\nExtra source line',ko) is None
        assert len(src.splitlines())==len(ko.splitlines())
    assert ROWS[5+3*17]['source']=='Coinflip 2.5K Dollars'  # actual upstream text
    assert ROWS[5+3*17]['translation']=='동전 던지기 2,500달러'  # not a silent price edit
    cpp=(ROOT/'src/GamblerTraderOddsLocale.cs').read_text()
    overlay=(ROOT/'src/ClientLocaleModOverlay.cs').read_text()
    for token in ('internal static bool TryRender','RegexOptions.CultureInvariant','string.Equals(source.Groups["label"].Value','oddsRows == 0'):
        assert token in cpp
    for token in ('GamblerTraderOddsLocale.TryRender(', 'english.TryGetValue(key, out var actualEnglish)', '(string)e["mod_id"] == "com.hood.gamblertrader"'):
        assert token in overlay
    print('OK: 30 currency items, 90 rows; source preservation, numeric odds replacement, unknown labels rejected (Python static model)')

if __name__=='__main__':check()
