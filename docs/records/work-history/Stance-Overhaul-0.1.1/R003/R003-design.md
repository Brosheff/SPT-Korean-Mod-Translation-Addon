# Stance Overhaul 0.1.1 — R003 원본 조사·편집 명세

## A. 기준 및 자료 범위
- 누적 입력: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Stance-Overhaul-0.1.1-R002-Source.zip` (1045개 파일). 원본 `spt-stance-overhaul-0.1.1.zip` SHA-256 `34dd617001f9d4e4c5b028912a9a17318ca96292df46888e5eec78e5f9fb1e5d`, 보관된 `docs/reference-data/Stance-Overhaul-0.1.1/` ZIP과 동일.
- 실제 플러그인 `src/Plugin.cs`: `MOD_GUID = "com.fontaine.spt-stance-overhaul"`, `MOD_VERSION = "0.1.1"`; `PluginConfig.InitConfigBindings(Config)` 호출.
- 현행 문서: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md` 2-5 및 7절, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`, `배포_업데이트노트_작성지침.md` 참조.
- 이번 고정 범위: `PluginConfig.cs`의 설정 인덱스 131~180, Low Ready 26개 및 Short-Stocking 24개. 전술 자세 선택 휠 자체 UI는 R005 별도 기능.

## B-0. 원본 출력 → 현행 소비자 → 편집 명세
| 출력 후보 | 원본 진입·등록·실제 입력 | 출력 소비자 및 조건 | 변경 사항 / 보존 사항 |
|---|---|---|---|
| F12-LowReady-26 | `Plugin.Awake()` → `PluginConfig.InitConfigBindings(Config)` → `config.Bind(lowReady, key, default, new ConfigDescription(...))`; `lowReady = "11. Low Ready."` | BepInEx 설정 객체 → `ConfigurationManagerHooks.AfterBuildSettingList()` → `InspectSetting()` → `ConfigManagerProfiles.Resolve()`의 플러그인 GUID+원본 section/key+표시명/설명 가드 | 원본과 동일한 section/description으로 기존 26행 이관, 원본 표현 보존, 게임 설정값·조작 불변 |
| F12-ShortStock-24 | 같은 호출 경로, `shortStock = "12. Short-Stocking."` | 동일한 소비자/언어 선택. 일반 설정·고급 설정이 존재하며 설정 키는 그대로 사용 | 기존 24행 이관, 설명 2개 문체 개선, 설정 기본값·실제 키·내부 상태 불변 |
| F12-Category-2 | 위 두 `string` 상수를 실제 category로 사용 | `ConfigManagerProfiles.Resolve`에서 원본 분류 `source` 별도 exact 조회 | 구 분류 `9. Low Ready`, `10. Short-Stocking`만 `11. Low Ready.`, `12. Short-Stocking.`으로 대체 |
| F12-Values | `Config.Bind`의 bool/float/KeyboardShortcut값 및 `AcceptableValueRange` | 게임 저장값; 번역 로더의 `ResolveValue`가 표시 선택값을 처리하는 별도 경로 | `values: []` 유지, 저장값과 허용 범위는 건드리지 않음 |

## B-3. 공급원 조사와 별도 출력 조사
- **공급원에서 출발:** 원본 `PluginConfig.cs`의 `Config.Bind` 정규식 추출 후 개별 50행의 section/key/ConfigDescription 원문과 `ConfigManagerAttributes`를 소스에서 직접 확인. 기존 원문 설명 50개 모두 0.1.1과 일치하고, 새 키는 0개. 원본 설명의 빈 문자열도 그대로 유지.
- **출력에서 출발:** `Plugin.Awake`가 `InitConfigBindings`를 호출하고 ConfigurationManager 설정 목록의 `Category`, `DispName`, `Description`을 애드온이 원본 상태로 캡처함. `AfterBuildSettingList`는 한국어 모드에서 `profiles.Resolve`의 결과를 화면용 필드에만 대입, 영어 모드에서 원래 값으로 복원하고 필요한 경우 필터 목록을 재구성함. 실제 SPT 설치 및 원본의 ConfigurationManager 어셈블리는 첨부되지 않아 게임 표시 단계는 미확인.
- **차집합:** 이번 50개는 모두 이 F12 출력 경로로 정적 연결되어 있는 것으로 파악. 고유 선택 휠 11종 표시와 남은 원본 설정 70개는 이번 화면 경로 검증 완료로 보고하지 않음. 원본 전체 파일·자동 추출 후보 674개에 대한 최종 전수 분류는 R006에 남겨둠.

## B-4. 적용 규칙과 예상 출력
- `kr`/`kr-en`: 한국어 분류·표시명·설명. `en`: 원문 출력. 실제 UI를 실행한 결과가 아니라 현재 애드온 `LocaleText.Select` 로직으로 도출한 정적 기대값임.
- 원본 키·영어 description·주요 숫자·기본값·조건·내부 스탠스 enum·폰트·휠 입력을 변경하지 않음. 원본 설명이 빈 경우 한국어 설명을 만들어 넣지 않음.
- 50개는 모두 기존 번역이 존재하므로 한국어 설정명 50개 모두 유지. 기존 설명의 `하향 대기(으)로`, `단축 견착(으)로` 등 잘못된 조사 및 괄호로 끊어진 Idle 전환 설명 4개만 R002의 대응 자세 전환 문체로 바로잡음.
- `Low Ready Stamina Rate`와 `Short-Stock Stamina Rate`의 영어 `regenerates`는 모두 `팔 스태미나 회복률`로 유지. R002의 Active Aim `drain` 오역 수정과 혼동하지 않음.
- 새 분류 2개는 원본 숫자와 마침표를 그대로 포함하며, category source만 현재 원문으로 갱신. 나머지 14개 category는 변경하지 않음.

## 회차 경계
- 시작 시 현행 매칭 130/250개, 기존 번역 241개. R003 이후 180/250개 정적 연결, 다음 R004는 나머지 70개(기존 구분류 행 61개+신규 원본 설정 9개)를 처리함.
- 전체 게임 내 적용, 애드온 C# 실제 컴파일, ConfigurationManager 표시·언어 왕복·저장·기능은 런타임 검증 전까지 미확인.
