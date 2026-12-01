#!/usr/bin/env python3
"""R006 upstream/source/translation and protected-row regression, static only.

Run without SPT runtime. This does not prove WTT registration or game rendering.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R006/CustomItems'
PROFILE = ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R007/translation-profile-r007.json'
FILES = {
    'VEPR12.json': '088b309c8f3aafdb49570387e1829c0ac45aceaba937d937bf019e4e1be94ebc',
    'Attachments/Rails.json': '7700b5b1ab2133ed31ab31ce31f11827918e12b56a504eff3d5acbda94c8490a',
    'Attachments/handguards.json': 'a84a14123bb7afde96bd0841efbb9080c99a6feb02ac729441cf243f7229b119',
}
FIELDS = {'name': 'Name', 'shortName': 'ShortName', 'description': 'Description'}
CHANGED = {
    '6aa728ec8877550fb7ea7c69 Description',
    '6aa72a4a8877550fb7ea7c6d Description',
    '6aa72a998877550fb7ea7c6f Description',
}
PROTECTED_363_HASH = '7a9351c7d205a25ef8b09954479e56228951fa97d412e816366660e1ec4c53bc'
REVISED_CLAIM = '시판되는 Vepr-12 총열덮개 가운데 가장 길고 품질이 가장 뛰어난 제품입니다.'
# Reviewer-selected meaning anchors from upstream source, independent of Korean values.
ANCHORS = {
 '6aa59cd69d536417f3e88939': ('VPO-205-03', '12게이지', '반자동', '탈착식 탄창', '이즈마쉬', 'Saiga-12'),
 '6aa71fe78877550fb7ea7c59': ('483mm', '총열'),
 '6aa887ff2a75b6d0fce84183': ('680mm', '총열'),
 '6aa721398877550fb7ea7c5b': ('305mm', '총열'),
 '6aa7227d8877550fb7ea7c5d': ('폴리머', '개머리판'),
 '6aa722cd8877550fb7ea7c5f': ('피카티니', '개머리판', '어댑터'),
 '6aa723118877550fb7ea7c61': ('완충관', '어댑터'),
 '6aa725178877550fb7ea7c63': ('권총손잡이', '인체공학성', '조작성'),
 '6aa726bd8877550fb7ea7c65': ('폴리머', '총열덮개'),
 '6aa727b58877550fb7ea7c67': ('RPK', 'B-20', 'B-19', '상부 마운트'),
 '6aa728ec8877550fb7ea7c69': ('MOD2', '엠락', '키모드', '16인치', '양극산화 블랙'),
 '6aa729718877550fb7ea7c6b': ('중형', '엠락', '총열덮개'),
 '6aa72a4a8877550fb7ea7c6d': ('MOD2', '키모드', '엠락', '16인치', '양극산화 블랙'),
 '6aa72a998877550fb7ea7c6f': ('MOD1', '관형', '엠락', '16인치', '양극산화 블랙'),
 '6aa72ae88877550fb7ea7c71': ('목재', '총열덮개'),
 '6aa72b458877550fb7ea7c73': ('5발', '12게이지', '탄창', '폴리머'),
 '6aa72b888877550fb7ea7c75': ('10발', '12게이지', '탄창', '폴리머'),
 '6aa72bc08877550fb7ea7c77': ('20발', 'Powermag', '12/76', '12/70', '탄창'),
 '6aa72c138877550fb7ea7c79': ('25발', 'RS-S1', '12게이지', '탄창'),
 '6aa72c988877550fb7ea7c7b': ('노리쇠덮개', '피카티니', 'Molot'),
 '6aa873b12a75b6d0fce8417b': ('폴리머', '상부 총열덮개'),
 '6aa873df2a75b6d0fce8417f': ('레일', '상부 총열덮개'),
 '6aa874662a75b6d0fce84181': ('총구제퇴기', '반동', '총구 앙등'),
 '6ab2fe90f59f2cb62a571429': ('제니트', 'B-2U', '전술 장비', 'Basis'),
 '6ab2fe90f59f2cb62a57142a': ('제니트', 'B-2', '전술 장비', 'Basis'),
 '6ab2dff4f59f2cb62a571425': ('AKS-74U', 'B-11', 'B-19N', 'D16T', '피카티니', '레이저 표적지시기'),
 '6ab2f75df59f2cb62a571427': ('AR-15', 'Joker-2', '11.2인치', '티타늄', 'Basis', '1.35인치'),
}


def digest_rows(rows):
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def verify(profile=PROFILE):
    data = json.loads(Path(profile).read_text(encoding='utf-8-sig'))
    assert data['mod_id'] == 'mod_628a0eba3644' and data['mod_version'] == '2.0.2'
    rows = data['channels']['locale']
    assert len(rows) == len({r['key'] for r in rows}) == 366
    others = [r for r in rows if r['key'] not in CHANGED]
    assert len(others) == 363 and digest_rows(others) == PROTECTED_363_HASH, 'unrelated 363 locale rows altered'
    index = {r['key']: (i, r) for i, r in enumerate(rows)}
    items = {}
    retained = 0
    for fname, expected_hash in FILES.items():
        path = REF / fname
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash, 'upstream reference changed: ' + fname
        for ident, item in json.loads(path.read_text(encoding='utf-8-sig')).items():
            assert ident not in items, 'duplicate ID within R006 sources'
            items[ident] = item
            en = item['locales']['en']
            for field, suffix in FIELDS.items():
                idx, row = index[ident + ' ' + suffix]
                assert row['source'] == en[field], 'mismatched source: ' + ident + '/' + suffix
                assert row['translation'] and 'translation_bilingual' not in row, 'invalid entry: ' + ident + '/' + suffix
                mode = None
                for r in rows[:idx+1]:
                    mode = r.get('match_mode') or mode
                assert mode in ('item_decorated', 'exact'), 'unknown match_mode: ' + ident
                if suffix == 'Description':
                    assert row['translation'].endswith(('니다.', '습니다.', '됩니다.')), 'non-polite description: ' + ident
                    assert '(Russian Special Forces Pack)' not in row['translation'], 'manually appended provenance: ' + ident
                    assert '[' + en['name'] + ']' not in row['translation'], 'manually appended source name: ' + ident
                if row['source'] == row['translation']:
                    assert suffix == 'ShortName', 'unexpected untranslated name or description'
                    retained += 1
            text = index[ident+' Name'][1]['translation'] + '\n' + index[ident+' Description'][1]['translation']
            for phrase in ANCHORS[ident]:
                assert phrase in text, 'missing reviewed semantic anchor: ' + ident + ' ' + phrase
    assert len(items) == 27 and len(ANCHORS) == 27 and retained == 22, ('count differs',len(items),retained)
    for key in CHANGED:
        row = index[key][1]
        assert REVISED_CLAIM in row['translation'], 'source assertion softened or omitted: ' + key
        assert '지향합니다' not in row['translation'], 'old mistranslation remains: ' + key
        assert '16인치' in row['translation'] and '양극산화 블랙' in row['translation']
    reg = (ROOT / 'docs/reference-data/Russian-SF-Pack-2.0.2/R001/RussianSFPack.cs').read_text(encoding='utf-8-sig')
    bridge = (ROOT / 'src/AddonBridge.cs').read_text(encoding='utf-8-sig')
    overlay = (ROOT / 'src/ClientLocaleModOverlay.cs').read_text(encoding='utf-8-sig')
    display = (ROOT / 'src/LocaleDisplayRules.cs').read_text(encoding='utf-8-sig')
    assert 'CreateCustomItems(assembly)' in reg and 'overlay.Apply(__0, raw, result, count, english)' in bridge
    assert 'var presentInRaw = target.RawKey != null && raw.TryGetValue(target.RawKey, out incoming);' in overlay
    assert 'LocaleDisplayRules.Select(sourceCandidate, (string)e["translation"]' in overlay
    assert 'internal static string Select(' in display
    print(f'OK: R006; 27 items/81 exact source fields; 3 assertion mistranslations repaired; {retained} ShortNames intentionally retained; 363 other rows protected; loader static only')


if __name__ == '__main__':
    try: verify(Path(sys.argv[1]) if len(sys.argv)>1 else PROFILE)
    except (AssertionError, KeyError, ValueError, OSError) as e:
        print('FAIL:',e,file=sys.stderr)
        sys.exit(1)
