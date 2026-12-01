"""WTT Legends 1.0.1 R006 source-to-profile static checks. Does not prove runtime loading."""
import argparse, json, pathlib, sys, zipfile, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROFILE = ROOT/'translations/WTT Legends.json'
PREFIX = 'WTT-Legends-main/WTT-Legends/'

def check(original: pathlib.Path):
    doc=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    assert (doc['mod_id'],doc['mod_version'],doc['target_spt']) == ('com.wtt.legends','1.0.1','4.1.6')
    assert set(doc['channels'])=={'locale'}
    rows=doc['channels']['locale']; assert len(rows)==63
    assert len(set(r['key'] for r in rows)) == 63
    with zipfile.ZipFile(original) as z:
        def file(rel): return z.read(PREFIX+rel)
        def data(rel):return json.loads(file(rel))
        csproj=file('WTT-Legends.csproj').decode('utf-8-sig')
        plugin=file('WTTLegends.cs').decode('utf-8-sig')
        helper=file('Helpers/EcoQuestHelper.cs').decode('utf-8-sig')
        assert '<Version>1.0.1</Version>' in csproj
        assert 'com.wtt.legends' in plugin and 'com.wtt.commonlib' in plugin
        assert 'CreateCustomItems(assembly)' in plugin and 'CreateCustomAssortSchemes(assembly)' in plugin
        assert 'ecoQuestHelper.ModifyQuests()' in plugin
        assert helper.count('questHelper.AddWeaponsToKillCondition(')==12
        assert 'CreateCustomQuests' not in plugin and 'CreateCustomQuests' not in helper
        originals={}
        for f in ['AWM.json','Howa_Type_64.json']:
            p='Resources/db/CustomItems/'+f
            assert file(p)==file('bin/Debug/-1.0.1/'+p), f+' debug copy differs'
            originals.update(data(p))
        assert len(originals)==21
        expected={}
        for id,item in originals.items():
            assert len(id)==24 and 'en' in item['locales']
            en=item['locales']['en']
            for field,lower in [('Name','name'),('ShortName','shortName'),('Description','description')]:
                expected[id+' '+field]=en[lower]
        assert {r['key']:r['source'] for r in rows}==expected
        for r in rows:
            key=r['key']; id,field=key.rsplit(' ',1)
            assert r['translation']
            assert r['match_mode']==('item_decorated' if field=='Name' else 'exact')
            if field=='Name':
                assert r.get('display_type')=='item_name'
                assert '탄창' in r['translation'] if 'magazine' in r['source'].lower() else True
            elif field=='Description':
                assert r.get('display_type')=='item_description'
                assert r['translation'].endswith(('다.','…'))
                assert '[%' not in r['translation'] and '\n(WTT Legends)' not in r['translation']
            else:assert not r.get('display_type')
            assert not r.get('source_variants')
        # Verify actual per-item distinctions, fixed numbers, and original-truncated description handling.
        bykey={r['key']:r for r in rows}
        for id,rounds in [('6b087ba316116decd22bf0c2','5'),('6b087bda16116decd22bf0c3','7'),('67f757e76a8379e1874e8556','20')]:
            assert bykey[id+' Name']['translation'].startswith(rounds+'발, ')
            assert rounds+'발' in bykey[id+' Description']['translation']
        for id,n,length in [('6b087cac16116decd22bf0c5','20','508'),('6b087cc516116decd22bf0c7','27','686'),('6b087cf216116decd22bf0c9','27','686'),('6b087d1016116decd22bf0cb','32','813')]:
            assert n+'인치' in bykey[id+' Name']['translation']
            assert length+'mm' in bykey[id+' Description']['translation']
        assert expected['6b070da47d0e825f4a7e71b7 Description'].endswith('over extremely')
        assert bykey['6b070da47d0e825f4a7e71b7 Description']['translation'].endswith('극도로…')
        assert '1.375' in bykey['6b087e5e16116decd22bf0cd Description']['translation']
        assert '12.0' in bykey['6b087e5e16116decd22bf0cd Description']['translation']
        assert '1989~1990' in bykey['67f757e6e60606b56610261d Description']['translation']
        assert '30정' in bykey['67f757e6e60606b56610261d Description']['translation']
        # Preset names and quest IDs are not locale source strings.
        assert [originals['6b070da47d0e825f4a7e71b7']['weaponPresets'][0]['_name'],originals['67f757e6e60606b56610261d']['weaponPresets'][0]['_name']] == ['L115','TYPE64']
        assert all(not r['key'].endswith(' preset') for r in rows)
        all_keys=set()
        for p in (ROOT/'translations').glob('*.json'):
            if p==PROFILE: continue
            other=json.loads(p.read_text(encoding='utf-8-sig'))
            all_keys.update(r['key'] for r in other['channels'].get('locale',[]) if r.get('key'))
        assert not set(expected)&all_keys, 'overlapping translated locale keys'
    print('OK WTT Legends R006: 21 distinct items, 63 exact locale keys; quest/preset roles, duplicate guards and numeric/terminology checks')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original',type=pathlib.Path,required=True)
    a=ap.parse_args();check(a.original)
