"""Read-only upstream update triage using the existing conservative inventory.

JSON strings match by file + JSON pointer. C# literals match by file + kind +
exact value, preserving multiplicity; offsets are evidence, never stable IDs.
This does not prove visibility, method compatibility or translation completion.
"""
import argparse
from collections import defaultdict, deque
import json
from pathlib import Path, PurePosixPath

from workflow_evidence import inventory, read_json
from workspace_paths import PROJECT_ROOT, require_record_output


def normalized_inventory(original, prefix=''):
    inv = inventory(original)
    prefix = prefix.replace('\\', '/').strip('/')
    if prefix and (':' in prefix or '..' in PurePosixPath(prefix).parts):
        raise ValueError('prefix must be an archive-relative directory')
    prefix = prefix + '/' if prefix else ''
    selected = {name: name[len(prefix):] for name in inv['files'] if name.startswith(prefix)}
    if not selected or any(not name for name in selected.values()):
        raise ValueError('prefix selects no source files: ' + prefix)
    return {
        'source_digest': inv['source_digest'], 'extractor': inv['extractor'], 'prefix': prefix,
        'files': {mapped: {**inv['files'][name], 'original_file': name} for name, mapped in selected.items()},
        'excluded_files': sorted(set(inv['files']) - set(selected)),
        'candidates': [{**c, 'original_file': c['file'], 'file': selected[c['file']]}
                       for c in inv['candidates'] if c['file'] in selected],
    }


def profile_index(root):
    """Exact-text references are triage hints, not proof of a runtime connection."""
    index = defaultdict(list)
    for directory in ('translations', 'config-ui'):
        for path in sorted((Path(root) / directory).glob('*.json')):
            doc = read_json(path)
            rel = path.relative_to(root).as_posix()
            def add(source, pointer, key=None):
                if isinstance(source, str) and source:
                    index[source].append({'file': rel, 'pointer': pointer, 'key': key})
            if directory == 'translations':
                for channel, rows in doc.get('channels', {}).items():
                    for i, row in enumerate(rows):
                        pointer = '/channels/' + channel.replace('~', '~0').replace('/', '~1') + '/' + str(i)
                        add(row.get('source'), pointer, row.get('key'))
                        for value in row.get('source_variants') or []:
                            add(value, pointer, row.get('key'))
                        for j, alternative in enumerate(row.get('source_alternatives') or []):
                            add(alternative.get('source'), pointer + '/source_alternatives/' + str(j), row.get('key'))
            else:
                for i, row in enumerate(doc.get('entries') or []):
                    pointer = '/entries/' + str(i)
                    for field in ('source_display_name', 'source_description'):
                        add(row.get(field), pointer + '/' + field, row.get('key'))
                    for j, value in enumerate(row.get('values') or []):
                        add(value.get('source'), pointer + '/values/' + str(j), row.get('key'))
                for i, row in enumerate(doc.get('categories') or []):
                    add(row.get('source'), '/categories/' + str(i))
    return index


def compare(old, new, references=None):
    if old['extractor'] != new['extractor']:
        raise ValueError('inventory extractor versions differ')
    refs = references or {}
    files = {'added': [], 'removed': [], 'changed': [], 'unchanged': []}
    for name in sorted(set(old['files']) | set(new['files'])):
        before, after = old['files'].get(name), new['files'].get(name)
        status = 'added' if before is None else 'removed' if after is None else (
            'unchanged' if before['sha256'] == after['sha256'] else 'changed')
        files[status].append({'file': name, 'before': before, 'after': after})
    changed_files = {f['file'] for f in files['changed']}
    buckets = defaultdict(deque)
    def identity(c):
        # A code insertion shifts every later literal's offset. Never call that
        # a changed translation or pair unrelated literals by numeric position.
        return (c['file'], c['kind'], c['locator'] if c['kind'] == 'json' else c['source'])
    for c in old['candidates']:
        buckets[identity(c)].append(c)
    groups = {'added': [], 'removed': [], 'changed': [], 'unchanged': []}
    def record(status, before, after):
        candidate = after or before
        found = []
        for c in (before, after):
            if c:
                for ref in refs.get(c['source'], []):
                    if ref not in found:
                        found.append(ref)
        context_changed = candidate['file'] in changed_files
        groups[status].append({
            'before': before, 'after': after, 'profile_references': found,
            'action': ('preserve_text_review_context' if context_changed else 'preserve_text')
                      if status == 'unchanged' else 'review_required',
        })
    for after in new['candidates']:
        bucket = buckets[identity(after)]
        before = bucket.popleft() if bucket else None
        record('added' if before is None else 'unchanged' if before['source'] == after['source'] else 'changed', before, after)
    for bucket in buckets.values():
        for before in bucket:
            record('removed', before, None)
    code_review = [f for status in ('added', 'removed', 'changed') for f in files[status]
                   if f['file'].lower().endswith(('.cs', '.dll', '.js', '.ts'))]
    unparsed = {'before': [name for name, f in old['files'].items() if f['mode'] == 'unparsed'],
                'after': [name for name, f in new['files'].items() if f['mode'] == 'unparsed']}
    return {
        'schema_version': 1, 'report_type': 'upstream_update_triage',
        'old_source_digest': old['source_digest'], 'new_source_digest': new['source_digest'],
        'extractor': old['extractor'], 'prefixes': {'old': old['prefix'], 'new': new['prefix']},
        'excluded_by_prefix': {'old': old['excluded_files'], 'new': new['excluded_files']},
        'summary': {name: len(rows) for name, rows in groups.items()},
        'candidates': groups, 'files': files, 'code_review_files': code_review,
        'unparsed_files': unparsed,
        'limitations': [
            'Candidates include logs, internal IDs and non-visible strings. Counts are not missing translations.',
            'Changed JSON pointers in arrays or moved files may mean reorder/rename. No automatic deletion or fuzzy matching.',
            'Code method signatures/call paths must be reviewed in code_review_files; no AST or call-graph proof is provided.',
            'Unchanged text can change meaning or display route. Review changed files, including non-string JSON values.',
            'profile_references match exact text only, may belong to other mods, and do not prove a loader/hook connection.',
            'Native/contract locales are not indexed as profile references. Unparsed files and excluded prefixes need explicit scope review.',
            'No translation, source, evidence status or existing handoff is modified. Game verification remains separate.',
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--old', type=Path, required=True, help='Previous upstream directory or ZIP')
    parser.add_argument('--new', type=Path, required=True, help='Updated upstream directory or ZIP')
    parser.add_argument('--old-prefix', default='', help='Explicit root inside old input; excluded files are reported')
    parser.add_argument('--new-prefix', default='', help='Explicit root inside new input')
    parser.add_argument('--output', type=Path, required=True, help='JSON under docs/records/')
    args = parser.parse_args()
    try:
        output = require_record_output(args.output)
        for original in (args.old, args.new):
            if output == original.resolve() or (original.is_dir() and output.is_relative_to(original.resolve())):
                raise ValueError('report must be outside both original inputs')
        report = compare(normalized_inventory(args.old, args.old_prefix),
                         normalized_inventory(args.new, args.new_prefix), profile_index(PROJECT_ROOT))
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('OK: review candidates ' + json.dumps(report['summary']) + '; not a completion verdict')
        print(output)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
