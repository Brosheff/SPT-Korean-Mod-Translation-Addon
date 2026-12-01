# QuestBackport 0.4.0 R006 — 신규 퀘스트 30건의 설명·완료 대사 부분 적용

## A. 원본, docs 지침 및 결정 범위
- 최신 누적 기준: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R005-Source.zip` (811개 파일).
- 원본: `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip` SHA-256 `86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e`.
- 현행 `docs/AGENTS.md`와 절차, 응답전, 번역 안내, 포맷, 문체, 인계, 배포, 검사 지침을 확인. 기존 R003 제목 32행과 R005 시스템 우편 1규칙, 다른 번역 프로필 및 모든 C# 코드를 보존.
- 원본 `data/wiki.json`의 신규 퀘스트 32개 × 설명·완료 2문구를 `translations/en.csv`의 `{qid} description`, `{qid} successMessageText`와 정확한 키/영문값으로 대조.
- 이번 R006: **60개의 신규 locale 행을 활성화**(30개 퀘스트 × 2), 확인 불충분한 2개 퀘스트 × 2행 **4개 보류**. `translations/QuestBackport.json` locale 누적 92(제목 32 + 설명·완료 60). 원본 모드 파일은 수정하지 않음.

## B-0. 실제 표시 경로와 이전 기능 보호
- 원본 개발용 모드의 `tools/build.py:new_quest()`가 외부 `data/tasks_pve.json`의 `trader` ID를 `traderId`로 읽고, 신규 퀘스트용 locale `{qid} description` / `{qid} successMessageText`를 생성한다. 생성물 `db/CustomQuests/<trader>/Locales`는 `src/Mod.cs`의 WTT CommonLib `CreateCustomQuests`를 통해 등록된다.
- 애드온 기존 글로벌 locale overlay는 `translations/*.json`의 `channels.locale`를 병합하며 `key`와 실제 `source`가 일치하는 한국어 행만 번역한다. 기존 한국어를 보호하는 분기가 있어 **활성 행 수가 실제 한국어 변경 수나 인게임 검증 수를 뜻하지 않는다**.
- 설명 30행은 `display_type=quest_description`로, 한국어/한영 설정에서 기존 부모가 `\n(mod_name)`를 출력할 수 있다. `successMessageText` 30행은 평문으로 둔다. 영문 원문 병기·모드명 접미사는 번역 본문에 직접 쓰지 않았다.
- 60행에 `match_mode=exact` 명시. 자동 상속이 새 그룹에서 `segment`가 되는 부작용을 막고, 다른 프로필에 동일한 locale 키가 없는지 전역 확인. 해당 키의 최종 클라이언트 locale 값 또는 WTT 등록 시점은 미확인.
- 신규 Harmony, 퀘스트 로직, 보상, 기존 상인 메시지, F12, 알림·메일 처리 코드는 변경하지 않았다.

## B-3. 공급원과 출력 경로의 양측 조사 / 외부 정보 구분
- **사용자 제공 원본에서 직접 확인**: 32개 신규 퀘스트, 64개 dialogue 키·원문, `new_quest()`의 locale 키 구성과 `traderId` 할당식, `CreateCustomQuests` 등록. **불명확**: 원본 ZIP에 `data/tasks_pve.json`, 생성된 `db/CustomQuests`, 한국어 생성 로케일이 없음. 따라서 0.4.0 빌드가 실제로 사용하는 상인 ID와 게임 언어에서 표시되는 영어 원문은 검증하지 못함.
- **외부에서 확인한 동일 퀘스트 ID별 참고 데이터**: `szepiz/tarkov-quest-data`의 `api/quests/core.json`에서 27개 ID·trader 이름, `fs-c/tarkdar`의 `web/src/model/quests.fixture.json`에서 2개 ID·trader ID(테라피스트·스키어), `muedsa/tarkov-tools`의 `public/tarkov/data/pve/foundInRaidTaskItems.json`에서 1개 ID·Ragman. 이 자료는 공식 QuestBackport 0.4.0 `tasks_pve.json`이 **아니다**. 일부는 `the-hideout/tarkov-data-manager`의 `missing_quests.json`에서도 같은 ID와 상인 ID가 교차 일치했다.
- 전체 32건 중 30건을 **외부 동일-ID 근거에 의한 상인 잠정 확인**으로 분류해 해당 화자 문체를 검수하고 60행을 등록했다. 실제 생성 퀘스트의 제공자가 동일하다는 보장은 없다. 상세 경로·trader ID·활성 상태는 `R006-Confirmed-Trader-Quest-Index.csv` 및 `R006-Dialogue-Trader-Mapping.csv`에 기록.
- `Akimbo` (`6a7af2e48fddc3979d0510b8`)와 `Sisyphus` (`6a7b0df31ea00c9a980e2742`)는 신뢰할 만한 동일-ID 구조화 상인 값의 직접 대조가 없어 4개 대사 보류. 퀘스트 제목 2개는 이미 R003 기준 등록을 보존.
- 분류 범위: 원본 영어 CSV 후보 1,713행 중 누적 활성 92행, **추가 판정 필요 1,621행**(대사 4행 포함). 원본 CSV를 누락 없이 한국어로 표시했다고 주장하지 않는다. 시스템 우편은 이 CSV 밖 별도 1행.

## B-4. 표시/문체와 원본 보존 비교
| 분류 | `kr` 및 `kr-en`의 코드상 기대 | `en`의 코드상 기대 | 보존 대상 | 검증 수준 |
|---|---|---|---|---|
| 30 신규 설명 | 확정된 한국어 대사 + 부모 `\n(mod_name)` | 원문 영어 | 원본 줄바꿈·태그·식별자, 모드명 중복 방지 | 정적 번역 원문·표시 종류 확인; 실제 화면 미확인 |
| 30 신규 완료 대사 | 화자별 한국어 평문 | 원문 영어 | 상인·성공/보상 조건, 원문 병기 없음 | 정적 키/문체/원문 확인; 실제 화면 미확인 |
| 보류 2퀘스트의 4개 대사 | 기존 영어/부모 번역 유지 | 원문 영어 | 불확실한 화자에 대한 무리한 번역 금지 | 비활성 상태 검사 |
| 기존 제목·시스템 알림 | R003 32개 + R005 우편 템플릿 규칙 유지 | 기존 영어 | 코드 자동 병기·치환 변수·타 프로필 | R003/R005 회귀 시험 통과 |

- R004의 64개 번역 초안은 **역사적 자료이므로 변경하지 않음**. R006 별도 CSV에 실제 화자 근거와 최종 사용 번역문을 기록.
- 예거의 어투 `...들었어` → `...들었네`, 프라퍼 성공 대사의 `...좋겠어` → `...좋겠네` 두 부분을 확인된 등장인물의 표현에 맞춰 다듬었다. 상인별 참고 대사는 4.0.13의 일부만 포함되므로 완전한 동작 검증이나 전체 바닐라 스타일과의 일치는 아직 단정할 수 없다.

## C. 실제 수정·테스트·미실시
- 수정: `translations/QuestBackport.json` (locale 60행 추가); 기존 R003/R004/R005 검사 도구가 누적 번역 행을 R003 기존 제목 보존과 혼동하지 않도록 **제목 앞 32행만** 비교하게 변경. 기존 음성 시험 6종도 제목 행 제거를 검사하도록 업데이트. `docs/tools/test_questbackport_r006.py` 신규 6종 음성 대조 시험.
- 버전 대장과 버전 근거 CSV의 **QuestBackport 항목만** R006 적용/미확인 상태로 수정. `note/update.md`는 아직 전수 한글화가 아니므로 미수정.
- 실행: R001~R006 검사, 전체 프로필 형식 검사, 정적 원본/소스 검사, docs 구조, schema 2 진행형 handoff 검사. 각각의 실행 결과를 별도 기록.
- C# 실제 컴파일·WTT 서비스 등록·SPT 인게임 화면·모든 1,713행 의미 검수는 **미실시/미완료**. 빌드에 필요한 `dotnet` 실행파일을 이 컨테이너에서 확인하지 못함. 이 범위를 `--require-complete` 합격으로 바꾸지 않는다.

## D. R007 인계
1. 공식 0.4.0 바이너리 모드 또는 `data/tasks_pve.json`을 확보해 32개 퀘스트의 실제 `traderId`를 30개 외부 정보와 독립적으로 대조하고, 특히 보류 `Akimbo`, `Sisyphus`의 상인·대사 4개 확정. 외부 데이터와 다를 경우 해당 활성 번역의 화자 문체도 수정.
2. 빌드된 각 언어 `kr.json` 및 SPT 기존 한국어와 최종 등록 우선순위 조사. 1,621개 후보를 실제 필요한 목표·기존 제목·설명으로 나누어 누락 판정, R002 동일 키 충돌 8개 보존(영문 불일치 4).
3. 가능한 환경에서 .NET 실제 로딩/기능 및 게임 표시 검증. 기존 번역 보존과 사용자 언어별 표시, 신규 퀘스트 등록/보상을 별도 확인.
