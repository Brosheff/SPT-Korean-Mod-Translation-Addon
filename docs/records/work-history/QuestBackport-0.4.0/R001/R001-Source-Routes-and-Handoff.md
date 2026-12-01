# QuestBackport 0.4.0 R001 — 공급원 및 표시 경로 분석·인계

## A. 기준·범위

- 기준 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-GamblerTrader-UpdateNote-Source.zip` (SHA-256 `c3af3c4be2231bbeedd3bc126dea7c04854a22219725e49ceb8fa873c70a6681`), 프로젝트 `1.0.7`, `SPT 4.1.6`.
- 사용자 제공 모드: `1.0-QuestBackport-0.4.0.zip` (SHA-256 `86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e`), `src/Mod.cs`의 `com.shinniuwu.questsbackport`, 릴리스 `0.4.0`, SPT 범위 `~4.1.0`.
- 원본 자료 보존 위치: `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip` (ZIP 사본, 미수정).
- 이번 단계: **R001 공급 경로 조사, 후보 고정, 경로별 적용 명세 및 잔여 근거 판정**. 코드·번역 JSON·공개 note 갱신은 진행하지 않음.
- 참조 지침: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md` 2-4·2-5·3·6절, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`.
- 조사 파일 목록 및 해시 `R001-File-Survey.csv`; 모드 원본 파일 전부를 이해·검증했다는 의미는 아님.

## B. 기능 및 실제 등록 흐름

1. `src/Mod.cs` `QuestBackportMod.OnLoadAsync` — `OnLoadOrder.PostLoad + 5`에서 WTT `CreateCustomQuestZones`, `CreateCustomLootSpawns`, `CreateCustomAssortSchemes`, **`CreateCustomQuests(assembly)`** 호출. 이어 `LoadOptional`에서 설치된 GUID에 따라 별도 `db/Optional/<GUID>/CustomQuests` 등록 및 퀘스트 ID 교체.
2. `tools/build.py` `main()` — `patch_quest`(기존 ID 보존), `new_quest`(신규), `objectives_for`/`convert_objective`로 정의·목표 생성. 상인별 `db/CustomQuests/<traderId>/Quests/quests.json`과 `Locales/en.json`, `Locales/<lang>.json` 생성. `build_optional`도 조건부 변형 언어 파일 생성.
3. `tools/translations.py` `localize(english, translated, native, native_en, live, live_en)` — 우선순위 **CSV 직접 번역 → 일치하는 1.0 번역 → 영어가 변경되지 않은 SPT 원래 언어 → 영어 그대로**. `build.py`는 `translations/<lang>.csv` + 다운로드된 1.0 로케일 + SPT 로케일을 사용함. 원본에 `kr.csv`가 **없어** 이 ZIP만으로 실제 생성 한국어 값이 계산되지 않음. 한국어 언어 파일은 빌드 환경의 SPT `kr.json`이 있을 때 생성됨.
4. `src/Mod.cs`의 `CheckForUpdate`는 `UpdateCheck.GetNewerVersion`이 새 버전을 반환하면 영어 업데이트 문장 생성. `src/LoginNoticePatch.cs` `GameController.GameStart` postfix → `MailSendService.SendSystemMessageToPlayer(sessionId, message, null)` 호출. 별도 직접 발송 경로.
5. `src/ModConfig.cs`의 `CheckForUpdates`/`NotifyInGame`은 서버 JSON 설정명이고, BepInEx F12 `Config.Bind`와 자체 화면은 원본에서 발견하지 못함. 서버 콘솔 `logger.Info/Warning/Debug`는 게임 화면 텍스트로 합산하지 않음.
6. `tools/overrides.json`의 stand-in 목표 원문 8개는 실제 `en.csv`의 동일 ID와 **모두 원문이 일치함**. 단, `patch_quest`와 조건부 변형에 의해 최종 값·ID 사용 여부는 빌드 후 재확인해야 함.

## B-0. 표시 기능별 코드 연결·편집 명세

| 경로 | 원본 등록/출력 → 입력·마지막 소비 지점 | 애드온 연결 및 수정 위치 | 동작 보존·언어 조건 / 검사 상태 |
|---|---|---|---|
| QB-LOC-TITLE | `build.py:new_quest` / `patch_quest`가 `{qid} name` → WTT `CreateCustomQuests` → SPT 글로벌 로케일 → 퀘스트 제목 | `src/AddonBridge.cs:AfterMerge` → `src/ClientLocaleModOverlay.cs:Apply` → `LocaleDisplayRules.Select`; 신규 `translations/QuestBackport.json` `channels.locale`, 정확한 key/source + `display_type=quest_title` | 기존 한국어 비영어값 보존; 영어 일치 시만 한국어+원문 제목; en 변경 금지. 프로필·실게임 미시험 |
| QB-LOC-OBJ | `build.py:objectives_for`, `patch_quest`, `convert_objective`의 `conditions.AvailableForFinish[].id` → 동일 글로벌 로케일 표시 | 동일 `channels.locale`, **생성된 quest 조건 ID 확인 후에만** `quest_objective` 명시 | 목표만 `번역\n(원문)`; 현재 CSV bare ID 1,206개는 *확정된 조건 ID가 아닌 후보*. 미시험 |
| QB-LOC-DESC | `build.py:new_quest` → `{qid} description`, `data/wiki.json` 32개 → WTT `Locales` → 글로벌 로케일/퀘스트 설명 | 동일 `channels.locale`, `quest_description` | `한국어 설명\n(Shinni's 1.0 QuestsBackport)` (로더 자동 출처), 화자 말투는 `traderId` 확인 후. 미시험 |
| QB-LOC-SUCCESS | `build.py:new_quest` → `{qid} successMessageText`, `data/wiki.json` 32개 → 글로벌 로케일/완료 메시지 | 동일 `channels.locale`, `display_type=default` | 번역 본문만, 영문·모드명 자동 추가 금지, 상인 ID 확인 필요. 미시험 |
| QB-MAIL-UPDATE | `QuestBackportMod.CheckForUpdate` → `LoginNoticePatch.Postfix` → `MailSendService.SendSystemMessageToPlayer` | `server-src/SPT_Mod_Korean_Server/Mod.cs:EnableServerMessageHooks` → `BeforeSystemMessage` → `TranslateServerMessage` → `MessageTranslator.FromProfiles` (`server_messages` 채널). 별도 서버 코드 수정은 보류, 실제 원문 문장/템플릿 전체 일치 검사 후 전용 행 추가 검토 | `{newer}`/`{current}` 가변, URL 보존, 다른 모드 메일과 충돌 금지, 세션 언어 동기화 확인. 미시험 |
| QB-OPTIONAL | `build.py:build_optional` → `db/Optional` 개별 퀘스트/언어 → `src/Mod.cs:LoadOptional` | 기본 `locale`가 재사용 가능하더라도 조건부 키·변경 원문을 **별도 대조**해야 함 | Black Division / Manimal Icebreaker GUID별로 활성 조건 확인. 빌드 산출물 없어 보류 |

**원본 보존 조건:** 퀘스트 ID/조건 ID·보상·지역·상인 매물·조건부 제외·우편 발송 주기·메시지의 버전값과 URL을 변경하지 않고 번역에만 개입. 글로벌 로케일에 이미 번역된 비영어 값은 건드리지 않음. 서버 메일의 다른 모드 원문도 덮어쓰지 않아야 함.

## B-1. 동일 키의 후보 공급원 / 실제 영어

| 출력/키 | 공급원·실행 조건 | 정적 우선순위 / 예상 | 서버/게임 실제값 |
|---|---|---|---|
| 443개 `{qid} name` | `en.csv`와 `build.py`의 `TEXT`/`new_quest` 이름 문자열 | `build.py`의 `{qid} name` 최종값을 언어별 `localize` 선택. `en.csv`는 빌드 시 매번 재작성됨 | **미확인**(생성된 db/미제공) |
| 1,206개 bare objective ID 후보 | `TEXT` → `substitute`, `OVERRIDES.text`, `patch_quest`, `objectives_for` | 원본 선택/대체 텍스트가 우선, 해당 키에 `localize` 적용 | **미확인**(생성 조건 ID·db/미제공) |
| 32개 `{qid} description` | `data/wiki.json` 또는 `build.py` 기본값 | 빌드 시 생성한 언어 사전으로 등록 | **미확인** |
| 32개 `{qid} successMessageText` | `data/wiki.json` 또는 `build.py` 기본값 | 빌드 시 생성한 언어 사전으로 등록 | **미확인** |
| 업데이트 시스템 메일 | `src/Mod.cs:CheckForUpdate` 새 버전 발견 시 C# 보간 문자열 | `Shinni's 1.0 QuestsBackport {newer} is out (you have {current}). Get it at <ForgeUrl>` | **미확인**(버전 조회·로그인 미실시) |

**중요:** `en.csv`에서 뽑은 값은 *배포 소스에 포함된 빌드 템플릿*이지 실제 설치된 서버에서 병합된 한국어/영어의 최종 스냅샷이 아님. 원본은 `kr.csv`와 `db/CustomQuests`를 포함하지 않으며, SPT 베이스 DB·tarkov.dev 원본 데이터도 없음. 따라서 R001에서 `source`가 최종 입력과 일치한다고 확인할 수 없음.

## B-2. WTT CommonLib 의존 서비스

| 호출 | 입력 상대 경로 / 조건 | 생성 결과 / 원문 키 | 확인 범위 |
|---|---|---|---|
| `CreateCustomQuests(assembly)` | `db/CustomQuests/<traderId>/Quests` 및 `Locales` | 언어 사전 key 그대로, 퀘스트 생성 ID를 유지 | `Mod.cs`·`build.py` 호출 확인; WTT 구현 소스와 설치 DB 런타임 없음 |
| `CreateCustomQuests(assembly, path)` | `db/Optional/<GUID>/CustomQuests` 선택적 설치 | 추가·변경 퀘스트와 언어 사전 | 소스 조건 확인; 실제 동작 미시험 |
| `CreateCustomQuestZones`, `CreateCustomLootSpawns`, `CreateCustomAssortSchemes` | `db/*` 생성 결과 | 위치·스폰·매물 로직, 자체 한글 UI 확인 안 됨 | 번역 대상으로 오인하지 않음 |

WTT CommonLib 원본 버전은 현재 ZIP에서 `>=3.0.0` 의존성만 확인. 실제 설치 버전/서비스 구현 직접 검증은 미확인. 애드온의 2-4절 서비스 규칙은 *지침상 참고*이며 원본 모드 호출·언어 파일 생성은 위 실제 코드에서 확인.

## B-3. 출력 경로에서 역조사 / 공급원과의 차이

- **출력 진입점 독립 조사:** `QuestBackportMod.OnLoadAsync → WTT CreateCustomQuests → templateTable.Quests + 글로벌 locale → 게임 퀘스트 UI` 및 `GameStart → SendSystemMessageToPlayer → SYSTEM 우편 UI` 두 계통. 원본 제공 빌드 산출물 부재로 실제 프런트엔드 퀘스트 UI의 키 조회는 SPT 측 자료가 없어 최종 확인되지 않음.
- **공급원 독립 조사:** `data/wiki.json`, `translations/en.csv`, `tools/overrides.json`, `tools/build.py`가 만든 4가지 CSV 범주 1,713행. 업데이트 메일은 CSV 밖의 동적 C# 표현식 1종.
- **대조:** 443 + 1,206 + 32 + 32 = **1,713 CSV 후보**, **별도 업데이트 메일 표현식 1종**. 32개 설명/성공 문구의 출처 wiki ID와 CSV ID는 일치. `OVERRIDES.text` 8/8은 CSV와 일치. 1,206 objective는 생성 정의 미제공으로 정확한 조건 ID 연결 **보류**.
- **미해석 경계:** 타 언어 fallback, WTT 원본 내부 사전 병합 순서, 생성 결과의 `kr.json`, 기존 한국어 보존, 게임 UI 표시 및 선택적 모드 퀘스트 대체 전후, LoginNoticePatch 시간·등록 순서. 출력 경로 조사 미완료이므로 전체 한글화 완료로 판정하지 않음.
- 자동 `inventory.json`이 추출한 159개 후보는 CSV 파서가 CSV 행을 자동 추출하지 않는 한계로, **1,713개와 다른 단위**. `R001-Locale-Candidates.csv`가 CSV 1,713행 전수 목록이고 `inventory.json`은 별도 도구 후보 목록이며 병합 수치로 표현하지 않음.

## B-4. 적용 규칙과 예상 출력 (런타임 미확인)

| 구분 | `kr` / `kr-en` 기대 | `en` 기대 | 소비자/검증 |
|---|---|---|---|
| 확인된 퀘스트 제목 | `번역 제목 (Original Name)` | 원문 그대로 | `LocaleDisplayRules.Select(quest_title)`·`ClientLocaleModOverlay.Apply`; 동적 값 미검증 |
| 실제 conditions에서 확인한 목표 | `번역 목표\n(Original Objective)` | 원문 그대로 | `quest_objective` 명시, bare 키 전건 조건-ID 대조 필요 |
| 신규 설명 | `한국어 설명\n(Shinni's 1.0 QuestsBackport)` | 원문 그대로 | `quest_description`, 원문 텍스트에 모드명을 직접 삽입 금지 |
| 신규 완료 대사 | `한국어 대사`만 | 원문 그대로 | `default`, 실제 `traderId`에 맞춘 화자 검수 필요 |
| 업데이트 안내 메일 | `Shinni's 1.0 QuestsBackport {newer} 버전이 출시되었습니다. ...` 문장 양식은 차기 회차에서 확정, URL/동적 번호 보존 | 원문 그대로 | `server_messages` 후보는 해당 모드 외 동일 원문 매칭·캐시·언어 동기화 검사 필요 |

**번역 시작 차단 조건:** 한국어 원본 미확인 상태에서 1,713개 전부 번역으로 덮어쓰지 않음. 32개 설명·완료 문구의 상인 `traderId`는 `tasks_pve.json` 또는 생성 퀘스트 정의를 확보해 확인하기 전에는 화자를 확정하지 않음. `locale` 규칙 적용 여부는 실제 서버/클라이언트 값으로 추가 검사.

## C. 검증/원본 기능과 영향 범위

- 확인: 원본 ZIP 무결성, `ModMetadata.Version=0.4.0`, CSV 열 `{id,english,translation}`, 중복 ID 0, 1,713행 4범주 합계, wiki 신규 데이터 32건의 원문 키 대응, stand-in 목표 8개 원문 대응, `translations/kr.csv` 및 `db/CustomQuests` 부재.
- 범위 밖: C# 빌드, 전체 번역 의미 검수, 게임 내 퀘스트/우편, 다른 모드의 번역 회귀, WTT 직접 실행, SPT 부모 한글 로케일 실제값. 모두 **미실시 / 미확인**.
- 코드 수정: 없음. 기존 `src/`, `server-src/`, `translations/`, `config-ui/` 불변. 신규 `docs/records/work-history/QuestBackport-0.4.0/R001/*`와 `docs/reference-data/QuestBackport-0.4.0/`만 추가.
- 공개 `note/update.md`, `note/번역지원모드목록.md`, 버전 근거 대장: **미변경**(번역 프로필 아직 추가하지 않음; 향후 첫 구현 회차에서 0.4.0 출처 동기화 필요).

## D. 다음 회차 입력과 업무

- R002: `db/CustomQuests`가 생성되는 원본 의존 입력(`SPT DB`, `tarkov.dev` 다운로드)을 확보할 수 있는지 판정; 없는 경우 정확한 화자/목표 조건을 보류로 기록하면서 검증 가능한 범위만 대상으로 지정. `kr` 원본 대비 영어 유지값 판별과 locale 중복 검사, R003 목록 확정.
- R003: 검증된 source/key만 현행 애드온의 단일 `translations/QuestBackport.json`에 그룹별 반영, 코드 연결의 영어/한국어/기존 한국어 보존 단위 시험. 1,206 목표는 필요하면 독립 하위 회차 분할.
- R004: 신규 퀘스트의 화자·상황 검증 후 설명/완료 대사 번역(32+32).
- R005: 업데이트 우편과 조건부 퀘스트 연동, 역방향 누락·버전 근거·배포 문서 갱신 및 정적/빌드/인게임 판정 구분.
- 다음 턴 최우선 원본: 위 보존 ZIP + `R001-Locale-Candidates.csv` + `baseline.json`/`inventory.json`/`handoff.json`. R001에서 번역 행을 쓰지 않았으므로 1,713개를 '완료'로 옮기면 안 됨.
