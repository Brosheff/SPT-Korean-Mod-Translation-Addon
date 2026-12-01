"""Source-only regression for the two 2026-11-09 mod integrations.

Requires the *actual* upstream ZIPs on the command line. No claim of runtime
verification, assembly patch installation, or display behavior is made.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[2]
PLACEHOLDER = re.compile(r'\{[A-Za-z][A-Za-z0-9_]*\}')


def get_zipped(zip_path, suffix):
    with zipfile.ZipFile(zip_path) as archive:
        matches = [name for name in archive.namelist() if name.endswith(suffix)]
        if len(matches) != 1:
            raise AssertionError(f'{zip_path}: expected one {suffix}: {matches}')
        return archive.read(matches[0]).decode('utf-8-sig')


def lang_english(text):
    result = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        key, delimiter, value = line.partition('=')
        if not delimiter:
            continue
        key = key.strip()
        assert key not in result, f'duplicate language key {key}'
        result[key] = value.strip().replace('\\n', '\n')
    return result


def split_cpp_arguments(source):
    """Split C# call arguments while preserving nested expressions and string literals."""
    parts = []
    start = nesting = 0
    quoted = escaped = False
    for index, char in enumerate(source):
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "(<{[":
            nesting += 1
        elif char in ")>}]":
            nesting -= 1
        elif char == "," and nesting == 0:
            parts.append(source[start:index].strip())
            start = index + 1
    parts.append(source[start:].strip())
    return parts


def cpp_call_body(source, opening_parenthesis):
    assert source[opening_parenthesis] == "("
    depth = 0
    quoted = escaped = False
    for index in range(opening_parenthesis, len(source)):
        char = source[index]
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return source[opening_parenthesis + 1:index]
    raise AssertionError("Unterminated C# method invocation")


def cpp_string_literals(source):
    """Decode C# ordinary quoted literal fragments; the target Config.Bind descriptions are literals."""
    return "".join(json.loads(quoted) for quoted in re.findall(r'"(?:\\.|[^"\\])*"', source))


def aero_original_f12(code):
    """Read the static four-argument Config.Bind invocations without rewriting the mod source."""
    found = {}
    for match in re.finditer(r'\b(?:Config|config)\.Bind\s*\(', code):
        arguments = split_cpp_arguments(cpp_call_body(code, match.end() - 1))
        if len(arguments) < 4:
            continue
        section, key = (cpp_string_literals(arg) for arg in arguments[:2])
        fourth = arguments[3]
        if fourth.startswith("new ConfigDescription"):
            fourth = split_cpp_arguments(cpp_call_body(fourth, fourth.index("(")))[0]
        pair = (section, key)
        assert pair not in found, f"Duplicate upstream Config.Bind: {pair}"
        found[pair] = cpp_string_literals(fourth)
    return found


def main(aero_zip, automatic_zip):
    aero = json.loads((ROOT/'config-ui/aero.binocularads.json').read_text(encoding='utf-8'))
    f12 = json.loads((ROOT/'config-ui/com.automaticweaponsmith.json').read_text(encoding='utf-8'))
    ui = json.loads((ROOT/'translations/AutomaticWeaponsmith.json').read_text(encoding='utf-8'))
    lang = lang_english(get_zipped(automatic_zip, '/lang/en.txt'))
    source = get_zipped(automatic_zip, '/src/Plugin.cs')
    keys = list(lang)
    assert len(keys)==64 and len(set(keys))==64
    assert f12['plugin_guid']=='com.automaticweaponsmith' and ui['mod_id']=='com.automaticweaponsmith'
    assert f12['mod_version']==ui['mod_version']=='1.0.2'
    small_ui = ui['channels']['small_ui']
    assert len(small_ui)==40 and len(f12['entries'])==12 and len(f12['categories'])==3
    ui_keys=[row['id'] for row in small_ui]
    assert len(ui_keys)==len(set(ui_keys))
    expected_ui={k for k in keys if k.startswith(('button.','mode.','preview.','note.'))}
    assert set(ui_keys)==expected_ui, f'missing/extra UI keys: {set(ui_keys)^expected_ui}'
    for row in small_ui:
        key=row['id']
        assert row['source']==lang[key],f'wrong English source: {key}'
        assert Counter(PLACEHOLDER.findall(row['source']))==Counter(PLACEHOLDER.findall(row['translation'])),key
        assert row['source']!=row['translation'],key
    f12_pairs=[(r['section'],r['key']) for r in f12['entries']]
    assert len(f12_pairs)==len(set(f12_pairs))
    language=next(row for row in f12['entries'] if row['section']=='General' and row['key']=='Language')
    assert language['source_description'] in source
    assert '한국어 패치 애드온' not in language['translation_description']
    assert language['translation_description']=='모드의 언어를 선택합니다. 언어 파일은 이 모드의 lang 폴더에 있습니다. 이 메뉴에 표시되는 이름까지 변경하려면 게임을 다시 시작해야 합니다.'
    lang_pairs={(r['source_display_name'],r['source_description']) for r in f12['entries'] if r['key']!='Language'}
    assert len(lang_pairs)==11
    expected_pairs={(lang['setting.'+k+'.name'],lang['setting.'+k+'.desc']) for k in [
        'recoil_weight','time_limit','min_ergo','launchers','sight','min_mag','always_optic','flashlight','barter','use_budget','budget']}
    assert lang_pairs==expected_pairs, f'F12 descriptions mismatch: {lang_pairs^expected_pairs}'
    assert {v['source'] for e in f12['entries'] for v in e.get('values',[])}=={'en','Keep','SameType','Any'}
    assert {c['source'] for c in f12['categories']}=={'General',lang['section.optimizer'],lang['section.prices']}
    assert aero['plugin_guid']=='aero.binocularads' and aero['mod_version']=='0.1.0'
    assert len(aero['entries'])==38 and len(aero['categories'])==7
    assert sum(len(r.get('values',[])) for r in aero['entries'])==8
    aero_source = get_zipped(aero_zip, '/Plugin.cs') + '\n' + get_zipped(aero_zip, '/DefocusController.cs')
    original_aero_entries = aero_original_f12(aero_source)
    assert len(original_aero_entries)==39, f'expected 38 visible and 1 hidden, got {len(original_aero_entries)}'
    assert ('Contract','Schema Version') in original_aero_entries
    assert set(original_aero_entries)-{('Contract','Schema Version')} == {(r['section'],r['key']) for r in aero['entries']}
    for row in aero['entries']:
        key = (row['section'],row['key'])
        assert row['source_display_name']==row['key'], ('upstream F12 display name',key)
        assert row['source_description']==original_aero_entries[key], ('Aero upstream F12 description mismatch',key)
        assert row['translation_display_name'] and row['translation_description']
    automatic_code = '\n'.join(get_zipped(automatic_zip, '/' + item) for item in (
        'src/Plugin.cs', 'src/OptimizerRunner.cs', 'src/PreviewApplier.cs',
        'src/Patches/EditBuildScreenButtonPatch.cs'))
    for key in expected_ui:
        assert '"'+key+'"' in automatic_code, ('UI key not referenced by provided original code',key)
    addon_hook = (ROOT/'src/AutomaticWeaponsmithUiHooks.cs').read_text(encoding='utf-8')
    assert 'AutomaticWeaponsmith.Lang' in addon_hook and 'AfterLookup' in addon_hook
    assert 'LocaleMode.IsKoreanMode()' in addon_hook and 'profiles?.Translate(ProfileId, Channel, original)' in addon_hook
    assert not list(ROOT.glob('**/__pycache__')), 'bytecode directories must not be shipped'
    print('PASS: Automatic Weaponsmith 64 en.txt keys -> 40 UI + 24 F12, original placeholders, 12 F12 entries, 4 choices')
    print('PASS: Aero 39 original Config.Bind entries -> 38 visible F12 exact keys AND English descriptions; 7 sections, 8 choices')
    print('PASS: corrected Language description and no Python __pycache__')
    print('NOT TESTED: C# compilation, Harmony installation, F12 output, runtime UI, real C# semantic compilation')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--aero-original',required=True)
    p.add_argument('--automatic-original',required=True)
    args=p.parse_args()
    main(args.aero_original,args.automatic_original)
