# Improved Tab UI 1.0.0 — R002 구현 전 원본·출력·로더 대조

## A. 입력 및 범위
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R001-Source.zip` (R001 고정 설정과 전체 기존 애드온 보존).
- 원본: `Improved-Tab-UI-1.0.0.zip`의 `Client/Plugin.cs` (`com.hj.improvedtabui`, `1.0.0`), `Client/Config/TabSettings.cs`, `Client/Eft/InventoryTabs.cs`, `Client/Eft/TabRegistry.cs`.
- 이번 회차: 동적 F12 탭 표시/단축키 *설명* 2종 및 외부 탭의 표시용 `(mod)` 꼬리표. 내부 키와 다른 모드 탭의 실제 이름을 번역하지 않음. R003 자체 UI 제목·언어 선택은 보류.
- 작업 시작 전 `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md` 2-5/J절, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, 인계 양식, 검사 안내를 현재 ZIP에서 다시 확인함.

## B-0. 정확한 등록·콜백·필드 및 변경 경계
|후보|원본 생성·소비|애드온 실제 경로|B-4 규칙과 수정 지점|보존·시험|
|---|---|---|---|---|
| ITU-R002-VIS | `TabRegistry.GetOrCreate` → `TabSettings.Visible(string id,string name,int order)` → `_config.Bind(_visibilitySection,id,true,Named("Shows this tab on the tab bar.",id,name,order))` → `ConfigurationManagerAttributes.DispName=Label(id,name)` | `src/ConfigurationManagerHooks.cs::AfterBuildSettingList` → `InspectSetting` → `src/ConfigManagerProfiles.cs::Resolve` → `Category/DispName/Description` 표시 속성 | 정확한 GUID, `2. Tab Visibility`, description source, 모드 자체의 탭 ID 및 display label 형태를 모두 제한하는 동적 처리. `config-ui/com.hj.improvedtabui.json` 기존 채널의 `dynamic_tab_rules`에 원문·설명을 저장 | ConfigDefinition.Key `id`, Visible.Value, Changed 이벤트 및 원본 탭 선택을 건드리지 않음. 한국어 UI 설명, 영어 복원, 타 GUID/section/desc 불일치 원문 유지. |
| ITU-R002-KEY | `TabRegistry.GetOrCreate` → `TabSettings.Key(string id,string name,int order)` → `_config.Bind(_keysSection,id,KeyboardShortcut.Empty,Named("Opens this tab. Empty = no key.",id,name,order))` | 위와 같은 F12 표시 객체 경로 | 정확한 GUID, `3. Tab Keys`, description source, 원본 dynamic label 형태 검사. 설정 설명과 외부 모드 꼬리표만 표시값 교체 | 키 결합, KeyboardShortcut, KeysChanged 이벤트, 탭 저장값 불변. |
| ITU-R002-RENAME | `TabRegistry.RefreshNames` → `TabSettings.Rename` → `SetName` → `entry.Description.Tags[0].DispName=Label(id,name)` | F12 재생성 시 `BuildSettingList`가 새로운 표기를 읽는지 확인 대상; 애드온은 기존 표시 객체의 `OriginalDisplayState` 캐시를 사용 | 원본 label 구성: `InventoryTabs.IsVanilla(id)?name:name+" (mod)"`; 원본 label 접미사만 한글화 가능. 탭 이름 본문은 그대로 유지 | 같은 탭의 표시명 변경, 다시 열기, kr↔en↔kr-en 및 변경 없는 내부 ID를 테스트해야 함. 실제 F12 재생성 여부는 게임 미확인. |

## B-3. 독립 조사와 차집합
- **공급원에서 시작:** 원본 `TabSettings.cs`의 `Visible/Key` 두 Bind 원문, `Named/Label/SetName`의 표시명 조립, `Plugin.cs` 두 section 상수, `InventoryTabs.StableId/IsVanilla`의 내부 ID 문법을 조사.
- **출력에서 시작:** `TabRegistry.GetOrCreate` 탭 인스턴스 등록 → `Visible/Key` 호출 → BepInEx config description tags → F12 매니저의 setting 객체 (`DispName/Description/Category`) → `ConfigurationManagerHooks.AfterBuildSettingList`의 표시 전용 대입과 언어 복원을 확인. `TabRegistry.RefreshNames` 및 F12 재오픈 흐름은 독립 갱신 경로로 기록.
- **차집합:** 원본 동적 설정 2종은 고정 18개 JSON entry가 지원하지 않는 가변 `key=id`를 사용함. 기존 category 번역은 동적 설정에도 적용 가능하나 설명과 `(mod)` 꼬리표는 미지원. 표시명에는 언어가 바뀌는 기본 게임 이름/타 모드 이름이 혼합되므로 이름 전체는 번역하지 않음. 실제 F12 렌더링 및 Rename 후 즉시 갱신은 게임 자료 미제공으로 미검증.

## B-4. 규칙·예상 출력 및 제외
- UI/F12 `kr`,`kr-en`에는 한국어 본문만, `en`에는 원문. 아이템 이름·설명 병기 규칙을 F12에 적용하지 않음.
- `id=Gear`, name=`GEAR`, visible: `GEAR`/`탭 바에 이 탭을 표시합니다.` (kr); `GEAR`/`Shows this tab on the tab bar.` (en). 이름은 게임 로케일 소유이므로 손대지 않음.
- `id=Mod: CustomTab`, name=`CUSTOM`, key: `CUSTOM (모드)`/`이 탭을 엽니다. 비워 두면 단축키를 사용하지 않습니다.` (kr), `CUSTOM (mod)`/`Opens this tab. Empty = no key.` (en). 표시 전용 접미사만 변경.
- 타 플러그인 GUID, 다른 section, 설명 원문 변경, 이 모드의 고정 설정 키, 무관한 ID, 비정상 라벨의 경우 동적 번역 금지. category 독립 처리 및 기존 항목 매칭은 변경 금지.
- 실제 검증 대상: F12 목록 최초 생성/재시작/재열기, 동적 탭 추가/삭제/이름 변경, key 설정·visibility 저장 및 언어 왕복. 이번 환경에서 실제 게임은 실행 불가. 정적 분기 검사와 C# 계약 테스트 코드를 추가하되 실행 여부를 별도 보고.
