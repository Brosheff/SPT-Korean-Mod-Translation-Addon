# Stance Overhaul 0.1.1 — R004 원본·설계 대조

## A. 조사 자료 및 범위
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Stance-Overhaul-0.1.1-R003-Source.zip`(이 회차 시작 이전).
- 이번 실제 원본: `docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip`과 사용자가 첨부한 동일 바이트 ZIP; `src/Plugin.cs`의 GUID `com.fontaine.spt-stance-overhaul`, `MOD_VERSION=0.1.1` 확인.
- 기능 범위: `src/PluginConfig.cs`의 13~16번 분류에 있는 F12 설정 70개 = 순찰 26, 왼쪽 어깨 23, 권총 13, 자세 선택 휠 8. 다른 자체 UI 라벨 및 원본 전체 문자열 후보 674건의 역감사는 R005·R006에서 실시.
- 원본 `src/PluginConfig.cs`와 `src/Enums/EWheelStance.cs`, `src/Stances/LeftShoulder.cs`, `src/SubSystem/StanceStaminaSystem.cs`, `src/Patches/StancePatches.cs`, `src/SubSystem/Input/StanceSelectionWheel.cs`의 실제 사용처를 검사함.

## B-0. 출력 경로와 편집 명세

| 화면 경로 | 원본 공급 → 표시 소비 | 애드온 연결 | 수정할 것 / 보존할 것 |
|---|---|---|---|
| F12 표시명·설명 | `Plugin.Awake()` → `PluginConfig.InitConfigBindings(Config)`의 `config.Bind(section,key,default,ConfigDescription)` → ConfigurationManager 설정 목록 `Category`/`DispName`/`Description` | `src/ConfigurationManagerHooks.cs`의 `AfterBuildSettingList` → `src/ConfigManagerProfiles.cs`의 `Resolve` → `config-ui/com.fontaine.spt-stance-overhaul.json` | 70개 section/key/source+한국어 표시명·설명 및 4개 category. 원본 ConfigDefinition·기본값·입력 이벤트·허용 범위 불변 |
| F12 휠 자세 선택값 | `src/Enums/EWheelStance.cs`의 `None/HighReady/LowReady/ActiveAim/ShortStock/Patrol/LeftShoulder` → `PluginConfig.cs`의 6개 `Config.Bind<EWheelStance>` → ConfigurationManager enum drawer의 표시값 | `ConfigurationManagerHooks.AfterObjectToGuiContent`/`TranslateActiveValueText`가 활성 설정 컨텍스트를 추적 → `ConfigManagerProfiles.ResolveValue`의 entry `values` | 6개 F12 설정 각각 7개 `source`→`translation` 행. 원본 enum, 저장값, 휠의 슬롯 선택 동작 유지 |
| 자체 선택 휠 UI | `StanceSelectionWheel.cs`의 `ApplyLayout`과 TMP 라벨 대입 | R004에 별도 훅 추가 없음, R005에서 처리 | 자체 HUD의 영문 자세 라벨은 이번 F12 enum 번역과 **별도**임. R004 데이터만으로 HUD 한글화가 된다고 주장하지 않음 |

공통 코드는 기존 `ConfigManagerProfiles.Resolve`와 `ResolveValue`에서 GUID·section·key를 exact 비교하고, 표시명 및 설명은 필드별 source 가드를 사용함을 확인. `ConfigurationManagerHooks`는 영어 복귀 시 저장된 원문 표시 상태를 복원하고 언어 변경 시 새로 적용하는 코드가 있음. **코드 정적 확인과 실제 게임의 패치 설치·원형 메뉴 렌더링 증거는 별개**임.

## B-3. 공급원에서 출발한 조사와 출력에서 출발한 조사
- 공급원 쪽: `PluginConfig.cs`의 `config.Bind` 250개를 다시 추출하고 범위 180~249번 70개에 대해 `section/key/ConfigDescription`과 기존 JSON을 대조함. 이 중 구버전 section이 붙은 61개가 있고 원본 0.1.1에 새로 추가된 키 9개가 있음. 개별 70개 근거는 `R004-f12-audit.csv`.
- 출력 쪽: `Plugin.Awake`의 설정 생성 및 ConfigurationManager 설정 목록의 category/name/description, enum 선택 드로어를 별도 경로로 추적함. 순찰 수색 보너스는 `StancePatches.PatrolLootSpeedPatch`가 `AttentionLootSpeedValue`에 설정값을 더하는 기능이고, 왼쪽 어깨 스태미나는 `LeftShoulder.StaminaMode=Drain`이므로 기존 한국어 '회복률'은 실제 기능과 충돌함을 확인.
- 차집합: R004의 F12 등록 70개에 대응하는 translation/display 경로는 현행 JSON/훅으로 정적 연결됨. 그러나 선택 휠 자체 UI의 TMP 라벨 및 언어 갱신은 여전히 별도 R005 대상이며, 전체 59개 원본 파일에 대한 독립 출력 경로 전수 역감사는 R006의 미완료 674건으로 보존함.

## B-4. 언어별 기대 출력과 보존 조건
- 한국어(`kr`, `kr-en`): F12 섹션 4개, 설정 70개, enum 선택값 7종의 한국어 표시. 영어(`en`): 기존 원문 표시. 애드온의 `LocaleText.Select` 코드에 근거한 **정적 기대**이며 실제 게임 화면에서 확인한 결과가 아님.
- 정확한 source ID·ConfigDescription 영어와 `source_display_name`을 보존함. 원문 설명이 빈 설정은 새 설명을 창작하지 않음. `values`는 6개 wheel slice에만 추가하며 enum 입력값은 번역하지 않고 `source`에 보존함.
- `Stance Selection Wheel Keybind`: 기본 `Mouse4`, 누른 상태에서 방향 선택·떼면 켜기/끄기, 가운데서 해제, 권총 사용/모든 None 금지, Active Aim과 단축키 중복 시 휠 우선의 원문 조건 전부 번역에 포함. 마우스 감도는 값이 클수록 적은 이동으로 선택된다는 방향을 유지.
- `Patrol Search Speed Bonus`: `src/Patches/StancePatches.cs`에서 전리품 수색 보너스 추가를 확인하고 원문의 `0.25 = 1.25x speed` 보존. 원본 오타 `givces`는 source에 그대로 유지, 한국어 번역에서만 자연스럽게 서술.
- `Left Shoulder Stamina Rate`: 원문 설명은 'changes'지만 실제 자세 클래스의 스태미나 모드는 `Drain`. 기존 번역 '회복률'을 `팔 스태미나 소모 속도`로 수정한 근거는 원본 `LeftShoulder.cs`와 `StanceStaminaSystem.cs`의 모드 처리임.
- 원형 UI의 TMP 라벨, 레이아웃/폰트, 슬롯 순서, 휠 활성 조건, 게임 내 언어 왕복은 실제 환경에서 아직 미검증.
