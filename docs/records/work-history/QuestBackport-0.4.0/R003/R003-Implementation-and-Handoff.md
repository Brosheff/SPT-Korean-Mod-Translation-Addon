# QuestBackport 0.4.0 — R003 신규 퀘스트 제목 번역 및 한계 인계

## A. 기준·작업 범위

- 기준 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R002-Source.zip`; v1.0.7 / SPT 4.1.6의 기존 코드와 기존 프로필을 유지했다.
- 이번 원본: `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip`, SHA-256 `86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e`. `src/Mod.cs`의 GUID `com.shinniuwu.questsbackport`, 버전 0.4.0.
- 작업 규칙은 최신 `docs/AGENTS.md`에서 연결된 현행 절차, 응답 전 확인, 구현/번역 안내, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, 기록 양식과 워크플로 검사 규칙을 근거로 확인했다.
- **실제 추가:** `translations/QuestBackport.json` `locale` 제목 번역 **32행**. 원본 `data/wiki.json`의 ID 32개에 `translations/en.csv`의 `{quest_id} name` 키·영어 원문을 연결했다. 번역 `source`·key는 원본과 바이트 단위 일치, 제목은 `quest_title`, 첫 행 `match_mode: exact`, 그다음 행은 이 정확 일치 모드를 상속한다. 한국어에 원문 전체를 수동 병기하지 않았다.
- **적용하지 않음:** `docs/records/.../R003/R003-Conditional-Objective-Drafts.csv`의 특수 목표 8개. `tools/overrides.json`과 영문 CSV에는 존재하지만, 제공된 소스에서 빌드된 퀘스트의 최종 조건 ID 및 활성 경로가 확인되지 않았으므로 현재 프로필에 등록하면 안 된다.
- `docs/records/versioning`의 관리 대장과 근거 CSV에 **이번 신규 프로필만** 0.4.0으로 등록했다. 공개 지원 목록은 현행 `build/build_supported_mods.py`로 재생성했다. 미완성 작업이므로 `note/update.md`는 갱신하지 않았다.
- 번역 기준 소스 버전: 0.4.0(원본 소스), 공식 사이트 확인 버전: 미조회, C# 빌드·실게임 검증 버전: 미검증.

## B. 번역 후보와 상태 대조

| 후보 | 실제 원본 경로/근거 | 수량 | R003 상태 |
|---|---|---:|---|
| 신규 제목 | `data/wiki.json` 32 ID + `translations/en.csv:{id} name` | 32 | **번역 프로필 작성·정적 검증**, 로케일 실제 등록·표시 미확인 |
| 기존 퀘스트 제목 | `translations/en.csv`의 다른 `{id} name` | 411 | 부모 한국어 재사용 및 실제 패치 여부 미확인; 번역 보류 |
| 목표 | `en.csv` 조건 후보 | 1,206 | 최종 `conditions` ID 미확정; 8개는 문서 초안만 작성·비활성 |
| 신규 퀘스트 시작 설명 | `data/wiki.json:description` + CSV | 32 | `traderId`/실제 화자 미확정으로 보류 |
| 신규 퀘스트 완료 대사 | `data/wiki.json:success` + CSV | 32 | `traderId`/실제 화자 미확정으로 보류 |
| 업데이트 우편 | `src/LoginNoticePatch.cs` 직접 생성 | 별도 동적 문장 | 이번 프로필 밖의 독립 표시 경로, R005로 보류 |

**원본 CSV 합계 1,713행, 이번 번역 32행, CSV 나머지 1,681행은 미완료.** 8개 목표 초안은 1,206개의 부분집합이므로 추가 합산하지 않는다. R001 인계의 자동 inventory 159개는 CSV 행과 별도 파서 단위이며 CSV 전수 번역 완료와 혼동하지 않는다. R002의 다른 모드와 동일 키 8개(같은 영어 4, 다른 영어 4)는 변경하지 않았다.

## B-0. 수정 전/후 등록 및 로더 경로

| ID | 원본 등록·입력 | 애드온 소비자 / 보호 조건 | 이번 실제 변경 | 검증 수준 |
|---|---|---|---|---|
| QB-TITLE | `tools/build.py:new_quest`, `patch_quest`, `write_locales`; SPT quest ID + `name` | `src/Mod.cs:OnLoadAsync` → WTT CommonLib `CreateCustomQuests` → 클라이언트 로케일 → `src/AddonBridge.cs:AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Select` | `translations/QuestBackport.json` 신규 정확 키·영어 원문·한국어 제목 32행. 공통 C# 로더 수정 **불필요한 기존 경로**만 사용 | 원본 코드 확인, 실제 WTT 서버 병합·UI 미검증 |
| QB-OBJECTIVE | `tools/build.py:objectives_for`, `patch_quest`; `tools/overrides.json`의 8개 예외 원문 | 확인된 quest condition ID에만 `quest_objective` 가능 | 문서용 초안만; **프로필에는 추가하지 않음** | 조건 ID 미검증 |
| QB-DIALOG | `data/wiki.json`과 `tools/build.py`의 신규 설명·완료 대사 | 실제 상인 ID에 따라 번역 문체, `quest_description`/`default` 경로 | 미변경 | 상인 ID 미확정 |
| QB-UPDATE | `src/LoginNoticePatch.cs` → `MailSendService.SendSystemMessageToPlayer` | 일반 글로벌 로케일 키와 별도 서버 직접 우편 | 미변경 | 서버 메시지 실제 생성·세션 미확정 |

QB-TITLE의 언어 변경/지연 등록·종료 보존: 새 Harmony 훅이나 SPT 퀘스트 데이터 변조를 하지 않았다. 기존 `AddonBridge`의 `kr`/`kr-en` 합성 시점만 이용하므로 애드온 로더가 원문을 일치시키지 못하면 원문을 보존한다. 영어 및 다른 언어는 기존 게임 값을 보존해야 한다. 이러한 보호 조건은 코드 수준 근거이며 실제 인게임 시험은 하지 않았다.

## B-1/B-2. 같은 키 공급원과 WTT

`tools/translations.py:localize`는 직접 한국어 번역, 1.0 한국어, SPT 기존 한국어, 영어 대체 순서로 결과를 만든다. 생성된 `db/CustomQuests`, `translations/kr.csv`, SPT `locales/global/kr.json`/영어 스냅샷은 제공되지 않았으므로, 원본 영문 CSV가 실제 서버 최종 로케일과 같다는 것은 **추정 범위**다. 실제 한국어가 이미 있으면 애드온 로더가 이를 보존하며 **32개를 모든 게임 상황에서 덮어쓰는 것은 아니다**. WTT CommonLib 의존은 `src/Mod.cs:OnLoadAsync → CustomQuestService.CreateCustomQuests`; WTT 라이브러리의 실제 버전 및 실행 입력은 별도 설치 자료가 없어 확인하지 못했다. `LoadOptional`은 선택적 Black Division / Manimal Icebreaker 정의를 처리하므로 조건에 따른 표시는 추가 조사해야 한다.

## B-3. 공급원·출력의 독립 대조

- 공급원: 원본 ZIP `data/wiki.json` 신규 32 ID, `translations/en.csv` 1,713개 행, `tools/build.py:new_quest`, `patch_quest`, `write_locales`, `src/Mod.cs`의 등록부와 `src/LoginNoticePatch.cs`의 직접 우편 경로.
- 출력 방향: 서버에서 제공된 실제 로케일 ID/원문 → `src/AddonBridge.cs:AfterMerge` → `src/ClientLocaleModOverlay.cs:Apply`의 현재 값 비교 → `src/LocaleDisplayRules.cs:Select`의 `quest_title` 처리. `src/`/`server-src/`에 신규 코드를 쓰지 않고 기존 소비 경로를 재사용한다.
- 대조/누락: 제목 32개는 wiki·CSV 동일 원문으로 식별. 제목 411개, 목표 1,206개, 대사 64개 및 별도 시스템 우편은 **적용 미완료**, 배포용 WTT 결과물/게임 실제 값이 없어 마지막 출력 단계까지 대조 불가능. `R003-Title-Semantic-Review.csv`와 `R003-Conditional-Objective-Drafts.csv`는 서로 다른 적용 상태를 명시한다.

## B-4. 기대 문자열 및 분기

| 입력·조건 | 현행 코드상 기대 출력 | 실제 관찰 결과 |
|---|---|---|
| QB-TITLE: 원문 `War Never Changes`, culture `kr` / `kr-en`, 영어 source 정확 일치 | `전쟁은 변하지 않는다 (War Never Changes)` | 로케일 선택 함수 규칙 및 행 정적 대조만 수행, 미렌더 |
| QB-TITLE: 원문 `War Never Changes`, culture `en` | 원래 영어 이름 유지 | 미렌더 |
| QB-TITLE: 이미 별도 한국어로 번역된 부모 로케일 | 기존 번역을 보존해야 함 | 적용 코드의 가드 확인, 실제 스냅샷 없음 |
| QB-TITLE: 영어 source와 실제 키 값이 다름 | 임의 변경하지 않고 현재 값을 보존해야 함 | 원문 비교 조건 정적 확인, 실제 입력 없음 |
| QB-OBJECTIVE: `overrides.json` 8개 | 검증 전엔 번역 후보 미등록; 원문대로 표시 | 미등록 확인, 생성 조건 ID 없음 |
| QB-DIALOG 및 QB-UPDATE | 기존 대사·우편 기능 불변 | 게임 미실행 |

## C/D/E/F. 회귀·버전·실행·인계

- `docs/tools/test_questbackport_r003.py`: 32개 ID의 위키/CSV 대응, mod/version/schema, 8개 목표 초안 비활성, 타 프로필 제목 키 중복 없음, 영문 source 정확 비교 및 수동 한영병기/원문 태그 보존 검사; 원문 변경·행 삭제·종류 변경·중복·수동 병기·비정확 match_mode의 6종 음성 시험으로 검사 검출력을 확인한다.
- `build/validate_translations.py`의 전체 프로필/로케일 데이터 형식 검사, `build/verify_release.py source` 소스 정적 검사, `build/build_supported_mods.py` 목록 생성, `docs/tools/verify_workflow.py documents` 문서 배치 검사 결과는 이 폴더 로그에 보관한다.
- R002 누적본과 비교하여 C#·F12·기존 번역 프로필의 내용은 변하지 않아야 한다. 신규 번역과 공개 지원 목록, 버전 근거 및 R003 기록·검사만 추가된다.
- **미검증/남은 문제:** `dotnet`·PowerShell·게임 환경 미제공 → C# 실제 빌드, 런타임 계약, 설치용 배포, WTT 등록 성공, 언어 전환, 인게임 UI·퀘스트 진행/보상·우편, 화자 및 조건 연결은 전부 미실시. 사전 정적 검사 성공을 게임 검증이라고 주장하지 않는다.
- 이후 회차는 원본 생성 결과(가능하면 기준 SPT DB의 `kr`/`en` 및 `db/CustomQuests`)가 있어야 목표·화자·부모 번역 여부를 엄밀히 판정할 수 있다. 확보 전에는 확인된 신규 제목 32개 외의 원문을 일괄 등록하지 않는다. 기존 `note/update.md`는 R003에서는 수정하지 않는다.
