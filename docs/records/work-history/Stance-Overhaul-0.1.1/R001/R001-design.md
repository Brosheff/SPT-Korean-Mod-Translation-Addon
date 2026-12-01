# Stance Overhaul 0.1.1 R001 — 작업 전 출력 경로·편집 명세

## A. 조사 기준
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Scope-Handjob-1.0.3-R002-Source.zip`.
- 원본: 사용자 제공 `spt-stance-overhaul-0.1.1.zip`; `src/Plugin.cs`의 `MOD_VERSION = "0.1.1"`, `MOD_GUID = "com.fontaine.spt-stance-overhaul"`. 프로젝트 `.csproj`의 AssemblyVersion과 혼동하지 않음.
- 이전 F12: `config-ui/com.fontaine.spt-stance-overhaul.json`, 0.0.2용 229행·14개 분류.
- 0.1.1은 `PluginConfig.InitConfigBindings`에서 250개 `Config.Bind`와 17개 실제 분류 문자열을 등록하며, 이 중 R001은 0~8번 분류의 77개 설정. 나머지 173개는 R002~R004로 이관.
- 이전 229행과 키의 교집합은 226개, 새 키 24개, 과거 전용 키 3개. R001은 이 중 62개 기존 번역 재사용/15개 신규를 처리하고 구버전 키 3개를 현재 원본에는 없는 것으로 구분하여 제거. 다른 164개 구버전 행은 회차 밖이므로 데이터/번역을 보존하고 0.1.1 매칭 미지원으로 분명히 기록.

## B-0. 코드 연결 및 보존
| 경로 | 원본 생성·전달 | 애드온 연결 | 편집/보존 및 언어별 예상 | 검증 |
|---|---|---|---|---|
| F12-001, R001 77개 설정 | `Plugin.Awake()` → `PluginConfig.InitConfigBindings(Config)` → `ConfigFile.Bind(section, key, defaultValue, ConfigDescription)`; 이름은 key, 설명은 `ConfigDescription.Description` | `ConfigurationManagerHooks.AfterBuildSettingList` → `InspectSetting` (GUID, `Entry.Definition.Section/Key`, `DispName`/`Description`) → `ConfigManagerProfiles.Resolve`에서 GUID/정확한 section+key 및 원문 가드 선택. `AfterBuildSettingList`에서 GUI 표시 객체 필드 갱신 | `config-ui/com.fontaine.spt-stance-overhaul.json`의 77개 R001행 및 9개 분류. 이름·설명·분류만 한국어. `kr`, `kr-en`: 한국어, `en`: 원문. 저장 값·Keybind·ConfigDefinition, 원본 DLL은 절대 변경하지 않음 | 원본과 77개 키·설명 exact 검사; 나머지 173개는 미처리; C# 실행/게임 표시 미확인 |
| F12-GROUP, 신규 9개 분류 | `PluginConfig.InitConfigBindings`의 `dev`~`controls` 문자열 9개 | 같은 훅의 `InspectSetting.source_category` → `ConfigManagerProfiles.Resolve`의 `categories` exact | 원본의 마지막 마침표까지 그대로 보존. 새로운 분류의 한국어 표시만 갱신 | 원본 분류 9개 exact 검사 |
| F12-VALUES | R001 `Config.Bind`의 값 타입 `bool`, `float`, `KeyboardShortcut`, 숫자 범위 등 | `ConfigManagerProfiles.ResolveValue`에서 별도 값 표시만 처리 | R001 원본에서 추가 사용자 표시 enum 선택값 확인되지 않음. `values: []` 보존; 저장된 값 변경 안 함 | 값/기본값 원본 불변 검사 |

## B-3. 독립적인 공급/출력 조사 대조
- 공급원 경로: 원본 `PluginConfig.cs`의 `config.Bind` 250건, 분류 선언 17개. `src/Plugin.cs` 초기화에서 `InitConfigBindings` 호출을 별도로 확인.
- 출력에서 역추적한 경로: 원본 `Config.Bind`가 생성한 `ConfigEntryBase.Definition`과 `ConfigDescription` → BepInEx ConfigurationManager의 설정 표시 객체 → 애드온의 `AfterBuildSettingList`. 전용 C# 렌더링을 추가하지 않음.
- 차집합: F12 이외 전술 자세 휠 `StanceSelectionWheel.cs`는 R005 전용 조사·구현 경로; F12 R002~R004 173개 설정 미완료. 타 출력/모드의 전수 조사 완료를 주장하지 않음.

## B-4. 규칙 적용·예상 문자열
- `docs/TRANSLATION_FORMAT.md`의 F12 규격과 `docs/prompts/translate_prompt.txt`의 UI 기본 번역 규칙: 한국어/한영병기 모두 한국어 본문, 영어 모드는 원문, 수동 병기 없음.
- 대표 예시: GUID 일치 + `section="1. General."`, `key="Enable Reload Speed Changes"`, `source_description="Reload Speed Is Affected By Stance And Mounting. Recommend to disable if using Fika to avoid desync."` → `자세에 따른 재장전 속도 변경` / `자세와 무기 거치 상태에 따라 재장전 속도를 변경합니다. Fika를 사용하는 경우 동기화 문제 방지를 위해 비활성화를 권장합니다.`. `section="1. General"`(구버전) 또는 다른 원문이 들어오면 매칭되지 않아 원문 보존.
- 이미 `src/ConfigurationManagerHooks.cs`에서 설치·언어 갱신(`RefreshLanguage`)·해제(`Disable`)가 구현되어 있으므로 이번 작업에서 공통 C#을 변경할 근거가 없음. 설치된 SPT 실제 런타임 여부/한글 글꼴·언어 전환은 별도 미검증.

## R001 경계
- R001: 77개 설정만 갱신하고 결과 증거를 남김.
- R002: `9. Active Aim.` 및 `10. High Ready.` 53개.
- R003: `11. Low Ready.` 및 `12. Short-Stocking.` 50개.
- R004: `13. Patrol Stance.` ~ `16. Stance Selection Wheel.` 70개.
- R005: 고유 선택 휠 UI. R006: 전수 역감사·회귀 검사.
