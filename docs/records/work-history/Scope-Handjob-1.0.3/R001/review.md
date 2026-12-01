# Scope Handjob 1.0.3 — R001 원본 출력 경로 조사·설계·인계

## A. 기준과 범위
- 사용자 요구: 기존 Improved Tab UI R004 누적본을 보존하고 Scope Handjob 1.0.3 신규 한글화의 R001(F12 고정 설정)을 수행. R002는 전체 후보 전수 역감사와 회귀 검증.
- 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R004-Source.zip` (이 작업의 `baseline.json`에 보호 파일별 해시 기록).
- 원본: `Scope-Handjob-1.0.3.zip`, SHA-256 `3505b5394aefd8dbd3758ea648561a3f11611e6ad8adfa438954966453301c64`.
- 직접 확인한 선언: `source/src/Plugin.cs`의 `Guid = "scopehandjob.spt416"`, `Name = "Scope Handjob"`, `Version = "1.0.3"`; `source/ScopeHandjob.csproj`의 버전도 비교 대상. README의 오래된 설치 ZIP 이름 1.0.0은 플러그인 코드의 1.0.3보다 우선하지 않음.
- 직접 읽은 필수 현행 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/배포_업데이트노트_작성지침.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/DISTRIBUTION_LAYOUT.txt`.

## B-0. 수정 전 출력/등록/로더 편집 명세
| 후보 | 원본 등록과 사용자 표시 | 애드온 연결 확인 및 수정 위치 | 보호할 기능/값과 검사 |
|---|---|---|---|
| SH-F12-01..16 | `source/src/Plugin.cs:Awake -> Settings.Bind(Config)` → `source/src/Settings.cs:Bind(ConfigFile)`, `Config.Bind(section, key, default, new ConfigDescription(english, ..., Order(...)))`; 기본 BepInEx ConfigurationManager의 UI | `src/Plugin.cs`의 기존 공통 `ConfigurationManagerHooks.Enable` → `src/ConfigurationManagerHooks.cs:AfterBuildSettingList` → `ConfigManagerProfiles.Resolve`의 GUID + section + key + 원문 이름/설명 비교 → `config-ui/scopehandjob.spt416.json`. 코드 변경 필요 없음. | ConfigDefinition, default, range, Order, flags, 게임 내 애니메이션, 원본 Config.Bind 값을 모두 보존. 한국어/한영병기에서는 표시명·설명만 변경, 영어에서는 원문 복원. 소스 원문 변경·다른 GUID에서는 불일치로 원문 보존. 실행/인게임 검증은 미수행. |
| SH-CAT-01..04 | `Settings.cs:Bind`의 general=`1. General`, timing=`2. Timing`, stance=`3. Stance Overhaul`, shake=`4. Gun Shake` | 같은 공용 `Resolve`에서 별도 `categories` 원문 비교. 새 JSON에 정확한 source/translation 4종 | 내부 section 명칭 및 ini 설정 식별자 유지. |

- `src/ConfigManagerProfiles.cs:Resolve`가 `source_display_name` 불일치 시 이름·설명 번역을 건너뛰고 `source_description`이 일치할 때만 설명을 번역하는 것을 본문에서 확인함. `src/ConfigurationManagerHooks.cs`가 원본 Setting 객체와 설정 식별자를 변경하지 않고 표시용 Category/DispName/Description만 바꾸는 구조를 확인함.
- `Settings.Bind`에는 `ConfigurationManagerAttributes.Order`만 있으며 전용 CustomDrawer나 선택지 문자열 테이블은 없음. bool/float 값, 범위, enum 내부 값은 번역하지 않음.
- `Settings.cs`의 `DefCoverSpeed=2.5f`, `DefShake=1f`는 설명의 `Default ` 뒤에 문자열 결합되는 값. 해당 문자열은 현재 문화권에서 정적 영어 예상값 `2.5`, `1`; 실행 문화권이 달라 `2,5` 등으로 바뀔 수 있으므로 그 상황에서 설명 가드가 원문을 보존할 가능성은 인게임 미확인으로 남김. 이 이유로 임의로 원문 가드를 비우지 않음.

## B-1. 원문·후처리
- 원문 공급원은 `source/src/Settings.cs:Bind` 한 곳. `Config.Bind` 직후 BepInEx 설정 객체로 등록됨; 리셋/읽기에는 GUID/section/key로 참조됨. 개발용 플러그인 GUID `scopehandjob.dev.spt416`은 `Settings.FindDevBuild`가 Enabled 여부를 *조회*할 뿐 이 모드의 표시 설정은 아님.
- `ConfigDescription`에서 문자열 결합되는 두 옵션을 제외한 원문은 리터럴이고 선택값 정해진 영어 텍스트 없음. 실제 ConfigurationManager 렌더링·타 모드에 의한 재표시·언어 왕복은 실행 자료가 없으므로 미검증.

## B-3. 공급원 조사와 출력 조사 (독립 시작점)
| 출력 경로/화면 동작 | 출력 조사에서 시작 | 공급원 조사에서 시작 | 대응·남은 경계 |
|---|---|---|---|
| SH-F12: F12의 Scope Handjob 펼치기 및 설정 목록 표시 | 원본 `Plugin.Awake`와 `Settings.Bind` → BepInEx ConfigEntry → 외부 ConfigurationManager의 렌더링 → 애드온 `ConfigurationManagerHooks.AfterBuildSettingList` (동적 렌더는 외부 DLL에 의존) | 원본 모든 C# 소스에서 ConfigDescription/문자열/GUI/API 사용처 검색 → `Settings.cs` Bind 16개 설정과 4개 섹션 | SH-F12-01..16, SH-CAT-01..04; 실제 UI 화면 및 외부 DLL 버전 미확인 |
| SH-LOG: 플러그인 초기화/오류 및 선택적 dev 빌드 알림 | `Plugin.Awake`의 LogInfo/LogError와 `Settings.FindDevBuild`의 LogInfo/LogWarning | `Plugin.Log` 사용처 검색 | 일반 인게임 F12·UI가 아닌 진단 로그이므로 R001 제외; R002 추가 감사 예정 |
| SH-ACTION: 조준경/왼손 조작·자세 적용 | `Patches.Install`, `HandDriver`, `KnobStrokes`, `ScopeTargets` 및 pose 데이터 처리 | `poses.json`의 이름·식별자, 코드 내부 파츠/메시 키 검색 | 조작값, 자세 ID, 내부 식별자는 번역 비대상. 원본 외부 EFT UI 값은 직접 확인되지 않음. R002에서 재검토 |

## B-4. 규칙별 기대 출력과 검증 경계
- `docs/TRANSLATION_FORMAT.md`의 F12 기본 규칙 및 `docs/prompts/translate_prompt.txt`에 따라, `kr/kr-en`에서 F12 표시명·설명·분류는 한국어 번역, 영어에서는 동일 원문. F12 값/키/범위/정렬 상태는 유지.
- `Lens Cover Speed`는 `1 = Switch Time`, `2 = twice as fast`, `0.5 = half as fast`, 기본값 2.5와 Reach/Return Time이 별개라는 뜻을 모두 보존. `Shake Strength`는 0·3·기본값 1을 유지. `Short Stock` 조건, 모드 키 동작과 선택 의존성(Stance Overhaul) 보존.
- 게임 실행·문화권별 F12 렌더링 값은 미확인. 예상 문자열은 정적 코드에서 재구성했으며 실제 인게임 캡처를 확보한 것은 아님.

## C/D. 회차 구분
- R001: 확인한 16개 설정+4개 분류를 F12 프로필에 추가, 버전 관리 대장·근거 CSV 및 지원 목록 동기화, 새 원문 정합성 및 누적 회귀 검증.
- R002: 23개 원본 파일과 1,103개 자동 추출 후보(내부 ID/포즈 값 포함)의 사용처 전수 역감사, 코드·데이터/표시 경로 대응, 게임 실행 미검증과 실제 보류 범위 확인. 자동 후보 수는 번역 가능한 UI 문구 수가 아님.
