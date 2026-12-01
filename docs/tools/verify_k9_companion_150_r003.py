#!/usr/bin/env python3
"""Independent static source/baseline checks for K9 Companion 1.5.0 R003.

Does NOT run Harmony, compile C#, or simulate the SPT in-game UI.
Run: python -B docs/tools/verify_k9_companion_150_r003.py --original <K9 source dir> --before <R002 source zip>
"""
import argparse
import csv
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXPECTED_NEW = 16
EXCLUDED = {'k9-132-r003-068','k9-132-r003-078','k9-132-r003-082','k9-132-r003-145','k9-132-r003-169'}


def asserts(original, baseline):
    upstream = original / 'K9Companion'
    if not (upstream / 'Plugin.cs').exists():
        upstream = original / 'K9Companion-1.5.0' / 'K9Companion'
    assert (upstream / 'Plugin.cs').exists(), 'missing original client source'
    def up(name): return (upstream / name).read_text(encoding='utf-8-sig')
    hook = (ROOT / 'src/K9CompanionLangHooks.cs').read_text(encoding='utf-8-sig')
    plugin = (ROOT / 'src/Plugin.cs').read_text(encoding='utf-8-sig')
    profile = json.loads((ROOT / 'translations/K9Companion.json').read_text(encoding='utf-8-sig'))
    assert 'public const string Version = "1.5.0"' in up('Plugin.cs')
    assert profile['mod_id'] == 'jrs.k9companion' and profile['mod_version'] == '1.5.0'
    assert len(profile['channels']['locale']) == 215
    assert len(profile['channels']['small_ui']) == 565
    assert len(profile['channels']['notifications']) == 9
    new = [r for r in profile['channels']['small_ui'] if r['id'].startswith('k9-150-r003-')]
    assert len(new) == EXPECTED_NEW and len({r['id'] for r in new}) == EXPECTED_NEW
    for row in new:
        assert row['translation'].strip() and row['source'].strip()
        assert row['match_mode'] in ('exact','template')
        assert set(re.findall(r'\{\d+\}', row['source'])) == set(re.findall(r'\{\d+\}', row['translation'])), row
        assert 'K9 Companion 1.5.0' in row['note']

    # Verify EVERY previous K9 rule survived unchanged and no other profile changed.
    with zipfile.ZipFile(baseline) as z:
        before = json.loads(z.read('translations/K9Companion.json').decode('utf-8-sig'))
        for channel in ('locale','notifications'):
            assert before['channels'][channel] == profile['channels'][channel], 'previous '+channel+' altered'
        assert profile['channels']['small_ui'][:len(before['channels']['small_ui'])] == before['channels']['small_ui'], 'previous UI rows altered'
        assert len(profile['channels']['small_ui']) - len(before['channels']['small_ui']) == EXPECTED_NEW
        for filename in z.namelist():
            if filename.startswith(('translations/', 'config-ui/', 'server-src/')) and not filename.endswith('/'):
                if filename == 'translations/K9Companion.json': continue
                assert (ROOT / filename).read_bytes() == z.read(filename), 'untargeted runtime modification: '+filename
        assert 'return 1 + packRowHooks;' in z.read('src/K9CompanionLangHooks.cs').decode('utf-8-sig')

    assert 'private const string Raid150RulePrefix = "k9-150-r003-";' in hook
    assert 'r.id.StartsWith(Raid150RulePrefix, StringComparison.Ordinal)' in hook
    assert 'if (!active || patched || harmony == null) return 0;' in hook
    assert 'TryPatchDogMenu(assembly)' in hook and 'TryPatchDogHud(assembly)' in hook
    assert 'TryPatchDogRename(assembly)' in hook and 'TryPatchDogCam(assembly)' in hook
    assert 'TryPatchDogInteraction(assembly)' in hook
    assert 'TryPatchKennelTooltip(assembly)' in hook and 'TryPatchInteriorsArea(assembly)' in hook
    for val in EXCLUDED: assert '"' + val + '"' in hook
    assert '!ObsoleteBroadRaidTemplateIds.Contains(r.id)' in hook
    assert 'GetMethod("Actions", StaticFlags)' in hook and 'parameters[2].ParameterType.IsByRef' in hook
    assert 'if (!active || __result || !UseKoreanDisplay()' in hook
    assert 'if (nameProperty != null && nameProperty.CanWrite)' in hook
    assert 'if (!UseKoreanDisplay() || __0 == null || !__0.StartsWith("k9.kennel."' in hook
    assert 'dogName == "the dog" ? "반려견" : dogName' in hook
    assert 'params' not in set(re.findall(r'__[0-9]+', hook)), 'unexpected broad params mutation'
    assert 'TryTranslatePackDisplay(__0, culture, out var packDisplay)' in hook
    assert 'if (!UseKoreanDisplay()) return;' in hook
    assert 'k9LangHarmony?.UnpatchSelf()' in plugin and 'K9CompanionLangHooks.Disable()' in plugin
    assert 'K9 Companion 1.5.0 language lookup/raid UI hooks:' in plugin

    # Original entry points/dispatch and direct strings examined independently.
    orders = up('Companion.Orders.cs')
    control = up('Companion.Control.cs')
    kennel = up('Kennel.cs')
    screen = up('DogScreen.cs')
    cam = up('DogCam.cs')
    hud = up('DogHud.cs')
    interiors = up('InteriorsLink.cs')
    assert 'private static bool Actions(GamePlayerOwner owner, IInteractive interactive, ref AvailableInteractionState __result)' in orders
    assert 'if (!(interactive is DogInteractive target)) return true;' in orders
    assert 'state.InitSelected();' in orders
    assert 'Name = "Take " + Plugin.DogName.Value + "\'s gear"' in orders
    assert 'Name = "K9 Kennel upgrades"' in orders
    assert 'GetMethod("AddGroup", StaticFlags)' in hook and 'CreatePhraseGroup("DOG"' in orders
    assert 'GetCommandName' in orders and 'Dog: ' in orders
    assert 'class RenameDialog' in orders and 'GUI.ModalWindow' in orders
    assert 'GUI.FocusControl("K9DogName")' in orders
    assert 'string value = Dog.Killed ? "KILLED"' in hud and 'valueLabel.text = value' in hud
    assert 'REC  K9 CAM' in cam and 'NO SIGNAL' in cam
    assert 'controlHint = Lang.T(' in control and 'HideYourHud(true)' in control
    assert 'NotificationManager.DisplayMessageNotification(Lang.T(' in control
    assert 'private static void Refuse(GameObject icon, string reason)' in kennel
    assert 'HideoutExtensions.HideoutExtensionsApi.AddUnmovable(icon, reason)' in kennel
    assert 'private static void Add(string key, string name, Transform root)' in interiors
    assert 'HideoutInteriors.HideoutInteriorsApi.AddArea(key, name, root)' in interiors
    assert 'string itemName = item.ShortName.Localized();' in up('Companion.Care.cs')
    assert 'The kennel lockers are ready:' in screen
    assert 'The kennel lockers couldn\'t be set up (' in screen
    assert 'internal void Say(string text) { message = Lang.T(text);' in orders
    assert 'source' in profile['channels']['small_ui'][-1]

    # Selected TextRules exclude broad templates, retain all old data and do not
    # create duplicate source/id on the actually constructed display rules.
    def ids(name):
        m = re.search(r'private static readonly HashSet<string> '+name+r' = new HashSet<string>\(StringComparer.Ordinal\)\s*\{(.*?)\};',hook,re.S)
        assert m,name
        return set(re.findall(r'"([^"\n]+)"',m.group(1)))
    chosen = []
    exact = ids('VerifiedLegacyExactIds') | ids('VerifiedRaidLegacyExactIds')
    composites = ids('VerifiedLegacyComposites')
    for row in profile['channels']['small_ui']:
        uid = row['id']; mode = row.get('match_mode','exact')
        if not row.get('enabled', True) or not row['translation'] or uid in EXCLUDED: continue
        if uid.startswith(('k9-150-r002-','k9-150-r003-','k9-132-r002-','k9-132-r003-','k9-132-r005-')) or \
            (uid in exact and mode == 'exact') or uid in composites or \
            (mode=='segment' and row['source']=='ready to deploy'):
            chosen.append(row)
    for label, group in [('display',[r for r in chosen if not r['id'].startswith('k9-150-r002-term-')]),
                         ('breed/coat',[r for r in chosen if r['id'].startswith('k9-150-r002-term-')])]:
        for k in ('id','source'):
            count=Counter(r[k] for r in group)
            assert not any(v>1 for v in count.values()), (label,k, count.most_common(2))
    for row in new:
        if row['id'] in EXCLUDED: raise AssertionError('unselected R003 row')
        source_ref = row['note'].split(' 1.5.0 ',1)[-1]
        assert source_ref

    # Check version record without changing F12's independent earlier version.
    ledger=(ROOT/'docs/records/versioning/번역_원본모드_버전관리대장_20261023.md').read_text(encoding='utf-8-sig')
    assert '| K9Companion.json | 1.5.0 |' in ledger
    assert 'R003 레이드 메뉴' in ledger
    with (ROOT/'docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv').open(encoding='utf-8-sig',newline='') as f:
        records=[r for r in csv.DictReader(f) if r['filename'] in ('K9Companion.json','jrs.k9companion.json')]
    a=[r for r in records if r['profile_type']=='일반 번역']
    c=[r for r in records if r['profile_type']=='F12']
    assert len(a)==1 and a[0]['version']=='1.5.0' and 'R003' in a[0]['basis']
    assert len(c)==1 and c[0]['version']=='1.3.2'
    print('OK R003 static: upstream code routes; 16 new rules; 215/549/9 prior rows unchanged; duplicate-free selected rules; client language/disable checks; version evidence (build & game NOT RUN)')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--original',type=Path,required=True)
    parser.add_argument('--before',type=Path,required=True)
    args=parser.parse_args()
    asserts(args.original,args.before)
