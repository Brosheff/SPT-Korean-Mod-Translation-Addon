#!/usr/bin/env python3
"""Source-audited static regression for the 2026-10-31 Aishi/SF targeted fixes.

Never treats translated profile rows or patch source as proof of in-game behavior.
"""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]

def main(aishi: Path, sf: Path) -> int:
    profile = json.loads((ROOT/'translations/ISB Aishi.json').read_text())
    special = json.loads((ROOT/'translations/ISB Special Forces.json').read_text())
    a_rows = profile['channels']['small_ui']
    en = json.loads((aishi/'db/CustomItems/aishi_ammo_t6b_57x28.json').read_text())
    t6b = next(r for r in profile['channels']['locale'] if r.get('key')=='bf758ead73d35346a4843695 Description')
    assert t6b['source'] == en['bf758ead73d35346a4843695']['locales']['en']['description']
    assert 'aishiS2' in t6b['source'] and '팽창' in t6b['translation']
    assert t6b['display_type']=='item_description'
    clothes=[]
    for root in ['db/CustomClothing','db/AishiAndFemaleClothes','db/AishiAndWAAC']:
        for file in (aishi/root).rglob('*.json'):
            try: data=json.loads(file.read_text())
            except (ValueError,UnicodeDecodeError):continue
            for item in data if isinstance(data,list) else [data]:
                if isinstance(item,dict) and 'suiteId' in item and 'en' in item.get('locales',{}):
                    clothes.append((item['suiteId'],item['locales']['en'],str(file.relative_to(aishi))))
    assert len(clothes)==301,len(clothes)
    by_source={r['source']:r for r in a_rows}
    names={v['name'] for _,v,_ in clothes}
    descs={v['description'] for _,v,_ in clothes if v.get('description')}
    assert len(names)==201 and len(descs)==71
    untranslated_names={'USEC ISB TACRES'}
    assert all(name in by_source or name in untranslated_names for name in names)
    assert all(description in by_source for description in descs)
    for text in descs:
        r=by_source[text]
        assert r['translation'].endswith(('입니다.','합니다.','됩니다.')),text
    famdata=json.loads((aishi/'AishiKeysV2/ClothingGroups.json').read_text())
    families={g['Name'] for g in famdata['Groups']}
    assert len(families)==21
    assert all(f in names or f in by_source or f=='USEC ISB TACRES' for f in families)
    for r in profile['channels']['locale_source_fallback']:
        if r['source'] in by_source:
            assert r['translation']==by_source[r['source']]['translation'],r['source']
    hooks=(ROOT/'src/SmallUiLiteralHooks.cs').read_text()
    original=(aishi/'AishiKeysV2/AishiKeys/AishiWardrobe.cs').read_text()
    assert 'private void LateUpdate()' in original and 'private bool _dirty;' in original
    assert 'internal string Family, Variant, Name, Description;' in original
    assert 'PatchAishiWardrobeLabels(aishiAssembly)' in hooks
    patch=hooks.split('private static int PatchAishiWardrobeLabels(Assembly assembly)',1)[1].split('private static int PatchIsbSubtitleLookup(',1)[0]
    # Old collapse tooltip and new post-render names must share the same Harmony.Patch.
    assert 'nameof(TranslateSmallUiLiterals)' in patch
    assert 'nameof(BeforeAishiWardrobeRefresh)' in patch and 'nameof(AfterAishiWardrobeRefresh)' in patch
    assert 'out bool __state' in patch and 'bool __state' in patch
    assert 'rowType.GetField("Family"' in patch and 'rowType.GetField("Name"' in patch
    assert 'rowType.GetField("Description"' in patch
    sf_original=(sf/'ISBSOFExtras/Networking/AudioNetwork.cs').read_text()
    msg=next(r for r in special['channels']['small_ui'] if r['id']=='sf.fika.mismatch.notification')
    assert msg['source'] in sf_original
    assert 'ISBSSOFExtra.ISBSpecialForcesAudio", "CheckEventContent", 1' in hooks
    web=(ROOT/'server-src/SPT_Mod_Korean_Server/IsbWebUiHooks.cs').read_text()
    translator=(ROOT/'server-src/SPT_Mod_Korean_Server/MessageTranslator.cs').read_text()
    assert 'IsbWebUiHooks.Enable(translator)' in (ROOT/'server-src/SPT_Mod_Korean_Server/Mod.cs').read_text()
    assert 'Microsoft.AspNetCore.App' in (ROOT/'server-src/SPT_Mod_Korean_Server/SPT_Mod_Korean_Server.csproj').read_text()
    assert 'IsKoreanBrowser' in web and 'AcceptLanguage' in web
    assert 'typeof(IActionResult)' in web and 'FileContentResult' in web
    assert 'api/' not in web and 'IsbWebController' in web
    assert 'IndexSha256' in web and 'JsSha256' in web
    total=0
    for kind,path,digest in [
        ('html','Server/Web/index.html','IndexSha256'),
        ('js','Server/Web/app.js','JsSha256')]:
        source=(sf/path).read_text()
        raw=(sf/path).read_bytes()
        sha=hashlib.sha256(raw).hexdigest()
        assert sha in web and digest in web
        rows=[r for r in special['channels']['small_ui'] if r['id'].startswith('sf.web.'+kind+'.')]
        assert len(rows)>=30 if kind=='html' else len(rows)>=250
        for r in rows:
            assert r['match_mode']=='exact' and r['source']!=r['translation']
            assert source.count(r['source'])==1,(r['id'],source.count(r['source']))
            if kind=='js':
                # Existing key declarations must be retained, independent of visible label text.
                match=re.match(r'((?:[\w]+|"[\w]+"):\s+")',r['source'])
                if match:
                    assert r['translation'].startswith(match.group(1)),r['id']
        before=source
        for r in rows: source=source.replace(r['source'],r['translation'])
        assert source!=before
        if kind=='js':
            import subprocess,tempfile
            with tempfile.NamedTemporaryFile('w',suffix='.js',encoding='utf-8') as tmp:
                tmp.write(source);tmp.flush()
                result=subprocess.run(['node','--check',tmp.name],capture_output=True,text=True)
                assert result.returncode==0,result.stderr
            assert 'JSON.stringify({ id, revision, changes: pending })' in source
            assert 'credentials: "same-origin"' in source
            assert '"RequestVerificationToken"' in source
            assert 'state.token' in source and 'state.tokenHeader' in source
        else:
            assert 'id="' in source and '<script' in source
        total+=len(rows)
    assert 'TranslateIsbWebResource' in translator
    print(f'PASS: T6B, {len(clothes)} clothing suites, {len(names)} names, {len(descs)} descriptions, {len(families)} groups; scoped wardrobe/Fika hooks')
    print(f'PASS: {total} exact HTML/JS web fragments, original SHA256 guard, valid translated JS, protected API and security expressions')
    print('LIMIT: no C# build, EFT runtime, actual WTT registered suite IDs or real browser test')
    return 0

if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('usage: test_20261031_aishi_sf_fixes.py <aishi-src-dir> <sf-src-dir>')
    raise SystemExit(main(Path(sys.argv[1]),Path(sys.argv[2])))
