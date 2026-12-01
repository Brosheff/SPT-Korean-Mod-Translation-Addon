"""Read-only coverage audit using real server locale snapshots, not synthetic row sources.

English text is a review candidate, not automatically a missing translation:
ammo/model names, short names, internal keys and another mod's Korean need review.
"""
import argparse
import collections
import json
from pathlib import Path
import re
import sys
import hashlib
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "build"))
from locale_display import load

def payload(path):
    document = load(path)
    return document['data'] if isinstance(document.get('data'), dict) else document


def audit_maps(raw, english, parent, profiles):
    """Review candidates only. Does not execute the C# loader or resolve parents."""
    raw_ci = {k.casefold(): v for k, v in raw.items()}
    parent_ci = {k.casefold() for k in parent}
    candidates = collections.defaultdict(list)
    for filename, doc in profiles:
        if doc.get('enabled', True) is not True:
            continue
        mode = None
        for row in doc.get('channels', {}).get('locale', []):
            mode = row.get('match_mode') or mode
            if row.get('enabled', True) and row.get('translation'):
                candidates[row['key'].casefold()].append({'file':filename, **row, 'effective_match_mode':mode})
    unmatched, matches = [], []
    for key, rows in candidates.items():
        current = raw_ci.get(key)
        matching = [r for r in rows if r['effective_match_mode'] in ('exact', 'item_decorated')
                    and isinstance(current, str) and any(isinstance(s, str) and s.strip() and
                        current.strip() == s.strip() for s in [r['source'], *(r.get('source_variants') or [])])]
        if matching:
            matches.append({'key':rows[0]['key'], 'candidate_files':[r['file'] for r in matching],
                            'reason':'text_match_only_not_execution_or_profile_selection'})
            continue
        if current is None:
            reason = 'not_present_in_this_server_snapshot'
        elif not isinstance(current, str):
            reason = 'invalid_snapshot_value'
        elif re.search(r'[가-힣]', current):
            reason = 'other_korean_or_already_translated_preserve'
        elif re.fullmatch(r'[a-fA-F0-9]{24}', current):
            reason = 'opaque_locale_reference_not_an_english_sentence'
        else:
            reason = 'source_mismatch_review_decorations_and_mod_version'
        unmatched.append({'key':rows[0]['key'], 'reason':reason, 'current':current,
                          'candidates':[{k:r.get(k) for k in ('file','source','source_variants','effective_match_mode')} for r in rows]})
    uncovered = []
    for key, source in english.items():
        if key.casefold() in parent_ci or key.casefold() in candidates or not isinstance(source, str):
            continue
        current = raw_ci.get(key.casefold())
        if not re.search('[A-Za-z]', source) or (current is not None and current != source):
            continue
        kind = ('missing_in_korean_snapshot_review_supplier' if current is None else
                'shortname_review_models_and_acronyms' if key.endswith(' ShortName') else 'missing_key_review_display_context')
        uncovered.append({'key':key, 'source':source, 'reason':kind})
    return {'summary':{'server_keys':len(raw), 'registered_keys':len(candidates),
                       'text_matches_only':len(matches),
                       'unmatched':dict(collections.Counter(x['reason'] for x in unmatched)),
                       'uncovered':dict(collections.Counter(x['reason'] for x in uncovered))},
            'unmatched':unmatched, 'uncovered':uncovered, 'text_matches':matches,
            'limitations':['locale only; independent UI/F12/mail/native paths are not covered',
                           'no C# execution, parent protection, cache/language or first-candidate proof',
                           'decoration mismatches need actual loader tests; not automatic failures',
                           'input hashes identify files, not their runtime origin']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, required=True, help='Server Korean locale BEFORE the client overlay')
    parser.add_argument('--english', type=Path, required=True)
    parser.add_argument('--parent-english', type=Path, required=True)
    parser.add_argument('--translations', type=Path, default=Path(__file__).resolve().parents[2] / 'translations')
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    from workspace_paths import require_record_output
    args.report = require_record_output(args.report)
    raw, english, parent = payload(args.raw), payload(args.english), payload(args.parent_english)
    paths = sorted(args.translations.glob('*.json'))
    report = audit_maps(raw, english, parent, [(p.name, load(p)) for p in paths])
    report['inputs'] = {str(p):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in [args.raw, args.english, args.parent_english, *paths]}
    report['runtime_origin'] = 'unverified: record capture time, game/mod versions and capture method separately'
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report['summary'], ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
