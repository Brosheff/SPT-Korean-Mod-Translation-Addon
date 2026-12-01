# Improved Tab UI 1.0.0 — R004 원본 기능→출력 및 공급원→소비 독립 역감사

## 기준과 방법
- 원본: `Improved-Tab-UI-1.0.0.zip`, SHA-256 `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`. 원본 `Client/Plugin.cs`에서 버전·GUID를 확인함.
- 누적 기준: R003 소스 ZIP, SHA-256 `c116c70885201685553ec7ca3f96263fa62388afdb0ac35fd424e728f3330c91`.
- 조사 시작은 원본 `Client/Plugin.cs`의 설정 등록, `QuickAccess` 화면 진입, `TabBar.Prepare`, `NavigatorWindow.Create`, `WheelEditor.Create`, `RadialMenu.Show`임. **기존 JSON 목록에서만 시작하지 않음**.
- 39개 원본 파일의 SHA-256과 보수적 리터럴 후보 498건은 원본 ZIP 재추출 목록과 대조함. 경로·원문·개별 판정은 `R004-candidate-audit.csv`, 파일 조사 목록은 `R004-file-audit.csv`. C# 리터럴 후보는 화면 문구 수가 아님.
- R004에서는 소스 코드의 경로 추적만 수행. EFT/UI/Harmony의 실제 로드, 원본 모드가 타 모드와 함께 만드는 탭 이름·글꼴, 런타임 언어 선택은 게임 스냅샷이 없어 미확인.

## B-0/B-3. 출력 진입에서 시작한 조사와 원문 공급원 대응

| 경로 ID | 원본 출력 조사(실제 소비 함수) | 원본 공급원 조사 | R003까지 애드온 연결·판정 |
|---|---|---|---|
| ITU-01 F12 고정 | `Plugin.Awake` → `Config.Bind` 18개, 4개의 section → BepInEx Configuration Manager (외부) | `Plugin.cs` 18개의 키·표시명·설명, 4개의 section 상수 | `config-ui/com.hj.improvedtabui.json` 18개 `entries`·4개 `categories` → `ConfigManagerProfiles.Resolve` → `ConfigurationManagerHooks.AfterBuildSettingList`; 정적 원문 일치, 인게임 미검증 |
| ITU-02 F12 탭별 | `TabRegistry.GetOrCreate` → `TabSettings.Visible/Key` → `Config.Bind` → BepInEx F12; 이름 변경 시 `TabRegistry.RefreshNames` → `TabSettings.Rename/SetName` | `TabSettings.cs` 설명 2개와 `Label(id, name)`의 ` (mod)` 접미부; `InventoryTabs.StableId/IsVanilla`로 내부 key 공급 | `config-ui/...json`의 `dynamic_tab_rules` 2개, `ConfigManagerProfiles.ResolveImprovedTabDynamic`. GUID/section/description/ID 형식 제한, 설정값 불변. 외부 Configuration Manager가 재생성·언어 전환시 최신 이름을 표시하는지는 게임 미확인 |
| ITU-03 자체 언어 15개 | `QuickAccess.EnsureBar` → `UiText.OnLanguageChanged` → `NavigatorWindow.ApplyLanguage`/`WheelEditor.ApplyLanguage`/`OptionToggle.ApplyLanguage`; `RadialMenu`, `NavigatorRow` 툴팁도 `UiText.Get` 소비 | `UiText.Languages` 17개 언어, 각각 15개; `Get(int)`의 문화 코드 fallback. `kr` 있음, `kr-en` 없음 | `src/ImprovedTabUiHooks.cs`의 `AfterGet`: 원본 결과가 동일한 영어 항목이며 부모 `kr-en`이면 원본 한국어 항목 선택. 한국어 사전 중복 작성 없음. Harmony 및 실제 렌더 미검증 |
| ITU-04 고정 제목 | `NavigatorWindow.Create` → `BuildHeader` → `UiHelpers.Label(...,"TAB NAVIGATOR",...)`; `OnLanguageChanged` → `ApplyLanguage`는 제목을 갱신하지 않음 | `NavigatorWindow.cs` 한 번 생성되는 직접 영어 제목 | `translations/ImprovedTabUI.json` `small_ui` 한 행을 `ImprovedTabUiHooks.AfterHeader`가 생성/갱신 두 시점에 제한 적용. 대상 TMP 렌더 미검증 |
| ITU-05 탭 이름 | `TabBar`, `NavigatorRow`, `WheelEditor`, `RadialMenu`에서 `.DisplayName` 표시 | `InventoryTabs.DisplayName`은 게임 `LocalizedText`나 탭 TMP 라벨을 우선하고, 없으면 `StableId` 기반 fallback을 사용. `TabOwners.Resolve`의 플러그인 소유자 이름도 별도 공급 | 게임·다른 모드의 텍스트와 내부 저장 ID를 변경하지 않음. `Mod: `, `Unnamed`, 바닐라 enum ID 등 원본 후보 11곳에서 fallback 노출 가능성은 외부 입력·실제 UI 값 부족으로 **보류**. 내부 ID를 번역하여 해결하지 않음 |
| ITU-06 키 표시 | `TabKeyButton.ApplyKey`, `TabLabel`, `NavigatorRow.Update` → UI key label | `UiInput.KeyText/Name`의 `Ctrl/Alt/Shift/MMB/M4/M5`·`+`, 게임 KeyCode 이름 | 조작 식별에 쓰는 단축키 표기는 원문 유지. 별도 일반 텍스트 번역 대상으로 두지 않음 |
| ITU-07 계수·컨트롤 | `NavigatorWindow.UpdateCount` 가시 수/전체 수, `WheelEditor` 페이지, 닫기 X/증감 +/- | 숫자 `ToString`, ` / `, UI 전용 부호, `<color>` 태그 | 수치/리치텍스트/기호 보존. 독립 영문 문장이 아님 |
| ITU-08 경고 로그 | `QuickAccess.OpenRadial`, `TabBar.Prepare`, `UiButton.UseGameStyle`, Harmony patches → `TabLog` 또는 `Plugin.Log` | 영어 로그 메시지/키 | 게임 알림·TMP/툴팁에 전달하지 않고 로거를 호출. 이번 게임 UI 한글화 범위에서 비대상. 게임 외 로그 번역을 했다고 주장하지 않음 |
| ITU-09 구조/컨트롤 | `InventoryTabs.StableId`, `TabRegistry.SavedOrder`, `WheelLayout` 직렬화, Reflection 패치, UI Rect 생성 | `Mod: `, `_tabs`, `Header`, `Text`, `Page`, `Mouse X`, enum·객체 이름, 구분자 | 동작·파일·데이터 키이므로 번역하면 안 됨. fallback 표시 가능성은 ITU-05로 별도 보류 |

## B-4. 규칙별 기대 출력과 실제 확인 수준
- 한글 `kr`, 한영병기 `kr-en`의 F12와 일반 UI: 번역 **본문만**; 아이템용 원문 병기·출처 접미부 미적용. 영어 `en`/다른 언어에서는 원본 표시 보존. R001~R003 소스 로더와 JSON을 대조했지만 게임 출력값은 확보하지 못함.
- 고정 F12: 원본 section/key/description과 JSON source 18×2+4개 조합 대조; 40개의 서로 다른 **리터럴 발생 위치**가 등록과 이어짐. 실제 Configuration Manager의 최종 GUIContent는 게임 미확인.
- 동적 F12: 화면에 표시되는 설명 두 개와 모드 탭의 접미부를 교체하고 stable ID, ConfigEntry.Value, 실제 단축키는 불변. R002 원본·애드온 조건의 정적 테스트만 시행.
- 원본 `UiText.Get`의 한국어 15개는 새 번역문이 아니라 **원본 모드에 이미 존재하는 문구**임. R003은 `kr-en` fallback만 수정. 텍스트 요소의 글꼴 지원·동적 언어 변경 확인은 미실시.
- 단일 하드코딩 제목 `TAB NAVIGATOR`는 `탭 탐색 창`으로 선택되도록 제한된 훅·JSON 존재. TMP 객체 및 `BuildHeader`/`ApplyLanguage` 실제 Postfix는 미실행.
- Ctrl/Alt/Shift·페이지 숫자·표시 기호·외부 모드 탭 이름·설정 ID는 조작과 저장을 유지하기 위해 변경하지 않음.

## 직접 조사·현재 경계
- 이번 원본은 C# 35개, 소스 프로젝트/솔루션, `.gitignore` 및 라이선스의 39개 실제 파일로 구성. 관련 실행 의존 EFT/SPT DLL과 Unity 게임 UI는 이번 원본 ZIP 안에 없음.
- 발견한 영어 로그는 실제 `TabLog.WarnOnce`/`TabLog.Warn` 호출문을 다시 확인하였으며 원형 메뉴 팝업이나 게임 알림으로 분류하지 않음.
- 자동 수집 후보에는 이미 한국어·다른 언어 240건, 원문 영어의 내장 사전 15건, 리터럴이 아닌 외부 공급식·동적 이름·직렬화 부호가 공존함. 문자열 후보 건수와 실제 UI 문구 수를 혼동하지 않음.
- `TabRegistry.RefreshNames`, `UiText.Get`, `NavigatorWindow.ApplyLanguage`의 언어 왕복은 원본 및 연결 코드에서 경로만 확인. 실제 화면·모드 탭 설치 상태가 없는 이상 성공으로 판정하지 않음.
- 보류: (1) 외부 라벨을 찾지 못할 때 `StableId` fallback이 UI에 출력되는지, (2) F12 매니저 동적 이름 변경/재오픈, (3) 실제 C# 빌드 및 SPT UI/기능 회귀. 이 증거가 없는 상태에서 추가 게임 데이터나 원본 DLL을 임의 수정하지 않음.
