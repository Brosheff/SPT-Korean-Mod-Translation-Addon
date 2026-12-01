"""Scoped static regression checks for Aishi/SOF UI translations.

Run with: python docs/tools/test_three_mods_followup_ui.py --aishi <extracted Aishi root> --sf <extracted SF root>
This is NOT evidence of game execution, live locale registration or C# compilation.
"""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--aishi', type=Path, required=True)
    p.add_argument('--sf', type=Path, required=True)
    args = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    code = (root/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8-sig')
    aishi_code = (args.aishi/'AishiKeysV2/AishiKeys/AishiWardrobe.cs').read_text(encoding='utf-8-sig')
    sf_code = (args.sf/'ISBSOFExtras/LabsVariantMenu.cs').read_text(encoding='utf-8-sig')
    sf_server = (args.sf/'Server/LabsVariants.cs').read_text(encoding='utf-8-sig')
    aishi = json.loads((root/'translations/ISB Aishi.json').read_text(encoding='utf-8-sig'))
    sf = json.loads((root/'translations/ISB Special Forces.json').read_text(encoding='utf-8-sig'))
    amap = {r['source']:r for r in aishi['channels']['small_ui']}
    smap = {r['source']:r for r in sf['channels']['small_ui']}
    expected_aishi = ['<  ALL CLOTHING', ' VARIANTS  /  CLICK TO OPEN']
    expected_sf = [
        'Confirmando a versão da Labs...',
        'Conclua a última quest da colaboração com o Manimal Lab para liberar as versões da Labs.',
        'By completing the Containment Breach event, you have new The Labs options available.\nThe Lab · Containment Breach · Blackout',
        'Não foi possível selecionar esta Labs.',
        'Conclua a última quest da operação para liberar as versões da Labs.',
        'A versão desta incursão já foi confirmada.',
        'Versão de Labs inválida.',
    ]
    for source in expected_aishi:
        assert source in aishi_code, 'Aishi original text missing: ' + source
        assert amap[source]['translation'] != source
    for source in expected_sf:
        assert source in sf_code or source.replace("\n", "\\n") in sf_code or source in sf_server, 'SOF original text missing: ' + source
        assert smap[source]['translation'] != source
    expected_scopes = [
        '"AishiKeys.AishiWardrobeView", "LateUpdate", 0',
        '"AishiKeys.AishiWardrobeView", "CreateBack", 3',
        '"ISBSSOFExtra.LabsVariantMenu", "UpdateButton", 0',
        'PatchIsbLabsMenuNotification(isbSubtitleAssembly)',
        'PatchIsbLabsMenuNotification(assembly)',
        'nameof(BeforeIsbLabsMenuNotification)',
    ]
    for scope in expected_scopes: assert scope in code, 'missing scoped hook: '+scope
    assert 'var isAishiWardrobe' in code and '!isAishiWardrobe' in code
    sf_en = json.loads((args.sf/'Server/db/CustomLocales/en.json').read_text(encoding='utf-8-sig'))
    key = 'ISB/Labs/ChooseVariant'
    assert key not in sf_en, 'Missing-key classification changed; re-audit before retaining addition'
    assert sf_code.count('ISBLocalizedText.Get("'+key+'"') == 2
    additions = [r for r in sf['channels']['locale_additions'] if r['key']==key]
    assert len(additions)==1 and additions[0]['source']==key
    assert all(r.get('match_mode')=='exact' for r in [amap[x] for x in expected_aishi]+[smap[x] for x in expected_sf])
    assert aishi['mod_version']=='2.0.5' and sf['mod_version']=='2.0.2'
    print('PASS: 2 Aishi + 7 SF exact UI strings, scoped hooks and SF missing-key lookup')
    print('LIMIT: no C# compilation, actual game GUI, server runtime locale or UI language switch tested')

if __name__ == '__main__': main()
