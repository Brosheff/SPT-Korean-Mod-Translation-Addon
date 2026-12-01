# Nicotine 0.1.2 — R002 F12 원본·로더 연결 및 편집 명세

## A. 작업 근거와 범위
- 사용자 지시: 앞서 확정한 R002 F12 설정 4개와 공통 분류 1개만 한글화. R001 알림 보호, R003 서버 설명 미착수.
- 누적 입력: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Nicotine-0.1.2-R001-Source.zip` (이번 회차의 원본 보호 기준).
- 원본 ZIP: `docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip`; 원본 SHA256 `8918b4237b256f4d98dab9c0eccc98c26d0d4e61d7f3e0f4bbe507ff31bacfd4`. 실행 C# 참고 사본: `docs/reference-data/Nicotine-0.1.2/NicotinePlugin.cs`.
- 버전: 클라이언트 `NicotinePlugin.Guid=com.nicotine.client`, `Version=0.1.2`; 서버 버전 및 게임에 설치된 실제 버전은 별도 증거 없음.
- 현행 지침 재확인: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`, `docs/DISTRIBUTION_LAYOUT.txt`.

## B-0. 원본 공급·실제 소비·편집 명세
| 후보/출력 | 원본 등록·입력·실행 조건 | 애드온의 실제 연결·조회 | 변경/보존 조건 |
|---|---|---|---|
| F12-CAT | `NicotinePlugin.Awake`의 `Config.Bind("General", ...)` 4회, 원본 section=General | `src/Plugin.cs`의 `new ConfigManagerProfiles(addonRoot)`→`ConfigurationManagerHooks.Enable` 및 `BetterBepInExF12Hooks.Enable`; `src/ConfigurationManagerHooks.cs`의 `InspectSetting`에서 Setting.Entry.Definition.Section와 표시 Category 추출; `src/ConfigManagerProfiles.cs`의 `Resolve`에서 원본 category 정확 비교 | `config-ui/com.nicotine.client.json`의 categories[0] `General`→`일반`. ConfigDefinition.Section은 불변 |
| F12-001 | `Config.Bind("General", "Enabled", true, "Track addiction and withdrawal. One cigarette per use always applies.")` | `ConfigManagerProfiles.Resolve`에서 GUID + section + key 및 `source_display_name` 가드 후 표시명·설명 각각 비교 | 표시명·설명만 한국어; bool 기본 true와 중독 추적 효과 변경하지 않음 |
| F12-002 | `Config.Bind("General", "Notifications", true, "Craving, withdrawal and milestone messages.")` | 같은 조회, F12 일반 설정 | 표시명·설명만 한국어; 사용자의 On/Off, 알림 발생 시점 변경하지 않음 |
| F12-003 | `Config.Bind("General", "Smoke info", true, "After each cigarette, show what's left in the pack and your addiction.")` | 같은 조회 | 표시명·설명만 한국어; 흡연 계산·알림 로직 불변 |
| F12-004 | `Config.Bind("General", "Look down while smoking", true, ... )` — `NicotinePlugin.cs`의 연결된 C# 문자열 리터럴 3개가 하나의 설명으로 합성됨 | 같은 조회. JSON `source_description`에 **세 조각을 결합한 정확한 최종 원문**을 기록 | 표시명·설명만 한국어; 카메라 기능·Head Bobbing 배율·0.2 예시는 보존 |

- BepInEx Config.Bind를 전수 검색해 네 개를 확인했고 `ConfigurationManagerAttributes`, 열거형 선택지, `CustomDrawer`는 이 모드에서 확인되지 않음. 각 `values`는 `[]`로 작성.
- F12 로더는 `plugin_guid + section + key`를 사용하며, 실제 source display name/description 불일치 시 해당 필드 번역을 건너뜀. 런타임 ConfigManager `Setting` 생성이 표준 Config.Bind를 그대로 표시한다는 전제는 **인게임 미확인**.
- `src/ConfigurationManagerHooks.cs::AfterBuildSettingList`는 `DispName`, `Description`, `Category` 표시 멤버를 갱신하고 비한국어 전환에 원문을 복구함. `src/BetterBepInExF12Hooks.cs`는 별도 모델의 GUIContent에 같은 프로필을 적용하며, 지원 버전 1.0.4 범위 안에서만 연결됨. F12 설치/버전/실제 렌더링 검증은 미실시.
- 공통 C# 훅은 **변경 불필요**: 알림용 `DisplayHooks`와 서버 로케일 코드는 수정하지 않음. 새 F12 프로필이 공통 로더의 파일 목록에 들어가도록 기존 루트 `config-ui` 배치와 공개 목록 생성기의 `CONFIG` 매핑만 확장.

## B-1·B-3. 독립 공급원·출력 대조
- 공급원 독립 조사: 전체 원본 C#에서 `Config.Bind`, `ConfigDefinition`, `ConfigurationManagerAttributes`, `GUI/GUILayout`, enum, 직접 리소스 출력 경로를 검색. F12 공급 문구는 하나의 section, 네 설정 키, 각 네 설명. `true`는 내부 bool 기본 설정값으로 번역 제외.
- 출력 독립 조사: `Awake → Config.Bind`로 BepInEx ConfigEntry 등록 → ConfigurationManager/BetterBepInEx의 Setting 모델 → 애드온 `BuildSettingList`/`TranslateModel` → 화면 표시. 내부 UI 라이브러리 바이너리와 실제 게임 렌더링까지 관찰하지 못해 마지막 경계 미확인.
- 원본 리터럴 조사기에서는 `Look down ...`의 **하나의 출력 설명을 세 개의 리터럴 후보로 분리**한다. 이 세 후보를 각각 동일한 source인 번역 행으로 허위 연결하지 않는다. 최종 결합 원문은 전용 R002 검사에서 대조. 원문 하나당 F12 설정/설명 하나로 계산.
- 본 회차 파일 내 출력 후보 조사 = F12 설정 4경로+카테고리 1경로; 공급원에서 4개 키와 4개 조합 설명, section 1개. 미연결 = 0 (정적 애드온 설계 수준); 게임에서 실제 표시/언어전환/설정 저장 확인 = 0.

## B-4. 규칙·기대 출력 / 원본 기능 보존
- 한국어(`kr`)와 한영병기(`kr-en`): `일반` 및 한국어 설정명/설명만 표시(임의 영문 병기 금지). 영어/비한국어: 모든 F12 원본 이름·분류·설명 복원.
- `Enabled`: 중독/금단 추적을 끄더라도 1회 흡연 효과는 적용된다는 조건을 오역하지 않도록 번역함.
- `Notifications`: craving=흡연 욕구, withdrawal=금단 증상, milestones=중독 단계(알림의 문맥)로 번역함.
- `Smoke info`: 매 흡연 후 남은 개비와 중독도를 표시한다는 정보 표시 설명 유지.
- `Look down while smoking`: 라이터 불꽃, 한 모금마다 시선 이동, Head Bobbing 설정과 무관한 작동/설정값에 따른 움직임 크기, 하한 `0.2`, 화면 아래쪽 가장자리 표시를 모두 보존함.
- 원본 `ConfigDefinition.Section/Key`, bool 값과 `.cfg`, 사용자 설정, 동작, 리소스, 게임 코드 모두 불변. F12 표시명/설명은 서로 독립적으로 source-guard를 확인하며, 원본 설명 변경 시 잘못된 번역을 적용하지 않음.
- 정적 대응 결과와 **실제 `kr → kr-en → en → kr` UI 관찰은 별개**. 해당 UI 렌더링 및 저장·다시 열기는 런타임 미확인.

## R002 결과로 예정된 파일
- `config-ui/com.nicotine.client.json` 신규, `build/build_supported_mods.py` CONFIG 매핑 추가, `config-ui/README.md` 프로필 숫자 현행화, 버전 기록 대장·CSV 및 공개 지원 모드 목록 갱신.
- `docs/reference-data/Nicotine-0.1.2/NicotinePlugin.cs` 원문 사본, `docs/records/work-history/Nicotine-0.1.2/R002/` 인계, `docs/tools/test_20261126_nicotine_r002.py` 정적 검사 추가.
- `note/update.md`는 동일 v1.0.7 내부 개발 회차이므로 미변경. 다음 R003 서버 동적 설명, R004 최종 역검사·회귀는 계속 미구현.
