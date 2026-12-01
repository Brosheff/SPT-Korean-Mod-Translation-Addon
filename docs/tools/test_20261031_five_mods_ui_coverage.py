"""Targeted regression for Forecaster heading and WristAccessories UI (source-level only).

No game invocation and no external Python dependencies. The optional source ZIP check
reconstructs literal origin; it must not be confused with in-game execution.
"""
import json
import re
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

class FiveModUiCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wrist = json.loads((ROOT/'translations/WristAccessories.json').read_text(encoding='utf-8'))['channels']['small_ui']
        cls.forecast = json.loads((ROOT/'translations/SPT Forecaster.json').read_text(encoding='utf-8'))['channels']['small_ui']
        cls.code = (ROOT/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')

    def test_forecast_heading_is_one_template(self):
        row = next(r for r in self.forecast if r['id'].endswith('.020'))
        self.assertEqual('FORECAST FOR THE {time} RAID:',row['source'])
        self.assertEqual('{time} 레이드 예보:',row['translation'])
        self.assertEqual('template',row['match_mode'])
        for time in ('06:30','20:30','00:00'):
            original=f'FORECAST FOR THE {time} RAID:'
            # The real TextRules uses an anchored template with one capture group.
            m=re.fullmatch(r'FORECAST FOR THE (.+?) RAID:',original)
            self.assertIsNotNone(m)
            translated=row['translation'].replace('{time}',m.group(1))
            self.assertEqual(f'{time} 레이드 예보:',translated)
            self.assertNotIn('FORECAST FOR',translated)
        self.assertTrue(all(r['translation'] for r in self.forecast if r['source'].startswith('FORECAST FOR THE')))

    def test_wrist_required_screen_literals(self):
        rows={r['source']:r for r in self.wrist}
        sources=('LEFT WRIST','RIGHT WRIST','WATCH, RING AND OPTIONS','PREVIEW','HANDS',
                 'SAVE AS','SAVE','DELETE','ADJUST','STRAIGHTEN BRACELETS',
                 'SOFT TATTOO EDGES','SAME ON BOTH HANDS','PICKS PER PROFILE',
                 'MATCH SKIN TONE','ON YOUR SCAV','WATCHES IN WRIST SLOTS',
                 'DRAW BOTH SIDES','EVERY SHOE','ALL TAGS','DOGTAG PRESET',
                 'SAVE DOGTAGS AS','RING PRESET','SAVE RINGS AS','CLEAN SKIN UNDER WATCH',
                 'As its outfit wears it','Over the sleeve / arm','Back of the wrist',
                 'Inner wrist',"OUTFIT'S OWN",'YOUR OWN',"SLEEVE'S OWN",'Nothing worn',
                 'Load a tag set...','Load a ring set...', 'Golden neck chain',
                 'Prokill medallion chain','Dogtag on a chain','Sacred Amulet',
                 'Kill sleeve (USEC Predator)','Kill sleeve (Black Division)',
                 'Kill sleeve (ISB)','Dogtag chains')
        for source in sources:
            with self.subTest(source=source):
                self.assertIn(source,rows)
                self.assertEqual('exact',rows[source]['match_mode'])
                self.assertNotEqual('',rows[source]['translation'])
        for source in (' (left)',' (right)'):
            self.assertIn(source,rows)
            self.assertEqual('segment',rows[source]['match_mode'])
        self.assertEqual(len(self.wrist),len({r['source'] for r in self.wrist}))
        self.assertEqual(len(self.wrist),len({r['id'] for r in self.wrist}))

    def test_wrist_display_only_hook_kept(self):
        for symbol in ('PatchFiveModWrist','AfterFiveModWristText','AfterFiveModWristBuild',
                       'AfterFiveModWristTip','AfterFiveModWristRefresh',
                       'TrackOrUpdateTextPropertyLabel'):
            self.assertIn(symbol,self.code)
        self.assertNotIn('new Target(FiveModWristProfileId, FiveModWristAssembly, "WristAccessories.Plugin"',self.code)

    def test_other_five_mod_preservation(self):
        doc=json.loads((ROOT/'translations/Plate Durability.json').read_text(encoding='utf-8'))
        self.assertEqual('com.mybutthasarash.platedurability',doc['mod_id'])
        self.assertEqual(5,len(doc['channels']['small_ui']))
        for method in ('PlateTooltip','PlateAlerts','PatchFiveModRadar','AfterFiveModForecastShow'):
            self.assertIn(method,self.code)

    def test_origin_against_mounted_mod_sources_if_present(self):
        base=Path('/mnt/data')
        wf=base/'WristAccessories-1.3.0.zip'
        ff=base/'SPTForecaster-1.0.0.zip'
        if not wf.is_file() or not ff.is_file():
            self.skipTest('original source ZIPs are not mounted; profile self-checks remain')
        with zipfile.ZipFile(wf) as z:
            n=next(n for n in z.namelist() if n.endswith('/src/AccessoriesTab.cs'))
            source=z.read(n).decode('utf-8-sig')
        with zipfile.ZipFile(ff) as z:
            n=next(n for n in z.namelist() if n.endswith('/src/Forecaster/ForecastPanel.cs'))
            forecast=z.read(n).decode('utf-8-sig')
        for r in self.wrist[115:]:
            s=r['source']
            if s in (' (left)',' (right)'):
                self.assertIn('it.side == "L" ? "left" : "right"',source)
            else:
                self.assertIn('"'+s.replace('"','\\"')+'"',source, s)
        self.assertIn('"Forecast for the " + Maps.Clock(start) + " raid:"',forecast)
        self.assertIn('heading.ToUpperInvariant()',self._forecast_view(ff))

    @staticmethod
    def _forecast_view(archive):
        with zipfile.ZipFile(archive) as z:
            p=next(n for n in z.namelist() if n.endswith('/src/Forecaster/ForecastView.cs'))
            return z.read(p).decode('utf-8-sig')

if __name__=='__main__':
    unittest.main(verbosity=2)
