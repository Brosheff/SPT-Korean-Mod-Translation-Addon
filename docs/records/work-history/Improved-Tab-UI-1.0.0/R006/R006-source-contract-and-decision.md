# Improved Tab UI 1.0.0 — R006 원본·동적 UI 연결 재검토 및 구현 판정

## 0. 누적 입력·결정 범위
- 현행 누적 입력: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R005-Source.zip`; 원본: `Improved-Tab-UI-1.0.0.zip`, SHA-256 `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`.
- 해당 버전의 원본 39개 파일과 `Client/Plugin.cs`에 선언된 GUID `com.hj.improvedtabui` 및 1.0.0을 확인함. R001~R005의 소스 근거를 현재 누적 소스에서 다시 읽었음.
- 사용자 요청에 따라 R005 계획의 **R006 구현 회차**를 실시. 확정되지 않은 UI 결함에 대해서는 저장 ID를 번역하거나 훅을 확대하지 않는다.
- 원본 EFT 게임 및 BepInEx Configuration Manager 설치 DLL은 제공되지 않았으며, 실제 설정 화면 객체 재사용·갱신 타이밍, 플러그인 로드 우선순위, Unity TMP 글꼴·UI 이벤트는 **실행으로 확인하지 못함**.

## B-0. 기능별 입력→결과 경로 및 원본 보존 조건
| 표시/기능 경로 | 원본 공급·호출 | 애드온 소비·적용 | 실행 관찰의 첫 미확인 지점 | 원본 기능 보존 |
|---|---|---|---|---|
| 탭 자체 표시 이름 | `Eft/InventoryTabs.cs:DisplayName`은 로케일 값 유효 시 선택 → TMP 라벨 → `StableId` fallback | 기존 번역 훅은 내부 ID가 아닌 F12 옵션 표시명 접미부를 제한하여 변경; 게임/외부 모드가 제공한 표시명 전체를 치환하지 않음 | 게임/타 모드 실제 로케일과 TMP 라벨 입력이 미제공 | `StableId`, 저장 순서, 탭 선택 키 불변 |
| 탐색 창/휠/원형 메뉴 | `Eft/TabRegistry.cs:GetOrCreate`/`RefreshNames`에서 `DisplayName` 보관 → `UI/NavigatorRow.cs`, `UI/WheelEditor.cs`, `UI/RadialMenu.cs`의 출력 | 기존 R003 자체 문구/탐색 창 고정 제목 번역만 유지 | 실제 화면 렌더, 폰트, 늦은 라벨 변경 미시험 | 원래 탭 구조·버튼·정렬/드래그 불변 |
| 동적 F12 두 섹션 | `Config/TabSettings.cs:Visible/Key`가 `_config.Bind(section,id,...)` 및 `Named/Label` 공급 | `config-ui/com.hj.improvedtabui.json` 동적 규칙 2건 → `ConfigManagerProfiles.ResolveImprovedTabDynamic` → `ConfigurationManagerHooks.AfterBuildSettingList` | 외부 Configuration Manager의 `_allSettings` 객체 생성·재사용 동작 미확인 | ConfigDefinition.Key, 값, 단축키 불변 |
| F12 이름 재갱신 | `UI/QuickAccess.cs` 언어 이벤트 → `TabRegistry.RefreshNames` → `TabSettings.Rename`가 설정 `Description.Tags[0].DispName` 갱신 | `ConfigurationManagerHooks`는 F12 표시 객체별 `OriginalDisplayState`를 `ConditionalWeakTable`에 최초 캐시, 한국어 적용/비한국어 복원, 언어 전환 때 `BuildSettingList` 호출 | 재생성된 UI 객체와 캐시된 동일 객체 중 무엇이 실제 설치 DLL에서 사용되는지 미확인 | 원본 메타데이터와 사용자 cfg 값 수정하지 않음 |

## B-3. 소스 공급원과 출력 지점의 역추적
1. `StableId`는 바닐라 탭은 enum 이름(`Notes`만 `Tasks`)으로, 외부 탭은 `Mod: `+`CleanKey(GameObject.name)`으로 만든다. 내부 저장 키와 사용자용 이름이 동일하지 않을 수 있으므로 저장 키를 출력 번역에 그대로 사용하면 안 된다.
2. `DisplayName`이 정상 로케일을 찾으면 로케일 문자열을, 그렇지 않으면 TMP 라벨을, 둘 다 비어 있으면 안정 ID를 반환한다. `TabRegistry.RefreshNames`는 실제 표시명을 다시 계산하고 F12 메타데이터로 전달한다. `NavigatorRow`의 `_name.text`, `WheelEditor`, `RadialMenu` 소비까지 원본 코드로 재확인했다.
3. 11개 원본 발생 위치 중 R005에서 `IsVanilla`의 `switch` 상수 8건을 `non_target`으로 분리한 근거가 유지된다. 조건부 3개(`Mod: `, `Tasks`, `Unnamed`)는 실제 게임에서 fallback으로 보일지 알 수 없어 보류한다. 게임에서 English fallback 출력이 확인되지 않았고, 직접 표시값만 안전하게 가로챌 정확한 설치 환경 경로가 결정되지 않아 새 번역을 만들지 않는다.
4. F12 두 종류의 원본 문장은 각각 `Shows this tab on the tab bar.`와 `Opens this tab. Empty = no key.`이고, 애드온 JSON 동적 규칙의 Section·source_description·` (mod)` 접미부가 정확히 일치한다. 연결 코드는 GUID·section·원문·안정 ID를 모두 검사한 후 UI용 설명과 접미부를 선택한다. `ConfigEntry.Value`와 `Definition.Key`를 치환하지 않는다.
5. 현재 `ConfigurationManagerHooks.AfterBuildSettingList`는 각 GUI 표시 객체의 원문 속성을 `ConditionalWeakTable`에 캡처하여 이후 언어 전환에서 재사용한다. 반면 원본의 `TabSettings.Rename`은 원본 ConfigEntry 메타데이터를 갱신한다. **같은 표시 객체가 재사용되면서 그 메타데이터의 새 이름이 자동 반영되지 않는 환경**에서만 이전 이름을 재생할 위험이 있다. 첨부된 자료에는 해당 외부 DLL의 실제 객체 생성·갱신 구현이나 사용자 화면이 없으므로 이 조건의 충족을 확인할 수 없다. 따라서 실제 결함으로 단정할 수 없다.

## B-4. 소스 조건별 기대 출력·확정/미확정
| 입력 상태 | 소스 상 기대 동작 | R006 판단 |
|---|---|---|
| 한국어 로케일 탭 이름 유효 | 그 번역된 게임/외부모드 이름 그대로 전달 | 소스 분기 확인, 실제 출력 미확인 |
| 로케일 무효·TMP 라벨 유효 | TMP를 정리해 이름으로 사용 | 소스 분기 확인, 실제 출력 미확인 |
| 두 표시 경로 모두 비어 있음 | 안정 ID가 사용자용 표시명으로 전파될 수 있음 | 조건부 보류 3건 유지 |
| F12 동적 옵션 한국어 모드 | 원본 탭 이름 유지, ` (mod)`→` (모드)`와 두 한국어 설명 적용 | 코드·JSON 구조 확인, 실제 표시 미확인 |
| F12 영어 모드 | 원본 영어 설명·접미부·이름 복원 | 코드 복원 경로 확인, 실제 언어 왕복 미확인 |
| 탭 표시명 늦은 변경 + 동일 UI 객체 재사용 | 최초 캐시된 이름을 표시할 가능성 | **미확인 위험**, 실제 객체 생명주기 확인 필요 |
| 탭 표시명 늦은 변경 + 새 UI 객체 생성 | 새 원문을 캡처할 수 있음 | **미확인 위험 반대 분기**, 실제 객체 생명주기 확인 필요 |

## 수정 판단
- **확정된 새 번역 누락: 0건**, **확정된 F12 재갱신 기능 결함: 0건** (게임 재현/라이브러리 구현 확인이 없으므로 부재를 증명한 것은 아님).
- `src/`, `server-src/`, `config-ui/`, `translations/`, `build/`, `note/`, 업스트림 원본 소스는 **변경하지 않음**. 원본의 번역 전용 값이나 설정 키에 손대는 추측성 패치는 기능 손상 위험이 있어 만들지 않음.
- 이번 회차의 실제 추가물: 위 R006 정적 호출 경로 조사/판정, `docs/tools/test_improved_tab_r006.py` 독립 원본 경계 검사, 인계/검증 기록. 원본 훅의 동작을 재현하는 테스트가 아니라 **향후 원본이나 애드온 계약이 바뀌면 검출**하는 정적 회귀 검사이다.
- 남은 R007 또는 게임 검증 단계: 실행 중인 Configuration Manager DLL 버전·`BuildSettingList`의 객체 수명과 `TabSettings.Rename` 갱신 순서, F12 재열기 및 영어/한국어/한영병기 왕복, 동적 탭 추가·제거, 외부 탭 fallback의 실제 화면 출력, 탭 선택·단축키·순서 저장 회귀.

## 버전·문서 동기화
- `config-ui/com.hj.improvedtabui.json`과 `translations/ImprovedTabUI.json`은 모두 모드 원본 1.0.0, GUID `com.hj.improvedtabui`를 유지한다.
- 버전 근거 CSV의 두 행(F12, 일반 번역)은 사용자가 제공한 동일 원본 ZIP SHA-256과 1.0.0을 기록하고 있으며, 버전 대장에서도 해당 원본을 조회했다. **대상 2 / 근거 일치 2 / 불일치 0 / 미확인 0**. 이 판정은 C# 빌드·실제 동작까지 확인했다는 뜻이 아니다.
- 현행 문서 규칙 변경 사항 없음. 순수 조사/보류 증거 추가이므로 공개 `note/update.md`의 신규 배포 변경점 없음.

## 실제 검증 한계
- 이번 회차는 원본 코드와 현재 애드온의 표시 경로 정적 재분석 및 명시적인 회귀 검증이다. 498개 자동 추출 문자열을 게임 화면 498개로 간주하거나 21개 blocked 후보를 모두 미번역으로 해석하지 않는다.
- 누적 스키마 2의 현재 상태는 `translated 41`, `non_target 436`, `blocked 21`을 보존한다. 미확인 21건의 구성은 R005 문서를 참조한다. 완료 강제 검사는 이 보류 상태를 이유로 실패해야 한다.
- C# 실제 컴파일·설치용 패키징·SPT 인게임 실행·Harmony 실제 설치·Unity TMP 글꼴 렌더링은 **미실시**. 코드 경로를 확인했으나 화면 표시와 기능 보존의 최종 판단은 할 수 없다.
