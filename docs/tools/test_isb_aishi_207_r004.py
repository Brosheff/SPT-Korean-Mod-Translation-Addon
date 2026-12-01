#!/usr/bin/env python3
"""R004: source-anchored playlist-error final-label contract.

This is a static test, NOT an in-game Harmony or TMP rendering test.
"""
import argparse
import copy
import json
from pathlib import Path
from zipfile import ZipFile

EXPECTED = {
    'aishi.music.playlist.error.invalid_name': ('Use a folder name of 1–64 characters without path separators or reserved names.', '폴더 이름은 1~64자로 입력해야 하며, 경로 구분 문자나 예약된 이름은 사용할 수 없습니다.'),
    'aishi.music.playlist.error.invalid_path': ('Invalid playlist folder.', '올바르지 않은 재생 목록 폴더입니다.'),
    'aishi.music.playlist.error.duplicate': ('A file or playlist with this name already exists.', '같은 이름의 파일이나 재생 목록이 이미 존재합니다.'),
    'aishi.music.playlist.error.limit': ('Limit of 200 playlist folders reached.', '재생 목록 폴더는 최대 200개까지 만들 수 있습니다.'),
}

def run(current, previous, source, code, previous_code):
    assert current['mod_id']=='com.samc137.aishi' and current['mod_version']=='2.0.7'
    for channel, old in previous['channels'].items():
        now = current['channels'][channel]
        if channel == 'small_ui':
            assert now[:len(old)] == old, 'pre-existing UI translation modified'
        else:
            assert now==old, 'other channel modified'
    rows=current['channels']['small_ui']
    assert len(rows)==len(previous['channels']['small_ui'])+4
    assert len({x['id'] for x in rows})==len(rows)
    assert len({x['source'] for x in rows if x.get('match_mode')=='exact'})==len([x for x in rows if x.get('match_mode')=='exact'])
    assert set(x['id'] for x in rows[-4:])==set(EXPECTED)
    for row in rows[-4:]:
        en,ko=EXPECTED[row['id']]
        assert row=={'id':row['id'],'source':en,'translation':ko,'match_mode':'exact'},row['id']
    library=(source/'AishiKeysV2/AishiKeys/AishiMusicLibrary.cs').read_text('utf-8-sig')
    player=(source/'AishiKeysV2/AishiKeys/AishiMusicPlayer.cs').read_text('utf-8-sig')
    panel=(source/'AishiKeysV2/AishiKeys/AishiMusicPanel.cs').read_text('utf-8-sig')
    menu=(source/'AishiKeysV2/AishiKeys/AishiTapeMenu.cs').read_text('utf-8-sig')
    for en,ko in EXPECTED.values():
        assert library.count('"'+en+'"')==1, en
        assert code.count('"'+en+'"')==1, en
    assert 'throw new ArgumentException("Use a folder name of 1–64 characters without path separators or reserved names.")' in library
    assert 'throw new ArgumentException("Invalid playlist folder.")' in library
    assert 'throw new IOException("A file or playlist with this name already exists.")' in library
    assert 'throw new IOException("Limit of 200 playlist folders reached.")' in library
    assert 'string path = AishiMusicLibrary.Create(_musicRoot, name)' in player
    assert '_status = AishiMusicText.Get("createError", "Cannot create playlist: ") + ex.Message;' in player
    assert '_status.text = _player.Status;' in panel and 'private void Update()' in panel
    assert 'AishiMusicText.Get("createError", "Cannot create playlist: ")' in player
    assert any(x['key']=='aishi_music_createError' and x['source']=='Cannot create playlist: ' and x['translation']=='재생 목록을 만들 수 없습니다: ' for x in current['channels']['locale'])
    assert 'AishiNativeMusicButton.Create(rect, "TAPES", click, font);' in menu
    # The previously reviewed badge is still out of scope and is not injected as a new translation.
    assert 'aishi.music.tapes.badge' not in {x['id'] for x in rows}
    for old in ('new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiHammerheadStatus", "Postfix", 2)', 'new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiTapeConversion", "Postfix", 2)', 'private static int PatchAishiTapeOptions(Assembly assembly)', 'private static int PatchAishiWardrobeLabels(Assembly assembly)'):
        assert old in code and old in previous_code, old
    assert 'total += PatchAishiPlaylistErrorLabel(aishiAssembly);' in code
    assert 'PatchAishiPlaylistErrorLabel(assembly);' in code
    start=code.index('        // Aishi 2.0.7: playlist creation catches')
    end=code.index('        // Aishi 2.0.5: source-audited',start)
    hook=code[start:end]
    for check in (
        'assembly?.GetType("AishiKeys.AishiMusicPanel", false)',
        'GetMethod("Update", BindingFlags.Instance | BindingFlags.NonPublic',
        'null, Type.EmptyTypes, null)',
        'GetField("_status", BindingFlags.Instance | BindingFlags.NonPublic)',
        'statusField == null || !typeof(TMP_Text).IsAssignableFrom(statusField.FieldType)',
        'PatchAdditionalDisplayMethod(method, nameof(AfterAishiPlaylistErrorLabel), false)',
        'if (__instance == null || profiles == null || !LocaleMode.IsKoreanMode()) return;',
        'visible.StartsWith(koreanPrefix, StringComparison.Ordinal)',
        'visible.StartsWith(originalPrefix, StringComparison.Ordinal)',
        'var error = visible.Substring(prefix.Length);',
        'AishiPlaylistCreationErrors.Contains(error, StringComparer.Ordinal)',
        'profiles.CanTranslate(AishiWardrobeProfileId, Channel, error)',
        'profiles.Translate(AishiWardrobeProfileId, Channel, error,',
        'LocaleMode.CurrentCulture()',
        'statusLabel.text = prefix + translated;',
    ):
        assert check in hook, check
    for forbidden in ('File.Write', 'Directory.Create', 'Exception.Data', 'throw new', 'Select.SetValue', 'Color.SetValue', 'Item.Name', 'AishiMusicLibrary.Create('):
        assert forbidden not in hook, 'unsafe side effect '+forbidden
    assert '"TAPES"' not in hook
    assert 'option.Select' not in hook and 'Select = ' not in hook
    normalized=code.replace(hook,'').replace('                total += PatchAishiTapeOptions(aishiAssembly);\n                total += PatchAishiPlaylistErrorLabel(aishiAssembly);', '                total += PatchAishiTapeOptions(aishiAssembly);').replace('                    PatchAishiTapeOptions(assembly);\n                    PatchAishiPlaylistErrorLabel(assembly);', '                    PatchAishiTapeOptions(assembly);')
    assert normalized==previous_code, 'code outside exact new hooks changed'
    # Independent matching behavior mirror: exact four error suffixes only, never guessed OS errors.
    pairs={en:ko for en,ko in EXPECTED.values()}
    for prefix in ('Cannot create playlist: ', '재생 목록을 만들 수 없습니다: '):
        for eng,ko in pairs.items():
            text=prefix+eng
            suffix=text[len(prefix):]
            assert prefix+pairs.get(suffix,suffix)==prefix+ko
        unknown='Access to path denied by Windows'
        assert prefix+pairs.get(unknown,unknown)==prefix+unknown
    return len(rows)

def negative(current, previous, source, code, old):
    def expect_fail(title, tamper):
        a=copy.deepcopy(current); b=code
        a,b=tamper(a,b)
        try:run(a,previous,source,b,old)
        except (AssertionError, ValueError) as e: print('REJECTED deliberate defect',title,'::',str(e)[:90])
        else:raise AssertionError('UNDETECTED: '+title)
    def bad_row(key, field, value):
        def f(data,code):
            next(x for x in data['channels']['small_ui'] if x['id']==key)[field]=value
            return data,code
        return f
    expect_fail('wrong error source',bad_row('aishi.music.playlist.error.invalid_name','source','Use a folder name'))
    expect_fail('incorrect Korean',bad_row('aishi.music.playlist.error.limit','translation','한도 없음'))
    expect_fail('wrong ID',bad_row('aishi.music.playlist.error.duplicate','id','aishi.music.playlist.error.invalid_path'))
    expect_fail('existing row mutated',bad_row('aishi.music.playlist.error.invalid_name','match_mode','regex'))
    expect_fail('missing registration', lambda p,c:(p,c.replace('total += PatchAishiPlaylistErrorLabel(aishiAssembly);','')))
    expect_fail('wrong hook method', lambda p,c:(p,c.replace('GetMethod("Update", BindingFlags.Instance | BindingFlags.NonPublic','GetMethod("LateUpdate", BindingFlags.Instance | BindingFlags.NonPublic')))
    expect_fail('language guard removed', lambda p,c:(p,c.replace('if (__instance == null || profiles == null || !LocaleMode.IsKoreanMode()) return;','if (__instance == null || profiles == null) return;')))
    expect_fail('non-exact matching', lambda p,c:(p,c.replace('AishiPlaylistCreationErrors.Contains(error, StringComparer.Ordinal)','error.Contains("playlist")')))
    expect_fail('select callback mutation', lambda p,c:(p,c.replace('statusLabel.text = prefix + translated;','statusLabel.text = prefix + translated; option.Select = null;')))


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',required=True,type=Path);ap.add_argument('--baseline-zip',required=True,type=Path);ap.add_argument('--addon',default='.',type=Path);ap.add_argument('--negative-tests',action='store_true');a=ap.parse_args()
    current=json.loads((a.addon/'translations/ISB Aishi.json').read_text('utf-8'))
    with ZipFile(a.baseline_zip) as z:
        previous=json.loads(z.read('translations/ISB Aishi.json'));old=z.read('src/SmallUiLiteralHooks.cs').decode('utf-8-sig')
    code=(a.addon/'src/SmallUiLiteralHooks.cs').read_text('utf-8')
    n=run(current,previous,a.source,code,old)
    if a.negative_tests:negative(current,previous,a.source,code,old)
    print('OK ISB Aishi 2.0.7 R004:',n,'small_ui rows; 4 fixed errors, final music panel status, exact scope; STATIC ONLY')

if __name__=='__main__': main()
