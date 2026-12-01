# Better Tactical Devices Handling 1.0.0 — R001 공급·출력 경로 조사 및 구현 설계

## A. 기준·범위·버전

- 사용자 증거: 전술 장비 휠에 `VIS LASER`, `TAC LIGHT`, `IR ILLUMINATOR`, `IR LASER`, `GTL 21 · OFF`, `LA-5B/PEQ · OFF`가 그대로 표시된 게임 스크린샷. 번역 미적용은 화면에서 **확인**되지만 이번 소스가 실제 게임에 설치돼 있는지와 정확한 DLL 버전은 게임 로그가 없어 **미확인**.
- 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R006-CS1503-BuildFix-R001-Source.zip`. `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`를 현행 기준으로 확인.
- 사용자 원본: `BetterTacticalDevicesHandling-master.zip`, SHA-256은 동봉된 `inventory.json`과 버전 근거 CSV에 기록. 동일한 원본 ZIP 복사본을 `docs/reference-data/BetterTacticalDevicesHandling-1.0.0/`에 보존. 이 근거만으로 공식 배포의 최신 버전 또는 실게임 설치 버전을 추측하지 않음.
- GUID `com.dmnv.bettertacticaldeviceshandling`, 어셈블리 `BetterTacticalDevicesHandling.Client`, `Client/Plugin.cs`의 `[BepInPlugin(Guid, Name, Version)]`, `Version = "1.0.0"`, `Client/BetterTacticalDevicesHandling.Client.csproj`의 `<Version>1.0.0</Version>`, `Server/ModMetadata.cs`의 `Version = new("1.0.0")`, `SptVersion = new("~4.1.6")` 상호 확인.
- 애드온 표시용 안정 ID는 `Better Tactical Devices Handling`로 계획하며, 실제 BepInEx 플러그인 GUID `com.dmnv.bettertacticaldeviceshandling`과 별도로 관리. R002의 `translations` 프로필 `mod_id` 및 신규 훅의 Translate 인수는 이 계획 ID와 일치해야 함.
- R001 범위: **F12 일반 설정 표시 데이터 구현**, 원형 메뉴/검사 창 문자열의 **근거별 번역안 및 훅 설계**. R002에서 독립 UI의 로더 연결·Harmony 훅·폰트, R003에서 원본 역감사·회귀·인계. 원본 모드·DLL·서버 저장 로직 변경 금지.

## 1. 원본 구성·작동 조사

- `Client/Plugin.cs`: 세 개의 `Config.Bind` 후 휠 입력 갱신; 휠 단축키 재설정·검사 창 활성화 이벤트는 원본 그대로 유지.
- `Client/Wheel/DeviceWheel.cs`: 레이드 중 손에 무기를 들고 화면이 잠긴 조건에서 `TacticalDevice.Collect`로 장비를 얻고 `DeviceAction.AddFor` 목록을 만든 뒤 `WheelTile`을 생성한다. 키·우클릭·Esc 종료, 입력 차단·커서 복귀·장비 전환은 텍스트와 독립적으로 보존.
- `Client/Wheel/WheelTile.cs`: 생성자에서 TMP 라벨을 만든 뒤 `Refresh()`로 `action.Title`과 `action.Footer`를 각각 `_title.text`, `_footer.text`에 대입한다. 원형 메뉴에서 장비를 전환할 때 모든 타일 `Refresh()`가 재호출됨.
- `Client/Devices/DeviceAction.cs`: 고정 기능명·상태어·버튼 약칭의 유일한 번역 공급원. `Title`, `Footer`, `ChipTitle`은 `DeviceActionKind`와 선택 모드·장치 상태에 따라 동적으로 문자열을 조립한다. `Device.Name`은 이미 EFT 로케일 `Item.ShortName.Localized`에서 공급하므로 변경 금지.
- `Client/Devices/TacticalDevice.cs`: 장치의 모드·활성 기능·변형 선택을 결정한다. `ModePicker.cs`, `DeviceModes.cs`는 게임의 모드 데이터를 탐색·선택하므로 문자열 번역 대상이 아님. `DeviceModes.Dump`와 게임 로그는 사용자 UI가 아님.
- `Client/Inspect/InspectPanel.cs`: `Attach` → 미리보기 모델 생성 시 `OnModelBuilt` → `Rebuild`에서 장치별 행/칩, 필요시 `ALL OFF`와 잠금 안내 생성. `RefreshChips()`에서 `chip.Label.text`에 `ChipTitle` 또는 `ChipAllOff`를 대입한다. 상태 변경 및 F12 토글에서 재생성·재갱신하므로 최초 생성만 후처리하면 누락.
- `Client/Patches/InspectPatches.cs`: EFT 창 표시·닫기·미리보기 모델 재생성 시 연결하는 세 패치. UI 문구 변환을 이유로 원본 패치 또는 EFT 상태 로직을 변경하지 않음.
- `Client/UiFont.cs`: `Bender` 우선 TMP 글꼴 선택; 한국어 글리프 여부는 현재 증거만으로 확정 불가. R002에서 별도 처리·점검 필수.
- `Client/Inspect/InspectAccess.cs`, `LightStateStore.cs`, `Server/LightStateRouter.cs`, `Server/ModMetadata.cs`: 인벤토리/레이드 조건과 무기 조명 상태의 저장·실패 ID 반환을 담당. JSON 필드명/HTTP 경로/로그/프로필 데이터는 번역 비대상.
- `Tests/ModePickerTests.cs`는 선택 알고리즘 테스트. `README.md`, `LICENSE.txt`, `.slnx`, `.csproj`, `.gitignore`는 게임 표시 문자열이 아니라 원본·의존·버전 근거. 사용자가 요청한 모드 이외의 코드는 번역하지 않음.

## B-0. 번역 행 작성 전 공통 코드·실제 편집 명세

| 경로 ID | 원본 공급 → 최종 쓰기 | 애드온 로더/등록·콜백·데이터 | 보존 동작·언어 갱신·검증 | 현재 판정 |
|---|---|---|---|---|
| F12-01 | `Client/Plugin.Awake`: `Config.Bind("Wheel", "Wheel key", ..., ConfigDescriptionWheelKey)` → Configuration Manager Setting | 기존 `src/Plugin.cs`가 `ConfigManagerProfiles` 로드·`ConfigurationManagerHooks.Enable`을 호출하며, `ConfigManagerProfiles.Resolve`는 GUID/section/key/영어 원문을 비교한다. 신규 `config-ui/com.dmnv.bettertacticaldeviceshandling.json` | 설정의 `KeyboardShortcut` 값·기본 마우스 가운데 버튼·`SettingChanged`/`Update` 보존. 영어 원문, kr/kr-en 한국어 결과·재열기 확인 | **F12 데이터 작성; 정적 연결 경로 확인; 실게임 미확인** |
| F12-02 | `Client/Plugin.Awake`: `Config.Bind("Inspect window", "Show device panel", ..., ConfigDescriptionInspectPanel)` | 위 공용 ConfigManager 경로 및 같은 F12 프로필 | `bool` 기본값 true·`InspectPanel.RefreshAll()` 변경 금지 | 동일 |
| F12-03 | `Client/Plugin.Awake`: `Config.Bind("Debug", "Log device modes", ..., ConfigDescriptionLogModes)` | 위 공용 ConfigManager 경로 및 같은 F12 프로필 | `bool` 기본값 false·`DeviceModes.Scan`의 조건부 진단 로그 보존 | 동일 |
| UI-01 | `DeviceAction.Title` (Part/Variant/Power/NextMode) → `WheelTile.Refresh`: `_title.text` | **R002 구현 필요:** 대상 GUID·1.0.0 확인 후 `get_Title`의 반환 string 표시용 Postfix 또는 타일 라벨 후처리. `src/EditableProfiles.Translate(mod_id, "small_ui", source)` 사용, 전용 `translations/BetterTacticalDevicesHandling.json` 등록 예정 | 제목에 삽입된 MODE 숫자 보존; `WheelTile.Refresh` 재갱신, 장비 ON/OFF 전환, 원어 복구, 비한국어 미수정 | 번역안 보관, 현재 미연결 |
| UI-02 | `DeviceAction.Footer` → `WheelTile.Refresh`: `_footer.text` | **R002 구현 필요:** 조립 결과를 파싱할 때 `Device.Name`은 절대 건드리지 않음. 고정 상태 `ON`, `OFF` 또는 `NEXT: MODE`의 표시 부분만 정확히 교체. 번역된 전체 문자열을 다시 입력받아 중복 변환하지 않도록 원문 선택 지점 확정 | 이름·` · ` 구분자·숫자·상태 토글 보존, 무명·다른 로케일 값 미손상 | 번역안 보관, 현재 미연결 |
| UI-03 | `DeviceAction.ChipTitle` → `InspectPanel.RefreshChips`: `chip.Label.text` | **R002 구현 필요:** 반환 string만 조작하거나 `RefreshChips` 이후 대상 라벨만 처리. `VAR {n}/{m}`, `POWER M{n}` 등 동적 패턴 분리. | 장비 전환·칩별 클릭·Fika 동기화·서버 저장·상태 복구 보존 | 번역안 보관, 현재 미연결 |
| UI-04 | `InspectPanel.Rebuild`: `Text(Row(), "Take the weapon in hands to switch", ...)` → TMP; `RefreshChips`에서 `ALL OFF` | **R002 구현 필요:** 정확한 `InspectPanel.Rebuild`/`RefreshChips` 실행 경로에만 제한된 표시 후처리. 문자열 상수/버튼 로직/원본 Fika 저장 처리 불변 | 검사 창 재열기·미리보기 재생성·장비 부착·F12 변경 시 재표시, 버튼 기능 보존 | 번역안 보관, 현재 미연결 |
| UI-05 | `UiFont.Get()` → `WheelTile.CreateText`/`InspectPanel.Text` TMP_FontAsset | **R002 조사·구현 필요:** 글꼴의 한국어 지원 가능 여부를 게임 실행 없이 확정 불가. 확인된 한국어 지원 폰트만 대상 TMP 라벨에 적용 | 게임 원본 다른 텍스트/폰트 변경 금지, 숫자/영문 모델명 유지, 잘림 확인 | 보류 |

`ConfigurationManagerHooks.AfterBuildSettingList`는 `ConfigManagerProfiles.Resolve`의 결과로 표시 객체만 수정하고 `ConfigDefinition`, `.cfg`, `ConfigEntry.Value`는 건드리지 않는다. 공통 코드의 `src/EditableProfiles.Translate`는 일반 `small_ui` 데이터만 조회하며, **신규 소스의 UI에는 호출자가 없으므로 R001에서 translations 활성 파일을 만들지 않는다.** 상세 원문/번역안은 `R001-ui-translation-draft.json`에 저장. 프롬프트·스키마·인계 양식의 관련 절과 함께 R002에서 재확인한다.

## B-1/B-3. 공급원 목록과 UI 진입점의 독립 대조

| 원본 UI 진입/갱신 | 공급원·조립 방식 | 대응·미확인 |
|---|---|---|
| `DeviceWheel.Toggle` → `Build` → `WheelTile` → `Refresh` | `DeviceAction.Title` → `PartName` 4개/Variant/Power/NextMode; `Footer` → 장비 로케일명+상태/모드·분수 | UI-01·02. 스크린샷에서 영문 제목/상태 **관찰**, 현재 애드온 미연결 확정. TMP/폰트는 R002·인게임에서 검사. |
| `DeviceWheel.Apply` → `WheelTile.Refresh` | 동일 `Title/Footer` 재호출, 모드 변화 후 다시 대입 | UI-01·02. 첫 생성과 후속 갱신 모두 적용돼야 함. |
| `InspectShowPatch/PreviewBuiltPatch` → `InspectPanel.Attach/Rebuild` | `DeviceAction.ChipTitle` 선택 버튼, `LabelLockedHint`, 장비 로케일명, `ChipAllOff` | UI-03·04. 검사창의 실제 게임 결과는 스크린샷 없음. |
| `InspectPanel.OnChip` → `RefreshChips`, `RefreshAll` → `Rebuild` | 위 `ChipTitle`, `ALL OFF`, 잠금 안내 재표시 | UI-03·04. 게임 측 UI 갱신과 순서는 원본 코드에서 확인. |
| `Plugin.Awake` → `Config.Bind` → 게임 Configuration Manager | 문자열 리터럴 3 section+3 key+3 설명, 타 모드의 ConfigManager 로더는 이를 모드 GUID로 식별 | F12-01/02/03. 데이터 3행 작성. 원문 설명의 `+` 연결은 공백 포함 그대로 복원. |
| 서버 POST `LightStateStore.Save` → `LightStateRouter.Apply` | JSON ID/상태/선택 모드, 실패 ID·로그 | 표시에 직접 사용되지 않는 전송/내부값·진단 로그는 **비대상**. 서버 웹 UI는 없음. |

원본에서 문자열 공급 위치를 별도로 조사하고 게임 입력 호출 순서에서 역방향 대조했다. `ModePicker` 수치와 `DeviceModes` 진단 로그를 UI 문자열 후보로 자동 승격하지 않음. 자동 문자열 후보 추출은 `inventory.json`에 보존하며 **후보별 전체 분류/단위별 장비 분기 완성은 아직 R002/R003 보류**.

## B-4. 번역 규칙·언어별 기대 출력·원본 기능 보존

- `VIS LASER`→`가시광 레이저`; `IR LASER`→`적외선 레이저`; `TAC LIGHT`→`전술 조명`; `IR ILLUMINATOR`→`적외선 조사기`. `DeviceParts` enum, 장비 모델명, 레이드 사용 값은 원문 그대로.
- `GTL 21 · OFF`→`GTL 21 · 꺼짐`; `LA-5B/PEQ · OFF`→`LA-5B/PEQ · 꺼짐`. 이름은 원본 EFT `ShortName.Localized` 결과 그대로 보존. `ON`→`켜짐`은 **상태 출력에서만** 적용하고 조작 설정/버튼 enum에 사용하지 않음.
- `VAR 2/3`→`변형 2/3`, `POWER M2`→`전원 모드 2`, `MODE 3`→`모드 3`, `NEXT: MODE 2`→`다음: 모드 2`: 숫자·분모·분자·원본 작동 방식 보존. 이들은 UI 초안이며 **아직 게임에 적용되지 않음**.
- `ALL OFF`→`모두 끄기`; 잠금 안내 `Take the weapon in hands to switch`→`전환하려면 무기를 손에 들어야 합니다.`; 클릭/저장 정책 변경 금지.
- F12 기본 영어(`en`)는 원본 표시, `kr`·`kr-en`은 한국어 표시. UI도 같은 기대값이지만 **R001에서 미연결**. 임의 수동 영문 병기, 다른 모드에 대한 전역치환 금지.
- 기능 보존 시험 R002/R003 항목: 마우스 가운데 휠 열기/닫기, Esc·우클릭 종료, 마우스 클릭 전환, 원본 T키 보존, 레이드·은신처·보관함 무기 검사창 접근 구분, F12 검사창 토글, 미리보기 재생성, Fika·서버 저장·실패 복원, 원본 장비 이름 유지. 실제 SPT 실행 환경이 없으므로 **모두 미검증**.

## 다음 회차와 현재 상태

- **이번에 실제 수정:** `config-ui/com.dmnv.bettertacticaldeviceshandling.json` 신규 파일 1개(설정 3개, 분류 3개); 기록 및 버전 대장; 원본 참조 ZIP 보존.
- **이번에 수정하지 않음:** `src/`, `translations/`, `server-src/`, 원본 모드. 원형 메뉴와 검사창 영문은 이번 ZIP에서도 그대로 나타날 수 있으므로 **인게임 전체 지원 완료 아님**.
- **R002:** 정확한 타입·메서드·버전 가드, 애드온 등록/언어 변경/해제·폰트 처리, 연결되는 `small_ui` 프로필을 함께 구현. 임의 범용 문자열 후크 금지.
- **R003:** 원본 파일/추출 후보 재검토, 인게임 미확인 경계 유지, 가능한 C# 컴파일·회귀·schema 2 완료 검사·note 문서 재점검.
