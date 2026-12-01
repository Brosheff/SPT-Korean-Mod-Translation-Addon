"""Lots of Ammo 2.0.0 R004: independently compare the 16 new ammo items to the original.

Static evidence only: this does not launch SPT, WTT, Unity, or compile C#.
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 'Lots-of-Ammo-2.0.0/Server/db/CustomItems/'
FILES = ('ammo_10x25.json', 'ammo_1163x40.json', 'ammo_1163x53r.json')
PREVIOUS_60_SHA256 = '41a89b0e5de7acd472dbe0811963ca43f160bab0bacf3e2b2aa471b9a5b8ec73'
# Fixed semantic markers reviewed against each item's English source, not derived from translations.
TECHNICAL = {
    'e8f5463abdd2b4543ad8d06b': ('180그레인', '셀리에', '평두형', 'FMJ'),
    '56379d5cf94c8205b6310193': ('180그레인', '호너디', 'XTP', 'JHP', '방탄'),
    '2cd7fe765b5c4c3d0c658dc0': ('140그레인', '니켈', '리하이', '홈 4개', '연질 방탄'),
    'e3f78a76321aaa8a7523cd92': ('스타라인', '황동', '경화 강철', '구리', 'AP'),
    '8db573eed8c91a46b9bed038': ('350그레인', '언더우드', 'FMJ', '관통'),
    'a11c63c7684f4ab34ce64a6c': ('300그레인', '호너디', 'JHP', '방탄'),
    '2aafbab46b6f3d4f3af86059': ('350그레인', '윌슨 컴뱃', 'SP', '관통'),
    '8e786e929266b687d3d128fc': ('250그레인', 'MonoFlex', '95%', '명중률'),
    '05ab1a70728b08fb84aa00fd': ('300그레인', 'Controlled Fracturing', '파편', '후방부'),
    'c5c8f1df6359264c06c380d4': ('302그레인', '리하이', '홈', '중량'),
    'a2706c278469074839aad6b0': ('1873년', '405그레인', '레밍턴', 'Core-Lokt', 'SP'),
    '9d192e1e08e9cdec89c586b4': ('1873년', '325그레인', 'LEVERevolution', '폴리머', '관형 탄창'),
    'b95bf5b62d684bc1a5666f54': ('1873년', '300그레인', 'JHP', '방탄'),
    '1a1ce7b91d8f4d47e299b78a': ('1873년', '430그레인', '버펄로', 'LBT-LFN', '반동'),
    '8d02a933231150ef18c66c1b': ('1873년', '305그레인', '강철 관통심', '중량'),
    '4c22baa7918ff03793b0a92f': ('1873년', '350그레인', '경화 강철', '총열', '작동 기구'),
}

def check(profile_path, original_path):
    profile = json.loads(Path(profile_path).read_text(encoding='utf-8'))
    assert profile['mod_id'] == 'com.vinihns.lotsofammo' and profile['mod_version'] == '2.0.0'
    assert profile['mod_name'] == 'Lots of Ammo'
    rows = profile['channels']['locale']
    assert len(rows) >= 108, 'R003 + R004 must contain at least 108 rows'
    previous = json.dumps(rows[:60], ensure_ascii=False, sort_keys=True).encode()
    assert hashlib.sha256(previous).hexdigest() == PREVIOUS_60_SHA256, 'R003 translated rows modified'
    index = {row['key']: row for row in rows}
    assert len(index) == len(rows), 'duplicate keys'
    ids = set()
    with zipfile.ZipFile(original_path) as archive:
        for fn in FILES:
            original = json.loads(archive.read(BASE + fn).decode('utf-8'))
            for item_id, obj in original.items():
                assert item_id not in ids
                ids.add(item_id)
                en = obj['locales']['en']
                for source_field, key_part in [('name', 'Name'), ('shortName', 'ShortName'), ('description', 'Description')]:
                    key = item_id + ' ' + key_part
                    assert key in index, key
                    row = index[key]
                    assert row['source'] == en[source_field], key
                    assert row['match_mode'] == ('item_decorated' if key_part == 'Name' else 'exact'), key
                    if key_part == 'Name':
                        assert row['display_type'] == 'item_name'
                        assert row['translation'] == en['name'], key
                    elif key_part == 'ShortName':
                        assert 'display_type' not in row
                        assert row['translation'] == en['shortName'], key
                    else:
                        ko = row['translation']
                        assert row['display_type'] == 'item_description'
                        assert ko and ko != row['source'] and ko.endswith('니다.'), key
                        assert ko.count('\n\n') == en['description'].count('\n\n'), key
                        assert not ko.startswith('[') and '\n(Lots of Ammo)' not in ko
                        assert not re.search(r'\b(?:\d+-grain|10x25mm\))\s*[a-z]{3}', ko, re.I), key
                        for mark in TECHNICAL[item_id]:
                            assert mark in ko, (key, mark)
        for name in archive.namelist():
            if '/db/SharedItems/msga/' in name and name.endswith('.json'):
                other = json.loads(archive.read(name))
                assert not (ids & set(other)), 'R004 must not include MSGA-shared IDs'
    assert ids == set(TECHNICAL) and len(ids) == 16
    assert len([row for row in rows if row['key'].split(' ')[0] in ids]) == 48
    assert len([row for row in rows if row['key'].split(' ')[0] not in ids and row['key'].split(' ')[0] not in {x['key'].split(' ')[0] for x in rows[:60]}]) == 0, 'R005 items unexpectedly present'
    # Confirm the actual source callback / loader chain exists, not merely a guessed profile channel.
    src_loader = (ROOT/'docs/reference-data/Lots-of-Ammo-2.0.0/LotsOfAmmoLoader.cs').read_text()
    bridge = (ROOT/'src/AddonBridge.cs').read_text()
    locale = (ROOT/'src/ClientLocaleModOverlay.cs').read_text()
    assert 'CustomItemServiceExtended.CreateCustomItems(assembly)' in src_loader
    assert 'overlay.Apply(__0, raw, result, count, english)' in bridge
    assert 'ExpandLocaleTargets(entries, raw, result)' in locale
    return len(ids), len(rows)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--profile', default=str(ROOT/'translations/Lots of Ammo.json'))
    parser.add_argument('--original', default=str(ROOT/'docs/reference-data/Lots-of-Ammo-2.0.0/Lots-of-Ammo-2.0.0.zip'))
    args = parser.parse_args()
    item_count, row_count = check(args.profile, args.original)
    print(f'PASS: R004 {item_count} items / 48 new source fields, {row_count} total profile rows (static only)')
