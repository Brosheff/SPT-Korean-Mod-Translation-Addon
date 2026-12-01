#!/usr/bin/env python3
"""K9 1.5.0 R002 static evidence checks. NOT a build or runtime/game test."""
import argparse, hashlib, json, re, zipfile
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]


def check(original:Path, baseline:Path):
    upstream=original/'K9Companion'
    if not (upstream/'DogScreen.Pack.cs').exists():
        upstream=original/'K9Companion-1.5.0'/'K9Companion'
    assert (upstream/'DogScreen.Pack.cs').exists(), 'missing K9 1.5.0 source'
    plugin=(upstream/'Plugin.cs').read_text(encoding='utf8')
    screen=(upstream/'DogScreen.Pack.cs').read_text(encoding='utf8')
    pack=(upstream/'Pack.cs').read_text(encoding='utf8')
    lang=(upstream/'Lang.cs').read_text(encoding='utf8')
    hook=(ROOT/'src/K9CompanionLangHooks.cs').read_text(encoding='utf8')
    display=(ROOT/'src/DisplayHooks.cs').read_text(encoding='utf8')
    p=json.loads((ROOT/'translations/K9Companion.json').read_text(encoding='utf8'))
    assert 'public const string Version = "1.5.0"' in plugin
    assert 'internal static string T(string text)' in lang and 'return cache[text] = result' in lang
    assert 'private const string ExpectedVersion = "1.5.0";' in hook
    assert 'private const string ProfileId = "jrs.k9companion"' in hook
    assert 'GetMethod("T", StaticFlags, null, new[] { typeof(string) }, null)' in hook
    assert 'new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterTranslate))' in hook
    assert 'private static bool UseKoreanDisplay()' in hook and '"auto"' in hook
    assert 'private static int TryPatchPackRow(Assembly assembly)' in hook
    assert 'parameters[0].ParameterType.FullName != "K9Companion.PackDog"' in hook
    assert 'finalizer: new HarmonyMethod(typeof(K9CompanionLangHooks), nameof(AfterPackRow))' in hook
    assert 'packRowFallbackBreed' in hook and 'string.IsNullOrEmpty(name)' in hook
    assert 'packTerms = new TextRules(terms);' in hook
    assert 'clientText = new TextRules(display);' in hook
    assert 'if (packRowShown != null && string.Equals(__0, packRowShown.ToUpperInvariant(), StringComparison.Ordinal))' in hook
    assert 'packTerms.Translate(packRowFallbackBreed.ToUpperInvariant(), culture)' in hook
    assert 'if (TryTranslatePackDisplay(__0, culture, out var packDisplay))' in hook
    assert 'row.ReturnType != typeof(void)' in hook
    assert 'return 1 + packRowHooks;' in hook
    assert 'return 1 + packRowHooks + TryPatchDogMenu' not in hook
    assert 'OnMainThread' in pack and 'NotificationManager.DisplayMessageNotification' in screen
    assert '"jrs.k9companion"' in display and 'K9CompanionLangHooks.AllowsKoreanNotice()' in display
    assert 'ProfileByPluginGuid' in display and 'FindCallingPluginProfile()' in display
    assert 'Lang.T(text)' in screen and 'Lang.T(' in (upstream/'DogScreen.cs').read_text()

    assert p['mod_version']=='1.5.0'
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf8')
    assert '| K9Companion.json | 1.5.0 |' in ledger
    import csv
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        versions=[r for r in csv.DictReader(f) if r['filename']=='K9Companion.json' and r['profile_type']=='일반 번역']
    assert len(versions)==1 and versions[0]['version']=='1.5.0' and versions[0]['archive']=='K9Companion-1.5.0.zip'
    assert len(p['channels']['locale'])==215
    add=[r for r in p['channels']['small_ui'] if r.get('id','').startswith('k9-150-r002-')]
    terms=[r for r in add if r['id'].startswith('k9-150-r002-term-')]
    generic=[r for r in add if r not in terms]
    alerts=[r for r in p['channels']['notifications'] if r.get('id','').startswith('k9-150-r002-')]
    assert len(add)==89,(len(add), 'R002 UI')
    assert len(terms)==36,(len(terms),'R002 terms')
    assert len(generic)==53,(len(generic),'R002 generic')
    assert len(alerts)==3
    assert len({r['id'] for r in add})==89
    assert len({r['source'] for r in add})==89
    assert len({r['source'] for r in alerts})==3
    # Match Enable() selection rather than checking only freshly created rows:
    # TextRules throws during plugin startup if old/new selected sources collide.
    def read_id_set(name):
        match=re.search(r'private static readonly HashSet<string> '+re.escape(name)+r' = new HashSet<string>\(StringComparer.Ordinal\)\s*\{(.*?)\};',hook,re.S)
        assert match,name
        return set(re.findall(r'"([^"\n]+)"',match.group(1)))
    legacy=read_id_set('VerifiedLegacyExactIds') | read_id_set('VerifiedRaidLegacyExactIds')
    composites=read_id_set('VerifiedLegacyComposites')
    chosen=[]
    for row in p['channels']['small_ui']:
        uid=row['id']
        mode=row.get('match_mode','exact')
        if row.get('enabled',True) and row['translation'] and (
            uid.startswith(('k9-150-r002-','k9-132-r002-','k9-132-r003-','k9-132-r005-'))
            or uid in legacy and mode=='exact'
            or uid in composites
            or mode=='segment' and row['source']=='ready to deploy'
        ):
            chosen.append(row)
    chosen_display=[r for r in chosen if not r['id'].startswith('k9-150-r002-term-')]
    chosen_terms=[r for r in chosen if r['id'].startswith('k9-150-r002-term-')]
    for group in (chosen_display,chosen_terms):
        for key in ('id','source'):
            assert len({r[key] for r in group})==len(group),(key,'TextRules startup duplicate')
    assert not any('\\n(' in r['translation'] and r['source'] != r['translation'] for r in add)

    bysource={r['source']:r for r in add}
    def translated(source):return bysource[source]['translation']
    # pack row and reusable labels must translate without overwriting a user's name
    for key in ['Your dogs','DOGS','DOGS ({0})','ADOPTION PAPERS',
                'ACTIVE DOG','TAKE ON RAIDS','GIVE BACK','SURE? GIVE BACK',
                'comes on raids','at its kennel','no kennel yet','grown',
                'young ({0}%)','growing ({0}%)','nearly grown ({0}%)','health {0}%',
                'Rottweiler','ROTTWEILER','black and tan','BLACK AND TAN']:
        assert key in bysource,key
    assert translated('Rottweiler')==translated('ROTTWEILER')
    assert translated('black and tan')==translated('BLACK AND TAN')
    assert '<size=75%>' in screen and '<size=70%><color=#9a9a94>' in screen
    assert 'PackRow(PackDog dog, float y, float width)' in screen
    assert 'Reopen(true)' in screen and 'OpenPack()' in screen

    # Test exact English inputs vs original source; avoid inventing an unproven UI route
    english=json.loads((upstream/'lang/en.json').read_text(encoding='utf8'))
    composed={
        'DOGS ({0})','young ({0}%)','growing ({0}%)','nearly grown ({0}%)','health {0}%',
        'building','(building)','Giving {0} back...',
        'Give {0} back to Dr. Yang? Its gear goes to your stash, and its breed\'s papers are back on his shelf. Click again to give it back.',
        '{0} has gone back to Dr. Yang. Its breed\'s papers are on his shelf again.',
        'You have a {0} already: one dog of each breed.',
        'The papers are used, but the server mod didn\'t take the dog on ({0}). Check the SPT server window.',
        '{0} piece(s) of its gear wouldn\'t fit in your stash: make room and try again.',
        '{0} piece(s) of gear went to your stash: there was nowhere else for them.',
        'you have a {0} already: one dog of each breed',
    }
    server_pack=(upstream.parent/'K9Companion.Server'/'K9Pack.cs').read_text(encoding='utf8')
    assert 'return Fail(' in server_pack
    native=(upstream/'Breed.cs').read_text(encoding='utf8')
    whole='\n'.join(x.read_text(encoding='utf8',errors='replace') for x in upstream.glob('*.cs'))+'\n'+server_pack
    casefold_original={k.casefold() for k in english} | {v.casefold() for v in re.findall(r'"([^"\n]+)"', native)}
    for r in add:
        source=r['source']
        assert source in english or source in whole or source in composed or source.upper() in whole or source.lower() in whole or source.casefold() in casefold_original, source
        assert r['match_mode'] in ('exact','template')
        svars=set(re.findall(r'\{([0-9]+)\}',source))
        tvars=set(re.findall(r'\{([0-9]+)\}',r['translation']))
        assert svars==tvars,(source,svars,tvars)
    for r in alerts:
        assert r['match_mode']=='template'
        assert re.findall(r'\{([0-9]+)\}',r['source'])==re.findall(r'\{([0-9]+)\}',r['translation'])
        assert any(x in screen for x in ('DisplayMessageNotification',))
    # Old translated data and R001 server rules stay byte-for-byte unchanged as JSON rows.
    with zipfile.ZipFile(baseline) as z:
        old=json.loads(z.read('translations/K9Companion.json'))
        assert old['mod_version']==p['mod_version']
        assert p['channels']['locale']==old['channels']['locale']
        assert p['channels']['small_ui'][:len(old['channels']['small_ui'])]==old['channels']['small_ui']
        assert p['channels']['notifications'][:len(old['channels']['notifications'])]==old['channels']['notifications']
        assert len(old['channels']['small_ui'])==460
        assert len(old['channels']['notifications'])==6
        # Every runtime file other than the two explicitly targeted sources must be untouched.
        allchanged=[]
        for entry in z.infolist():
            f=ROOT/entry.filename
            if not f.is_file():raise AssertionError('missing original: '+entry.filename)
            if hashlib.sha256(f.read_bytes()).digest() != hashlib.sha256(z.read(entry)).digest():
                allchanged.append(entry.filename)
        expected_changes={
            'src/K9CompanionLangHooks.cs',
            'translations/K9Companion.json',
            'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md',
            'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv',
        }
        assert set(allchanged)==expected_changes,allchanged
    print(f'PASS: R002 static source match; UI={len(add)} (display={len(generic)}, terms={len(terms)}), notifications={len(alerts)}, existing locale=215, original small_ui=460, original notifications=6; original runtime files changed=2')
    print('NOTE: C# compiler, Harmony installation, SPT game and actual rendered text NOT checked')


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--original',required=True,type=Path)
    ap.add_argument('--before',required=True,type=Path)
    args=ap.parse_args()
    check(args.original,args.before)
