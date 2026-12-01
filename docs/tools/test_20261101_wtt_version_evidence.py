#!/usr/bin/env python3
"""Verify modified WTT-item source profiles against their current version register."""
import csv,hashlib,io,json,pathlib,zipfile,sys
root=pathlib.Path(__file__).resolve().parents[2]
sys.argv[1:] or sys.exit('Usage: test_20261101_wtt_version_evidence.py Mod_Sources.zip')
source=sys.argv[1]
names={'JSOC Service Weapon Replacment Program.json':'JSOC-3.0.1.zip','WTT- Armory.json':'WTT-Armory-4.1-dev.zip','C11 - True North.json':'True-North-4.0.29.zip'}
with (root/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:rows={r['filename']:r for r in csv.DictReader(f) if r['profile_type']=='일반 번역'}
ledger=(root/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8-sig')
with zipfile.ZipFile(source) as z:
 for f,a in names.items():
  p=json.loads((root/'translations'/f).read_text(encoding='utf-8-sig'));r=rows[f]
  assert r['version']==p['mod_version'] and r['archive']==a
  assert hashlib.sha256(z.read(a)).hexdigest()==r['source_archive_sha256']
  assert r['checked_on']=='2026-11-01' and r['evidence_type']
  assert any(line.startswith('| '+f+' | '+r['version']+' |') for line in ledger.splitlines()),f
  if f=='WTT- Armory.json':
   with zipfile.ZipFile(io.BytesIO(z.read(a))) as inner:
    for name in ('WTT-Armory-4.1-dev/WTT-Armory/WTT-Armory.csproj','WTT-Armory-4.1-dev/WTT-ArmoryClient/WTT-ArmoryClient.csproj'):
     assert '<Version>2.0.5</Version>' in inner.read(name).decode('utf-8-sig')
print('PASS: 3/3 profile JSON ⇔ version CSV ⇔ version ledger; current source ZIP hash and Armory project Version verified')
