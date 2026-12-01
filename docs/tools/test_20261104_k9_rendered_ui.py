#!/usr/bin/env python3
"""Static display-rule regression for K9Companion 1.1.0.

This mirrors TextRules' ordered exact/segment/regex_segment substitutions for test
strings collected from the source and game capture. It is NOT a Harmony/runtime test.
"""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
d=json.loads((ROOT/'translations/K9Companion.json').read_text(encoding='utf-8'))
rules=d['channels']['small_ui']

def translate(source):
    s=source
    for row in rules:
        pattern=row['source']
        tr=row['translation']
        mode=row['match_mode']
        if mode=='exact' and s==pattern:
            s=tr
        elif mode=='segment' and pattern in s:
            s=s.replace(pattern,tr)
        elif mode=='regex_segment':
            pattern=re.sub(r'\(\?<([A-Za-z]\w*)>',r'(?P<\1>',pattern)
            m=re.search(pattern,s,re.S)
            if m:
                rep=tr
                for k,v in m.groupdict().items(): rep=rep.replace('{'+k+'}', v or '')
                s=s[:m.start()]+rep+s[m.end():]
    return s

samples={
    'K9 dog  ·  <color=#9fc58a>Healthy</color>  ·  <color=#9fc58a>ready to deploy</color>':
        ['반려견','건강','출격 준비 완료'],
    '<b>Class 5</b>\nDurability 75/75\n\nSpeed 93%\n10 items inside':
        ['방탄 등급 5','내구도 75/75','이동 속도 93%','내부 아이템 10개'],
    '+6% an hour':['시간당 +6%'],
    '60% as fast':['기본 대비 60%'],
    'none yet':['아직 없음'],
    'Plain bed':['일반 침대'],
    '0 of 3':['0/3'],
    'Next: Makeshift Kennel  ·  Complete Dr. Yang\'s quest Trust Is Earned':
        ['다음: 임시 견사','양 박사'],
    'Straight at anything within 14 m, and works its way in to anything further off.':
        ['14m 이내의 적','은밀하게 접근'],
    'Also goes for whoever shoots at you or it, up to 100 m away, unasked.':
        ['100m 이내'],
    'level 2 of 3':['훈련 2/3단계'],
    'food 45%  water 80%':['사료 45%','물 80%'],
    '5 in stock':['보유 5개'],
    '1 vet kit':['수의용 구급상자 1개'],
    '2 materials':['재료 2개'],
    'LEVEL 1  ·  MAKESHIFT KENNEL':['1단계','임시 견사'],
    '레벨 1  ·  MAKESHIFT KENNEL':['1단계','임시 견사'],
    'Next: Working Dog Station  ·  Requires Dr. Yang loyalty level 2':
        ['다음: 사역견 시설','양 박사 우호도 2단계'],
    'Built':['건설 완료'],
    'drag to turn':['드래그하여 회전'],
    'ON':['켜짐'],
    'OFF':['꺼짐'],
}
errors=[]
for internal in ('Healthy', 'Dead', 'Unknown', 'K9 dog'):
    if translate(internal)!=internal: errors.append(f'internal K9 state changed: {internal}')
for source, expectations in samples.items():
    result=translate(source)
    for expected in expectations:
        if expected not in result: errors.append(f'{source!r} -> {result!r}, missing {expected!r}')
    print(f'{source!r} -> {result!r}')
for r in rules:
    if r['match_mode']=='regex_segment':
        pattern=re.sub(r'\(\?<([A-Za-z]\w*)>',r'(?P<\1>',r['source'])
        try: re.compile(pattern)
        except re.error as exc: errors.append(f'bad regex {r["id"]}: {exc}')
# The K9 DOG display hook must be independent from general optional small-UI mods.
k9hook=(ROOT/'src/K9CompanionUiHooks.cs').read_text(encoding='utf-8')
general=(ROOT/'src/SmallUiLiteralHooks.cs').read_text(encoding='utf-8')
plugin=(ROOT/'src/Plugin.cs').read_text(encoding='utf-8')
for signature in ('GetMethod("Refresh"', 'm.Name == "Text"', 'GetMethod("Status"',
                  'GetMethod("AddTab"', 'nameof(AfterRefresh)', 'nameof(BeforeText)',
                  'nameof(TranslateTabLiteral)', 'AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad',
                  'profiles.Translate(ProfileId, Channel, source)',
                  'K9Companion.DogScreen', 'K9Companion.DogTab'):
    if signature not in k9hook: errors.append('isolated K9 hook missing: '+signature)
if 'new Target(K9CompanionProfileId, K9CompanionAssembly, "K9Companion.DogScreen"' in general:
    errors.append('DOG screen still patched by general small-UI family')
if 'new Target(K9CompanionProfileId, K9CompanionAssembly, "K9Companion.DogTab"' in general:
    errors.append('DOG tab still patched by general small-UI family')
if 'k9UiHarmony = new Harmony("spt.korean.modtranslation.addon.k9-display")' not in plugin:
    errors.append('K9 Harmony owner missing')
if 'K9CompanionUiHooks.Enable(k9UiHarmony, assemblies, data)' not in plugin:
    errors.append('K9 plugin startup connection missing')
if 'K9CompanionUiHooks.Disable()' not in plugin:
    errors.append('K9 shutdown connection missing')
if 'Installed.Count >= 4' in k9hook or 'coreReady' not in k9hook:
    errors.append('K9 hook retry is incorrectly gated on optional literal count')
if errors:
    raise AssertionError('\n'.join(errors))
print(f'PASS: {len(samples)} display examples, {sum(r["match_mode"]=="regex_segment" for r in rules)} regex patterns, isolated K9 owner/source registration')
