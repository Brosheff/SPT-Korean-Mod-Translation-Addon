"""Static regression for Lots of Ammo 2.0.0 / R003 20 audited item locales.

This never launches WTT, SPT or Unity and must not be used as game-translation proof.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = (
    'ammo_9x19.json','ammo_300blk.json','ammo_357mag.json',
    'ammo_338lapua.json','ammo_762x51.json','ammo_556x45.json',
    'ammo_50ae.json','ammo_127x42_beowulf.json','ammo_boxes_556x45.json'
)
BASE = 'Lots-of-Ammo-2.0.0/Server/db/CustomItems/'


def check(profile_path, original_path):
    p = json.loads(Path(profile_path).read_text(encoding='utf-8'))
    assert p['mod_id']=='com.vinihns.lotsofammo' and p['mod_version']=='2.0.0'
    assert p['mod_name']=='Lots of Ammo'
    rows = p['channels']['locale']
    assert len(rows)>=60, 'R003 minimum 60 rows must remain'
    index = {r['key']:r for r in rows}
    assert len(index)==len(rows), 'duplicate locale key'
    source_ids=set()
    with zipfile.ZipFile(original_path) as z:
        for fn in FILES:
            originals=json.loads(z.read(BASE+fn).decode('utf-8'))
            for id_, obj in originals.items():
                source_ids.add(id_)
                en=obj['locales']['en']
                for prop, field in [('name','Name'),('shortName','ShortName'),('description','Description')]:
                    key=f'{id_} {field}'
                    r=index[key]
                    assert r['source']==en[prop],(fn,key)
                    if field=='Name':
                        assert r['match_mode']=='item_decorated' and r['display_type']=='item_name'
                        if fn=='ammo_boxes_556x45.json':
                            size='420' if '420' in en['name'] else '1200'
                            assert r['translation']==f'5.56x45mm M855 탄약 팩 ({size}발)'
                        else: assert r['translation']==en[prop]
                    elif field=='ShortName':
                        assert r['match_mode']=='exact' and r['translation']==en[prop]
                    else:
                        assert r['match_mode']=='exact' and r['display_type']=='item_description'
                        assert r['translation'] != en[prop]
                        assert r['translation'].endswith('니다.'),key
                        assert not r['translation'].startswith('['),'manual item header'
                        assert '\n(Lots of Ammo)' not in r['translation'],'manual mod credit'
                        assert r['translation'].count('\n\n') == en[prop].count('\n\n')
        others=['ammo_10x25.json','ammo_1163x40.json','ammo_1163x53r.json']
        for fn in others:
            assert not set(json.loads(z.read(BASE+fn)).keys())&source_ids,'R004 overlap'
        for name in z.namelist():
            if '/db/SharedItems/msga/' in name and name.endswith('.json'):
                assert not set(json.loads(z.read(name)).keys())&source_ids,'MSGA overlap'
    assert len(source_ids)==20
    assert source_ids.issubset({k.split(' ')[0] for k in index}), 'R003 rows must survive later rounds'
    # Critical meaning checks independently fixed to the inspected source content.
    desc={r['source']:r['translation'] for r in rows if r['key'].endswith(' Description')}
    def find(needle):
        found=[v for k,v in desc.items() if needle in k]
        assert len(found)==1,needle
        return found[0]
    assert all(x in find('16.2-gram') for x in ('16.2g','도탄'))
    assert '175그레인' in find('175-grain Boat Tail')
    assert '250그레인' in find('250-grain armor-piercing')
    assert all(x in find('eight lead balls in two layers') for x in ('8개','2층'))
    assert '300그레인' in find('300-grain Hornady FTX')
    assert all(x in find('350-grain Lehigh Defense Xtreme Penetrator on Starline') for x in ('350그레인','홈 4개'))
    assert '420발' in find('contains 420 rounds')
    assert '1,200발' in find('contains 1200 rounds')
    return len(source_ids),len(source_ids)*3


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--original', default=str(ROOT/'docs/reference-data/Lots-of-Ammo-2.0.0/Lots-of-Ammo-2.0.0.zip'))
    parser.add_argument('--profile',default=str(ROOT/'translations/Lots of Ammo.json'))
    args=parser.parse_args()
    n,m=check(args.profile,args.original)
    print(f'PASS: Lots of Ammo R003 {n} items / {m} original source fields (static only)')

if __name__=='__main__':main()
