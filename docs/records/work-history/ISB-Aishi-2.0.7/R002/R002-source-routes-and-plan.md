# ISB Aishi 2.0.7 R002 — 프리셋 출력 경로와 검수 계획

## A. 작업 기준과 제한
- 누적 기준: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-ISB-Aishi-2.0.7-R001-Source.zip`. R001 의류 6벌 18키와 이전 지원 데이터를 보존합니다.
- 원본 2종: 실제 설치 `ISB-Aishi-v2.0.7.zip`, C# 프로젝트 `ISB-Aishi-v.2.0.7.zip`; 후자의 SHA-256 `197cf83d0d5b2d828f25150a480d9a23eac2e2e72df8c8c109d7d99182944ae7`, 원본 설치본 SHA-256 `178603b4af0d2d84d13cbd1299374afd5f9b5229b4dc00cbad89f07ecf77ea76`.
- 모드 ID `com.samc137.aishi`, `mod_version` 2.0.7. 이번 수정은 프리셋 이름 키에 한정; 아이템 이름·설명·C# 런타임/상점/퀘스트/F12 데이터는 수정하지 않습니다.

## B-0. 실제 적용 경로/편집 명세
- 원본 서버 `aishi_trader.cs`: `RegisterCommonContent()` → `wttCommon.CustomWeaponPresetService.CreateCustomWeaponPresets(assembly)`. WTT 내부 등록 서비스의 런타임 구현은 이번 환경에서 직접 실행하지 못했습니다.
- 별도 원본 경로 `AishiLocaleData.ReadDefaults(root)`: `db/CustomLocales/en.json`부터 읽고 `db/CustomWeaponPresets/*.json`의 사전 키와 `_name`, `db/CustomItems/*.json`의 `weaponPresets[]._id`와 `_name`을 `TryAdd`로 보충합니다. 따라서 `en.json`의 동일 키가 먼저 선택됩니다.
- `AishiLocaleFinalization.OnLoadAsync()`: `LocaleTable.Global`의 각 언어 `AddTransformer`에 `AishiLocaleData.Apply`를 연결합니다. 이미 값이 들어 있는 로케일 키는 기존 값을 보존하고, `db/CustomLocales/<언어>.json`에 별도 값이 있으면 그것을 적용할 수 있습니다. 설치본에는 `kr.json`이 없으며, 서버 실제 최종값은 미확인입니다.
- 애드온 `src/AddonBridge.cs`: `MergeGlobal` 후 `AfterMerge()`에서 `ClientLocaleModOverlay.Apply` 호출. `src/ClientLocaleModOverlay.cs`는 `locale` 채널 키·원문과 `match_mode`를 검사하며 `LocaleDisplayRules.Select`가 `item_name`의 kr/kr-en 최종 표시 정책을 결정합니다. 로더 소스 확인은 게임 훅 활성화의 실행 증명이 아닙니다.
- 편집 위치 `translations/ISB Aishi.json`, `channels.locale` **키 7개**, 원본 item/weapon preset/옵션/슬롯/상점 구조를 보존합니다. 새 훅·캐시·등록·해제 조작은 필요하지 않으며 이번 회차에서는 작성하지 않습니다.

## B-1. 동일 키 복수 공급/후처리
- ID `4225b3906d0b58c58adb91d5`, `e3ed60320f6053119913facd`, `43477b2513995fb2afa2ed24`는 독립 `CustomWeaponPresets/TEMP1~3.json`의 `_name=Terminus`와 `CustomItems` 내 `_name=TEMP1~3`가 같은 키를 제공합니다. `CustomLocales/en.json`에도 `Terminus` 값이 있어 `ReadDefaults`의 예상 기본값은 `Terminus`입니다. 기존 번역 행을 유지합니다. WTT 서버 서비스가 이미 값을 넣었을 때 `AishiLocaleData.Apply`가 보존하는 분기가 있으므로 **최종 게임 값은 미확인**입니다.
- 이번 수정 7개는 `CustomLocales/en.json`의 직접 키로 덮어쓰지 않는 프리셋입니다. 설치본과 C# 소스 두 패키지에서 원본 `_name`이 일치했습니다. 단, WTT 서버 로케일 값까지 실제 확인한 것은 아닙니다.

## B-3. 문자열 공급원 목록과 출력 경로 별도 대조
- 공급원 시작점: 실제 설치 `db/CustomWeaponPresets`(29 JSON)과 `db/CustomItems`(669 JSON)의 `_name`을 프리셋 ID별로 독립 추출하고, `db/CustomLocales/en.json`의 선행 키와 비교했습니다. 총 406개 출현, 고유 403 ID; 3 ID에는 상충 원문이 있습니다.
- 출력 경로 시작점: `aishi_trader.cs`의 `CreateCustomWeaponPresets` 호출, `AishiLocaleData.ReadDefaults/Apply` 및 `AishiLocaleFinalization`, 애드온 `AddonBridge.AfterMerge → ClientLocaleModOverlay.Apply → LocaleDisplayRules.Select`의 실제 함수 본문을 확인했습니다.
- 대조: 기존 키·원문 396 ID 일치 / 프로필 누락 6 ID / 프로필 원문 불일치 1 ID. 프로필의 `locale`은 5,605행에서 5,611행으로 증가합니다. 원문 `CustomLocales/en.json` 25개는 기존 `display_type` 미명시(기본값)로 남아 있으며 본 회차 변경 대상이 아닙니다. 원본 전체 UI 실행 경로의 전수 증명으로는 취급하지 않습니다.

## B-4. 언어별 규칙과 기대 표시
- `display_type=item_name`; `kr`은 번역 이름 단독, `kr-en`은 `번역 이름\n(정확한 영어 원문)` 자동 병기, 다른 언어는 원문입니다. 번역 문자열에 병기를 직접 덧붙이지 않습니다.
- 새 6개 행은 기존 같은 모드 아이템의 한국어 `Name`과 동일한 용어를 사용합니다. `Black Division` → `블랙 디비전`, `Chaos Insurgency` → `카오스 인서전시`, `Modified Glock 17` → `개조 글록 17` 및 FDE `사막색`을 유지합니다.
- 정확한 7개 ID·원문·번역은 `R002-preset-7-audit.csv`의 행마다 기록했습니다. 이들은 `source` 전체 일치 후에만 번역되어야 하고, 기존 번역·다른 모드 값은 보존되어야 합니다.

## D. 분할 판단
- R002는 프리셋 7개에 한정합니다. 별도 화면 직접 문자열 `(Charged)`, `Change Tape` 및 의상 관리 훅은 R003에서, 모드 전체 런타임 경로/회귀 검증은 R004에서 다룹니다. 선행 R001의 미완료 상태를 유지합니다.

## 실제 수정 원본 파일의 파일별 확인
- `db/CustomItems/aishi_plateminus_bd_multicam.json`: 방탄복 프리셋 44b646f420b423a825fd5451의 이름이 `Black Division`으로 등록됨을 확인했습니다.
- `db/CustomItems/aishi_plateminus_chaos_insurgency.json`: Chaos Insurgency 방탄복 프리셋 ID 4개의 `_name`이 추가됨을 확인했습니다.
- `db/CustomItems/aishi_weapon_modified_glock17.json`: 개조 Glock17 프리셋 ID 2개와 FDE 표기를 확인했습니다.
