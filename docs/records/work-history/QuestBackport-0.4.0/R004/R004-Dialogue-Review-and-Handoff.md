# QuestBackport 0.4.0 — R004 신규 퀘스트 대사 초안과 적용 보류 인계

## A. 기준·변경 범위

- 기준 누적 소스: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R003-Source.zip`.
- 원본: `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip`, SHA-256 `86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e`.
- 지원 식별: `com.shinniuwu.questsbackport`, 모드 0.4.0, SPT 4.1.6, 애드온 1.0.7.
- **R004 실제 작성:** `R004-Dialogue-Drafts.csv`의 한국어 초안 **64행**(신규 퀘스트 설명 32 / 완료 대사 32), 각 원문·키·출처 해시와 **화자 미확정/비활성** 표시. `R004-Source-and-Draft-Metrics.json`, 전용 정적 검증 스크립트, 본 조사·인계 기록, schema 2 인계를 추가했다.
- **R004 실제 적용 번역 행은 0개.** `translations/QuestBackport.json`에 있는 R003 신규 퀘스트 제목 32개는 바이트 단위 그대로 보존했다. 타 모드 번역, 서버/클라이언트 코드, UI, 공개 노트, 버전 대장·근거 CSV를 수정하지 않았다.
- 직접 원문과 의미를 대조하여 초안을 작성했지만 상인 ID 기반 **문체 최종 승인 및 실제 게임 적용 검증은 하지 못했다**. CSV는 인게임 로더가 사용하는 파일이 아니며 설치 파일로 배포하지 않는다.

## B-0. 생성·등록·소비 경로의 양방향 추적

| 경로 | 원본 공급원·실행 | 애드온 처리 / 표시 규칙 | R004 결과 | 미확인 분기 |
|---|---|---|---|---|
| QB-DESC | `data/wiki.json: {quest_id}.description` → `translations/en.csv: {quest_id} description` → `tools/build.py:new_quest()`에서 `description = f"{qid} description"` → `build.py:write_locales` → `db/CustomQuests/<trader_id>/Locales` → `src/Mod.cs:CreateCustomQuests` | WTT CommonLib 로케일 등록 → `src/AddonBridge.cs:AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Select`의 `quest_description` 표시 | 32개 원문-한국어 **초안만 작성**; 실제 locale 미수정 | `new_quest(t)`에서 `traderId=t["trader"]`를 읽지만 `t`는 압축본에 없는 `data/tasks_pve.json`에서 온다. 최종 서버 `kr.json`, 게임 표시 미확인 |
| QB-SUCCESS | `data/wiki.json: {quest_id}.success` → `translations/en.csv: {quest_id} successMessageText` → `tools/build.py:new_quest()`에서 `successMessageText = f"{qid} successMessageText"` → 동일 WTT 서버 생성·등록 | 동일 글로벌 로케일 병합, `successMessageText`의 일반 표시 규칙 적용. 발화 주체가 실제 퀘스트 발행 상인과 일치하는지 데이터 확인 필요 | 32개 원문-한국어 **초안만 작성**; 실제 locale 미수정 | 등록된 퀘스트의 `traderId`와 최종 로케일 원문 부재 |
| QB-TITLE | 동일 원본의 `{quest_id} name` → R003 `translations/QuestBackport.json` 32행 | `quest_title` 자동 표시 규칙 | **변경 없음** | 실제 WTT 병합·화면 표시 미검증 |
| QB-OBJECTIVE | `tools/build.py:objectives_for`, `tools/overrides.json`, `translations/en.csv` | `quest_objective`; 최종 조건 ID 근거 필요 | **변경 없음**, R003 특수 목표 8개 초안은 그대로 비활성 | 생성된 조건 ID 미확인 |
| QB-MAIL | `src/LoginNoticePatch.cs` → `MailSendService.SendSystemMessageToPlayer` | 글로벌 로케일이 아닌 직접 전송 메시지 | **변경 없음** | 실제 발송·본문·서버 번역 처리 R005 후속 |

**출력과 공급원의 독립 비교(B-3):** `data/wiki.json`에서 신규 퀘스트 32개의 `description`·`success`를 64개 추출했고, 별도 `translations/en.csv`에서 그 64개 키와 영어 원문을 역조회했다. 누락 0, 소스 불일치 0, 중복 키 0. 이는 `1,713`개 CSV 전체가 적용됐다는 뜻이 아니다. `tools/build.py`의 생성식·WTT 등록 경로를 별도로 읽었으나 빌드 결과물은 아직 확보하지 못했다.

**표시 예상과 검증 경계(B-4):** 한국어 사용자가 퀘스트 설명을 열 때 기대하는 값은 *검증된 화자의 한국어 문장 + 현행 quest_description 출처 표시*이며 원문 전체를 수동 병기하지 않는다. 성공 메시지는 *검증된 화자의 한국어 문장*만 기대한다. 한국어 원문 유지·영어·타 언어와 복수 로케일 병합은 기존 로더 보존 조건을 따른다. **현재 활성화된 64개 행이 없으므로 실제 언어별 출력은 전혀 확인되지 않았다.**

## B-1/B-2. 한국어 공급 우선순위와 발화 주체 차단 근거

1. `tools/translations.py:localize`의 한국어 선택은 직접 작성 한국어 → 타르코프 1.0 한국어 → SPT 기존 한국어(조건 충족 때) → 영어 대체이다. 현재 개발용 ZIP에는 생성된 `db/CustomQuests`, `translations/kr.csv`, 실제 SPT 글로벌 로케일이 없다. 64개가 실제로 영어로 남아 있는지 **미확인**이다.
2. `tools/build.py:new_quest(t)`의 최종 `traderId`는 `t["trader"]`이다. 입력 `t`의 공급원 `data/tasks_pve.json`은 `tools/fetch_data.py`가 별도로 받지만 이 ZIP에 없다. `data/wiki.json`의 대사 내용·어투·신규 퀘스트 제목만으로 그 ID를 확정할 수 없다.
3. 원문에 등장하는 인물 또는 말투를 보고 상인을 유추할 수 있지만, 이는 문체의 **임시 번역 선택**이지 검증된 화자 식별이 아니다. 상인별 호칭·반말·존댓말의 정확성은 **의미·화자 검수 미완료**이며 모두 blocked 처리한다.
4. `docs/reference-data/QuestBackport-0.4.0`의 원본 파일은 수정하지 않았다. 공식 공개 0.4.0 설치 ZIP의 존재는 별도 공개 릴리스 메타데이터로 확인했지만, 이 작업에서는 **그 ZIP의 실제 파일·상인 ID를 읽거나 검증하지 못했다.** 현재 소스 외의 자료가 검증되었다고 주장하지 않는다.

## B. 범위·회차 결과 요약

| 항목 | 원본 후보 | 이번 회차 상태 |
|---|---:|---|
| 신규 퀘스트 제목 | 32 | R003 실제 번역 프로필 32행 보존 / R004 변경 0 |
| 기존 퀘스트 제목 | 411 | 게임 원문·한국어 재사용 경로 미확인 |
| 퀘스트 목표 | 1,206 | 조건 ID 미확정; R003 초안 8행 보존·비활성 |
| 신규 설명 | 32 | 원문 확인+초안 작성 32 / **실제 적용 0** |
| 신규 완료 대사 | 32 | 원문 확인+초안 작성 32 / **실제 적용 0** |
| 업데이트 알림 | 별도 | 실제 전송 문구의 독립 번역은 보류 |

총 후보 **1,713** 중 R003 실사용 번역 데이터는 제목 **32행**, R004는 **비활성 64행 초안**이다. 현재 1,681 후보의 로케일 적용을 완료하지 않았으며, R002에서 찾은 기존 모드와 중복 키 **8개(동일 원문 4, 다른 원문 4)**도 기존 상태로 남겨 두었다.

## C. 검증·회귀 기록

- 원본 ZIP SHA 및 압축 파일 무결성: 확인; 원문 wiki↔en.csv 대응 64/64; 중복 없음.
- R004 전용 검사: 한국어 초안 64/64, `NOT_APPLIED`, `trader_id=미확인`, 6종 오류 주입(원문 불일치, 키 중복, 임의 활성화, 화자 추측, 빈 번역, 누락)을 감지하도록 설계·실행.
- R003 전용 검사 재실행: 제목 32행·특수 목표 비활성 8행, 다른 프로필 제목 충돌 여부 정적 통과.
- `translations/QuestBackport.json` SHA-256: `2b25097c1d0dc52676d365bf0d1346bf7320d40d4fa1a1b518ec5a47ae5455f5` (R003과 동일).
- 기존 `src/`, `server-src/`, `translations/`, `config-ui/`, `note/`, `build/`, `docs/records/versioning/` 변경 없음. 기존 프로젝트 파일의 ZIP 바이트 일치를 별도로 대조한다.
- 기타 정적/문서/인계 검사는 `R004-Validation-Results.txt` 참조. C# 실제 컴파일, 설치 ZIP 생성, WTT 등록, 인게임 로케일 표시는 **미실시**.
- 번역 초안의 품질은 원문 대조 기반 초안이며 최종 화자·상황·고유명사·게임상 조건 확인 없이 확정 번역이라고 표시하지 않는다.

## D. 후속 연결 / 남은 작업

1. 0.4.0의 생성된 `db/CustomQuests/**/Quests/quests.json`의 `traderId` 및 `Locales/en.json`·`Locales/kr.json`, 또는 **같은 버전 빌드 입력인 `data/tasks_pve.json`**을 확보해 신규 퀘스트 32개와 상인 연결을 개별 확정한다. 해당 자료가 없어 확인이 불가능하면 64개 문구를 활성화하지 않는다.
2. 화자/퀘스트 등록 경로가 확인되면 `R004-Dialogue-Drafts.csv`의 문체·인물 호칭과 원문의 의미를 한 행씩 재검수하고, 확인된 경로에 한해서 `translations/QuestBackport.json`의 `locale`에 추가한다. 기존 한국어가 우선 선택되는 키는 원문과 기대 출력이 일치하는지 판정하고 덮어쓰기를 지양한다.
3. `tools/overrides.json`의 특수 조건 8개를 포함하여 퀘스트 목표와 기존 제목을 조건 ID·부모 한국어·충돌 우선순위별로 대조한다. 서버 직접 업데이트 우편은 별도 경로로 처리한다.
4. 새 활성 행을 작성하는 회차마다 버전 대장·근거 CSV·지원 목록을 동기화하고, JSON 정적 검사·실제 로더·C# 컴파일·게임 표시를 독립 검증한다. 최종 완료 검사는 schema 2 `--require-complete`이며 현재 blocked가 남아 있으므로 **통과를 주장하지 않는다**.

**문서 후처리:** 현행 docs 정책·코드 로더의 규격 변경은 없음. 본 회차 기록은 `docs/records/work-history/QuestBackport-0.4.0/R004/`, 회차 검사 도구는 `docs/tools/`에만 기록한다. 공개 `note/update.md`는 미완료 개발 회차이므로 변경하지 않는다.
