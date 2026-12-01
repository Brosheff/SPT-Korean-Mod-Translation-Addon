"""Run the real build validator on deliberately corrupted MMGA candidate data.

This is a Python fail-closed schema test, not a C# build or an in-game test.
"""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / 'build' / 'validate_translations.py'
SOURCE = ROOT / 'translations' / 'Make Magnifier Great Again.json'
ID = '6a668154ed607881737e22c4'


def validate(profile, folder):
    (folder/'MMGA.json').write_text(json.dumps(profile, ensure_ascii=False), encoding='utf-8')
    return subprocess.run([sys.executable, '-B', str(VALIDATOR), str(folder)],
                          capture_output=True, text=True)


def main():
    profile=json.loads(SOURCE.read_text('utf-8-sig'))
    name=next(x for x in profile['channels']['locale'] if x['key']==ID+' Name')
    desc=next(x for x in profile['channels']['locale'] if x['key']==ID+' Description')
    assert len(name['source_alternatives'])==len(desc['source_alternatives'])==1
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        result=validate(profile,folder)
        assert result.returncode==0,(result.stdout,result.stderr)
        cases={
            'duplicate_old_source': lambda p: next(x for x in p['channels']['locale'] if x['key']==ID+' Name')['source_alternatives'][0].update(source=name['source']),
            'missing_translation': lambda p: next(x for x in p['channels']['locale'] if x['key']==ID+' Name')['source_alternatives'][0].update(translation=''),
            'missing_display_type': lambda p: next(x for x in p['channels']['locale'] if x['key']==ID+' Name').pop('display_type'),
            'manual_credit': lambda p: next(x for x in p['channels']['locale'] if x['key']==ID+' Description')['source_alternatives'][0].update(translation='잘못된 본문\n('+profile['mod_name']+')'),
            'manual_english_suffix': lambda p: next(x for x in p['channels']['locale'] if x['key']==ID+' Name')['source_alternatives'][0].update(translation='잘못된 이름\n('+name['source_alternatives'][0]['source']+')'),
            'source_mismatch_duplicate_alternative': lambda p: next(x for x in p['channels']['locale'] if x['key']==ID+' Name')['source_alternatives'].append(copy.deepcopy(name['source_alternatives'][0])),
        }
        for title, mutate in cases.items():
            bad=copy.deepcopy(profile)
            mutate(bad)
            result=validate(bad,folder)
            assert result.returncode!=0, f'Validator silently accepted {title}'
            assert 'locale[' in result.stdout, f'Unclear failure for {title}: {result.stdout}'
    print('PASS: valid profile accepted and 6 intentional violations rejected by the real build validator')
    print('LIMITATION: C# compilation and actual game output not exercised')


if __name__=='__main__':
    main()
