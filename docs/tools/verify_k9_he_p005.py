"""P005 source-bound regression for K9 Companion 1.5.0 and Hideout Extensions 1.3.0.

Checks only source contracts, data, lifecycle, and preservation. This cannot prove
Harmony binary compatibility, game-screen rendering, font coverage, or controls.

Usage: python -B docs/tools/verify_k9_he_p005.py --k9 K9.zip --hideout HE.zip --previous P004.zip
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
a = argparse.ArgumentParser()
a.add_argument('--k9', type=Path, required=True)
a.add_argument('--hideout', type=Path, required=True)
a.add_argument('--previous', type=Path, required=True)
args = a.parse_args()

def check(condition, message):
    if not condition:
        raise AssertionError(message)

def source(z, suffix):
    hits = [n for n in z.namelist() if n.endswith(suffix)]
    check(len(hits) == 1, f'upstream source ambiguous: {suffix} ({len(hits)})')
    return z.read(hits[0]).decode('utf-8-sig')

with zipfile.ZipFile(args.previous) as old, zipfile.ZipFile(args.k9) as k9, zipfile.ZipFile(args.hideout) as he:
    range_source = source(he, '/Client/RangeFittings.cs')
    check('internal static class RangeControl' in range_source, 'no source RangeControl')
    for frag in ('internal static void Panel(Transform parent, Site site, RangeMarksInfo marks)',
                 'internal static void Select(int choice)',
                 'private static TextMeshPro chosen;',
                 '"TARGET DISTANCE"', 'chosen.text = Name(choice)',
                 'private static string Name(int choice) => choice == AllTargets ? "All targets" : choice == OwnTargets ? "Range\'s own targets" : choice + " M";',
                 'new GameObject("Extension range control")'):
        check(frag in range_source, 'upstream sign path mismatch: '+frag)
    check('Version = "1.3.0"' in source(he, '/Client/Plugin.cs'), 'HE version change')
    check('new("1.5.0")' in source(k9, '/K9Companion.Server/ModMetadata.cs'), 'K9 version change')

    config_he = json.loads((ROOT/'config-ui/jrs.hideoutextensions.json').read_text('utf-8'))
    config_k9 = json.loads((ROOT/'config-ui/jrs.k9companion.json').read_text('utf-8'))
    he_data = json.loads((ROOT/'translations/Hideout Extensions.json').read_text('utf-8'))
    k9_data = json.loads((ROOT/'translations/K9Companion.json').read_text('utf-8'))
    old_he = json.loads(old.read('translations/Hideout Extensions.json'))
    old_k9 = json.loads(old.read('translations/K9Companion.json'))
    check(he_data['mod_id']=='jrs.hideoutextensions' and he_data['mod_version']=='1.3.0', 'HE identity/version')
    check(k9_data['mod_id']=='jrs.k9companion' and k9_data['mod_version']=='1.5.0', 'K9 identity/version')
    check(config_he['mod_version']=='1.3.0' and len(config_he['entries'])==7,'HE F12 changed')
    check(config_k9['mod_version']=='1.5.0' and len(config_k9['entries'])==66,'K9 F12 changed')
    check(k9_data==old_k9, 'K9 translation rows changed without a source finding')
    check(he_data.keys()==old_he.keys(), 'HE profile schema changed')
    check(he_data['channels']['notifications']==old_he['channels']['notifications'], 'HE alert rules changed')
    small = he_data['channels']['small_ui']
    previous = old_he['channels']['small_ui']
    check(small[:len(previous)]==previous, 'P004 HE rules not preserved in order')
    check(len(small)==len(previous)+2, 'unexpected appended HE rows')
    check(len({r['source'] for r in small})==len(small), 'duplicate HE source')
    check(len({r['id'] for r in small})==len(small), 'duplicate HE rule id')
    check(small[-2] == {'id':'hex-p005-range-title','source':'TARGET DISTANCE','translation':'표적 거리','match_mode':'exact'}, 'range header data')
    check(small[-1] == {'id':'hex-p005-range-metres','source':'^(?<distance>[0-9]+) M$','translation':'{distance}m','match_mode':'regex_segment'},'range numeric choice data')
    by_source = {r['source']:r for r in small}
    check(by_source['All targets']['translation']=='모든 표적' and
          by_source["Range's own targets"]['translation']=='사격장 기존 표적', 'existing range choices absent')

    sign=(ROOT/'src/HideoutExtensionsRangeSignHooks.cs').read_text('utf-8')
    plugin=(ROOT/'src/Plugin.cs').read_text('utf-8')
    for frag in ('RangeControl', 'AssemblyName = "HideoutExtensions"',
                 'typeof(Transform)', 'typeof(int)', 'chosen.FieldType != typeof(TextMeshPro)',
                 'nameof(AfterPanel)', 'nameof(AfterSelect)',
                 'holder.name != "Extension range control"',
                 'label == chosen || label.text == "TARGET DISTANCE"',
                 'profiles.Translate(ModId, Channel, source)',
                 'if (chosen != null && states.TryGetValue(chosen, out _))',
                 'LocaleMode.IsKoreanMode()', 'RefreshLanguage()',
                 'owner.Unpatch(panel, HarmonyPatchType.Postfix, owner.Id)',
                 'RestoreFont(label, state)', 'GetComponentsInChildren<TextMeshPro>(true)'):
        check(frag in sign, 'range sign patch contract: '+frag)
    check('Selected =' not in sign and 'Action =' not in sign and 'Name(choice)' not in sign,
          'range code touched control selection or action')
    for frag in ('HideoutExtensionsRangeSignHooks.Enable(',
                 'HideoutExtensionsRangeSignHooks.RefreshLanguage();',
                 'HideoutExtensionsRangeSignHooks.Disable();',
                 'hideoutExtensionsRangeHarmony?.UnpatchSelf();',
                 'spt.korean.modtranslation.addon.hideout-extensions-range-sign'):
        check(frag in plugin,'range lifecycle missing: '+frag)
    check('Compile Include="src\\**\\*.cs"' in (ROOT/'SPT_Mod_Korean_Addon.csproj').read_text('utf-8'),
          'new source not included in client project')

    # Representative source-backed sample outputs (Python mirror, not compiled C# execution).
    def translate_sign(text, korean=True):
        if not korean: return text
        for rule in small:
            mode=rule.get('match_mode','exact')
            if mode=='exact' and text==rule['source']:
                text=rule['translation']
            elif mode=='segment' and rule['source'] in text:
                text=text.replace(rule['source'],rule['translation'])
            elif mode=='regex_segment':
                pattern=re.sub(r'\(\?<([a-zA-Z]\w*)>',r'(?P<\1>',rule['source'])
                m=re.search(pattern,text)
                if m:
                    out=rule['translation']
                    for k,v in m.groupdict().items(): out=out.replace('{'+k+'}',v)
                    text=text[:m.start()]+out+text[m.end():]
        return text
    for input_, expected in [('TARGET DISTANCE','표적 거리'),
                            ('All targets','모든 표적'),
                            ("Range's own targets",'사격장 기존 표적'),
                            ('10 M','10m'), ('40 M','40m')]:
        check(translate_sign(input_)==expected,(input_,translate_sign(input_),expected))
        check(translate_sign(input_,False)==input_,'English must keep original: '+input_)
    for input_ in ('', 'TARGET RANGE', 'Unknown target name', '15 meters', 'UNKNOWN RANGE SIGN'):
        check(translate_sign(input_)==input_,'unrelated sign string rewritten: '+input_)

    # Targeted protection of the existing cumulative source and supporting assets.
    allowed = {'src/Plugin.cs', 'translations/Hideout Extensions.json',
               'docs/tools/verify_k9_he_p004.py'}
    unchanged=0
    for member in old.infolist():
        name = member.filename
        if member.is_dir() or name in allowed: continue
        f=ROOT/name
        check(f.is_file(), 'P004 file missing: '+name)
        check(f.stat().st_size==member.file_size, 'P004 file size modified: '+name)
        # Build-file contents, DLL refs and translation profiles must remain byte-identical.
        with f.open('rb') as stream:
            digest=hashlib.sha256()
            while True:
                chunk=stream.read(1048576)
                if not chunk:break
                digest.update(chunk)
        with old.open(member,'r') as stream:
            prior=hashlib.sha256()
            while True:
                chunk=stream.read(1048576)
                if not chunk:break
                prior.update(chunk)
        check(digest.digest()==prior.digest(),'P004 file modified beyond allowed scope: '+name)
        unchanged+=1
    print('PASS: original HE 1.3.0 sign writer and 1.5.0 K9 version, panel/select hooks, isolated lifecycle, '
          '5 sign sample translations and English/negative cases, 66/7 F12 definitions, prior translation rows, '
          f'{unchanged} unchanged P004 files SHA256-verified.')
    print('NOT VERIFIED: actual C# compilation; Harmony install; Unity TMP 3D fonts/visibility; in-game UI, controls and Fika; schema-2 all-candidate completion.')
