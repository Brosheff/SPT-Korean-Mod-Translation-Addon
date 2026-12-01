"""Beretta 93R Raffica 1.1.3 R001 targeted source + regression checks.
Usage: python -B docs/tools/test_20261129_beretta93r_r001.py --original /path/93R-Migration-r4-1-6.zip --baseline /path/previous-addon.zip
"""
import argparse, csv, io, json, pathlib, sys, zipfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
NAME='translations/93R Migration.json'
IDS=('3293f0a8287d4ab48682b517','727645411b11fbde71515ecb')
EXPECTED={
IDS[0]:('93R SM M9 조준경 장착판','93R SM M9','베레타 93R에 사용하는 조준경 장착판으로, 검증된 SM M9 마운트 계열을 지원합니다.'),
IDS[1]:('93R SM 220-239 조준경 장착판','93R SM220','베레타 93R에 사용하는 조준경 장착판으로, 검증된 SM 220-239 마운트 계열과 ACRO를 지원합니다.')
}
FIELDS=('Name','ShortName','Description')
LOC_FIELDS=('name','shortName','description')

def check(profile, old, src):
    if profile['mod_id']!='source3.93r_migration' or profile['mod_version']!='1.1.3':return 'profile identifier or version mismatch'
    if len(profile['channels']['locale'])!=30:return 'expected 30 locale rows'
    rows=profile['channels']['locale']
    if rows[:24]!=old['channels']['locale']:return 'legacy 24 rows changed'
    if len({r['key'] for r in rows})!=30:return 'duplicate keys'
    if len(src)!=10:return 'source item count changed'
    for id_,ko in EXPECTED.items():
        obj=src[id_]['locales']['en']
        for i,(field,lf) in enumerate(zip(FIELDS,LOC_FIELDS)):
            key=f'{id_} {field}'
            row=next((x for x in rows if x['key']==key),None)
            if not row:return 'missing row '+key
            if row['source']!=obj[lf]:return 'source mismatch '+key
            if row['translation']!=ko[i]:return 'Korean meaning/model mismatch '+key
            if any(x in row for x in ('translation_bilingual','source_variants','source_alternatives')):return 'unnecessary variant/manual bilingual '+key
            if field=='Name' and row.get('match_mode')!='item_decorated':return 'Name must use inherited item_decorated'
    all_keys={f'{id_} {field}' for id_ in src for field in FIELDS}
    if set(r['key'] for r in rows)!=all_keys:return 'unmapped or unexpected item key'
    return None

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--original',required=True);parser.add_argument('--baseline',required=True);args=parser.parse_args()
    with zipfile.ZipFile(args.original) as z:
        src=json.loads(z.read('93r-migration/db/CustomItems/templates.json'))
        meta=z.read('93r-migration/Metadata.cs').decode('utf-8')
        loader=z.read('93r-migration/Mod.cs').decode('utf-8')
    assert 'new("1.1.3")' in meta and 'com.zincropes.beretta93r' in meta
    assert 'CreateCustomItems(assembly)' in loader and 'RegisterPresetLocale(localeTable)' in loader
    with zipfile.ZipFile(args.baseline) as z: old=json.loads(z.read(NAME))
    profile=json.loads((ROOT/NAME).read_text('utf-8'))
    assert check(profile,old,src) is None,check(profile,old,src)
    assert old['mod_version']=='1.1.2' and len(old['channels']['locale'])==24
    mutations=[]
    def m(fn):
        p=json.loads(json.dumps(profile,ensure_ascii=False));s=json.loads(json.dumps(src,ensure_ascii=False));fn(p,s)
        reason=check(p,old,s)
        assert reason is not None,'mutant escaped'
        mutations.append(reason)
    m(lambda p,s:p['channels']['locale'].pop())
    m(lambda p,s:p['channels']['locale'][-1].update(source='WRONG DESCRIPTION'))
    m(lambda p,s:p['channels']['locale'][24].update(key='f'*24+' Name'))
    m(lambda p,s:p['channels']['locale'][24].update(translation='광학장비'))
    m(lambda p,s:p['channels']['locale'][26].update(translation='원문을 번역하지 않은 설명'))
    m(lambda p,s:p['channels']['locale'][29].update(translation='ACRO 미지원'))
    m(lambda p,s:p['channels']['locale'].append(dict(p['channels']['locale'][-1])))
    m(lambda p,s:p.update(mod_version='1.1.2'))
    m(lambda p,s:p['channels']['locale'][0].update(translation='구번역 손상'))
    m(lambda p,s:p['channels']['locale'][27].update(match_mode='exact'))
    m(lambda p,s:p['channels']['locale'][28].update(translation='잘못 바꾼 약칭'))
    md=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text('utf-8')
    assert '| 93R Migration.json | 1.1.3 |' in md
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        csvdata=list(csv.DictReader(f))
    rec=[x for x in csvdata if x['filename']=='93R Migration.json'];assert len(rec)==1 and rec[0]['version']=='1.1.3'
    assert rec[0]['archive']=='93R-Migration-r4-1-6.zip'
    note=(ROOT/'note/번역지원모드목록.md').read_text('utf-8');assert '93R Migration' in note and '1.1.3' in note
    print('PASS: 10 source items, existing 24 rows preserved, new 6 rows, 30 key/source mappings, version ledger+public list')
    print(f'PASS: {len(mutations)} independent negative mutation cases rejected')
    for i,x in enumerate(mutations,1): print(f'  negative-{i}: {x}')
if __name__=='__main__':main()
