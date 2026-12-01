"""Source-only R006 audit: test/CLI build closure and cumulative handoff preservation.

This tool does not prove Unity/SPT runtime translation or per-string meaning.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workflow_evidence import digest, protected_files

PRODUCTION = (
    'client/pitFireTeam.csproj', 'server/pitFireTeam.Server.csproj',
    'addon/pitFireTeam.SAINAddon.csproj',
    'going-rogue/client/pitFireTeam.GoingRogue.csproj',
    'going-rogue/server/pitFireTeam.GoingRogue.Server.csproj',
)
ROOT_PREFIX = 'SPT-PitFireTeam-1.1.3/'


def run(root: Path, original: Path) -> None:
    hist = root / 'docs/records/work-history'
    src = hist / '20261124_PitFireTeam_113_R001/inventory.json'
    old = hist / '20261124_PitFireTeam_113_R005/handoff.json'
    newdir = hist / '20261124_PitFireTeam_113_R006'
    current = newdir / 'handoff.json'
    inv = json.loads(src.read_text(encoding='utf-8'))
    before = json.loads(old.read_text(encoding='utf-8'))
    after = json.loads(current.read_text(encoding='utf-8'))
    assert inv['source_digest'] == before['source_digest'] == after['source_digest']
    assert before['round'] == 5 and after['round'] == 6
    assert len(before['targets']) == len(after['targets']) == len(inv['candidates'])
    count = collections.Counter()
    files = collections.Counter()
    with zipfile.ZipFile(original) as z:
        for relative in PRODUCTION:
            doc = ET.fromstring(z.read(ROOT_PREFIX + relative))
            for node in doc.iter():
                if node.tag in ('Compile', 'Content', 'EmbeddedResource', 'ProjectReference'):
                    value = node.attrib.get('Include', '')
                    assert not re.search(r'(?:^|[\\/])(?:tests|tools)(?:[\\/]|$)', value, flags=re.I), (relative,value)
        sln = z.read(ROOT_PREFIX+'pitFireTeam.sln').decode('utf-8-sig')
        assert 'tests/' not in sln and 'tools/' not in sln
        help_text=z.read(ROOT_PREFIX+'tools/DatabaseTool/README.md').decode('utf-8-sig')
        assert 'do not install it in BepInEx or the server mod directory' in help_text
        for relative, meta in inv['files'].items():
            data = z.read(relative)
            assert digest(data) == meta['sha256'],relative
            scope = relative[len(ROOT_PREFIX):].split('/',1)[0]
            if scope in ('tests', 'tools'):
                files[scope] += 1
                assert after['file_reviews'][relative]['status'] == 'reviewed'
            else:
                assert after['file_reviews'][relative] == before['file_reviews'][relative]
        for relative in z.namelist():
            if not relative.endswith(('.cs','.csproj','.razor','.props','.targets')):
                continue
            sub = relative[len(ROOT_PREFIX):]
            if not sub.startswith(('client/','server/','addon/','going-rogue/','shared/')):
                continue
            text = z.read(relative).decode('utf-8-sig',errors='replace')
            assert not re.search(r'(?:\.\./|\.\.\\|["\x27/\\])(?:tests|tools)[/\\]',text,flags=re.I), relative
    for cand, previous, now in zip(inv['candidates'],before['targets'],after['targets']):
        assert cand['id']==previous['id']==now['id']
        scope=cand['file'][len(ROOT_PREFIX):].split('/',1)[0]
        if scope in ('tests','tools'):
            count[scope]+=1
            assert previous['status']=='blocked' and now['status']=='non_target', cand['file']
        else:
            assert previous == now, cand['file']
    assert count == {'tests':16800,'tools':56},count
    assert files == {'tests':371,'tools':6},files
    rows=list(csv.DictReader((newdir/'nonruntime-file-audit.csv').open(encoding='utf-8')))
    assert len(rows)==sum(files.values())
    assert sum(int(r['candidate_count']) for r in rows)==sum(count.values())
    base=json.loads((newdir/'baseline.json').read_text(encoding='utf-8'))
    assert base==protected_files(root), 'unexpected change to runtime/translation/build files'
    assert after['changes']=={},'R006 must not silently change runtime files'
    print(f'PASS R006: {sum(count.values())} non-runtime candidate exclusions from {sum(files.values())} files; '
          f'{len(inv["candidates"])-sum(count.values())} active candidates still blocked; protected source unchanged')
    print('LIMITS: tests/CLI exclusion is source/build-graph evidence; active UI meaning, C# compile and game runtime not verified')


if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--original',type=Path,required=True)
    args=ap.parse_args()
    try:
        run(Path(__file__).resolve().parents[2],args.original)
    except Exception as ex:
        print(f'FAIL R006: {type(ex).__name__}: {ex}',file=sys.stderr)
        sys.exit(1)
