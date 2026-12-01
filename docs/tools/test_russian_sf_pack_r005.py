#!/usr/bin/env python3
"""R005: SVCh/SVDM source and protected-profile static regression; not game/build proof."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[2]
REF=ROOT/'docs/reference-data/Russian-SF-Pack-2.0.2/R005/CustomItems'
PROFILE=ROOT/'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
FILES={'SVCH.json': '78f3b9c0f3f21024717989d5b068ae93493f562dd51d30bda7ca5f6c305be446', 'SVDM.json': 'bdfae7b2048edbe8cd5f7e88f62f27d1fb5ec259795079dc1c3fa4638f5574a2'}
# Historical R005 originally guarded the full 366 rows. Following the scoped R006
# corrections, retain a strict digest of the 60 R005 rows instead; R006 guards
# all 363 unaffected rows plus the three authorized changes.
R005_SCOPE_HASH='2fe11dbbffd1abafb07ee9db903fd759490af266ad42d59a9a714221babb8802'
EXPECTED={'6aa07d6955c3a243f195ed5f': ['SVK-2016', '2017', '2021', '2022', '2023', '2024', '2026', '칼라시니코프'], '6aa1c6a6a10e3944e7f07fd8': ['SVCh', '450mm', '총열'], '6aa1c72fa10e3944e7f07fd9': ['SVCh', '폴리머', '개머리판'], '6aa1f17fa10e3944e7f07fe3': ['피카티니', '개머리판', '어댑터'], '6aa1c782a10e3944e7f07fdb': ['7.62x54R', '총구제퇴기', '반동', '총구 앙등'], '6aa1c7d0a10e3944e7f07fdd': ['권총손잡이', '인체공학', '조작성'], '6aa1c95fa10e3944e7f07fdf': ['10발', '7.62x54R', '폴리머', '탄창', 'SVD'], '6aa1c9b4a10e3944e7f07fe1': ['폴리머', '총열덮개', '엠락'], '6aa9bd88a1ebc11ab0a6b50c': ['800m', '단행정 피스톤', '가스 조절기', '접이식', '칙 라이저'], '6aaac1c0e4cb78c569b193bd': ['565mm', '7.62x54R', '총열'], '6aaac273e4cb78c569b193bf': ['폴리머', '개머리판', '이즈마쉬'], '6aaac3b5e4cb78c569b193c1': ['총구제퇴기', '보정기', '이즈마쉬'], '6aaac436e4cb78c569b193c3': ['폴리머', '총열덮개', '목재', '이즈마쉬'], '6aaac481e4cb78c569b193c5': ['전방 트러니언', '가늠자'], '6aaac531e4cb78c569b193c7': ['가늠자', 'SVDM'], '6aaac588e4cb78c569b193c9': ['가늠쇠', '이즈마쉬'], '6aaac5eae4cb78c569b193cb': ['VPO-205', '상부 총열덮개', '반자동 산탄총'], '6aaac890e4cb78c569b193cd': ['SVDS', '레일', '노리쇠덮개', 'SVDM', '이즈마쉬'], '6aab0fa9e4cb78c569b193cf': ['양각대', 'SVDM'], '6aad7ea990af71bf0b0d263c': ['소음기', '총성', '총구 화염', '이즈마쉬']}
CONFLICT_ID='6aa1c6a6a10e3944e7f07fd8'
FIELDS={'name':'Name','shortName':'ShortName','description':'Description'}
def verify(profile=PROFILE):
 data=json.loads(Path(profile).read_text(encoding='utf-8-sig'))
 assert data['mod_id']=='mod_628a0eba3644' and data['mod_version']=='2.0.2'
 rows=data['channels']['locale']; assert len(rows)==366
 # Preserve all 60 R005 SVCh/SVDM rows while allowing independently audited later changes.
 scope_ids=set(EXPECTED)
 scope_rows=[r for r in rows if r['key'].split(' ')[0] in scope_ids]
 assert len(scope_rows)==60
 current=hashlib.sha256(json.dumps(scope_rows,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
 assert current==R005_SCOPE_HASH,'existing 60 R005 locale rows modified'
 ix={r['key']:r for r in rows};count=0;items=[];kept=0
 for fn,expect in FILES.items():
  p=REF/fn
  assert hashlib.sha256(p.read_bytes()).hexdigest()==expect,'reference source changed: '+fn
  for item_id,item in json.loads(p.read_text(encoding='utf-8-sig')).items():
   items.append(item_id)
   en=item['locales']['en']
   txt='\n'.join(ix[item_id+' '+suffix]['translation'] for suffix in ['Name','ShortName','Description'])
   for anchor in EXPECTED[item_id]:assert anchor in txt,(item_id,anchor)
   for field,suffix in FIELDS.items():
    row=ix[item_id+' '+suffix]
    assert row['source']==en[field],(item_id,suffix,'source mismatch')
    assert row['translation'],(item_id,suffix,'empty translation')
    if row['source']==row['translation']:kept+=1
    count+=1
 assert len(items)==20 and count==60 and len(EXPECTED)==20
 # Never translate ORSIS into SVCh on an unverified shared item ID.
 svch=json.loads((REF/'SVCH.json').read_text())[CONFLICT_ID]['locales']['en']
 assert 'SVCh' in svch['name']
 assert 'ORSIS' not in ix[CONFLICT_ID+' Name']['source']
 # Guard normal item's model association: VPO-205 is legitimately present in SVDM JSON.
 assert ix['6aaac5eae4cb78c569b193cb Name']['translation'].startswith('VPO-205')
 assert ix['6aaac890e4cb78c569b193cd Name']['translation'].startswith('SVDS')
 assert 'SVDM' in ix['6aaac890e4cb78c569b193cd Description']['translation']
 print('OK: R005; SVCh 8 + SVDM 12 items, 60 source fields, %d English-kept, collision 3 fields blocked, 60 R005 rows protected; R006 independently protects other rows'%kept)
if __name__=='__main__':
 try:verify(Path(sys.argv[1]) if len(sys.argv)>1 else PROFILE)
 except Exception as exc:print('FAIL:',exc,file=sys.stderr);sys.exit(1)
