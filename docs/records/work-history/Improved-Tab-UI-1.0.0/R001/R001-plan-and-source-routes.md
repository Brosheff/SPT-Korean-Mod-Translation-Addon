# Improved Tab UI 1.0.0 — R001 사전 경로/규칙 대조

## A. 작업 기준·범위
- 애드온 누적 원본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-RoN-Shields-0.5.0-R004-Source.zip`; 제공된 원본을 새 작업 공간에 추출함
- 대상 원본: `Improved-Tab-UI-1.0.0.zip` 내부 `Improved-Tab-UI-1.0.0/Client`.
- 원본 `Client/Plugin.cs`: `BepInPlugin(PluginGuid, PluginName, PluginVersion)`, `PluginGuid=com.hj.improvedtabui`, `PluginVersion=1.0.0` (배포 ZIP 파일명과 일치, 인게임 미검증)
- 작업 단계: F12 고정 18개, 분류 4개 **데이터만** 추가. `TabSettings.Visible/Key`의 동적 탭 설정, `NavigatorWindow.BuildHeader`의 자체 제목, `UiText` 언어 선택은 후속 단계. 원본 모드 파일·DLL은 보존.
- 확인한 현행 지침: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`.

## B-0. 적용 경로·공통 코드 편집 명세 (번역 작성 전)
| 후보·출력 경로 | 원본 공급·소비 | 애드온 등록·조회 연결 | 번역 대상과 보존 대상 / 검증 |
| --- | --- | --- | --- |
| ITU-F12-STATIC-01~18 | `Client/Plugin.cs`의 `Plugin.Awake` → `Config.Bind(SECTION, key, default, Describe(description,order,range))` → BepInEx `ConfigEntry`/설정 관리자 F12 목록 | `src/ConfigurationManagerHooks.cs`의 `AfterBuildSettingList`가 `_allSettings`의 `PluginInfo.GUID`/`Entry.Definition.Section/Key`/`DispName`/`Description`을 읽음 → `src/ConfigManagerProfiles.cs::Resolve`가 `config-ui/<GUID>.json`의 `entries`에서 정확한 GUID·section·key·source_display_name 및 source_description 검사 → 표시 멤버 `Category`, `DispName`, `Description`에만 대입 | `ConfigEntry.Value`, `Definition`, `KeyboardShortcut`, 범위·정렬 우선순위·기본값/저장값 불변. 원본에 `DispName` 오버라이드가 없으므로 일반 설정명은 key와 동일. 영어 모드는 `OriginalDisplayState`를 복원. 값 선택지는 이번 고정 설정에서 별도 사용자 정의 enum 없음 (bool/숫자/shortcut/저장 문자열). |
| ITU-F12-CATEGORIES-01~04 | `Client/Plugin.cs`의 `GENERAL_SECTION`, `VISIBILITY_SECTION`, `KEYS_SECTION`, `RADIAL_SECTION` | 같은 `Resolve`의 `categories[source]` 정확 원문 매칭 → `AfterBuildSettingList`가 category 표시 속성만 변경하고 `BuildFilteredSettingList` 재생성 | section 저장 문자열 자체는 바꾸지 않음. `Visible/Key` 동적 입력에 해당 분류의 번역이 적용되는지는 원본·F12 UI 실행 미확인. |
| ITU-F12-DYNAMIC | `TabSettings.Visible/Key` → `_config.Bind(section, id, ..., Named(...))` → `ConfigurationManagerAttributes.DispName=Label(id,name)`; `Rename`에서 `SetName` 갱신 | 현재 공통 JSON의 고정 키로 각 탭 id를 일반화할 근거가 부족함. 고정 분류 외 **R002 구현 필요/검토** | 탭 id·이름·(mod), `VisibilityChanged/KeysChanged` 이벤트와 탭 선택 동작 보존. |
| ITU-UI-TITLE/LANGUAGE | `NavigatorWindow.BuildHeader`, `UiText.Get/QuickAccess.OnLanguageChanged` | 현재 F12 매칭과 별도. **R003 조사·구현 예정** | 원본 한국어 15개 보존, 새 코드를 R001에 무단 추가하지 않음. |

## B-3. 공급원 ↔ 출력 독립 조사 대조
1. **공급원 출발 조사**: `Plugin.cs`에서 섹션 상수 4개와 `Config.Bind` 고정 18개, `TabSettings.cs`의 동적 설명 2개·표시명 조립을 별도 추출. GUI 문자열/자체 언어는 UI 폴더와 분리.
2. **출력 출발 조사**: `Plugin.Awake`의 BepInEx 설정 생성, `TabSettings.Initialize/Visible/Key/Rename`의 후속 설정 생성, `ConfigurationManagerHooks.AfterBuildSettingList`의 `InspectSetting` 및 `ConfigManagerProfiles.Resolve`의 GUID/section/key 비교를 역방향 추적. `Settings` 생성 직후가 아닌 F12 목록 재구축 시 표시용 복사본만 번역됨.
3. **차집합**: R001에서 고정 18건과 분류 4건은 source-출력 대응을 정적으로 확인. 동적 2개 설정 생성식과 R003 자체 UI는 별도 추적/구현 필요; F12 GUI 실제 렌더링, 기동 순서 및 기존 설정의 재열람 검증은 런타임 미확인.

## B-4. 적용 규칙 및 예상 표시값
- `TRANSLATION_FORMAT.md`의 F12는 일반 텍스트: 한국어 `kr`·`kr-en`은 번역명/번역 설명/번역 분류만, `en`은 실제 영문 원문. 원문 괄호 병기 없음.
- `docs/번역작업안내서.md` 2-5-J: 정확한 GUID·section·key 원문 가드 유지. `values`는 가시적 선택 문자열이 있는 경우만 사용하고 저장값/enum은 건드리지 않음.
- 예: `1. General/Enabled`에서 `kr`·`kr-en`: `활성화`, `모드를 켜거나 끕니다. 변경 사항을 적용하려면 게임을 다시 시작해야 합니다.` / `en`: `Enabled`, `Turns the mod on or off. Needs a game restart.`. `Enabled.Value`는 원래 bool 그대로.
- 예: `4. Radial Menu/Wheel Layout`: `kr`: `원형 메뉴 구성` 및 한국어 설명 / `en`: 원래 영어 표시. `WheelLayout.Value`의 저장 문자열은 원본 그대로.
- 보존 시험 입력: 비대상 GUID, 다른 key/section, source guard 불일치, 영어·한국어 왕복, false/숫자/키 변경 및 재시작. 현 작업 환경에서는 F12 렌더링 실검증은 할 수 없음.

## D. 회차 범위
- R001은 F12 고정만 실행·검증. R002 동적 탭별 F12, R003 자체 UI/언어, R004 최종 역감사/실게임 증거.
- schema 2 원본 문자열 후보는 폭넓은 식별자·코드 리터럴을 포함하므로 R001의 통과 22건을 원본 전체 완역으로 세지 않음. 미분류 후보는 `blocked` 상태 유지.
