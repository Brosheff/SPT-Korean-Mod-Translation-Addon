#!/usr/bin/env python3
"""K9 Companion 1.3.2 R005: independent source-vs-addon static contract checks.

This is NOT a C# compiler, Harmony runtime, nor a Korean UI screenshot test.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL_REL = 'K9Companion-1.3.2'


def ensure(ok, reason):
    if not ok:
        raise AssertionError(reason)


def read(path):
    return Path(path).read_text(encoding='utf-8-sig')


def original_root(path):
    p = Path(path)
    if (p / 'K9Companion' / 'Plugin.cs').is_file():
        return p
    if (p / ORIGINAL_REL / 'K9Companion' / 'Plugin.cs').is_file():
        return p / ORIGINAL_REL
    if (p / 'Plugin.cs').is_file() and (p / 'DogCam.cs').is_file():
        return p.parent
    raise AssertionError('original K9Companion 1.3.2 source not found: ' + str(p))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('original', help='extracted original K9Companion-1.3.2 source directory')
    args = parser.parse_args()
    orig = original_root(args.original)
    client = orig / 'K9Companion'
    addon = json.loads(read(ROOT / 'translations/K9Companion.json'))
    ensure(addon['mod_version'] == '1.3.2', 'wrong source version in K9 profile')
    rules = addon['channels']
    r005 = {r['id']: r for rows in rules.values() for r in rows if r.get('id', '').startswith('k9-132-r005-')}
    expected = {
        'k9-132-r005-camera-caption',
        'k9-132-r005-solo',
        'k9-132-r005-fika-host-timeout',
        'k9-132-r005-fika-peer-version',
        'k9-132-r005-fika-host-version',
        'k9-132-r005-revive-notice',
        'k9-132-r005-died-notice',
    }
    ensure(set(r005) == expected, 'R005 rule set mismatch')
    ensure(len(rules['notifications']) == 6, 'missing or extra K9 direct notification rules')
    ensure(len(rules['small_ui']) >= 460, 'prior K9 display rows dropped')
    for row in r005.values():
        source = row['source']
        translated = row['translation']
        ensure(translated != source and any('\uac00' <= x <= '\ud7a3' for x in translated), 'translation missing: ' + row['id'])
        ensure(sorted(re.findall(r'\{\d+\}', source)) == sorted(re.findall(r'\{\d+\}', translated)),
               'placeholder parity mismatch: ' + row['id'])

    solo = read(client / 'Plugin.cs')
    combat = read(client / 'Companion.Combat.cs')
    camera = read(client / 'DogCam.cs')
    dogtab = read(client / 'DogScreen.cs')
    fika = read(orig / 'K9Companion.Fika/FikaLink.cs')
    dognet = read(client / 'DogNet.cs')
    ensure('" stays out of this raid: solo raids only."' in solo, 'solo raid notification source lost')
    ensure('" is down: revive it with a K9 veterinary kit.' in combat, 'revive notification source lost')
    ensure('" has died of its wounds."' in combat, 'fatal notification source lost')
    ensure('REC  K9 CAM  ' in camera and 'label.text = ' in camera, 'camera label source not verified')
    ensure('Lang.T("DOG")' in dogtab and 'shownTab' in dogtab, 'persistent DOG tab path not verified')
    ensure('the host didn\'t answer' in fika and 'Everyone in the raid needs the same version' in fika,
           'Fika alerts not sourced')
    ensure('DisplayWarningNotification(why)' in dognet, 'Fika warnings do not reach EFT notification')

    ui = read(ROOT / 'src/K9CompanionLangHooks.cs')
    display = read(ROOT / 'src/DisplayHooks.cs')
    ensure('ExpectedVersion = "1.3.2"' in ui and 'nameof(AfterTranslate)' in ui and 'Lang.T' in ui,
           'K9 scoped Lang.T adapter missing')
    ensure('TryPatchDogCam(assembly)' in ui and 'nameof(AfterDogCamUpdate)' in ui,
           'dog camera UI hook missing')
    ensure('TryPatchDogHud(assembly)' in ui and 'lastDogHudDown' in ui and 'lastDogHudKilled' in ui,
           'health overlay Korean/bilingual and return-to-English path missing')
    ensure('lastDogCamCaption' in ui and 'existing.Replace(lastDogCamCaption, desired)' in ui,
           'camera return-to-English/bilingual path missing')
    ensure('RefreshDogTabLabel()' in ui and 'nativeLangMethod' in ui and
           'GetComponentsInChildren<TMP_Text>(true)' in ui,
           'existing DOG tab language refresh path missing')
    ensure('string.Equals(choice, "auto"' in ui and 'string.Equals(choice, "kr"' in ui and
           '!LocaleMode.IsKoreanMode()' in ui,
           'K9 explicit non-Korean language guard missing')
    ensure('TryPatchDogCam' not in read(ROOT / 'src/Plugin.cs') or 'K9CompanionLangHooks.Enable' in read(ROOT / 'src/Plugin.cs'),
           'K9 hook lifecycle disconnected')
    ensure('"jrs.k9companion"' in display and 'FindCallingPluginProfile()' in display and
           'K9CompanionLangHooks.AllowsKoreanNotice()' in display and
           'profiles.Translate(profile, "notifications", input, culture)' in display,
           'K9-only EFT notification translation / language override missing')
    ensure('network.SendData(' not in ui and 'network.SendData(' not in display and
           'K9Companion.Fika' not in display,
           'K9 translation code unexpectedly writes to Fika network')
    print('PASS: K9 R005 — 7 source-backed translation rules, 6 notification templates, '
          'isolated client UI hooks, language override/restore guards, and original packet preservation (static)')


if __name__ == '__main__':
    main()
