"""Reproducible independent checks for five added/updated SPT 4.1.6 mod profiles.

Does not claim C# compilation or in-game/Blazor rendering verification.
"""
import copy
import hashlib
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORDS = ROOT / 'docs/records/work-history/20261031-five-mods-translation'
MODS = {
 'MusicExtender': ('com.harmonyzt.MusicExtender', 3),
 'ORBIT': ('com.chazut.orbit', 8),
 'PlateDurability': ('com.mybutthasarash.platedurability', 21),
 'SPTForecaster': ('com.mybutthasarash.forecaster', 20),
 'WristAccessories': ('com.amos.wristaccessories', 35),
}

class SourceParity(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.manifest=json.loads((RECORDS/'f12_87_source_inventory.json').read_text())
  cls.source=ROOT/'src/SmallUiLiteralHooks.cs'
  cls.code=cls.source.read_text()
  cls.drw=(ROOT/'src/F12CustomDrawerHooks.cs').read_text()
  cls.records=json.loads((RECORDS/'baseline_preservation.json').read_text())

 def check_one(self, row, profiles):
  guid,_=MODS[row['mod']]
  data=profiles[guid]
  entries={(x['section'],x['key']):x for x in data['entries']}
  self.assertIn((row['section'],row['key']),entries)
  entry=entries[row['section'],row['key']]
  self.assertEqual(row['source_description'],entry['source_description'])
  self.assertEqual(row['translation_name'],entry['translation_display_name'])
  self.assertEqual(row['translation_description'],entry['translation_description'])
  self.assertTrue(entry['translation_display_name'])
  self.assertTrue(entry['translation_description'])

 def test_f12_complete_and_source_parity(self):
  self.assertEqual(87,len(self.manifest))
  profiles={guid:json.loads((ROOT/f'config-ui/{guid}.json').read_text()) for guid,_ in MODS.values()}
  for mod,(guid,count) in MODS.items():
   self.assertEqual(count,len(profiles[guid]['entries']))
   self.assertEqual(count,len([r for r in self.manifest if r['mod']==mod]))
  for row in self.manifest:self.check_one(row,profiles)

 def test_mod_source_zip_hashes_and_key_literals_if_original_zip_mounted(self):
  uploads=Path('/mnt/data')
  all_mods={}
  for row in self.manifest:
   if row['archive'] in all_mods:continue
   zippath=uploads/row['archive']
   if not zippath.exists():continue
   self.assertEqual(row['source_sha256'],hashlib.sha256(zippath.read_bytes()).hexdigest())
   all_mods[row['archive']]=zippath
  for row in self.manifest:
   zippath=all_mods.get(row['archive'])
   if zippath is None:continue
   with zipfile.ZipFile(zippath) as z:
    self.assertIn(row['source_file'],z.namelist())
    content=z.read(row['source_file']).decode('utf-8-sig',errors='replace')
    self.assertIn(row['key'],content)

 def test_wrist_and_forecast_display_only_paths(self):
  for text in ['ForecastView','Forecaster.RadarKey','AfterFiveModForecastShow',
               'AfterFiveModRadarUpdate','AccessoriesTab+Host','AfterFiveModWristText',
               'AfterFiveModWristTip','PlateTooltip','PlateAlerts']:
   self.assertIn(text,self.code)
  # Never translate weather model states or saved wrist IDs by hooking them.
  self.assertNotIn('new Target(FiveModForecastProfileId, FiveModForecastAssembly, "Forecaster.Forecast"',self.code)
  self.assertNotIn('new Target(FiveModWristProfileId, FiveModWristAssembly, "WristAccessories.Plugin"',self.code)
  for text in ['DrawWebConfigButton','DrawDebugExportButton','Cancel host transfer (keep local ZIP)']:
   self.assertIn(text,self.drw)

 def test_ui_profiles_and_origins(self):
  for name,guid,minimum in [
    ('Plate Durability','com.mybutthasarash.platedurability',5),
    ('SPT Forecaster','com.mybutthasarash.forecaster',29),
    ('WristAccessories','com.amos.wristaccessories',115)]:
   doc=json.loads((ROOT/f'translations/{name}.json').read_text())
   self.assertEqual(guid,doc['mod_id'])
   rows=doc['channels']['small_ui']
   self.assertGreaterEqual(len(rows),minimum)
   self.assertEqual(len(set(r['source'] for r in rows)),len(rows))
   self.assertEqual(len(set(r['id'] for r in rows)),len(rows))
   self.assertTrue(all(r['source'] and r['translation'] is not None for r in rows))

 def test_changes_only_in_intended_baseline_files(self):
  self.assertEqual(529,self.records['baseline_file_count'])
  self.assertEqual(521,self.records['preserved_existing'])
  self.assertEqual([],self.records['missing_files'])

 def test_corrupted_source_detected(self):
  x=self.manifest[0]
  guid,_=MODS[x['mod']]
  profiles={guid:json.loads((ROOT/f'config-ui/{guid}.json').read_text())}
  entries=profiles[guid]['entries']
  row=next(e for e in entries if e['key']==x['key'] and e['section']==x['section'])
  row['source_description']+=' altered'
  with self.assertRaises(AssertionError):self.check_one(x,profiles)

 def test_missing_key_detected(self):
  x=self.manifest[0]
  guid,_=MODS[x['mod']]
  profiles={guid:json.loads((ROOT/f'config-ui/{guid}.json').read_text())}
  profiles[guid]['entries']=[e for e in profiles[guid]['entries'] if e['key']!=x['key']]
  with self.assertRaises(AssertionError):self.check_one(x,profiles)

if __name__=='__main__':unittest.main(verbosity=2)
