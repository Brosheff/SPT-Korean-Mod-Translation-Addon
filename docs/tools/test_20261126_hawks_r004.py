#!/usr/bin/env python3
"""R004 static scope audit for Hawks RoN Shields 0.5.0.

Does not load SPT, EFT, Unity, Harmony, C# or verify a screenshot.
"""
import collections
import csv
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REC = ROOT / 'docs/records/work-history/Hawks-RoN-Shields-0.5.0'
UPSTREAM = ROOT / 'docs/reference-data/Hawks-RoN-Shields-0.5.0/Hawks-RoN-Shields-0.5.0.zip'


def check(ok, msg):
    if not ok:
        raise AssertionError(msg)


def read_csv(name):
    with (REC / 'R004' / name).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def run():
    with zipfile.ZipFile(UPSTREAM) as z:
        check(z.testzip() is None, 'original source archive corrupt')
        code = z.read('Hawks-RoN-Shields-0.5.0/Client/Shields.cs').decode('utf8')
        server = z.read('Hawks-RoN-Shields-0.5.0/Server/Shields.cs').decode('utf8')
        preview = z.read('Hawks-RoN-Shields-0.5.0/Client/ShieldItemPreview.cs').decode('utf8')
        files = {x.filename: hashlib.sha256(z.read(x)).hexdigest() for x in z.infolist() if not x.is_dir()}
        check(len(files) == 94, 'original file set changed')
        check('globals.ItemPresets[key]=new Preset' in server and 'Name=name' in server, 'preset Name route changed')
        check('RegisterPreset(id, en);' in server and 'RegisterPreset(string shield, string name)' in server,
              'preset creation route changed')
        check('DisplayWarningNotification(ShieldAmmoUnloadMessage)' in code and
              'new FailedResult(ShieldAmmoUnloadMessage,0)' in code, 'shared alert/failure source changed')
        check('SetItemTypeText(Local("Gear > Shields"' in preview and 'DisplayNameFunc=title' in preview,
              'preview language/direct-assignment split changed')
    inventory = json.loads((REC / 'R003/inventory.json').read_text(encoding='utf-8'))
    previous = json.loads((REC / 'R003/handoff.json').read_text(encoding='utf-8'))
    current = json.loads((REC / 'R004/handoff.json').read_text(encoding='utf-8'))
    candidates = {c['id']: c for c in inventory['candidates']}
    check(len(candidates) == 362 and set(files) == set(inventory['files']), 'inventory count/files differ')
    check(all(files[f] == v['sha256'] for f, v in inventory['files'].items()), 'original file bytes differ')
    assert current['round'] == 4 and current['source_digest'] == previous['source_digest']
    check(set(candidates) == {c['id'] for c in current['targets']}, 'R003 candidate IDs missing')
    check({c['id'] for c in previous['targets'] if c['status'] == 'translated'} ==
          {c['id'] for c in current['targets'] if c['status'] == 'translated'}, 'existing translations lost')
    audit = read_csv('R004-candidate-audit.csv')
    check(len(audit) == 362 and {r['candidate_id'] for r in audit} == set(candidates), 'candidate CSV incomplete')
    for row in audit:
        c = candidates[row['candidate_id']]
        check(row['file'] == c['file'] and row['locator'] == c['locator'] and row['source'] == c['source'],
              'candidate CSV source evidence changed')
        check(bool(row['category']) and bool(row['rationale']), 'unreasoned candidate classification')
    counts = collections.Counter(x['audit_status'] for x in audit)
    check(counts == {'translated_static': 11, 'non_target_static': 340, 'route_pending': 11},
          'R004 static categories changed')
    callback = {r['source'] for r in audit if r['audit_status'] == 'route_pending'}
    check(len(callback) == 7 and all(s in code for s in callback), 'callback-only error strings changed')
    check(all(x['status'] == 'blocked' for x in current['targets'] if x['id'] in
              {r['candidate_id'] for r in audit if r['audit_status'] == 'route_pending'}),
          'unverified callback cannot become translated')
    fileaudit = read_csv('R004-file-audit.csv')
    check(len(fileaudit) == 94 and {r['file'] for r in fileaudit} == set(files), 'file audit incomplete')
    check(collections.Counter(r['review_status'] for r in fileaudit) ==
          {'static_code_review': 22, 'static_text_review': 69, 'unparsed_binary': 3},
          'file review categories changed')
    check({r['file'].split('/')[-1] for r in fileaudit if r['review_status'] == 'unparsed_binary'} ==
          {'ShieldMotion.bin', 'HRT.bytes', 'Patrol.bytes'}, 'unparsed binary boundaries changed')
    profile = json.loads((ROOT / 'translations/Ready or Not Shields.json').read_text(encoding='utf-8'))
    check(len(profile['channels']['locale']) == 12 and len(profile['channels']['small_ui']) == 5
          and len(profile['channels']['notifications']) == 1, 'earlier supported profile row removed')
    check(all(x['status'] == 'pending' for k, x in current['stages'].items()
              if k not in ('documents', 'loader')), 'unverified final gate falsely completed')
    check(all(x['status'] == 'not_run' for x in current['outcomes'].values()),
          'unexecuted C#/SPT test treated as passing')
    check(not current['changes'], 'R004 must not make unreported execution-code edits')
    print('OK: 94 original files, 362 candidate IDs, 340 source-based non-targets, '
          '11 existing translated sources, 11 callback occurrences blocked, 2 presets separately pending (static only)')


if __name__ == '__main__':
    run()
