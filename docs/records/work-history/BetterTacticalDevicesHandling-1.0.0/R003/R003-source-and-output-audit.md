# Better Tactical Devices Handling 1.0.0 — R003 원본 문자열 78건 역감사 및 회귀 검증

## A. 조사·수정 범위 및 원본 증거

- 최신 기준: 사용자 제공 SPT Korean Addon **R002 누적본**, 원본 `BetterTacticalDevicesHandling-master.zip`(SHA-256 `d1045febe534bb24a4f10bf9e5f81574167b53e19699bc6d349e48f82d48ee18`), 이전 인계 `R002/handoff.json`.
- `docs/AGENTS.md` 및 현행 절차·번역 지침·원문 형식·검증 안내를 확인한 후 `Client/`, `Server/`, `Tests/`, 프로젝트/README 등 **22개 원본 파일**, 독립 추출 후보 **78건**을 조사. 파일별 결과 `R003-file-review.md`, 후보별 원문·경로·사유 `R003-78-candidates.csv`.
- R003 단계에서 **애드온 실행 소스, 기존 번역 22개, F12 3개, 원본 장비 제어·저장값은 수정하지 않음**. R002에 작성된 훅이 실제 실행되는지는 아직 미확인.

## B-0. 코드 개입 경로와 기능 보존 기준

1. 등록: 애드온 `src/Plugin.cs`가 고유 Harmony 소유자에서 `BetterTacticalDevicesHandlingUiHooks.Enable`을 호출하고, 언어 변경에 `RefreshLanguage`, 종료에 `Disable`과 `UnpatchSelf`를 호출. 어셈블리 `BetterTacticalDevicesHandling.Client`, GUID `com.dmnv.bettertacticaldeviceshandling`, 버전 `1.0.0`으로 제한.
2. 데이터: `translations/BetterTacticalDevicesHandling.json`의 `small_ui` 22행(정적 18·동적 템플릿 4). `config-ui/com.dmnv.bettertacticaldeviceshandling.json`의 F12 원문 키·설명/분류.
3. 원문/출력: `Client/Devices/DeviceAction.cs`에서 `Title`, `ChipTitle`, `Footer` 생성 → `Client/Wheel/WheelTile.cs:Refresh` / `Client/Inspect/InspectPanel.cs:RefreshChips`에서 TextMeshProUGUI에 대입. `InspectPanel.Rebuild`에서는 별도 `ALL OFF`, 무기 소지 안내 생성.
4. R002 훅이 바꾸는 것은 위 **완성된 TMP 텍스트**뿐. 장비의 모드 전환 `ModePicker`, `LightsState`, `InspectAccess`, 서버의 `LightStateRouter`, UI 버튼 연결·키바인딩·메뉴 닫기·원본 장비명은 변경하지 않음. 글꼴 fallback과 언어 전환은 R002 정적 설계가 있으며 실제 Unity 확인 전까지 미확인.

## B-3. 독립된 화면 출력 경로 조사

| 플레이어 화면/이벤트 | 원본 최종 할당 | 원문 공급원/반복 조건 | R002 훅이 관찰하는 지점 |
|---|---|---|---|
| 레이드 중 전술 장비 휠 최초 생성 | `WheelTile.Refresh`의 `_title.text = action.Title`, `_footer.text = action.Footer` | `DeviceAction.AddFor` → 기능 유형/ON·OFF·선택 모드. 생성 시 `Refresh()` | `AfterWheelRefresh` Postfix, `_title`·`_footer` |
| 장비 ON/OFF 및 모드 변경 후 | `DeviceWheel.Apply`가 타일의 `Refresh` 재호출 | 이전 기능명이 아니라 현재 `DeviceAction` 상태 재조회 | 동일 Postfix 재적용 |
| 무기 검사 창 최초 생성/장비 변경 | `InspectPanel.RefreshChips`의 `chip.Label.text = chip.Action?.ChipTitle ?? ChipAllOff` | `InspectPanel.Rebuild`, `AddChip`, `RefreshChips` 및 재진입 | `AfterChipRefresh` Postfix, `_chips[*].Label` |
| 무기 소지 조건을 충족하지 않는 검사 창 | `InspectPanel.Rebuild`의 `Text(Row(), LabelLockedHint, ...)` | `InspectAccess.Locked`일 때만 나타남 | `AfterPanelRebuild` Postfix가 해당 패널의 정확 원문 TMP만 찾아 수정 |
| BepInEx Configuration Manager F12 | `Client/Plugin.Awake`의 `Config.Bind` 3개 | 섹션 3개, 이름 3개, 최종 설명 3개 | 기존 공용 `ConfigurationManagerHooks/ConfigManagerProfiles.Resolve` |
| 클라이언트/서버 로그·프로토콜 | `Log.LogInfo/Error`, HTTP JSON 및 서버 `logger.Warning` | 사용자 화면이 아닌 로그/프로필 직렬화 | UI 훅 적용 대상이 아니며 번역 금지 |

원본 코드는 자동 후보의 문자열 공급원만 보면 누락되는 **직접 출력 지점 3곳**과 재갱신 조건을 별개로 확인했습니다. 단순한 정적 호출 대조이며 Harmony 실제 패치/렌더 성공은 아닙니다.

## B-4. 후보 분류 및 언어별 의미/템플릿 대응

- 자동 추출 후보 **78건**: 원문 자체가 번역 행에 연결된 **27건**(직접 UI 19건, F12 분류/이름/단일 설명 8건), **비대상/독립 번역 불필요 51건**. 51건에는 *완성 UI가 번역되는 조립 단편 10건*과 실제 내부 식별자·서버 키·로그·메타데이터 41건이 포함됩니다. 이 51건을 실제 미번역 51건이라고 주장하지 않습니다.
- 동적으로 조립되는 4개의 완성 문자열은 **별도 원문 리터럴 후보가 아니며** 화면에 대입되는 최종값에서 `MODE {number}` → `모드 {number}`, `VAR {current}/{count}` → `변형 {current}/{count}`, `POWER M{number}` → `전원 모드 {number}`, `NEXT: MODE {number}` → `다음: 모드 {number}` 템플릿으로 처리됩니다. `DeviceAction.cs`의 후보 9·17·21~25를 통째로 번역하지 않습니다.
- `DeviceAction.Footer`: `GTL 21 · OFF` → `GTL 21 · 꺼짐`; `LA-5B/PEQ · ON` → `LA-5B/PEQ · 켜짐`. 상태 접미부만 수정. 장비 모델명, 가운데 점과 변형 분수 `2/3`은 유지됩니다.
- `Client/Plugin.cs`의 후보 **53 + 54**는 하나의 F12 `ConfigDescriptionWheelKey` 상수로 C# 컴파일 시 결합됩니다. 각각을 데이터 원문으로 취급하면 오히려 설정 매칭이 실패합니다. F12 프로필의 `/entries/0/source_description`은 결합한 전체 문자열을 사용하며 R001 검사가 이를 대조합니다.
- 영어 및 비한국어 로케일에는 원문 복구, 한국어/한영병기에는 번역을 시도하도록 R002 훅에 설계되어 있습니다. 설치 게임의 글꼴에 글리프가 없으면 원문으로 되돌리게 설계했으나 Unity 실제 표시는 아직 미확인입니다.
- 분류 세부와 각 후보 출처·개별 사유는 `R003-78-candidates.csv`에서 **ID를 보존**하여 기록했습니다.

## R003 문서 근거 정합성 보완

R002 누적본은 근거 CSV에 일반 번역/F12 두 프로필의 원본 1.0.0 레코드가 존재했지만 버전 관리 대장의 해당 프로필 표에는 두 행이 빠져 있었습니다. R003 Schema 2 버전 대조 검사에서 `version ledger mismatch`를 재현했고, 기존 CSV·번역 본문·버전 수치를 변경하지 않고 대장의 **일반 번역 표 1행과 F12 표 1행만 추가**했습니다.

## 검증 한계와 남은 실제 확인

- 자동 추출기는 전체 C# AST 파서가 아닙니다. 78건을 감사했다고 모든 실행 시 UI 경로를 자동으로 보장하지 않으며, 레이드·검사 창의 실제 출력은 따로 확인해야 합니다.
- C# 컴파일러(`dotnet/csc/mcs`)를 현재 환경에서 확인하지 못했습니다. SPT 4.1.6 런타임, BepInEx/Harmony 실제 패치, 한국어 TMP 글꼴, 텍스트 폭·줄바꿈, 버튼 선택, Fika/서버 저장 동작은 **미검증**입니다.
- 정적 역대조에서 추가 확정된 번역 누락은 **0건**이며, R003에서 번역·런타임 소스 수정을 하지 않는 결정의 근거입니다. 이는 인게임 완전 성공을 의미하지 않습니다.
- 실제 검증이 필요한 항목: 한국어·한영병기·영어 왕복, `VIS LASER/TAC LIGHT/IR ILLUMINATOR/IR LASER` 및 `OFF`의 최초 출력, 모드 변경 후 재출력, `ALL OFF`/잠금 안내, 글꼴 표시, 장비 이름 보존, 키·클릭·서버 저장 기능 보존.

## 검증 실행 기록

`R003-verification.md`에 실행한 정확한 명령과 성공/실패/미실시 범위를 별도로 기록합니다. 이전 R002의 78개 인계 blocked는 이 회차의 정밀 감사 결과로 갱신하되, 실제 빌드·게임 결과는 별도 `not_run`으로 유지합니다.
