# QuestBackport 0.4.0 — R008 실제 설치용 ZIP·부모 한국어 정합성 분석과 번역 보강

## A. 입력·문서·검증 범위

- **기준 누적본:** 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R007-Source.zip` (R007 로케일 515개, 서버 업데이트 우편 1규칙).
- **원본 개발 소스:** `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip`, 원본 `translations/en.csv` 1,713개.
- **새 원본:** `docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip` 사용자 제공 공식 설치용 0.4.0 배포본, `db/CustomQuests/`·`db/Optional/` 및 컴파일된 모드 DLL 포함.
- **부모 번역:** `docs/reference-data/QuestBackport-0.4.0/SPT-KR-2.1.1.zip`의 `locales/4.1.5/{en,kr}.json`. 사용자 제공 `user-supplied-en.json`, `user-supplied-kr.json`은 별도 31,550키 로케일로 보관함. **부모 4.1.5를 4.1.6 게임 실행 검증으로 간주하지 않음.**
- `docs/AGENTS.md` → 작업절차 0·0-A → 응답전 게이트, 번역작업안내서, TRANSLATION_FORMAT, Prompt, 인계 양식 및 검사 안내서를 적용하며 `src/ClientLocaleModOverlay.cs`, `src/AddonBridge.cs`, `src/LocaleDisplayRules.cs`와 이전 R001~R007 인계 대조.

## B-0. 번역 적용 경로 확인 및 편집 명세

| 경로 | 실제 원본/표시 공급 | 애드온 소비자 | 이번 변경 및 보존 | 기대값/한계 |
|---|---|---|---|---|
| QB-title | `db/CustomQuests/<traderId>/Quests/quests.json`, 퀘스트별 `name`/`QuestName` 및 `Locales/{en,kr}.json`의 `<quest_id> name` | `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.QuestTitle` | 키·원본·게임 ID 유지, 기존 `channels.locale`에 제목 113건만 추가 | 정확한 영어가 최종 로케일에 있는 경우 `한국어 (English)`; 이미 한국어가 병합됐다면 기존 결과 보존; 인게임 미검증 |
| QB-objective | `conditions.AvailableForFinish[*].id`와 원본 언어 파일의 동일 24자리 ID | 같은 `Apply`의 `exact`/`QuestObjective` | 실제 조건 ID/영어 원문·부모 4.1.5의 동일 영어 원문을 동시에 확인한 목표 215건 추가 | `한국어\n(English)` 표시 규칙은 로더에 위임; 한글 원문 존재 시 기존값 보존; 인게임 미검증 |
| QB-new-quest-dialogue | `<quest_id> description`, `<quest_id> successMessageText` | 같은 `Apply`의 `QuestDescription`/`Default` | 기존 64건 보존, 배포 `quests.json`으로 32개 `traderId` 재대조 | 32개 실제 상인 확인, `QuestDescription` 출처 병기 및 서버 등록 실제 실행 미확인 |
| QB-mail | 모드 `CheckForUpdate` 및 `SendSystemMessageToPlayer` | 기존 서버 `BeforeSystemMessage` | R005 동적 버전 템플릿 1행 보존 | 버전·URL 보존, 인게임 메일 미실행 |
| QB-optional | `db/Optional/index.json`의 선택적 Black Division/Icebreaker, Black Division 별도 `Locales/en.json`과 퀘스트 경로 | 선택 모드 활성 분기 후 일반 로케일 | 서로 다른 영어가 있는 3개 키를 무턱대고 source 변형 처리하지 않음 | 설치 조건/서버 로드 순서 실제 확인 전 보류 |

신규 서버/클라이언트 훅은 만들지 않았다. 한국어 변경 뒤에도 퀘스트 조건·보상·잠금·상인 ID·클라이언트 사용자 조작을 원본 그대로 유지해야 한다. 텍스트 경로의 등록·다시 열기·언어 변경·종료는 기존 `AddonBridge/ClientLocaleModOverlay`가 담당하므로 **이번에는 실행 코드 변경 불필요**, 그러나 설치 모드 + 부모 DLL + 실제 로드 순서 검증 전까지 인게임 적용은 미확인이다.

## B-1. 동일 키·영어 공급원 대조

- 기본 `db/CustomQuests/<상인ID>/Locales/en.json`은 중복 없는 **1,937개** 로케일 키이며 `kr.json`도 1,937개. 443개 퀘스트의 `Quests/quests.json` 존재 확인. 신규/갱신 32개 신규 대사 포함.
- 원본 개발 CSV의 1,713개 키는 설치용 `Locales/en.json`에도 동일한 원문이 존재하며, **목표 ID 1,206개는 모두 실제 `AvailableForFinish[*].id`에 존재한다.** 단순 존재 확인은 실제 화면 표시/완료 조건의 일치까지 증명하지 않는다.
- `db/Optional/com.blackdiv.tacticaltoaster` 활성 시 **3개의 목표 ID**는 기본 소스와 서로 다른 영어를 사용할 수 있다. 구체 키·값·옵션은 `R008-Optional-Locale-Conflicts.csv`에 기록. 불명확한 상태에서 `source_variants` 또는 다른 모드 프로필 강제 덮어쓰기 없음.
- 사용자 제공 `en.json`과 SPT-KR 2.1.1 내 `4.1.5/en.json`은 31,550개 키·값이 일치하지만, 두 `kr.json`은 **13,795개 키만 값이 동일**하므로 동일한 한국어 데이터로 취급하지 않는다. 버전/병합 단계가 다를 수 있다.

## B-3. 독립 출력 조사와 공급원 재대조

1. **출력에서 역추적:** 설치용 퀘스트 정의 443건의 `QuestName`, `name`, `traderId`, `conditions.AvailableForFinish[*].id` → 상인별 `Locales/en.json`/`kr.json`에 실제 키 존재를 조사함. 퀘스트 UI/목표는 WTT CommonLib `CreateCustomQuests` 등록 후 글로벌 로케일 선택, 업데이트 우편은 직접 시스템 메일.
2. **공급원에서 역추적:** 개발 CSV의 1,713키, 설치용 기본 영어·한국어 파일의 1,937키, 부모의 31,550키 및 기존 프로필 515키를 각각 독립 추출. `R008-All-1713-Candidate-Audit.csv`에 원본 영/한, 부모 값, 원문 차이, 실제 목표 ID 연결, 등록 유무를 1:1 기록.
3. **차집합:** R008 적용 328건을 더한 총 843 등록 후보. **미등록 870개 = 설치용 기본 한국어가 이미 존재하는 제목 269·목표 459 + 별도 검수가 필요한 영어 제목 29·목표 113.** 한국어 기존값 728개도 의미와 게임 병합 상태에 따라 재검토해야 하므로 전체 완료가 아니다.
4. **부모 한국어 재사용 기준:** 기본 배포 `kr`과 사용자 제공 `kr`이 해당 키에서 영어 원문이고, 배포 `en` = 사용자 `en` = 부모 4.1.5 `en`인 키에 한정. `4.1.5/kr.json`에 실제 한국어가 있으며 해당 목표 조건 ID가 설치용 퀘스트에 존재해야 함. 이 조건을 만족하는 제목 113·목표 215개를 추가함.
5. **미확인 경계:** WTT CommonLib 3.x 런타임 로드 순서, SPT-KR 실제 4.1.6 설치 부모 병합 결과, 영어/한국어 전환 최종 결과, 모드의 선택 분기 및 레이드 완료/실패 UI는 확인하지 못함.

## B-4. 출력 규칙·의미·부모 한국어 보호

- 제목 113개: 4.1.5 기존 값의 `(정확한 영어 원문)` 자동 병기만 제거하여 `translation`에 한국어 본문만 작성. `display_type=quest_title`과 `match_mode=exact` 명시. 실제 UI의 제목 `한국어 (English)`는 로더에서 구성.
- 목표 215개: 한국어 본문 뒤 `\n(정확한 영어 원문)` 또는 `\n정확한 영어 원문`만 제거. `display_type=quest_objective`/`match_mode=exact`; 실제 목표 ID와 영문이 동일한 경우만 재사용. 수량/지역/무기/대상 원문이 바뀐 항목은 자동 재사용하지 않음.
- 부모 영어 원문이 다른 기존 제목 29건(예: `Test Drive - Part 4` → `Getting Some Air`, `Colleagues - Part 2` → `Tarkov-Style Diplomacy`)은 **구 번역의 새 퀘스트 의미 오염 위험** 때문에 제외. 미등록 목표 중 59건은 부모 영어가 달라졌고, 51건은 부모에 해당 키가 없으며, 추가 3건은 선택적 자료에 영어 공급원이 둘이라 별도 검사한다.
- 이미 번역된 설치용 한국어 728개에 대한 개별 의미 검수는 아직 하지 않았다. 그 값이 원문과 다르다고 해서 현재 런타임에서 사용됨을 보장하지 않으며, 기존 번역을 강제 덮어쓰지 않는다.
- 신규 원본의 사용자 조작·퀘스트 완료 조건/보상은 수정하지 않음; `src`/`server-src`/타 모드 번역 프로필 불변.

## C. 변경 파일·검증과 미완료

- **번역:** `translations/QuestBackport.json` 515 → 843행(+328). 이전 515행과 서버 메시지 1규칙 값·순서 보존. 기존 다른 모드 프로필과 신규 키 충돌 0.
- **검증기:** `docs/tools/test_questbackport_r008.py` 신설. 이전 `test_questbackport_r007.py`는 R007 범위 **최초 515행을 검증**하도록 하되, 이후 추가 328행 때문에 기존 515개 고정 제약이 오류를 내지 않도록 변경. R007 본문의 515개 의미·원문·회귀 검사는 축소하지 않음.
- **참고 자료:** 설치용 ZIP, SPT-KR 2.1.1 ZIP, 사용자 제공 영·한 로케일 원문을 `docs/reference-data/QuestBackport-0.4.0/` 아래 보존해 이후 재업로드 불필요.
- **기록:** R008 1,713 후보표, 328개 원문/번역 대응표, 32개 발화 상인, 선택 모드 3개 충돌, 검증 결과, 진행 인계. 버전 대장/근거 CSV는 0.4.0 유지하며 실제 배포 원본 해시와 검증 범위 갱신.
- `note/update.md`, 공개 README는 전체 완료 전이므로 변경하지 않음. 빌드 스크립트·C#·실제 모드 DLL 변경 없음.
- **검증:** R006/R007 회귀·R008 새 검사·전체 프로필 정적 형식 검사·빌드 입력 정적 검사·docs 구조 검사를 수행. 그 결과는 `R008-Test-Results.txt`. `dotnet`/PowerShell이 없고 게임도 없어 C# 실제 빌드와 게임 내 표시·퀘스트 완료/보상 기능 검증은 **미실시**.

## D. 다음 회차 작업

1. 나머지 영어 후보 **142개(제목 29, 목표 113)**는 실제 퀘스트 정의와 화자·지역·총기·조건을 개별 의미 대조해 번역. 선택 모드의 3개 키는 기본/선택 영어 중 실제 사용되는 분기를 먼저 확정.
2. 이미 한국어인 **728개(제목 269, 목표 459)**는 실제 1.0 조건·수량·무기·장소와 번역 의미를 비교. 필요 시 **기존 한국어 보존 규칙이 오래된 퀘스트 제목/목표를 남기는 문제**를 특정 키에 한정해 조사하고 일반적인 강제 덮어쓰기는 하지 않는다.
3. 실제 SPT 4.1.6 런타임·SPT-KR 부모 패치/WTT 등록 순서의 원문·결과 로케일 스냅샷과 게임 화면을 확인할 때만 게임 적용 단계 완료로 승격.

**R008 상태:** 부분 번역 등록·원본/부모 정적 대조 완료. 전수 의미 검수·C# 컴파일·실게임 적용은 미완료.
