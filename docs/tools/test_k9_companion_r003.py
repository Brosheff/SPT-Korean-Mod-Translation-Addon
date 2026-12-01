#!/usr/bin/env python3
"""R003 K9 1.3.2 client raid/dialog/command source-review contract.

Static source and data checks only: not Harmony installation, C# compilation or runtime.
Usage: python -B docs/tools/test_k9_companion_r003.py /path/to/K9Companion-1.3.2/K9Companion
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

project = Path(__file__).resolve().parents[2]
original = Path(sys.argv[1]) if len(sys.argv) > 1 else None
assert original is not None and (original / 'Plugin.cs').is_file(), 'source path required'
profile = json.loads((project / 'translations/K9Companion.json').read_text('utf-8-sig'))
rows = profile['channels']['small_ui']
assert len(rows) >= 459, len(rows) # R003 baseline; later rounds may append verified rules
assert len(profile['channels']['locale']) == 167
ids = [r['id'] for r in rows]
assert len(ids) == len(set(ids)), 'duplicate translation rule ids'
legacy = [r for r in rows if not r['id'].startswith(('k9-132-r002-','k9-132-r003-','k9-132-r005-'))]
r002 = [r for r in rows if r['id'].startswith('k9-132-r002-')]
r003 = [r for r in rows if r['id'].startswith('k9-132-r003-')]
assert (len(legacy),len(r002),len(r003)) == (162,127,170)
assert profile['mod_id'] == 'jrs.k9companion' and profile['mod_version'] == '1.3.2'

upstream = json.loads((original / 'lang/en.json').read_text('utf-8-sig'))
assert len(upstream) == 398 and '_about' in upstream
r002_review = list(csv.DictReader((project / 'docs/records/work-history/20261112_K9Companion_R002/r002_client_key_reviews.csv').open(encoding='utf-8-sig')))
assert len(r002_review)==206, len(r002_review) # 205 source keys, one code-only LOCKED
r002_keys = {r['english_original'] for r in r002_review if r['english_original'] in upstream}
assert len(r002_keys)==205
remaining = set(upstream)-{'_about'}-r002_keys
assert len(remaining)==192, len(remaining)
review = list(csv.DictReader((project / 'docs/records/work-history/20261112_K9Companion_R003/r003_client_key_reviews.csv').open(encoding='utf-8-sig')))
assert len(review)==192 and {r['source_key'] for r in review}==remaining
assert collections.Counter(r['status'] for r in review) == {'translated_rule':167,'reused_verified_exact':21,'non_target':4}
byid={r['id']:r for r in rows}
for candidate in review:
    status, key = candidate['status'],candidate['source_key']
    if status=='non_target':
        assert not candidate['rule_id'] and candidate['reason']
        assert key in ('{0}intensity {1}, range {2}, {3} shadows.',
                       "Camera report, {0} '{1}': on {2}, far {3}, hdr {4}, depth {5}, path {6}, clear {7}, mask {8}",
                       'K9 dog camera grass depth','your view')
        continue
    match=byid[candidate['rule_id']]
    assert match['translation'] and match['translation']==candidate['korean_translation'],candidate
    assert match['match_mode'] in ('exact','template','segment')
    if status == 'reused_verified_exact':
        assert match['source']==key and match['match_mode']=='exact'
    elif candidate['rule_id'] == 'k9-132-r003-175':
        assert key=='{0}a container' and match['source']==' in a container' and match['match_mode']=='segment'
    elif candidate['rule_id'] == 'k9-132-r003-192':
        assert key=='{0} is too badly hurt to deploy ({1}'
        assert match['source']=='{0} is too badly hurt to deploy ({1}%)'
        assert match['translation']=='{0}: 부상이 심해 레이드에 동행할 수 없습니다({1}%)'
    else:
        assert match['source']==key, candidate
    if '{0}' in match['source'] or '{1}' in match['source']:
        assert collections.Counter(re.findall(r'\{\d+\}',match['source']))==collections.Counter(re.findall(r'\{\d+\}',match['translation'])),match['id']

for key,ko in [('auto','자동'),('stealth','은밀'),('direct','직접')]:
    row=byid['k9-132-r003-approach-'+key]
    assert (row['source'],row['translation'],row['match_mode']) == (key,ko,'exact')

orders = (original / 'Companion.Orders.cs').read_text('utf-8-sig')
assert 'internal static class DogMenu' in orders and 'private const int Base = 7300;' in orders
assert 'CreatePhraseGroup("DOG",' in orders
assert 'private static void AddGroup(GesturesMenu __instance)' in orders
assert 'private static readonly Dictionary<GesturesMenu, RectTransform> Groups' in orders
assert '__result = "Dog: " + Labels[index - Base]' in orders
assert 'caption = dog?.NeedsLabelFor(Orders[i]) ?? Labels[i];' in orders
assert 'Lang.T(caption)' in orders and 'Lang.T(why)' in orders
assert 'window = GUI.ModalWindow(GetInstanceID(), window, Draw, "Name your dog")' in orders
assert 'GUI.Button(new Rect(220, 145, 94, 32), "Save")' in orders
assert 'GUI.Button(new Rect(320, 145, 94, 32), "Cancel")' in orders
assert '"Attack: " + AttackName' in orders and '"Approach: " + Plugin.Approaching' in orders
assert 'K9.Report("come")' in orders
assert 'SendState(DogState state)' in (original/'DogNet.cs').read_text('utf-8-sig')
assert 'takeLabel.text = Lang.T("TAKE DOG: "' in (original/'DogLobby.cs').read_text('utf-8-sig')
assert 'Lang.T("NO SIGNAL")' in (original/'DogCam.cs').read_text('utf-8-sig')
assert 'Dog.Killed ? "KILLED"' in (original/'DogHud.cs').read_text('utf-8-sig') and 'Dog.Downed ? (Dog.DownedSecondsLeft' in (original/'DogHud.cs').read_text('utf-8-sig')

hook=(project/'src/K9CompanionLangHooks.cs').read_text('utf-8-sig')
plugin=(project/'src/Plugin.cs').read_text('utf-8-sig')
for anchor in ['RaidRulePrefix = "k9-132-r003-"','VerifiedRaidLegacyExactIds.Contains(r.id)',
               'TryPatchDogMenu(assembly)','TryPatchDogHud(assembly)','TryPatchDogRename(assembly)', 'nameof(TranslateRenameLiterals)','nameof(AfterDogHudUpdate)','nameof(AfterAddDogGroup)','nameof(AfterDogBindName)',
               'DogOrderFirst = 7300','DogOrderCount = 16',
               'label.text == "DOG" || label.text == "반려견"',
               'GetComponentsInChildren<TMP_Text>(true)',
               'GetComponentsInChildren<UnityEngine.UI.Text>(true)',
               '"Stays home: ", "Attack: ", "Approach: "',
               'GetRawConstantValue()', 'ExpectedVersion = "1.3.2"',
               'string.Equals(__0, __result, StringComparison.Ordinal)',
               '!LocaleMode.IsKoreanMode()', 'ConfigEntry<string>']:
    assert anchor in hook,anchor
assert 'K9CompanionLangHooks.RefreshDogGroupLabels();' in plugin
assert 'K9CompanionLangHooks.Enable(k9LangHarmony, assemblies, data)' in plugin
assert 'K9CompanionLangHooks.Disable();' in plugin
assert 'k9LangHarmony?.UnpatchSelf();' in plugin
assert 'if (!string.Equals(declaredVersion, "1.1.0", StringComparison.Ordinal))' in (project/'src/K9CompanionUiHooks.cs').read_text()
print('PASS: K9 R003 — 192 remaining native keys reviewed (188 display candidates, 4 non-display), 170 new rules, UI/bind/native-locale safeguards (static)')
