"""R001 K9 1.5.0 source-derived server locale regression (static only).

Run with supplied K9 original and previous addon source ZIPs; does not claim
SPT engine, client hooks, locale merge or runtime behavior was executed.
"""
import argparse
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[2]

def require(ok, why):
    if not ok:
        raise AssertionError(why)


def from_zip(zipfile, ending):
    with ZipFile(zipfile) as archive:
        matches = [x for x in archive.namelist() if x.endswith(ending) and not x.endswith('/')]
        require(len(matches) == 1, f'archive member ambiguous/not found: {ending}: {matches}')
        return archive.read(matches[0]).decode('utf-8-sig')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original', required=True, type=Path, help='K9Companion-1.5.0.zip')
    parser.add_argument('--before', required=True, type=Path, help='Unmodified cumulative addon source ZIP')
    args = parser.parse_args()

    upstream = from_zip(args.original, 'K9Companion.Server/K9Pack.cs')
    ids = from_zip(args.original, 'K9Companion.Server/K9Items.cs')
    en = json.loads(from_zip(args.original, 'K9Companion.Server/lang/en.json'))
    old = json.loads(from_zip(args.before, 'translations/K9Companion.json'))
    now = json.loads((ROOT/'translations/K9Companion.json').read_text(encoding='utf-8-sig'))
    server = (ROOT/'server-src/SPT_Mod_Korean_Server/K9CompanionLocales.cs').read_text(encoding='utf-8-sig')

    require(old['mod_version'] == '1.3.2' and now['mod_version'] == '1.5.0', 'profile version mismatch')
    require(now['mod_id'] == old['mod_id'] == 'jrs.k9companion', 'mod ID changed')
    require(len(old['channels']['locale']) == 167, 'baseline 167 lines changed')
    require(now['channels']['locale'][:167] == old['channels']['locale'], 'existing locale rows changed')
    for channel in ('small_ui', 'notifications'):
        require(now['channels'][channel] == old['channels'][channel], f'{channel} changed in server-only R001')
    require(all(item['source'] in en.values() for item in now['channels']['locale'][:167]), 'old source not in 1.5 en')

    require('K9Ids.Template(0x40 + b.Index)' in upstream, 'coat 1 IDs changed')
    require('K9Ids.Template(0x50 + b.Index)' in upstream, 'coat 2 IDs changed')
    require('K9Ids.Template(0x58 + b.Index)' in upstream, 'coat 3 IDs changed')
    require('Make(6, 0, n)' in ids, 'item template ID algorithm changed')
    prefix = re.search(r'private const string Prefix = "([0-9a-f]+)";', ids).group(1)
    pat = (r'new\("([^"]+)", "([^"]+)", "([^"]+)", (\d+), ([\d_]+), (\d+),\s*'
           r'"([^"]+)",\s*new\[\] \{ ([^}]+) \}, new\[\] \{ ([^}]+) \}\)')
    breeds = re.findall(pat, upstream)
    require(len(breeds) == 5, 'five breeds not found')
    expected = {}
    for slug, name, short, index, price, level, blurb, coat_csv, short_csv in breeds:
        coats = re.findall(r'"([^"]+)"', coat_csv)
        shorts = re.findall(r'"([^"]+)"', short_csv)
        require(len(coats) == len(shorts) == 3, f'coat metadata: {slug}')
        for i, (coat, abbr) in enumerate(zip(coats, shorts)):
            n = (0x40, 0x50, 0x58)[i] + int(index)
            key_base = f'{prefix}600{n:02x}'
            expected[key_base + ' Name'] = f'K9 adoption papers: {name} ({coat})'
            expected[key_base + ' ShortName'] = f'{short} {abbr}'
            expected[key_base + ' Description'] = (
                f'A young {name}, {coat}. {blurb} '
                'Use the papers in the DOG tab (DOGS, ADOPT) to take the dog home: it lives at its own kennel in your hideout and grows up with you, with every day you have it and every raid it comes back from. One dog of each breed. Dr. Yang\'s K9 programme.')
    require('new("6a5d0c0c4fb9a3c5e1d0d090")' in upstream, 'roster holder ID changed')
    expected.update({
        '6a5d0c0c4fb9a3c5e1d0d090 Name':'K9 dog (at its kennel)',
        '6a5d0c0c4fb9a3c5e1d0d090 ShortName':'Dog',
        '6a5d0c0c4fb9a3c5e1d0d090 Description':'What one of your dogs not out with you is wearing.',
    })
    require(len(expected) == 48, 'new expected field count wrong')
    rows = now['channels']['locale'][167:]
    require(len(rows) == 48 and {r['key'] for r in rows} == set(expected), 'new field set mismatch')
    require(len({r['key'] for r in now['channels']['locale']}) == 215, 'duplicate server locale keys')
    for row in rows:
        key = row['key']
        suffix = key.rsplit(' ', 1)[1]
        require(row['source'] == expected[key], f'upstream source mismatch: {key}')
        require(row['match_mode'] == 'exact' and row['seed_missing'] is True, f'matching or seed policy: {key}')
        require(row.get('display_type', 'default') == {'Name':'item_name','ShortName':'default','Description':'item_description'}[suffix], f'display format: {key}')
        require(bool(row['translation'].strip()), f'missing translation: {key}')
        require('K9Companion)' not in row['translation'] and not row['translation'].startswith('['), f'manual generated decoration: {key}')
        require(not row['translation'].startswith(row['source']), f'untranslated field: {key}')
    require('[Injectable(TypePriority = OnLoadOrder.Preload + 7)]' in server, 'server sequencing not updated')
    require('SourceVersion = "1.5.0"' in server, 'server supported version not updated')
    require('mod.ModMetadata.Version.ToString(), SourceVersion' in server, 'installed mod guard missing')
    require('root.GetProperty("mod_version").GetString() != SourceVersion' in server, 'profile version guard missing')
    require('string.Equals(current, rule.Source, StringComparison.Ordinal)' in server, 'exact source matching not enforced')
    require('!CanSeedItem(key, rule, templates)' in server and 'templates.Items.ContainsKey(new MongoId(id))' in server, 'item seeding guard missing')
    require('if (!IsKorean(culture)) continue;' in server, 'other languages not protected')
    require('if (current != key || !CanSeedItem(key, rule, templates))' in server, 'existing translated text overwrite guard missing')
    print('PASS (static only): K9 1.5.0 generated English and MongoIds, 48 new field exact sources, 167 existing row preservation, 460 UI/6 notices unchanged, protected Korean server path, old-language guard. C# compile and SPT game NOT tested.')

if __name__ == '__main__':
    main()
