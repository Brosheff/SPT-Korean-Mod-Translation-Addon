"""Data-only R001 contract for Hideout Posters 0.5.22 (not game execution)."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'translations' / 'Hideout Posters.json'
R = ROOT / 'docs' / 'records' / 'work-history' / 'HideoutPosters-0.5.22' / 'R001'

# Independently transcribed from report+original Mod.cs (baseline diagnostics require separate manual review).
KNOWN = {
  '6a1b0c0de0000000000a0001': ('Hideout rules','Hideout rule','A poster for your hideout: Hideout rules.'),
  '6a1b0c0de100e03b7cbf8254': ('Hideout rules','Hideout rule','A poster for your hideout: Hideout rules.'),
  '6a1b0c0de1fb6ca73627d757': ('Keep the generator running','Keep the gen','A poster for your hideout: Keep the generator running.'),
  '6a1b0c0de19441eccb5ac4f3': ('Lost dog','Lost dog','A poster for your hideout: Lost dog.'),
  '6a1b0c0de18ba47f81b8dca9': ('Steel Winter','Steel Winter','A poster for your hideout: Steel Winter.')
}
STEMS = {'Hideout rules': '6a1b0c0de100e03b7cbf8254',
         'Keep the generator running':'6a1b0c0de1fb6ca73627d757',
         'Lost dog':'6a1b0c0de19441eccb5ac4f3',
         'Steel Winter':'6a1b0c0de18ba47f81b8dca9'}

def run():
    p=json.loads(PROFILE.read_text(encoding='utf-8'))
    assert (p['schema_version'],p['target_spt'],p['mod_version'],p['mod_id'],p['mod_name']) == (1,'4.1.6','0.5.22','praedlab.hideoutposters','Hideout Posters')
    assert 'locale' in p['channels'] and set(p['channels']) <= {'locale', 'small_ui', 'server_messages'}
    rows=p['channels']['locale']
    assert len(rows)==15
    assert len({x['key'] for x in rows})==15
    assert rows[0]['match_mode']=='item_decorated' and sum('match_mode' in x for x in rows)==1
    assert set(x['key'] for x in rows)=={f'{id} {sf}' for id in KNOWN for sf in ('Name','ShortName','Description')}
    for id,values in KNOWN.items():
        for sf,val in zip(('Name','ShortName','Description'),values):
            row=next(x for x in rows if x['key']==f'{id} {sf}')
            assert row['source']==val,(row['key'],val,row['source'])
            assert row['translation'] and re.search('[가-힣]',row['translation'])
            assert row.get('display_type')==({'Name':'item_name','ShortName':None,'Description':'item_description'}[sf])
            assert '\n(' not in row['translation'] and '\n[' not in row['translation']
            if sf=='Description':
                assert 'Hideout Posters' not in row['translation'] and not row['translation'].startswith('[')
    for stem,id in STEMS.items():
        actual='6a1b0c0de1'+hashlib.md5(stem.lower().encode('utf-8')).hexdigest()[:14]
        assert actual==id,(stem,actual,id)
    # Dynamic user-added images cannot be handled by the fixed rule set. No broad fallback.
    dynamic='6a1b0c0de1'+hashlib.md5(b'my-custom-poster').hexdigest()[:14]
    assert not any(x['key'].startswith(dynamic) for x in rows)
    assert not any(x.get('seed_missing') or x.get('source_variants') for x in rows)
    # Legacy name varies with the first image. Its single exact source MUST remain narrow.
    assert next(x for x in rows if x['key']=='6a1b0c0de0000000000a0001 Name')['source']=='Hideout rules'
    assert next(x for x in rows if x['key']=='6a1b0c0de0000000000a0001 Name')['source']!='Steel Winter'
    # Entire existing translation set must retain unique IDs.
    count=0
    for other in sorted((ROOT/'translations').glob('*.json')):
        doc=json.loads(other.read_text(encoding='utf-8-sig'))
        if other!=PROFILE: assert doc.get('mod_id')!='praedlab.hideoutposters'
        count+=1
    assert count>=162,count
    evidence=json.loads((R/'R001-translations-15.json').read_text(encoding='utf-8'))
    assert evidence['rows']==rows
    print('OK: 15 keys, exact sources, 4 deterministic IDs, legacy safeguard, dynamic excluded, other profile IDs unique; profiles',count)

if __name__=='__main__':
    try:run()
    except Exception as e:print('FAIL:',e,file=sys.stderr); raise
