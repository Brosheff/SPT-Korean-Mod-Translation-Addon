# R005 — 원본 후보-번역 표시 경로 연결 검토

범위: Malorian 3516 F12 6개 항목 + Stance Weapon Exclude F12 1개, 카테고리 3개, 원문에서 완전한 리터럴인 설명 6개.
원본 전체 5,621후보의 전수 분류는 아직 완료하지 않았으며, 나머지 항목은 이전 기록을 계승해 보류합니다.

## CANDIDATE `dfca2bd8dd12c158935e27602b433fad8230357081cd60f7aa417de3440d6d40`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:1617`
- 실제 문구: `Opacity`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/0`, 필드 `translation_display_name`
- 연결: `Config.Bind("Grip", "Opacity"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `a455f691bcbf3a6c4a93be495de1866e3b949017a5348501bf82190dddcb1643`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:1821`
- 실제 문구: `Glass mask`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/1`, 필드 `translation_display_name`
- 연결: `Config.Bind("Grip", "Glass mask"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `2f3decf70ce8babec00379033855efd27c9743ff2f3f8d80923a341f0e013ce1`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:2051`
- 실제 문구: `Tint brightness`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/2`, 필드 `translation_display_name`
- 연결: `Config.Bind("Grip", "Tint brightness"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `5ca5213d1af327d571f25557f92cfcb85ad4a13df50c41b90277eb208ce9d924`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:2214`
- 실제 문구: `Gloss`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/3`, 필드 `translation_display_name`
- 연결: `Config.Bind("Grip", "Gloss"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `8a54e16917eab167bad2dbafdd6603cf650b9ce8a3f3644baceb605fe7903778`
- 원본: `SankeseArms-main/src/Malorian3516/AnimSet.cs` / `offset:1344`
- 실제 문구: `Animation set`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/4`, 필드 `translation_display_name`
- 연결: `cfg.Bind("Animations", "Animation set"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `a03e42f161e92763e1c1649cc87027f10faed172d059f13eb169a0f0e209ceec`
- 원본: `SankeseArms-main/src/Malorian3516/AnimSet.cs` / `offset:12643`
- 실제 문구: `Log hand data`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/5`, 필드 `translation_display_name`
- 연결: `cfg.Bind("Animations", "Log hand data"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `56b14fc0fdad520d34e1a87596935be11c34b71a8e3a0fd56808c9bc89da83cc`
- 원본: `SankeseArms-main/src/StanceWeaponExclude/Plugin.cs` / `offset:1398`
- 실제 문구: `Weapon template ids`
- 프로필: `config-ui/com.yama.stanceweaponexclude.json`, 포인터 `/entries/0`, 필드 `translation_display_name`
- 연결: `Config.Bind("Excluded weapons", "Weapon template ids"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `822e3638e8b48dcd42e498ec308e89858670f92ef485b75d339386f08b0197c6`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:1657`
- 실제 문구: `How solid the red grip is. 0 = clear glass, 1 = as solid as this shader gets.`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/0`, 필드 `translation_description`
- 연결: `Config.Bind("Grip", "Opacity"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정 설명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `2699f46fd6c064acf41ae8d3632ee1f0a7f1c0de835375ed0075836b3e849100`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:1864`
- 실제 문구: `The shader's second transparency control. If Opacity alone does not go far enough, move this one too.`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/1`, 필드 `translation_description`
- 연결: `Config.Bind("Grip", "Glass mask"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정 설명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `53cdf3f16bca169a46952a432d21a05faac56d03c5ceb8b7cb2f85b0595f8662`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:2099`
- 실제 문구: `Brightness of the red tint.`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/2`, 필드 `translation_description`
- 연결: `Config.Bind("Grip", "Tint brightness"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정 설명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `6b1892ac80257f6ee05654abc5f93b1e2dea5eeece2ff5ca9ab0d9e07b124a1e`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:2252`
- 실제 문구: `How shiny the grip is.`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/3`, 필드 `translation_description`
- 연결: `Config.Bind("Grip", "Gloss"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정 설명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `57e053f24febb83b6e023de2de86046cbec5503a7ab60ef6a9e79343aa356cde`
- 원본: `SankeseArms-main/src/Malorian3516/AnimSet.cs` / `offset:12666`
- 실제 문구: `Temporary: logs the 3516's left-hand data to the BepInEx log during reloads/inspects (max 6000 lines per start). Turn off when asked.`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/entries/5`, 필드 `translation_description`
- 연결: `cfg.Bind("Animations", "Log hand data"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정 설명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `ada9f7eafbfe44620163c8a001d42947e3669cd237e118c7bbbc638995ca5db8`
- 원본: `SankeseArms-main/src/StanceWeaponExclude/Plugin.cs` / `offset:1515`
- 실제 문구: `Stance Overhaul is switched off while you hold one of these weapons (item template ids, comma separated). Default: the Sankese Arms guns with their own animations (Malorian Arms 3516, Pale Rider, Mauser C96).`
- 프로필: `config-ui/com.yama.stanceweaponexclude.json`, 포인터 `/entries/0`, 필드 `translation_description`
- 연결: `Config.Bind("Excluded weapons", "Weapon template ids"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(설정 설명), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `d041dd31ed810c26d2faa9975d5ffe04e3def95cb0d35965e02b2a94aaaca0a2`
- 원본: `SankeseArms-main/src/Malorian3516/Plugin.cs` / `offset:1609`
- 실제 문구: `Grip`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/categories/0`, 필드 `translation`
- 연결: `Config.Bind("Grip", "Opacity"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(카테고리), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `481cfbd8b39da301fd1d0f2d5029c8f166c4526b5307450c2c05f5979ef33417`
- 원본: `SankeseArms-main/src/Malorian3516/AnimSet.cs` / `offset:1330`
- 실제 문구: `Animations`
- 프로필: `config-ui/com.sankese.malorian3516.json`, 포인터 `/categories/1`, 필드 `translation`
- 연결: `cfg.Bind("Animations", "Animation set"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(카테고리), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.

## CANDIDATE `c7214f6749cde6198538cd504d305d03ae4ee2dad277bea35a5833e2431a67fd`
- 원본: `SankeseArms-main/src/StanceWeaponExclude/Plugin.cs` / `offset:1378`
- 실제 문구: `Excluded weapons`
- 프로필: `config-ui/com.yama.stanceweaponexclude.json`, 포인터 `/categories/0`, 필드 `translation`
- 연결: `Config.Bind("Excluded weapons", "Weapon template ids"` / `ConfigurationManagerHooks.Enable` → `ConfigManagerProfiles.Resolve` → F12 표시 텍스트
- 의미·표시 분류: F12 UI 문자열(카테고리), 내부 설정 ID/값 불변.
- 검사: 소스 원문과 JSON 필드 및 출력 Bind 연동 정적 대조. 실제 런타임 UI에서의 재현은 미실시.
