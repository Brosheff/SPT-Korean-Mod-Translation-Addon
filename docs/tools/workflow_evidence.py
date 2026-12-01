"""Evidence helpers for verify_workflow; optional, never imported by the build.

Inventories deliberately over-collect. Static extraction cannot prove that a
string is displayed, that a reviewer understood it, or that a hook ran.
"""
import collections
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import zipfile

EXTRACTOR = 'conservative-strings-v1'
STAGES = ('documents', 'loader', 'survey', 'scope', 'workload', 'translation',
          'connection', 'reverse', 'regression', 'delivery', 'handoff')
DATA_DIRS = ('translations', 'config-ui', 'native-locales', 'contract-locales')
PROTECTED_DIRS = DATA_DIRS + ('src', 'server-src', 'build')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate JSON property: ' + key)
        result[key] = value
    return result


def loads(data):
    return json.loads(data, object_pairs_hook=pairs)


def read_json(path):
    return loads(Path(path).read_text(encoding='utf-8-sig'))


def local_file(root, name):
    if not isinstance(name, str) or not name or ':' in name:
        raise ValueError('relative file required')
    part = PurePosixPath(name.replace('\\', '/'))
    if part.is_absolute() or '..' in part.parts:
        raise ValueError('path escapes evidence root: ' + name)
    target = (Path(root) / part).resolve()
    if not target.is_relative_to(Path(root).resolve()) or not target.is_file():
        raise ValueError('missing/escaping evidence file: ' + name)
    return target


def reference(root, ev, excerpt=False):
    if not isinstance(ev, dict):
        raise ValueError('hashed evidence object required')
    path = local_file(root, ev.get('file'))
    data = path.read_bytes()
    if ev.get('sha256') != digest(data):
        raise ValueError('stale evidence hash: ' + ev['file'])
    if excerpt:
        quote = ev.get('excerpt')
        if not isinstance(quote, str) or not quote.strip() or quote not in data.decode('utf-8-sig'):
            raise ValueError('missing evidence excerpt: ' + ev['file'])
    return path


def source_files(original):
    original = Path(original)
    result = {}
    if original.is_dir():
        for path in sorted(original.rglob('*')):
            if path.is_symlink():
                raise ValueError('source symlink requires an explicit materialized copy: ' + str(path))
            if path.is_file():
                result[path.relative_to(original).as_posix()] = path.read_bytes()
    elif zipfile.is_zipfile(original):
        with zipfile.ZipFile(original) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                name = info.filename.replace('\\', '/')
                part = PurePosixPath(name)
                if part.is_absolute() or '..' in part.parts or ':' in name or name in result:
                    raise ValueError('unsafe/duplicate source archive member: ' + name)
                result[name] = archive.read(info)
    else:
        raise ValueError('original must be a directory or ZIP')
    if not result:
        raise ValueError('empty original source')
    return result


def leaves(value, pointer=''):
    if isinstance(value, str):
        yield pointer, value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield from leaves(child, pointer + '/' + key.replace('~', '~0').replace('/', '~1'))
    elif isinstance(value, list):
        for i, child in enumerate(value):
            yield from leaves(child, pointer + '/' + str(i))


# C# literal lexer, not a parser. Interpolated/raw strings remain review-only.
LEX = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|\$*"{3,}[\s\S]*?"{3,}|'
                 r'(?:\$@|@\$|@)"(?:""|[^"])*"|\$?"(?:\\.|[^"\\])*"|'
                 r"'(?:\\.|[^'\\])*'", re.M)


def without_comments(text):
    return LEX.sub(lambda m: ' ' * len(m[0]) if m[0].startswith(('//', '/*')) else m[0], text)


def code_literals(text):
    for m in LEX.finditer(text):
        token = m[0]
        if token.startswith(('//', '/*', "'")):
            continue
        if token.startswith('$') or token.startswith('@$') or token.startswith('"""'):
            yield m.start(), token, 'dynamic_literal'
        elif token.startswith('@'):
            yield m.start(), token[2:-1].replace('""', '"'), 'literal'
        else:
            try:
                # JSON and ordinary C# string escapes mostly overlap. Anything
                # unsupported stays visible as a review candidate.
                yield m.start(), json.loads(token), 'literal'
            except ValueError:
                yield m.start(), token, 'unparsed_literal'


def quest_links(documents):
    links = collections.defaultdict(list)
    player = {'acceptPlayerMessage', 'declinePlayerMessage', 'completePlayerMessage'}
    issuer = {'description', 'startedMessageText', 'successMessageText', 'failMessageText'}
    def walk(value, file, ptr=''):
        if isinstance(value, dict):
            if 'traderId' in value:
                quest_id = value.get('_id', value.get('id', ptr.rsplit('/', 1)[-1]))
                for field in player | issuer | {'name', 'changeQuestMessageText'}:
                    role = 'player' if field in player else 'issuer' if field in issuer else 'narration' if field == 'name' else 'review'
                    fact = {'definition_file': file, 'definition_pointer': ptr,
                            'quest_id': quest_id, 'trader_id': value['traderId'],
                            'field': field, 'role': role}
                    if isinstance(value.get(field), str):
                        for key in {value[field], str(quest_id) + ' ' + field}:
                            links[key].append(fact)
                for cp, cv in leaves(value.get('conditions', {})):
                    if cp.endswith('/id') or cp.endswith('/_id'):
                        links[cv].append({'definition_file': file, 'definition_pointer': ptr,
                                          'quest_id': quest_id, 'trader_id': value['traderId'],
                                          'field': 'conditions', 'role': 'narration'})
            for key, child in value.items():
                walk(child, file, ptr + '/' + key.replace('~', '~0').replace('/', '~1'))
        elif isinstance(value, list):
            for i, child in enumerate(value):
                walk(child, file, ptr + '/' + str(i))
    for file, doc in documents.items():
        walk(doc, file)
    return links


def inventory(original):
    files = source_files(original)
    documents, modes, candidates = {}, {}, []
    for file, data in files.items():
        if file.lower().endswith('.json'):
            try:
                documents[file] = loads(data.decode('utf-8-sig'))
                modes[file] = 'json'
            except (ValueError, UnicodeError):
                modes[file] = 'unparsed'
        elif file.lower().endswith('.cs'):
            modes[file] = 'code_review'
        else:
            modes[file] = 'unparsed'
    links = quest_links(documents)
    for file, data in files.items():
        found = []
        if modes[file] == 'json':
            found = [(ptr, val, 'json') for ptr, val in leaves(documents[file])]
        elif modes[file] == 'code_review':
            try:
                found = [('offset:' + str(pos), val, kind) for pos, val, kind in code_literals(data.decode('utf-8-sig'))]
            except UnicodeError:
                modes[file] = 'unparsed'
        for locator, value, kind in found:
            key = locator.rsplit('/', 1)[-1].replace('~1', '/').replace('~0', '~') if kind == 'json' else None
            item = {'id': digest((file + '\0' + locator).encode()), 'file': file,
                    'locator': locator, 'source': value, 'kind': kind, 'key': key}
            if key in links:
                item['quest_facts'] = links[key]
            candidates.append(item)
    file_map = {name: {'sha256': digest(data), 'mode': modes[name]} for name, data in files.items()}
    return {'schema_version': 2, 'extractor': EXTRACTOR,
            'source_digest': digest(json.dumps(file_map, sort_keys=True).encode()),
            'files': file_map, 'candidates': candidates}


def protected_files(root):
    root = Path(root)
    paths = [p for folder in PROTECTED_DIRS for p in (root / folder).rglob('*')
             if p.is_file() and not any(x in ('bin', 'obj', '__pycache__') for x in p.relative_to(root).parts)]
    paths += [p for p in root.iterdir() if p.is_file() and (p.suffix == '.csproj' or p.name.startswith('BUILD_DISTRIBUTION.'))]
    return {p.relative_to(root).as_posix(): digest(p.read_bytes()) for p in sorted(paths)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def review(root, item, subject):
    require(isinstance(item, dict) and item.get('status') == 'reviewed', 'review incomplete')
    require(item.get('subject_sha256') == subject, 'stale review subject')
    reference(root, item.get('evidence'), excerpt=True)


def subject_hash(candidate, translation=None):
    return digest(json.dumps({'candidate': candidate, 'translation': translation}, ensure_ascii=False, sort_keys=True).encode())


def selected_row(root, target, candidate):
    ev = target.get('evidence')
    path = reference(root, ev)
    doc = read_json(path)
    pointer = ev.get('pointer')
    require(isinstance(pointer, str) and pointer.startswith('/'), 'evidence JSON pointer required')
    row = doc
    parts = pointer[1:].split('/')
    for part in parts:
        part = part.replace('~1', '/').replace('~0', '~')
        row = row[int(part)] if isinstance(row, list) else row[part]
    native = target.get('kind') == 'native_locale'
    if native:
        require(ev['file'].startswith('native-locales/pitfireteam/') and isinstance(row, str), 'native locale selector invalid')
        require(candidate.get('locator') == pointer, 'native locale key mismatch')
        row = {'source': candidate['source'], 'translation': row}
    require(isinstance(row, dict), 'evidence pointer must select an object')
    field = ev.get('translation_field', 'translation')
    source_field = ev.get('source_field', 'source')
    require(field in ('translation', 'translation_display_name', 'translation_description'), 'invalid translation field')
    require(source_field == {'translation':'source', 'translation_display_name':'source_display_name',
                             'translation_description':'source_description'}[field], 'source field does not match translation field')
    require(row.get('enabled', True) is True and doc.get('enabled', True) is True, 'disabled translation evidence')
    text = row.get(field)
    require(isinstance(text, str) and bool(text), 'empty translation evidence')
    source = row.get(source_field)
    variants = row.get('source_variants', [])
    require(isinstance(variants, list) and len(variants) <= 8 and
            all(isinstance(v, str) and v.strip() and v != source for v in variants) and
            len(set(variants)) == len(variants), 'invalid source_variants')
    require(candidate['source'] == source or candidate['source'] in variants, 'original source mismatch')
    if variants:
        review(root, target.get('variant_review'), subject_hash(candidate, text))
        require(target['variant_review'].get('origin') in ('server_snapshot', 'game_capture'), 'source_variants need runtime origin')
    kind = target.get('kind')
    if kind == 'locale':
        require(ev['file'].startswith('translations/') and parts[:2] == ['channels', 'locale'] and len(parts) == 3, 'locale evidence path invalid')
        require(row.get('key') == target.get('key') and
                (candidate.get('key') == row['key'] or target.get('key_mapping') is not None), 'original key mismatch')
        if candidate.get('key') != row['key']:
            review(root, target['key_mapping'], subject_hash(candidate, text))
    elif kind == 'f12':
        require(ev['file'].startswith('config-ui/') and parts[0] in ('entries', 'categories'), 'F12 evidence path invalid')
        if parts[0] == 'entries':
            entry = doc['entries'][int(parts[1])]
            require(all(isinstance(entry.get(x), str) for x in ('section', 'key')), 'invalid F12 identifiers')
            require(target.get('section') == entry['section'] and target.get('key') == entry['key'], 'F12 identifier mismatch')
    elif native:
        pass
    elif kind == 'channel_row':
        require(ev['file'].startswith('translations/') and parts[0] == 'channels' and len(parts) == 3 and parts[1] != 'reference_only', 'unconnected channel evidence')
    else:
        raise ValueError('unsupported evidence kind; record blocked until an audited selector exists')
    expected = target.get('classification')
    require(isinstance(expected, dict), 'classification required')
    review(root, expected.get('review'), subject_hash(candidate, text))
    if kind == 'locale':
        from locale_display import Resolver, validate_display
        require(not validate_display(doc), 'display policy violation')
        mode = None
        for current in doc['channels']['locale'][:int(parts[2]) + 1]:
            mode = current.get('match_mode') or mode
        require(mode in ('exact', 'item_decorated') and mode == expected.get('match_mode'), 'match_mode inheritance mismatch')
        display = Resolver(doc['channels']['locale']).resolve(row)
        require(display == expected.get('display_type'), 'display_type mismatch')
        from audit_locale_integrity import check_rows
        require(not check_rows([(path.name, doc['channels']['locale'])]), 'capacity/conflict violation')
        for fact in candidate.get('quest_facts', []):
            actual = {'name':'quest_title', 'description':'quest_description', 'conditions':'quest_objective'}.get(fact['field'], 'default')
            require(display == actual, 'display_type differs from original quest definition')
    if target['status'] == 'translated':
        require(text != candidate['source'], 'unchanged text must be source_kept')
    else:
        require(text == candidate['source'], 'source_kept text was changed')
    # Ordered text can change in Korean; retain token multiplicity, not order.
    tokens = lambda s: collections.Counter(re.findall(r'(?<!\{)\{[A-Za-z_0-9]+(?:[^{}]*)?\}(?!\})|</?[A-Za-z][^>]*>', s))
    require(tokens(candidate['source']) == tokens(text), 'variable/tag mismatch')
    require(candidate['source'].count('\n\n') == text.count('\n\n'), 'paragraph structure mismatch; explicit review needed')
    for fact in candidate.get('quest_facts', []):
        speaker = target.get('speaker', {})
        require(speaker.get('role') == fact['role'] and speaker.get('trader_id') == fact['trader_id'] and
                speaker.get('field') == fact['field'], 'speaker differs from original definition')
        require(fact['role'] != 'review', 'ambiguous quest speaker requires explicit source investigation')
        review(root, speaker.get('review'), subject_hash(candidate, text))
    review(root, target.get('meaning_review'), subject_hash(candidate, text))
    channel = 'native_locale' if native else 'f12' if kind == 'f12' else parts[1]
    profile = 'pitfireteam' if native else doc.get('plugin_guid') if kind == 'f12' else doc.get('mod_id')
    route_check(root, target.get('route', {}), profile, channel, subject_hash(candidate, text))
    return None if native else (doc, path)


def route_check(root, route, profile, channel, subject):
    require(isinstance(route, dict), 'route object required')
    require(isinstance(profile, str) and bool(profile) and isinstance(channel, str) and bool(channel), 'route identity required')
    require(route.get('status') == 'static_reviewed', 'unconnected route')
    require(route.get('channel') == channel and route.get('profile_id') == profile, 'route profile/channel mismatch')
    chunks = []
    for name in ('output', 'registration', 'loader'):
        ev = route.get(name)
        file = reference(root, ev, excerpt=True)
        require(file.suffix == '.cs', 'route evidence must reference C#')
        if name != 'output':
            require(file.relative_to(Path(root).resolve()).parts[0] in ('src', 'server-src'), 'route outside addon')
        code = without_comments(file.read_text(encoding='utf-8-sig'))
        require(ev['excerpt'] in code, 'route evidence exists only in comments')
        symbol = ev.get('symbol')
        require(isinstance(symbol, str) and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9.]*', symbol), 'route symbol required')
        from check_csharp_delimiters import code_without_literals
        require(re.search(r'\b' + re.escape(symbol) + r'\s*\(', code_without_literals(code)), 'route call/declaration not found')
        chunks.append(ev['excerpt'])
    if channel not in ('locale', 'f12'):
        require(profile in '\n'.join(chunks) and channel in '\n'.join(chunks), 'unsupported channel/profile route')
    review(root, route.get('review'), subject)


def version_check(root, manifest, profiles):
    ev = manifest.get('versions', {})
    review(root, ev.get('review'), manifest['source_digest'])
    csv_path = reference(root, ev.get('csv'))
    ledger = reference(root, ev.get('ledger')).read_text(encoding='utf-8-sig')
    rows = list(csv.DictReader(io.StringIO(csv_path.read_text(encoding='utf-8-sig'))))
    for doc, path in profiles:
        ident = doc.get('mod_id', doc.get('plugin_guid'))
        # Identical profile filenames and GUIDs can legitimately exist in
        # translations/ and config-ui/.  Match their distinct provenance types.
        folder = path.parent.name
        kind = 'F12' if folder == 'config-ui' else '일반 번역' if folder == 'translations' else None
        matching = [r for r in rows if r.get('filename') == path.name and r.get('profile_id') == ident]
        if len(matching) > 1 and kind is not None:
            # The legacy CSV had no folder-qualified duplicate.  Only a real
            # ambiguity needs the more specific profile type discriminator.
            expected = ('F12', 'F12 설정') if kind == 'F12' else ('일반 번역', '번역')
            matching = [r for r in matching if r.get('profile_type') in expected]
        require(len(matching) == 1, 'version evidence row missing/ambiguous: ' + path.name + ' (' + folder + ')')
        r = matching[0]
        require(r.get('version') == doc.get('mod_version') and bool(r.get('version')), 'mod_version differs from CSV')
        require(any(line.strip().startswith('| ' + path.name + ' | ' + r['version'] + ' |') for line in ledger.splitlines()), 'version ledger mismatch')
        require(bool(r.get('basis')) and bool(r.get('archive') or r.get('official_site_url')), 'version provenance missing')
        require(bool(r.get('evidence_type')) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', r.get('checked_on', ''))), 'version evidence type/date missing')


def prepare_manifest(root, inv, baseline):
    """A deliberately pending scaffold; never fabricates successful reviews."""
    root = Path(root).resolve()
    baseline = local_file(root, baseline)
    docs = ('docs/AGENTS.md', 'docs/모드번역_작업절차.md', 'docs/응답전_필수확인.md',
            'docs/번역작업안내서.md', 'docs/TRANSLATION_FORMAT.md', 'docs/prompts/translate_prompt.txt')
    return {'schema_version':2, 'source_digest':inv['source_digest'], 'round':1, 'previous':None,
            'documents':{name:digest(local_file(root,name).read_bytes()) for name in docs},
            'baseline':{'file':baseline.relative_to(root).as_posix(),'sha256':digest(baseline.read_bytes())},
            'changes':{}, 'versions':{},
            'targets':[{'id':c['id'],'status':'blocked','reason':'Not investigated; classify against original source'} for c in inv['candidates']],
            'file_reviews':{name:{'status':'pending','reason':'Source coverage not reviewed'} for name in inv['files']},
            'stages':{name:{'status':'pending','reason':'Required evidence not yet collected'} for name in STAGES},
            'outcomes':{name:{'status':'not_run','reason':'No execution evidence'} for name in ('build','package','game')}}


def strict_handoff(root, manifest, inv, original, complete):
    errors = []
    try:
        _strict_handoff(root, manifest, inv, original, complete, errors)
    except (ValueError, OSError, KeyError, TypeError, IndexError, AttributeError, UnicodeError) as exc:
        errors.append('handoff: ' + str(exc))
    return errors


def _strict_handoff(root, manifest, inv, original, complete, errors):
    def check(label, fn):
        try:
            return fn()
        except (ValueError, OSError, KeyError, TypeError, IndexError, AttributeError, UnicodeError) as exc:
            errors.append(label + ': ' + str(exc))
    require(isinstance(manifest, dict) and manifest.get('schema_version') == 2, 'schema_version 2 required')
    require(isinstance(inv, dict) and original is not None, 'inventory and --original required')
    fresh = inventory(original)
    for field in ('schema_version', 'extractor', 'source_digest', 'files', 'candidates'):
        require(inv.get(field) == fresh[field], 'inventory differs from independent extraction: ' + field)
    require(manifest.get('source_digest') == fresh['source_digest'], 'handoff source digest mismatch')
    targets = manifest.get('targets')
    require(isinstance(targets, list) and targets, 'nonempty targets required')
    by_id = {}
    for target in targets:
        require(isinstance(target, dict) and isinstance(target.get('id'), str), 'target object/id required')
        require(target['id'] not in by_id, 'duplicate target ID')
        by_id[target['id']] = target
    candidates = {c['id']: c for c in fresh['candidates']}
    require(set(by_id) == set(candidates), 'candidate/target set mismatch')
    profiles = []
    for ident, candidate in candidates.items():
        t = by_id[ident]
        def target_check():
            status = t.get('status')
            require(status in ('translated', 'source_kept', 'non_target', 'blocked'), 'invalid status')
            if status == 'blocked':
                require(bool(t.get('reason')), 'blocked reason required')
                require(not complete, 'blocked target prevents completion')
                return
            if status in ('source_kept', 'non_target'):
                require(isinstance(t.get('reason'), str) and bool(t['reason'].strip()), 'reason required')
                reference(root, t.get('rule'), excerpt=True)
                review(root, t.get('decision_review'), subject_hash(candidate))
            if status != 'non_target':
                if status == 'source_kept' and t.get('original_unchanged') is True:
                    route = t.get('route', {})
                    route_check(root, route, route.get('profile_id'), route.get('channel'), subject_hash(candidate))
                    review(root, t.get('meaning_review'), subject_hash(candidate))
                else:
                    profile = selected_row(root, t, candidate)
                    if profile:
                        profiles.append(profile)
        check(ident, target_check)
    # Every source file, including binary/config/unparsed files, needs an
    # explicit coverage decision. A successful extractor is not a survey.
    audits = manifest.get('file_reviews', {})
    require(isinstance(audits, dict) and set(audits) == set(fresh['files']), 'file review coverage mismatch')
    for file, info in fresh['files'].items():
        def file_review():
            item = audits[file]
            if not complete and isinstance(item, dict) and item.get('status') == 'pending':
                require(bool(item.get('reason')), 'pending source review reason required')
            else:
                review(root, item, info['sha256'])
        check(file, file_review)
    stages = manifest.get('stages', {})
    require(isinstance(stages, dict) and set(stages) == set(STAGES), 'eleven workflow stages required')
    pending = False
    for name in STAGES:
        stage = stages[name]
        def stage_check():
            nonlocal pending
            require(isinstance(stage, dict) and stage.get('status') in ('passed', 'pending'), 'stage status invalid')
            if stage['status'] == 'pending':
                pending = True
                require(bool(stage.get('reason')) and not complete, 'required stage incomplete')
            else:
                require(not pending, 'predecessor stage incomplete')
                refs = stage.get('evidence')
                require(isinstance(refs, list) and bool(refs), 'stage evidence required')
                for ref in refs:
                    reference(root, ref, excerpt=True)
        check('stage ' + name, stage_check)
    # Delivery stage means the independent statuses were recorded, not that
    # compile/package/game were performed. Explicit not_run remains valid.
    outcomes = manifest.get('outcomes', {})
    require(set(outcomes) == {'build', 'package', 'game'}, 'independent outcomes required')
    for name, item in outcomes.items():
        def outcome():
            require(item.get('status') in ('passed', 'failed', 'not_run'), 'outcome status invalid')
            if item['status'] == 'not_run':
                require(bool(item.get('reason')), 'not_run reason required')
            else:
                reference(root, item.get('evidence'), excerpt=True)
            require(not complete or item['status'] != 'failed', 'known failed outcome prevents completion')
        check(name, outcome)
    required_docs = manifest.get('documents', {})
    require(isinstance(required_docs, dict), 'document hashes required')
    for rel in ('docs/AGENTS.md', 'docs/모드번역_작업절차.md', 'docs/응답전_필수확인.md',
                'docs/번역작업안내서.md', 'docs/TRANSLATION_FORMAT.md', 'docs/prompts/translate_prompt.txt'):
        check(rel, lambda rel=rel: reference(root, {'file':rel, 'sha256':required_docs.get(rel)}))
    baseline_path = check('baseline', lambda: reference(root, manifest.get('baseline')))
    if baseline_path:
        baseline = read_json(baseline_path)
        current = protected_files(root)
        require(isinstance(baseline, dict) and bool(baseline), 'nonempty protected baseline required')
        changes = manifest.get('changes', {})
        actual = {k for k in set(baseline) | set(current) if baseline.get(k) != current.get(k)}
        require(set(changes) == actual, 'regression change list mismatch')
        for file in actual:
            def changed():
                change = changes[file]
                require(change.get('before') == baseline.get(file) and change.get('after') == current.get(file), 'regression hash mismatch')
                reference(root, change.get('evidence'), excerpt=True)
            check(file, changed)
    round_no = manifest.get('round')
    require(isinstance(round_no, int) and not isinstance(round_no, bool) and round_no > 0, 'positive round required')
    if round_no > 1:
        prev_path = reference(root, manifest.get('previous'))
        previous = read_json(prev_path)
        require(previous.get('round') == round_no - 1, 'previous round mismatch')
        previous_targets = {x['id']:x for x in previous['targets']}
        removed = set(previous_targets) - set(by_id)
        retired = manifest.get('retired', {})
        require(isinstance(retired, dict) and set(retired) == removed,
                'previous targets disappeared; explicit rescope audit required')
        for ident in removed:
            change = retired[ident]
            require(isinstance(change, dict) and change.get('previous_target') == previous_targets[ident]
                    and isinstance(change.get('reason'), str) and bool(change['reason'].strip()),
                    'retired target must preserve previous state and reason')
            reference(root, change.get('evidence'), excerpt=True)
    else:
        require(manifest.get('previous') is None, 'first round must not hide previous evidence')
        require(not manifest.get('retired'), 'first round has no targets to retire')
    if profiles:
        check('versions', lambda: version_check(root, manifest, profiles))
    return errors
