"""R002 source vs installed-addon-profile audit for QuestBackport 0.4.0.

This is a source-only overlap report, not a computed SPT Korean locale.
Run: python -B docs/tools/audit_questbackport_r002.py
All reports are written under docs/records/work-history/QuestBackport-0.4.0/R002.
"""
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]
R001 = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R001'
OUT = ROOT / 'docs/records/work-history/QuestBackport-0.4.0/R002'
ORIGINAL = ROOT / 'docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip'
EXPECTED_SHA = '86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e'
PREFIX = '1.0-QuestBackport-0.4.0/'


def write_csv(path, rows, headers):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, headers, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def main():
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest() == EXPECTED_SHA, 'Original source changed'
    with ZipFile(ORIGINAL) as z:
        assert z.testzip() is None
        def load(rel):
            return z.read(PREFIX + rel).decode('utf-8-sig')
        source = list(csv.DictReader(io.StringIO(load('translations/en.csv'))))
        wiki = json.loads(load('data/wiki.json'))
        override = json.loads(load('tools/overrides.json'))
        script = load('tools/build.py')
        translation_script = load('tools/translations.py')
        names = set(z.namelist())
    assert len(source) == len({r['id'] for r in source}) == 1713
    assert set(override['text']) <= {r['id'] for r in source}
    assert 'def patch_quest(' in script and 'def new_quest(' in script
    assert 'translations.localize(english' in script
    assert 'elif live.get(k) and live_en.get(k) == v:' in translation_script
    assert PREFIX + 'translations/kr.csv' not in names
    assert not any(n.startswith(PREFIX + 'db/CustomQuests/') for n in names)
    assert not any(n.startswith(PREFIX + 'data/tasks_pve') for n in names)
    with (R001 / 'R001-Locale-Candidates.csv').open(encoding='utf-8-sig', newline='') as f:
        prior = list(csv.DictReader(f))
    assert {(x['id'], x['english']) for x in prior} == {(x['id'], x['english']) for x in source}
    category_by_id = {r['id']:r['field_class'] for r in prior}
    assert Counter(category_by_id.values()) == {
        'quest_title':443,'objective_candidate':1206,
        'new_quest_description':32,'new_quest_success':32}
    profiles = defaultdict(list)
    for file in sorted((ROOT/'translations').glob('*.json')):
        document = json.loads(file.read_text(encoding='utf-8-sig'))
        for channel, rows in document.get('channels', {}).items():
            if not isinstance(rows, list):
                continue
            for i, entry in enumerate(rows):
                if not isinstance(entry, dict) or not isinstance(entry.get('key'), str):
                    continue
                profiles[entry['key'].casefold()].append({
                    'profile':file.name, 'mod_id':document.get('mod_id'), 'channel':channel,
                    'pointer':f'/channels/{channel}/{i}', 'key':entry['key'],
                    'source':entry.get('source',''), 'source_variants':entry.get('source_variants') or [],
                    'translation':entry.get('translation',''),
                    'display_type':entry.get('display_type',''),
                })
    output = []
    overlaps = []
    for r in source:
        key = r['id']
        original = r['english']
        category = category_by_id[key]
        matches = [p for p in profiles.get(key.casefold(), []) if p['channel'] in ('locale', 'locale_additions')]
        same = [p for p in matches if original == p['source'] or original in p['source_variants']]
        changed = [p for p in matches if p not in same]
        from_wiki = category in ('new_quest_description','new_quest_success')
        is_override = key in override['text']
        if from_wiki:
            qid = key.split(' ',1)[0]
            field = 'description' if category == 'new_quest_description' else 'success'
            assert wiki[qid][field] == original, f'wiki text changed: {key}'
        if is_override:
            assert override['text'][key] == original, f'override text changed: {key}'
        if changed:
            decision = 'existing_addon_different_source_manual_resolution'
        elif same:
            decision = 'existing_addon_same_source_verify_provider_and_display'
        elif from_wiki:
            decision = 'speaker_trader_id_required_before_dialogue_translation'
        elif category == 'objective_candidate':
            decision = 'generated_condition_id_required'
        else:
            decision = 'generated_quest_and_runtime_source_required'
        row = {
            'id':key,'field_class':category,'english':original,
            'source_path':'translations/en.csv',
            'origin_branch':'wiki.json/new_quest' if from_wiki else 'overrides.json text' if is_override else ('build.py patch_quest/new_quest' if category=='objective_candidate' else 'build.py new_quest/patch_quest'),
            'override_standin':str(is_override).lower(),
            'matching_other_profile_count':len(same),
            'different_other_profile_count':len(changed),
            'other_profiles':';'.join(sorted(set(p['profile'] for p in matches))),
            'decision':decision,
            'korean_native_value':'unavailable: SPT DB kr.json not supplied',
            'korean_live_value':'unavailable: tasks_pve_ko.json not supplied',
            'generated_db_and_actual_condition':'unavailable: db/CustomQuests not supplied',
            'in_game_match':'not_tested',
        }
        output.append(row)
        for p in matches:
            overlaps.append({
                'id':key,'field_class':category, 'questbackport_english':original,
                'existing_profile':p['profile'],'existing_mod_id':p['mod_id'],
                'existing_channel':p['channel'],'existing_pointer':p['pointer'],
                'existing_english':p['source'],
                'existing_translation':p['translation'],
                'same_exact_source':str(p in same).lower(),
                'required_action':('keep_existing_Korean_and_test_provider_priority' if p in same
                                   else 'do_not_reuse_old_objective_translation; verify_final_server_key/source'),
                'game_status':'not_tested',
            })
    assert len(output) == 1713
    OUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUT/'R002-Candidate-Decision-Matrix.csv', output, list(output[0]))
    write_csv(OUT/'R002-Cross-Mod-Locale-Collisions.csv', overlaps, list(overlaps[0]))
    summary = {
        'original_sha256':EXPECTED_SHA,
        'candidate_count':len(output),
        'candidate_categories':dict(Counter(r['field_class'] for r in output)),
        'decision_counts':dict(Counter(r['decision'] for r in output)),
        'cross_mod_overlap_rows':len(overlaps),
        'exact_source_overlap':sum(r['same_exact_source']=='true' for r in overlaps),
        'different_source_overlap':sum(r['same_exact_source']=='false' for r in overlaps),
        'override_standins':sum(r['override_standin']=='true' for r in output),
        'wiki_desc_success':sum(r['field_class'] in ('new_quest_description','new_quest_success') for r in output),
        'missing_inputs':['SPT_Data/database/templates/quests.json', 'SPT_Data/database/locales/global/kr.json',
                          'SPT_Data/database/locales/global/en.json',
                          'tasks_pve.json', 'tasks_pve_en.json', 'tasks_pve_ko.json', 'wtt_ids.json',
                          'WTT CommonLib runtime', 'generated db/CustomQuests'],
        'report_limit':'Only cross-matches with addon translations profiles; does not know actual merged SPT locale.',
    }
    (OUT/'R002-Source-Collision-Summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
