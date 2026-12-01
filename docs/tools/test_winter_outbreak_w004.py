#!/usr/bin/env python3
"""Winter Outbreak 1.0.1 W004 source-based final static reverse audit.

Runs on original ZIP and live addon files. Does not execute .NET, EFT, Fika,
or the callback consumer. An audit of selected display source patterns is not a
proof that all possible runtime UI has been exercised.
"""
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'docs/reference-data/WinterOutbreak-1.0.1/WinterOutbreak-1.0.1.zip'
CONFIG=ROOT/'config-ui/com.harmonyzt.winteroutbreak.json'
PROFILE=ROOT/'translations/Winter Outbreak.json'
BEPINEX_GUID='com.harmonyzt.winteroutbreak'
EXPECTED_CALL_SITES={
    'WinterOutbreakPlugin.cs':1,
    'Bonfires.cs':3,
    'FrozenFood.cs':1,
    'BonfireExposure.cs':1,
}
EFFECTS={
    ('_lowTemperature','WinterLowTemperature','Low Temperature'),
    ('_customFrostbite','WinterFrostbite','Frostbite'),
    ('_warmingUp','WinterWarmingUp','Warming Up'),
    ('_snowSlowed','WinterSnowSlowed','Slowed by Snow'),
    ('_gearWarmth','WinterGearWarmth','Dressed for the Cold'),
}

def need(test, reason):
    if not test: raise AssertionError(reason)


def main():
    with zipfile.ZipFile(SOURCE) as z:
        need(z.testzip() is None, 'upstream zip CRC')
        files=[i for i in z.infolist() if not i.is_dir()]
        cs={Path(i.filename).name:z.read(i).decode('utf-8-sig') for i in files if i.filename.endswith('.cs')}
        need(len(files)==83 and len(cs)==77, f'upstream inventory drift {len(files)} / {len(cs)}')
        need('PluginId = "com.harmonyzt.winteroutbreak"' in cs['WinterOutbreakPlugin.cs'], 'plugin GUID')
        need('PluginVersion = "1.0.1"' in cs['WinterOutbreakPlugin.cs'], 'plugin version')
        # Extraction independent of W002 translation array: traverse each original file.
        sites={}
        for name, source in cs.items():
            matches=re.findall(r'\bNotificationManager\s*\.\s*Display(?:Message|Warning|Error)Notification\s*\(',source)
            if matches: sites[name]=len(matches)
        need(sites==EXPECTED_CALL_SITES, 'additional/removed original NotificationManager callsite: '+str(sites))
        frozen=cs['FrozenFood.cs']
        need('private const string FrozenMessage = "This food or drink is frozen."' in frozen, 'frozen text source')
        need('NotificationManager.DisplayWarningNotification(FrozenMessage)' in frozen,'frozen notification')
        need('__2?.Invoke(new Result<IMedsController>(null, FrozenMessage))' in frozen,'frozen callback unchanged')
        # Independent extraction of five effect source registrations.
        found=set(re.findall(r'(_\w+)\s*=\s*RegisterEffect<(Winter\w+)>\("([^"]+)"',cs['StormExposure.cs']))
        need(found==EFFECTS,'original effect names or fields changed: '+str(found^EFFECTS))
        need('EffectsManager.RegisterEffect<T>' in cs['StormExposure.cs'], 'external EFTEffectManager registration')
        fika={n:s for n,s in cs.items() if n in ('WinterOutbreakFikaPlugin.cs','WinterPacket.cs')}
        need(len(fika)==2,'missing Fika components')
        need('writer.Put(Text ?? string.Empty)' in fika['WinterPacket.cs'] and
             'Text = reader.GetString()' in fika['WinterPacket.cs'], 'Fika packet wire data changed')
    data=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    f12=json.loads(CONFIG.read_text(encoding='utf-8-sig'))
    need(data['mod_id']==BEPINEX_GUID and f12['plugin_guid']==BEPINEX_GUID,'profile identity')
    need(data['mod_version']==f12['mod_version']=='1.0.1','profile source version')
    need(len(f12['entries'])==44 and len(f12['categories'])==7,'F12 cardinality')
    need(sum(len(item.get('values',[])) for item in f12['entries'])==2,'F12 enum value count')
    need(len(data['channels']['notifications'])==10,'notification rule cardinality')
    small_ui=data['channels']['small_ui']
    need(len(small_ui)==5 and {item['source'] for item in small_ui}=={a[2] for a in found},'effect localization mapping')
    need(all(item.get('match_mode')=='exact' for item in small_ui),'effect match mode')
    hook=(ROOT/'src/WinterOutbreakEffectLabels.cs').read_text(encoding='utf-8-sig')
    code=(ROOT/'src/DisplayHooks.cs').read_text(encoding='utf-8-sig')
    plugin=(ROOT/'src/Plugin.cs').read_text(encoding='utf-8-sig')
    need('Chainloader.PluginInfos.TryGetValue(ProfileId' in hook and 'plugin.Metadata.Version.ToString(3)' in hook, 'effect mod/version guard')
    need('ReferenceEquals(registrations[effectType], registration)' in hook, 'effect registration ownership guard')
    need('names[item.Source] = item.Target' in hook and 'names[item.Source] = item.Original' in hook, 'effect display-only update or rollback')
    need(f'["{BEPINEX_GUID}"] = "{BEPINEX_GUID}"' in code,'GUID notification routing')
    need('profiles.Translate(profile, "notifications", input, culture)' in code,'notification translation consumer')
    for lifecycle in ('Enable(data);','RetryPending();','RefreshLanguage();','Disable();'):
        need('WinterOutbreakEffectLabels.'+lifecycle in plugin,'effect lifecycle: '+lifecycle)
    # This particular path is not covered by the notification hook: require clear handoff.
    need('new Result<IMedsController>' not in code and 'new Result<IMedsController>' not in hook,
         'error callback routing changed; manual re-audit required')
    print('PASS W004: 83 source files / 77 C#; all six notification callsites; five effect registration sources')
    print('PASS W004: 44 F12 settings; 10 notification rules; five effect labels; GUID/version and hook linkage')
    print('PENDING: Result<IMedsController> callback consumer, EFTEffectManager runtime, actual C# compilation and SPT UI')

if __name__=='__main__': main()
