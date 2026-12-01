#!/usr/bin/env python3
"""Winter Outbreak 1.0.1 W002: source-anchored notification routing and data tests.
Static checks only: do NOT claim runtime callback interception or game rendering.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/reference-data/WinterOutbreak-1.0.1/WinterOutbreak-1.0.1.zip'
PROFILE = ROOT / 'translations/Winter Outbreak.json'
HOOK = ROOT / 'src/DisplayHooks.cs'

EXPECTED = {
  'weather.normal': ('Winter weather: Normal.', '겨울 날씨: 보통.', 'exact'),
  'weather.snowstorm': ('Winter weather: Snowstorm.', '겨울 날씨: 눈보라.', 'exact'),
  'weather.blizzard': ('Winter weather: Blizzard.', '겨울 날씨: 강한 눈보라.', 'exact'),
  'bonfire.limit': ("You can't place more than {count} bonfires in a raid.", '한 번의 레이드에서 모닥불은 최대 {count}개까지만 설치할 수 있습니다.', 'template'),
  'bonfire.missing.both': ('To build a bonfire you need matches or a lighter, and dry fuel, toilet paper or a rag.', '모닥불을 피우려면 성냥이나 라이터와 마른 연료, 화장지 또는 헝겊이 필요합니다.', 'exact'),
  'bonfire.missing.starter': ('To build a bonfire you need matches or a lighter.', '모닥불을 피우려면 성냥이나 라이터가 필요합니다.', 'exact'),
  'bonfire.missing.tinder': ('To build a bonfire you need dry fuel, toilet paper or a rag.', '모닥불을 피우려면 마른 연료, 화장지 또는 헝겊이 필요합니다.', 'exact'),
  'bonfire.tinder.use.failed': ('The tinder could not be used, so no bonfire was built.', '불쏘시개를 사용하지 못해 모닥불을 설치하지 못했습니다.', 'exact'),
  'food.frozen': ('This food or drink is frozen.', '이 음식이나 음료는 얼어 있습니다.', 'exact'),
  'exposure.test': ('Exposure test: with {with}, hidden {hidden}, again {again}', '노출도 검사: 모닥불 표시 {with}, 숨김 {hidden}, 다시 표시 {again}', 'template'),
}


def require(cond, message):
    if not cond: raise AssertionError(message)


def source(z, name):
    return z.read('WinterOutbreak-1.0.1/' + name).decode('utf-8-sig')


def translate(inp, rows, korean=True):
    if not korean: return inp
    for row in rows:
        en = row['source']; kr = row['translation']
        if row['match_mode'] == 'exact' and inp == en: return kr
        if row['match_mode'] != 'template': continue
        parts = re.split(r'\{([A-Za-z_][A-Za-z0-9_]*)\}', en)
        pat = '^'+''.join('(.+?)' if i%2 else re.escape(part) for i,part in enumerate(parts))+'$'
        m = re.fullmatch(pat, inp, flags=re.DOTALL)
        if m:
            for key,value in zip(parts[1::2],m.groups()):kr=kr.replace('{'+key+'}',value)
            return kr
    return inp


def test():
    with zipfile.ZipFile(SOURCE) as z:
        ztest=z.testzip();require(ztest is None, 'upstream ZIP corrupt: '+str(ztest))
        plugin=source(z, 'WinterOutbreakPlugin.cs');fire=source(z, 'Bonfires.cs')
        frozen=source(z,'FrozenFood.cs');exposure=source(z,'BonfireExposure.cs')
        require('PluginId = "com.harmonyzt.winteroutbreak"' in plugin, 'GUID drift')
        require('PluginVersion = "1.0.1"' in plugin, 'version drift')
        require('"Blizzard"' in plugin and '"Snowstorm"' in plugin and '_preset?.Name ?? "Normal"' in plugin,'weather branches drift')
        require('NotificationManager.DisplayMessageNotification(' in plugin and '"Winter weather: {_preset?.Name ?? "Normal"}."' in plugin,'weather call drift')
        require('NotificationManager.DisplayWarningNotification($"You can\'t place more than {_bonfireLimit.Value} bonfires in a raid.")' in fire,'bonfire limit drift')
        require('!hasStarter && !hasTinder ? "matches or a lighter, and dry fuel, toilet paper or a rag"' in fire,'materials both drift')
        require('!hasStarter ? "matches or a lighter" : "dry fuel, toilet paper or a rag"' in fire,'materials branch drift')
        require('NotificationManager.DisplayWarningNotification($"To build a bonfire you need {missing}.")' in fire,'materials output drift')
        require('NotificationManager.DisplayWarningNotification("The tinder could not be used, so no bonfire was built.")' in fire,'tinder warning drift')
        require('FrozenMessage = "This food or drink is frozen."' in frozen,'frozen source drift')
        require('NotificationManager.DisplayWarningNotification(FrozenMessage)' in frozen,'frozen notice drift')
        require('__2?.Invoke(new Result<IMedsController>(null, FrozenMessage))' in frozen,'callback boundary drift')
        require('DisplayMessageNotification(' in exposure and '"Exposure test: with {readings[0]:0.000}, hidden {readings[1]:0.000}, again {readings[2]:0.000}"' in exposure,'exposure literal drift')
        require('SetBonfiresShown(step != 1)' in exposure,'debug test meaning drift')
        src_calls=sum(s.count('NotificationManager.DisplayWarningNotification(')+s.count('NotificationManager.DisplayMessageNotification(') for s in (plugin,fire,frozen,exposure))
        require(src_calls==6, f'notification callsite count drift {src_calls}')
    doc=json.loads(PROFILE.read_text(encoding='utf-8-sig'))
    require(doc['schema_version']==1 and doc['target_spt']=='4.1.6' and doc['mod_id']=='com.harmonyzt.winteroutbreak' and doc['mod_version']=='1.0.1','profile metadata')
    require(set(doc['channels']) in ({'notifications'}, {'notifications', 'small_ui'}), 'unexpected channel set')
    rows=doc['channels']['notifications']
    actual={r['id'].removeprefix('winteroutbreak.'):r for r in rows}
    require(len(actual)==len(rows)==len(EXPECTED),'wrong notification count/duplicate ids')
    require(set(actual)==set(EXPECTED),'missing or extra notification rules')
    for key,expected in EXPECTED.items():
        r=actual[key]; require((r['source'],r['translation'],r['match_mode'])==expected,key+' mismatch')
        require(set(re.findall(r'\{([a-z]+)\}',r['source']))==set(re.findall(r'\{([a-z]+)\}',r['translation'])),key+' token mismatch')
        require(not r['translation_bilingual'] if 'translation_bilingual' in r else True,'unneeded bilingual')
        require(translate(r['source'],rows)==r['translation'],key+' sample')
    hook=HOOK.read_text(encoding='utf-8-sig')
    require(hook.count('["com.harmonyzt.winteroutbreak"] = "com.harmonyzt.winteroutbreak"')==1,'GUID scoped dispatch missing')
    require('FindCallingPluginProfile()' in hook and 'profiles.HasRules(profile, "notifications")' in hook,'GUID gating changed')
    require('m.Name == "DisplayWarningNotification" || m.Name == "DisplayMessageNotification"' in hook,'display methods missing')
    require('input = profiles.Translate(profile, "notifications", input, culture)' in hook,'actual consumption absent')
    for weather,out in [('Normal','보통'),('Snowstorm','눈보라'),('Blizzard','강한 눈보라')]:
        require(translate('Winter weather: '+weather+'.',rows)=='겨울 날씨: '+out+'.','weather output')
    for count in ['0','1','6','30']:
        require(translate(f"You can't place more than {count} bonfires in a raid.",rows)==f'한 번의 레이드에서 모닥불은 최대 {count}개까지만 설치할 수 있습니다.','count not preserved')
    for samples in [('0.000','0.500','1.000'),('0,000','0,500','1,000'),('-1.000','0.015','0.999')]:
        original=f'Exposure test: with {samples[0]}, hidden {samples[1]}, again {samples[2]}'
        require(translate(original,rows)==f'노출도 검사: 모닥불 표시 {samples[0]}, 숨김 {samples[1]}, 다시 표시 {samples[2]}','exposure number preservation')
    require(translate('To build a bonfire you need matches or a lighter, and dry fuel, toilet paper or a rag.',rows)=='모닥불을 피우려면 성냥이나 라이터와 마른 연료, 화장지 또는 헝겊이 필요합니다.','materials')
    for sample in ['A different mod: Winter weather: Blizzard.', 'This food or drink is frozen?','Winter weather: Hail.','Bonfire 6']:
        require(translate(sample,rows)==sample,'unsupported source mutated')
    require(translate('Winter weather: Blizzard.',rows,korean=False)=='Winter weather: Blizzard.','English untouched')
    print('PASS W002: 6 original callsites, 10 source-derived rule variants, GUID/English/negative guards, count and decimal parameter cases')
    print('NOT TESTED: real caller stack routing, callback Result<IMedsController>, assembly build, game UI')

if __name__=='__main__':
    try:test()
    except Exception as e: print('FAIL W002:',e);sys.exit(1)
