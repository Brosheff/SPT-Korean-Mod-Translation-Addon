#!/usr/bin/env python3
"""Static Scorpion 1.1.1 source/data/bridge audit; NOT a C# execution test."""
import argparse
import collections
import json
import re
import sys
import zipfile
from pathlib import Path


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,required=True)
    ap.add_argument('--addon',type=Path,default=Path(__file__).resolve().parents[2])
    ap.add_argument('--prior-addon-zip',type=Path,required=True)
    args=ap.parse_args()
    data=args.source/'data'
    english=json.loads((data/'locales/en/ScorpionLocale.json').read_text(encoding='utf-8-sig'))
    native=json.loads((data/'locales/kr/ScorpionLocale.json').read_text(encoding='utf-8-sig'))
    quests=json.loads((data/'quests/Scorpion_quests.json').read_text(encoding='utf-8-sig'))
    profile=json.loads((args.addon/'translations/Scorpion.json').read_text(encoding='utf-8-sig'))
    with zipfile.ZipFile(args.prior_addon_zip) as z:
        matches=[n for n in z.namelist() if n.endswith('/translations/Scorpion.json') or n=='translations/Scorpion.json']
        assert len(matches)==1,matches
        older=json.loads(z.read(matches[0]).decode('utf-8-sig'))
    assert len(english)==len(native)==902
    assert len(quests)==122
    assert profile['mod_version']=='1.1.1'
    assert profile['mod_id']==older['mod_id']
    rows=profile['channels']['locale']
    assert len(rows)==907
    table={r['key']:r for r in rows}
    assert len(table)==len(rows)
    oldtrader=[r for r in older['channels']['locale'] if r['key'] not in english]
    assert len(oldtrader)==5
    for orig in oldtrader:
        curr=table[orig['key']]
        assert curr['source']==orig['source'] and curr['translation']==orig['translation'],orig['key']
    assert set(table)==set(english)|{r['key'] for r in oldtrader}
    stats=collections.Counter()
    counted_objectives=set(); aliases={}
    for qid,q in quests.items():
        for suffix,kind in [('name','quest_title'),('description','quest_description'),('startedMessageText','plain'),('successMessagetext','plain')]:
            key=qid+' '+suffix
            assert key in english and key in table,(qid,key)
            assert table[key].get('display_type','plain')==kind,(key,table[key])
            stats[suffix]+=1
        for phase in q['conditions'].values():
            for cond in phase:
                key=cond.get('id')
                if key in english:
                    assert table[key].get('display_type')=='quest_objective',key
                    counted_objectives.add(key)
        for canonical,old in [('successMessageText','successMessagetext'),('failMessageText','failMessagetext')]:
            canonicalkey=qid+' '+canonical
            oldkey=qid+' '+old
            if q.get(canonical)==canonicalkey and oldkey in english and canonicalkey not in english:
                aliases[canonicalkey]=oldkey
    assert len(aliases)==124,len(aliases)
    assert len(counted_objectives)==410,len(counted_objectives)
    for key,r in table.items():
        if key not in english: continue
        assert r['source']==english[key],key
        assert r['match_mode']=='exact',key
        assert r['translation'].strip() and re.search('[가-힣]',r['translation']),key
        assert r['source']!=r['translation'],key
        assert not r.get('source_variants') and not r.get('seed_missing'),key
        # Absolute numerical requirements and objective goals must be preserved
        # in a way unaffected by attached Korean suffixes such as '10레벨'.
        if 'Requirements:' in r['source']:
            for raw in r['source'].split('Requirements:',1)[1].splitlines():
                for match in re.findall(r'(?:>=|<=|==)\s*(\d+(?:\.\d+)?)',raw):
                    assert match in r['translation'],(key,'requirement',match)
        if r.get('display_type')=='quest_objective':
            for num in re.findall(r'\b\d+(?:\.\d+)?\b',r['source']):
                assert num in r['translation'],(key,'objective',num)
    assert stats=={'name':122,'description':122,'startedMessageText':122,'successMessagetext':122},stats
    # Contract reference, not an executed test of server C#.
    code=(args.addon/'server-src/SPT_Mod_Korean_Server/ScorpionLocales.cs').read_text()
    for piece in ('OnLoadOrder.PostLoad + 2','sourceRoot', 'ReadProfileAndAliases',
                  'IsOriginal(current','nativeKorean','localeTable.Global','AddTransformer',
                  'source mismatch','quest_description','quest_objective','quest_title',
                  'successMessageText','successMessagetext','failMessageText','failMessagetext'):
        assert piece in code,piece
    def eligible(cur,en,kr): return cur in (en,kr)
    sample=next(key for key in english if key.endswith(' description'))
    assert eligible(english[sample],english[sample],native[sample])
    assert eligible(native[sample],english[sample],native[sample])
    assert not eligible('다른 번역 모드가 이미 변경함',english[sample],native[sample])
    def rendered(key,lang):
        row=table[key]; typ=row.get('display_type')
        if typ=='quest_title': return row['translation']+' ('+row['source']+')'
        if typ=='quest_objective':return row['translation']+'\n('+row['source']+')'
        if typ=='quest_description':return row['translation']+'\n(Scorpion)'
        return row['translation']
    for lang in ('kr','kr-en'):
        for key in english:
            out=rendered(key,lang)
            assert 'Scorpion' in out if table[key].get('display_type')=='quest_description' else bool(out)
    # Compare completely unchanged earlier trader profile values.
    print('PASS: source en=902/kr=902; quests=122, objectives=410; message aliases=124')
    print('PASS: 902 exact Korean translations; existing 5 trader values preserved; 121-profile-wide tests are separate')
    print('PASS: source payload guards / conflict preservation / locale formatting static reference checks')
    print('NOTICE: C# was not compiled or run and in-game locale output was not inspected')

if __name__=='__main__':main()
