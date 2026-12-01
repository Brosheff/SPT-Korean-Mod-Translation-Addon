#!/usr/bin/env python3
"""ISB Aishi 2.0.7 R003: source-anchored static UI route/regression tests.

Intentionally DOES NOT simulate SPT, Harmony runtime patch application, or EFT UI.
"""
from __future__ import annotations
import argparse
import copy
import json
from pathlib import Path
from zipfile import ZipFile

EXPECTED = {
    'aishi.hammerhead.charged_suffix': (' (Charged)', ' (충전됨)'),
    'aishi.tape.context.change': ('Change Tape', '테이프 변경'),
    'aishi.tape.color.green': ('Green', '녹색'),
    'aishi.tape.color.red': ('Red', '빨간색'),
    'aishi.tape.color.blue': ('Blue', '파란색'),
    'aishi.tape.color.gray': ('Gray', '회색'),
    'aishi.tape.color.yellow': ('Yellow', '노란색'),
    'aishi.tape.color.purple': ('Purple', '보라색'),
    'aishi.tape.color.brown': ('Brown', '갈색'),
    'aishi.tape.color.pink': ('Pink', '분홍색'),
    'aishi.tape.color.orange': ('Orange', '주황색'),
}


def check(edited, baseline, source, installed, code, old_code, *, validate_route=True):
    assert edited['mod_id']=='com.samc137.aishi' and edited['mod_version']=='2.0.7'
    assert {k:v for k,v in edited.items() if k!='channels'}=={k:v for k,v in baseline.items() if k!='channels'}
    for channel, old_rows in baseline['channels'].items():
        if channel!='small_ui': assert edited['channels'][channel]==old_rows, 'Unrelated channel changed: '+channel
    prior=baseline['channels']['small_ui']; current=edited['channels']['small_ui']
    assert current[:len(prior)]==prior, 'Existing UI rows modified or moved'
    assert len(current)==len(prior)+len(EXPECTED), 'Wrong new UI row count'
    ids=[row['id'] for row in current]
    assert len(ids)==len(set(ids)), 'Duplicate UI ID'
    sources=[row['source'] for row in current if row['match_mode']=='exact']
    assert len(sources)==len(set(sources)), 'Duplicate exact source in small_ui'
    actual={r['id']:r for r in current[len(prior):]}
    assert set(actual)==set(EXPECTED), 'Wrong R003 row set'
    for rid,(eng,kor) in EXPECTED.items():
        assert actual[rid]=={'id':rid,'source':eng,'translation':kor,'match_mode':'exact'},rid
    original_status=(source/'AishiKeysV2/AishiKeys/AishiHammerheadStatus.cs').read_text(encoding='utf-8-sig')
    original_tape=(source/'AishiKeysV2/AishiKeys/AishiTapeConversion.cs').read_text(encoding='utf-8-sig')
    original_menu=(source/'AishiKeysV2/AishiKeys/AishiTapeMenu.cs').read_text(encoding='utf-8-sig')
    original_variants=(source/'AishiKeysV2/AishiKeys/AishiMagazineVariants.cs').read_text(encoding='utf-8-sig')
    original_wardrobe=(source/'AishiKeysV2/AishiKeys/AishiWardrobe.cs').read_text(encoding='utf-8-sig')
    assert 'AccessTools.PropertyGetter(typeof(Item), nameof(Item.Name))' in original_status
    assert 'AccessTools.PropertyGetter(typeof(Item), nameof(Item.ShortName))' in original_status
    assert 'AishiHammerheadPower.IsCharged(__instance)' in original_status
    assert '__result = AishiLocalization.Localize(__result) + " (Charged)";' in original_status
    assert 'if (__result == null || !IsTapeEligible(item))' in original_tape
    assert '__result.method_2("aishi_change_tape", "Change Tape", () => Open(item, targets), null)' in original_tape
    assert 'new TapeOption { Label = v.Label, Color = v.Color, Selected =' in original_tape
    assert 'labels[key] = option.Label + (option.Selected ? "  •" : "")' in original_menu
    assert 'menu.Show((Vector2)Input.mousePosition, new TapeInteractions(options, Clear), labels, swatches)' in original_menu
    assert 'public string Label { get; set; }' in original_variants
    assert 'Families.Add(group.Tape, group)' in original_variants
    # Independent installed JSON source check, all 35 families/9 option labels.
    variants=json.loads((installed/'BepInEx/plugins/ISBAishiPlugin/MagazineVariants.json').read_text(encoding='utf-8-sig'))
    families=[item for item in variants if item.get('Kind')=='tape']
    assert len(families)==35
    expect_colors={english for rid,(english,_) in EXPECTED.items() if '.color.' in rid}
    for family in families:
        choices=[x for x in family['Variants'] if 100<=x.get('TagColor',-1)<=108]
        assert {v['Label'] for v in choices}==expect_colors
        assert {v['TagColor'] for v in choices}==set(range(100,109))
    # Prevent accidental modification of previously working wardrobe hook.
    start='        private static int PatchAishiWardrobeLabels(Assembly assembly)'
    stop='        private static int PatchIsbSubtitleLookup(Assembly assembly)'
    assert code[code.index(start):code.index(stop)] == old_code[old_code.index(start):old_code.index(stop)], 'Previous wardrobe hook altered'
    assert 'private void LateUpdate()' in original_wardrobe and 'if (!_dirty)' in original_wardrobe
    assert 'page.Family = null;' in original_wardrobe and '_dirty = true;' in original_wardrobe
    assert 'new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiWardrobeView", "LateUpdate", 0)' in code
    assert 'new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiWardrobeView", "CreateBack", 3)' in code
    if validate_route:
        # Exact owner and parameter guards, no EFT Item getter or native ContextInteractions broad hook.
        assert 'new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiHammerheadStatus", "Postfix", 2)' in code
        assert 'new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiTapeConversion", "Postfix", 2)' in code
        assert 'private static int PatchAishiTapeOptions(Assembly assembly)' in code
        assert 'assembly?.GetType("AishiKeys.AishiTapeMenu", false)' in code
        assert 'assembly?.GetType("AishiKeys.TapeOption", false)' in code
        assert 'm.GetParameters()[1].ParameterType == optionType.MakeArrayType()' in code
        assert 'm.GetParameters()[2].ParameterType == typeof(TMP_FontAsset)' in code
        assert 'if (profiles == null || !LocaleMode.IsKoreanMode()' in code
        assert 'var options = __args[1] as Array;' in code
        assert 'labelField.SetValue(option, translated)' in code
        assert 'profiles.Translate(AishiWardrobeProfileId, Channel, source' in code
        assert 'total += PatchAishiTapeOptions(aishiAssembly)' in code
        assert 'PatchAishiTapeOptions(assembly)' in code
        # source-safety: only mutable TapeOption.Label, not Select/Color/Selected, and no database/files writes.
        frag=code[code.index('        private static void BeforeAishiTapeOptions(object[] __args)'):code.index('        private static int PatchAishiWardrobeLabels(Assembly assembly)')]
        assert frag.count('SetValue(')==1 and 'labelField.SetValue(option, translated)' in frag
        assert 'option.Select' not in frag and 'option.Color' not in frag and 'option.Selected' not in frag
        for bad in ('Select.SetValue','Color.SetValue','Selected.SetValue','File.WriteAllText','TagColor.SetValue'):
            assert bad not in frag
        assert 'AishiTapeConversion"' in code and '"aishi_change_tape"' not in code[code.index('        // Aishi 2.0.7: exact original Harmony'):code.index('        // ISB SOF 2.0.2:')].replace('"aishi_change_tape" action ID','')
    return len(families)


def negative_tests(p,baseline,src,inst,code,old_code):
    def reject(label, mutate):
        q=copy.deepcopy(p); c=code
        q,c=mutate(q,c)
        try: check(q,baseline,src,inst,c,old_code)
        except (AssertionError,ValueError) as exc:
            print('REJECTED deliberate defect:',label,'::',str(exc)[:80])
        else: raise AssertionError('Undetected defect: '+label)
    def mutate_row(q,key,field,val):
        r=next(r for r in q['channels']['small_ui'] if r['id']==key)
        r[field]=val
        return q,code
    reject('suffix whitespace removed',lambda q,c:mutate_row(q,'aishi.hammerhead.charged_suffix','source','(Charged)'))
    reject('missing tape label',lambda q,c:(dict(q,channels=dict(q['channels'],small_ui=[x for x in q['channels']['small_ui'] if x.get('id')!='aishi.tape.context.change'])),c))
    reject('wrong color mapping',lambda q,c:mutate_row(q,'aishi.tape.color.blue','translation','빨간색'))
    reject('existing wardrobe UI corruption',lambda q,c:mutate_row(q,'aishi.wardrobe.back','translation','손상'))
    reject('missing charged hook',lambda q,c:(q,c.replace('"AishiKeys.AishiHammerheadStatus", "Postfix", 2','"AishiKeys.AishiHammerheadStatus", "Postfix", 1')))
    reject('incorrect tape picker option signature',lambda q,c:(q,c.replace('m.GetParameters()[1].ParameterType == optionType.MakeArrayType()','m.GetParameters()[1].ParameterType == typeof(string)')))
    reject('language guard removed',lambda q,c:(q,c.replace('if (profiles == null || !LocaleMode.IsKoreanMode()','if (profiles == null || true')))
    reject('mutate color selection',lambda q,c:(q,c.replace('labelField.SetValue(option, translated);','labelField.SetValue(option, translated); option.Select = null;')))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--installed',type=Path,required=True)
    parser.add_argument('--baseline-zip',type=Path,required=True)
    parser.add_argument('--addon',type=Path,default=Path('.'))
    parser.add_argument('--negative-tests',action='store_true')
    a=parser.parse_args()
    data=json.loads((a.addon/'translations/ISB Aishi.json').read_text(encoding='utf-8'))
    with ZipFile(a.baseline_zip) as z:
        baseline=json.loads(z.read('translations/ISB Aishi.json'))
        old_code=z.read('src/SmallUiLiteralHooks.cs').decode('utf-8-sig')
    code=(a.addon/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
    count=check(data,baseline,a.source,a.installed,code,old_code)
    if a.negative_tests: negative_tests(data,baseline,a.source,a.installed,code,old_code)
    print(f'OK R003: {len(EXPECTED)} exact small_ui rows + 2 exact literal owners; color choices {count} families x 9; wardrobe code preserved; all prior R002 rows preserved; static only')

if __name__=='__main__':main()
