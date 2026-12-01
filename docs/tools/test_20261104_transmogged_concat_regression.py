"""Source-backed regression for the original split string constants.

Static only; verifies the C# constant concatenation and addon JSON exact source.
"""
import argparse
import io
import json
import re
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[2]

def main(archive):
    d=json.loads((ROOT/'translations/transMOGGED.json').read_text('utf-8-sig'))
    rows=d['channels']['small_ui']
    assert len(rows)==46
    assert 'transmogged.ui.019' not in {r['id'] for r in rows}
    row=next(r for r in rows if r['id']=='transmogged.ui.018')
    assert row['match_mode']=='exact'
    with zipfile.ZipFile(archive) as parent:
        with zipfile.ZipFile(io.BytesIO(parent.read('transMOGGED-1.0.0.zip'))) as z:
            src=z.read(next(n for n in z.namelist() if n.endswith('/Spotlight.cs'))).decode('utf-8-sig')
    m=re.search(r'"(Nothing else fits where this sits\. [^"]+)"\s*\+\s*"([^"]+)"',src)
    assert m, 'original expression changed'
    assert row['source']==m.group(1)+m.group(2)
    assert row['translation'].startswith('이 위치에 맞는 외형이 없습니다.')
    print('PASS: transMOGGED combined constant exact rule; old dead fragment removed (static only)')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original',type=Path,required=True);args=ap.parse_args();main(args.original)
