#!/usr/bin/env python3
"""W003 source-based contract; does not execute Harmony, EFTEffectManager or game UI."""
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/reference-data/WinterOutbreak-1.0.1/WinterOutbreak-1.0.1.zip'
PROFILE = ROOT / 'translations/Winter Outbreak.json'
HOOK = ROOT / 'src/WinterOutbreakEffectLabels.cs'
PLUGIN = ROOT / 'src/Plugin.cs'
EXPECTED = {
    'WinterLowTemperature': ('_lowTemperature', 'Low Temperature', '저체온'),
    'WinterFrostbite': ('_customFrostbite', 'Frostbite', '동상'),
    'WinterWarmingUp': ('_warmingUp', 'Warming Up', '체온 회복 중'),
    'WinterSnowSlowed': ('_snowSlowed', 'Slowed by Snow', '눈으로 인한 이동 속도 감소'),
    'WinterGearWarmth': ('_gearWarmth', 'Dressed for the Cold', '방한 장비 착용'),
}


def check(test, why):
    if not test:
        raise AssertionError(why)


def main():
    with zipfile.ZipFile(SOURCE) as z:
        check(z.testzip() is None, 'upstream ZIP corrupt')
        storm = z.read('WinterOutbreak-1.0.1/StormExposure.cs').decode('utf-8-sig')
        base = z.read('WinterOutbreak-1.0.1/WinterOutbreakPlugin.cs').decode('utf-8-sig')
        fika = z.read('WinterOutbreak-1.0.1/FikaAddon/WinterOutbreakFikaPlugin.cs').decode('utf-8-sig')
        packet = z.read('WinterOutbreak-1.0.1/FikaAddon/WinterPacket.cs').decode('utf-8-sig')
        frozen = z.read('WinterOutbreak-1.0.1/FrozenFood.cs').decode('utf-8-sig')
        check('PluginVersion = "1.0.1"' in base and 'PluginId = "com.harmonyzt.winteroutbreak"' in base,
              'base version/GUID drift')
        registered = re.findall(r'(_\w+)\s*=\s*RegisterEffect<(Winter\w+)>\("([^"]+)",\s*"(effect_\w+\.png)"', storm)
        check(len(registered) == 5, f'exact registration count drift: {registered}')
        check({x[1]: (x[0], x[2]) for x in registered} ==
              {k: (v[0], v[1]) for k, v in EXPECTED.items()}, 'registered effect fields or English labels changed')
        check('EffectsManager.RegisterEffect<T>(typeof(WinterOutbreakPlugin).Assembly, new EffectOptions' in storm,
              'registered effect owner drift')
        check('DisplayName = name' in storm, 'display name input drift')
        check('NetworkEffectType = networkType' in storm, 'network effects drift')
        check('ProtocolVersion = "3"' in fika and 'packet.Text != ProtocolVersion' in fika,
              'Fika protocol is a non-translatable condition')
        check('Preset = packet.Text' in fika and 'Text = weather.Preset' in fika,
              'Fika weather payload is an internal enum-like identifier')
        check('writer.Put(Text ?? string.Empty)' in packet and 'Text = reader.GetString()' in packet,
              'wire serialization source drift')
        check('Result<IMedsController>(null, FrozenMessage)' in frozen,
              'untranslated separate error callback needs W004 investigation')
    j = json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    check(j['mod_id'] == 'com.harmonyzt.winteroutbreak' and j['mod_version'] == '1.0.1', 'profile mismatch')
    check(set(j['channels']) == {'notifications', 'small_ui'}, 'unexpected channels')
    effects = j['channels']['small_ui']
    check(len(effects) == 5 and len({e['id'] for e in effects}) == 5, 'missing/duplicate labels')
    check({(e['source'], e['translation']) for e in effects} ==
          {(v[1], v[2]) for v in EXPECTED.values()}, 'source/translation mismatch')
    check(all(e['match_mode'] == 'exact' and e['id'].startswith('winteroutbreak.effect.') for e in effects),
          'wrong identity or matching mode')

    code = HOOK.read_text(encoding='utf-8-sig')
    tuples = re.findall(r'\{ "(_\w+)", "WinterOutbreak\.(Winter\w+)", "([^"]+)" \}', code)
    check(len(tuples) == 5 and {t[1]: (t[0], t[2]) for t in tuples} ==
          {k: (v[0], v[1]) for k, v in EXPECTED.items()}, 'hook field/type/source mapping drift')
    checks = [
        'Chainloader.PluginInfos.TryGetValue(ProfileId',
        'plugin.Metadata.Version.ToString(3)',
        'ownerType.FullName != PluginTypeName',
        'ownerType.Assembly.GetName().Name, "WinterOutbreak"',
        'registrationType.GetProperty("EffectType"',
        'registrationType.GetProperty("Options"',
        'GetProperty("DisplayName"',
        'GetField("Registrations"',
        'GetField("DisplayNames"',
        'ReferenceEquals(registrations[effectType], registration)',
        'profiles.Translate(ProfileId, Channel, source, "kr")',
        'profiles.Translate(ProfileId, Channel, source, "kr-en")',
        'profiles.Translate(ProfileId, Channel, source, culture)',
        'foreach (var item in planned)',
        'names[item.Source] = item.Original',
    ]
    for marker in checks:
        check(marker in code, 'missing source guard/restore: ' + marker)
    app = PLUGIN.read_text(encoding='utf-8-sig')
    for call in ['WinterOutbreakEffectLabels.Enable(data);', 'WinterOutbreakEffectLabels.RetryPending();',
                 'WinterOutbreakEffectLabels.RefreshLanguage();', 'WinterOutbreakEffectLabels.Disable();']:
        check(call in app, 'lifecycle missing ' + call)
    check(app.index('WinterOutbreakEffectLabels.Enable(data);') < app.index('private void Update()'),
          'initial registration should occur during Start')
    check(app.index('WinterOutbreakEffectLabels.RetryPending();') > app.index('private void Update()'),
          'retry should be polling path')
    check('SmallUiLiteralHooks.RefreshLanguage();' in app and 'DisplayHooks.Enable(' in app,
          'other translations not preserved')
    check('src\\**\\*.cs' in (ROOT / 'SPT_Mod_Korean_Addon.csproj').read_text(encoding='utf-8-sig'),
          'new source not included by project')

    # Independent expected language outcomes for the exact five source inputs.
    for _effect, (_field, original, translated) in EXPECTED.items():
        for lang in ('kr', 'kr-en', 'en', 'jp', ''):
            expected = translated if lang in ('kr', 'kr-en') else original
            check(next(e['translation'] if lang in ('kr','kr-en') else e['source']
                       for e in effects if e['source'] == original) == expected,
                  'locale display contract ' + original + ' / ' + lang)
    check(len(j['channels']['notifications']) == 10, 'W002 notifications changed')
    print('PASS W003: 5 source effect registrations -> 5 exact small_ui rows -> scoped EFTEffectManager dictionary sync')
    print('PASS W003: mod/version/registration ownership guards, initial+retry+language refresh+disable, Fika protocol unmodified')
    print('NOT TESTED: compiled C# execution, actual EFTEffectManager DLL layout, in-game UI, frozen Result callback')

if __name__ == '__main__':
    main()
