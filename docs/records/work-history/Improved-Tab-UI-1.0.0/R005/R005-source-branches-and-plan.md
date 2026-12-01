# Improved Tab UI 1.0.0 — R005 원본 대체 표시 경로 정밀 조사 및 R006 계획

## 0. 입력·범위·실행 수준
- 사용자 원본: `Improved-Tab-UI-1.0.0.zip` (SHA-256 `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`). `Client/Plugin.cs`의 모드 버전 1.0.0, GUID `com.hj.improvedtabui`를 R004와 다시 대조.
- 누적 애드온 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-BodyCamera-1.0.0-R004-Source.zip` (SHA-256 `d8b9830dad5e6a653c320e285c5c38db3ab5c174ed12f5b9421c03e622fdc87b`). 이 파일 안의 Improved Tab UI R001~R004를 유지.
- 조사 범위: R004에서 보류한 `InventoryTabs.cs` 11개 발생 위치 및 F12 동적 설정의 이름 갱신. R004의 39개 원본 파일/498개 문자열 발생 위치 감사표를 조사 시작점으로 삼되 현재 원본의 구현 분기를 직접 다시 추적함.
- R005는 **원인 분류·계획 회차**. `src/`, `translations/`, `config-ui/`, `build/`, `server-src/`, 게임 원본 모드를 변경하지 않음.
- SPT/EFT 게임, BepInEx Configuration Manager GUI 구현, Harmony 실행 환경, C# SDK 미제공. 아래 설명은 **소스 상으로 재구성한 예상 출력**, 실제 화면 관찰 결과가 아님.

## B-0. 진입·등록·콜백·데이터·갱신·해제 (원본 및 애드온)
| 경로 | 등록 및 공급원 | 처리·소비(최종 표시 연결) | 갱신·해제 / 기존 애드온 | R005 판정 |
|---|---|---|---|---|
| ITU-05 표준·외부 탭 이름 | `Eft/InventoryTabs.cs:StableId`가 저장용 안정 ID 생성; `DisplayName(Tab,fallback)`은 EFT `LocalizedText`의 해석된 값 → TMP 라벨 → fallback 순서로 선택 | `Eft/TabRegistry.cs:GetOrCreate`에서 `InventoryTab.DisplayName` 저장. `UI/NavigatorRow.cs` 라벨, `UI/RadialMenu.cs` 제목/첫 글자, `UI/WheelEditor.cs` 라벨 소비. 게임 원본 탭 표시도 별도 소유 | `TabRegistry.RefreshNames`가 다시 이름을 읽고 `TabSettings.Rename` 호출. 외부 모드의 실제 라벨/언어 자료 부재. | 내부 이름 ID와 실제 번역 표시명을 구별; fallback 3건 **조건부 보류** |
| ITU-02 동적 F12 | `Eft/TabRegistry.GetOrCreate` → `Config/TabSettings.Visible/Key` → 원본 `Config.Bind` (`section`, 안정 ID가 key), `ConfigurationManagerAttributes.DispName` 지정 | Configuration Manager가 UI 객체를 만드는 경계는 외부 DLL. 애드온 `src/ConfigManagerProfiles.cs:ResolveImprovedTabDynamic`은 GUID, section, 영어 원문 2개, ` (mod)` 접미부를 제한해 화면 문자열만 변경 | 원본 `TabSettings.Rename`은 `ConfigEntryBase.Description.Tags[0].DispName`을 갱신. 애드온 `ConfigurationManagerHooks.AfterBuildSettingList`의 `ConditionalWeakTable`에 F12 표시 객체의 **첫 표시명 캐시** 존재. | UI 객체 재생성과 변경 감지 조건을 알 수 없어 **갱신 결과 미검증**, 결함 단정 금지 |
| ITU-03/04 언어 갱신 | `UI/QuickAccess.EnsureBar`가 `UiText.OnLanguageChanged` 구독 | 원본 `QuickAccess.OnLanguageChanged` → `TabRegistry.RefreshNames`, `LanguageChanged` 이벤트, 원본 UI 텍스트 갱신. 애드온 `ImprovedTabUiHooks`는 `kr-en` 자체 사전 fallback/탐색 제목만 처리 | 원본 언어 구독 해제 및 애드온 훅 설치/해제는 R003 정적 감사 대상. `kr→en→kr-en` 입력 실행 미실시. | 기존 코드 보존, 재검증 필요 |

## B-3. 공급원 후보→독립 출력 경로 역대조
1. `InventoryTabs.StableId`에서 Notes 키를 `"Tasks"` 안정 ID로 매핑하고, 외부 탭은 `"Mod: " + CleanKey(tab.gameObject.name)`을 생성합니다. 이 세 리터럴 가운데 `"Mod: "`, Notes의 `"Tasks"`, 빈 이름의 `"Unnamed"`만 fallback 표시명 생성에 **직접 관여할 수 있는 발생 위치**입니다. 원본 ID는 설정 저장과 탭 선택에도 사용됩니다.
2. `InventoryTabs.IsVanilla(string id)`의 `case "Overall"`, `"Gear"`, `"Health"`, `"Skills"`, `"Map"`, `"Tasks"`, `"Achievements"`, `"Prestige"`는 총 8개 분류용 비교 상수입니다. 코드가 반환하는 값은 **bool**이며 이 **리터럴 발생 위치**는 UI 출력 공급자가 아닙니다. 단, 같은 글자의 ID가 다른 경로에서 fallback으로 나타날 가능성은 배제하지 않습니다.
3. `InventoryTabs.DisplayName`은 원본 로케일 키가 제대로 로컬라이즈되어 비어 있지 않으면 그 값을 반환하고, 그렇지 않으면 TMP 라벨을 검사합니다. 두 경로 모두 비거나 사용 불가하면 `fallback`을 반환합니다. `TabRegistry`는 그 결과를 이름으로 저장하며, 탐색 창·원형 메뉴·휠 편집기에 전달합니다.
4. `TabBar.cs`의 자체 탭 배열/레이아웃 동작과 이름 변경은 구별해야 합니다. **자체 탭 바가 `InventoryTab.DisplayName`을 직접 렌더한다고 확인하지 않았으므로**, 해당 필드를 사용하지 않는 타 모드 UI까지 번역된다고 주장하지 않습니다.
5. `TabSettings.Visible/Key`는 설정 key에 `StableId`를 사용합니다. 저장 key를 한글화하면 설정 충돌·순서/단축키 손상이 생길 수 있습니다. `TabSettings.Rename`은 display metadata만 갱신하며, 애드온의 F12 정적 번역 분기와 캐시 재사용 여부는 GUI 라이브러리 실행 없이 확정할 수 없습니다.
6. 11건 중 **분류용 8건은 `non_target`**, **fallback과 연결된 3건은 `blocked`**입니다. `R005-candidate-resolution.csv`에서 원본 후보 ID/라인/원문/판정 근거를 전부 기록했습니다. 이 재분류는 실제 게임에서 표시되는 영어가 8개 줄었다는 뜻이 아닙니다.

## B-4. 입력 조건별 기대 동작·검증 방법
| 테스트 조건 | 소스로부터 예상되는 원본 표시 | 기존 번역 관점 | 검증 수준 |
|---|---|---|---|
| 바닐라 탭의 로케일 값 사용 가능 | 해석된 로케일 텍스트 사용 | 내부 ID 보존; 다른 게임 번역과 중복 치환 금지 | 코드 분기 확인, 게임 미실시 |
| 로케일 실패, TMP 이름은 사용 가능 | TMP 텍스트 `Clean(...)` 후 사용 | 외부 모드 제공 이름 유지 | 코드 분기 확인, 게임 미실시 |
| 로케일·TMP 이름 모두 없음 | `StableId` fallback 노출 **가능** | 이름 없는 UI에 대한 번역 방안은 확인된 게임 입력 후 결정 | 조건부, 인게임 미확인 |
| 외부 탭의 GameObject 이름 없음 | 안정 ID `Mod: Unnamed` | 번역이 필요한 표시 사례인지 확인 전 ID 변경 불가 | 조건부, 인게임 미확인 |
| 사용자 언어가 `kr`, `kr-en`, `en`으로 왕복 | 자체 문구·F12 명칭이 언어에 맞춰 재갱신되어야 함 | F12 객체 캐시 및 동적 `Rename` 순서 확인 필요 | 게임 미실시 |
| 외부 탭의 이름이 늦게 바뀜 | `RefreshNames`에서 새 표시명을 읽고 F12 `Rename` 호출 | Configuration Manager가 기존 객체를 재사용하는지 확인 필요 | 게임 미실시 |
| F12 메뉴 다시 열기 / 다른 모드 비활성 | 설정 메뉴가 최신 이름·원문 복원을 지켜야 함 | 훅·캐시 오류와 미호출 분기를 분리 검토 | 게임 미실시 |

## R006 구현 조건 및 제한
- 확보된 소스에서 **확정된 기능 결함이나 새 번역 누락은 아직 없음**. R006에서 원본 `StableId` 또는 `ConfigDefinition.Key`를 한국어로 바꾸지 않습니다. 외부 모드 이름을 임의 번역한 매핑도 작성하지 않습니다.
- (1) 실제 입력에서 영문 fallback을 보거나, (2) Configuration Manager에서 이름 재갱신 실패를 재현/명확히 입증한 경우에만 원본 상태 보존을 유지하면서 **애드온 UI의 최종 문자열만** 좁게 수정합니다. 적용할 실제 함수·시점과 회귀 대상을 그때 확정합니다.
- 정적 검사는 `docs/tools/test_improved_tab_r005.py`에서 원본/애드온의 분기와 후보 ID를 점검합니다. 원본 39개 파일/498개 후보와 R001~R004 검사 역시 재검증합니다.
- R007에서 실제 게임 확인해야 할 화면: F12 2개 동적 section (표시/단축키), 탐색 창, 원형 메뉴, 휠 편집기, 언어 왕복 및 외부 탭 추가/제거. 탭 선택/순서 저장/단축키/프로필 값은 변경 전후 동일해야 함.
- 미확인 입력·외부 런타임 때문에 `--require-complete` 실패를 정상적인 보류로 유지합니다. **정적 검사를 합격시키기 위해 임의의 완료 근거를 만들지 않습니다.**

## R005 누적 소스 등록부 재확인 (후속 코드 변경의 증거 갱신)
- R004 인계에서 번역 대상 41개는 당시 `src/Plugin.cs` SHA-256 `dc9917d21666663f6d08085c22899bf36a35fdcc2c0920bcf12bc6c4fad3c67b`을 등록 경로 증거로 참조했습니다. 이번 누적 소스의 다른 모드 기능 추가 후 **현재** `src/Plugin.cs` 전체 파일 해시는 `9f428125c2ee08ae3b6f4253e682c20ad4f45cc84d66a0ce8d49b3c2e7baaa11`입니다.
- 최신 `Plugin.cs`의 `Start` 실행부에서 `new ConfigManagerProfiles(addonRoot)` → `ConfigurationManagerHooks.Enable(configManagerHarmony, assemblies, configUi)` 호출을 실제 확인했습니다. 같은 소스에 `ImprovedTabUiHooks.Enable` 및 `Disable`도 유지됩니다. `ConfigurationManagerHooks.TryPatchAssembly`가 외부 Configuration Manager의 `BuildSettingList` Postfix를 등록하는 경로 역시 현재 본문에서 확인했습니다.
- **조치:** 현행 등록 경로를 확인한 41개 translated 타깃의 `route.registration.sha256`만 최신 파일 해시로 재증거화했습니다. 원본 번역/코드/JSON 값을 수정하지 않았으며, 이 검토만으로 런타임 훅 호출이 성공했다고 판정하지 않습니다.
