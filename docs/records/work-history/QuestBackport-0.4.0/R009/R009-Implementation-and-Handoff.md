# QuestBackport 0.4.0 — R009 실제 목표 조건 대조 및 영어 후보 번역

## A. 누적 원본과 규칙

- **기준:** 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R008-Source.zip` (번역 843개, 우편 1규칙).
- **모드 기준:** 사용자 제공 `ShinnisQuestsBackport-0.4.0.zip`의 실제 `db/CustomQuests/<traderId>/Quests/quests.json`, `Locales/{en,kr}.json`. 빌드용 개발 소스 `1.0-QuestBackport-0.4.0.zip`의 `translations/en.csv` 1,713개는 전체 후보 대조 기준.
- **부모 참고:** 사용자 제공 `kr.json`·`en.json` 및 `SPT-KR-2.1.1.zip`의 SPT 4.1.5 locale은 R008에서 대조함. **실제 SPT 4.1.6 최종 병합 로케일이라고 주장하지 않음.**
- **현행 docs:** `AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, 인계 양식 및 검사 안내 적용. 특별한 새 규칙은 생성하지 않음.
- **실행 코드:** `src/AddonBridge.cs`의 `AfterMerge` → `src/ClientLocaleModOverlay.cs`의 원문/기존 한국어 보호 → `src/LocaleDisplayRules.cs`의 `QuestTitle`/`QuestObjective`. 원본 WTT CommonLib의 `CreateCustomQuests` 로케일 등록은 이번 회차에 실행하지 않음.

## B-0. 경로별 편집 명세 및 원본 기능 보존

| 출력 | 원본 등록·데이터 | 애드온 소비자 | R009 편집 | 기대 출력·보류 |
|---|---|---|---|---|
| 퀘스트 제목 | 상인별 퀘스트 정의 `_id`와 `<id> name` 로케일 | `AfterMerge` → `ClientLocaleModOverlay.Apply` → `QuestTitle` | `translations/QuestBackport.json`에 29건 `exact/quest_title` 추가 | 로더가 영어와 일치할 때 한국어 `(영문 제목)` 자동 병기; 기존 한국어는 보존 |
| 퀘스트 목표 | `AvailableForFinish[*].id`와 같은 ID의 원문 | 같은 호출 경로 `exact/quest_objective` | 목표 113개 초안 작성 중 **109개만 활성 등록**, 4개는 `quests.json`의 조건과 영어 문구가 충돌해 보류 | 로더가 영어와 일치할 때 `한국어\n(영문 목표)`; 목표 수량·맵·처치 조건/완료 처리는 무변경 |
| 기존 한국어 | 배포 `Locales/kr.json`에 이미 한국어 728개 | 공용 병합 보호 로직 | **변경 없음**, 728개 키별 검토표 및 발견한 원문 불일치 11개 기록 | 기존 한국어 보존; 의미 전수검수 및 실제 병합 화면은 미검증 |
| 선택적 Black Division | `db/Optional/com.blackdiv.tacticaltoaster/.../Locales/en.json` | 조건부 등록 후 공용 병합 | 다른 영어 원문 3키는 기본 원문에 대해서만 지원하며 선택적 공급원은 보류 | 실제 활성 모드/로드 순서 미확인, `source_variants` 조작 금지 |
| 시스템 업데이트 우편 | `CheckForUpdate` → `SendSystemMessageToPlayer` | 기존 `BeforeSystemMessage` | R005 1규칙 변경 없음 | 동적 버전·URL·원본 우편 동작 유지; 실제 게임 수신 미확인 |

원본 퀘스트 정의·조건·보상·상인 ID·모드 DLL은 수정하지 않았다. 신규 훅을 추가하지 않고 기존 프로필에만 데이터를 추가했다. 게임 내부 실행과 언어 변경/캐시는 미검증.

## B-1/B-3. 양방향 원본 조사·차집합

- **출력에서 역추적:** 배포 443개 퀘스트 정의의 제목/목표와 1,206개 `AvailableForFinish[*].id`에서 실제 공급원인 1,937개 영어·한국어 키를 역추적. 142개 영어 후보의 ID/영어/상인/퀘스트 연결은 `R009-142-English-Translations.csv`에 보존.
- **공급원에서 역추적:** 원본 개발 CSV 1,713개 → R008 기존 프로필 843개 → R009 영어 후보 142개 및 기존 한국어 728개를 독립 집계. `R009-All-1713-Candidate-Audit.csv`에 전수 대응을 기록. 142개 초안 중 138개 등록(제목 29, 목표 109), 4개 보류; 전체 **843+138+4+728=1,713**개로 후보 키가 누락 없이 분류됨.
- **기존 한국어 728개는 번역 프로필에 중복 삽입하지 않음.** 한국어 소스와 영어 키·값의 구조 대조 728건을 수행했으나, **개별 한국어 의미 검수를 728개 모두 완료하지 않음.** 이번 회차에서 명확한 문구/조건 차이 후보 11개를 별도 발견·검토했고, 나머지 717개는 의미 검수 미완료로 남김.
- **선택적 원문 차이 3개**는 R008 `R008-Optional-Locale-Conflicts.csv`의 상태 그대로 보존. 각 키는 기본 소스 영어 번역만 검사했고 선택 소스 영어에 대해서는 로딩/게임 미확인.

## B-4. 원문과 실제 조건이 다른 4개 (새 번역 활성 보류)

| 후보 번호 | 키 | 근거 / 실질적 위험 |
|---|---|---|
| #15 Hunting Trip | `5fd8aa3206fb3a6b8154a2c3` | 영어는 *Shturman headshot*이지만 실제 `Kills.bodyPart=[]`이고 대상은 여러 보스 역할의 배열. 그대로 확정하면 플레이어에게 잘못된 처치 조건 안내 가능 |
| #30 Counteraction | `61a61c085d06a344766f3a29` | 영어는 Reserve 포함, 실제 `Location.target`은 Lighthouse/Sandbox/Shoreline/TarkovStreets이며 `RezervBase` 제외 |
| #93 Professional Fitness - Part 2 | `6978907718bd6d7cbd0e8b91` | 영어는 *any target*, 실제 `Kills.target=AnyPmc` |
| #94 Hold the Lead | `69789660b2187365e70bb94d` | 영어는 *any target*, 실제 `Kills.target=AnyPmc` |

영어 원문 자체가 실제 게임 실행 조건과 다른 상태를 번역만으로 해결했다고 주장하지 않는다. R009 기록에는 한국어 초안을 보존하되 프로필에 활성 등록하지 않았다. 원본·게임 동작 근거를 확인한 후 어떤 문구가 유효한지 확정해야 한다.

## 기존 한국어의 의미/정합성 우려 11개 — 원본 직접 수정 없음

- **20명과 10명 충돌:** `64f5deac39e45b527a7c4235`의 영어는 "Eliminate 20 PMCs"지만 실제 완료 조건 `value=10`. 한국어에는 수량 없음. 어느 수치를 번역에 명시해야 하는지는 **원본 소스 내에서 상충하므로 보류**.
- **장비명 오류:** `69c2745137b8de0e367891c6`의 영어는 `MS2000 Marker`인데 기존 한국어는 `MS200`.
- **한 레이드 조건 누락:** `6a7af67630b640e1392221b7`, `6a7af6808295795b9de6d790`은 영어 `In one raid`, 실제 `oneSessionOnly=true`인데 한국어에 누락.
- **헤드샷 조건 누락:** `6a5cd2178fd7c2b201032f41`은 영어 headshot 및 실제 `Kills.bodyPart=[Head]`, 기존 한국어에 누락.
- **FIR 조건 표현 누락:** `5ec79fb273279f683254baaa`, `5f75d4558f70ca7a1d684dac`, `5f75d521edb90b73913272a3`, `60d074ef401d874962160aee`는 영어에 *found in raid*가 있으나 한국어에는 명시되지 않음. 실제 인게임 아이템 조건이 해당 요구를 집행하는지는 별도 시험 필요.
- **장소 누락:** `64b694c8a857ea477002a408`의 영어·조건은 Woods 또는 Reserve지만 한국어는 Woods만 기재.
- **깨진 문장:** `65e08aa9f5879b2586d5fd4c`의 영어·조건은 Ground Zero 또는 Interchange지만 한국어는 `... 혹은 서 UNTAR ...`로 손상돼 두 번째 장소가 표시되지 않음.

자세한 영어·한국어·퀘스트 ID 및 개별 사유는 `R009-728-Existing-Korean-Semantic-Audit.csv`에 있다. **원본 `kr.json` 및 모드 ZIP은 변경하지 않았다.** 이 11개 중 일부는 영어 자체가 실제 조건과 다른 것으로 밝혀졌고, 최종 언어 병합 단계도 미실행이므로 오류 발견을 인게임 수정 완료와 혼동하지 않는다.

## C. 실제 변경 및 검증

- `translations/QuestBackport.json`: 활성 locale **843→981(+138)**. 초기 R008 843행·메일 1규칙 전부 보호, 기존 다른 모드 프로필·`src/`·`server-src/`·원본 모드 파일은 변경하지 않음.
- R009 증거: 142개 초안/조건 대조 CSV, 기존 한국어 728개 리뷰 CSV, 전체 1,713개 후보 상태 CSV, R009 지표·검증/인계 자료 추가.
- `docs/tools/test_questbackport_r009.py`는 원본 ZIP/조건/로케일과 138개 활성 행·4개 보류를 직접 대조하고 누적 843개 및 728개 기존 한국어 보존을 검증한다. 잘못된 원문, 중복 키, 보류 항목 임의 활성화의 음성 시험 3종 포함.
- 버전 근거 원본 `0.4.0` 및 배포 ZIP SHA256 `413fbd67fef2476273bf9f2252593897a42c2e47d84081818821e6de31558cd3` 보존. 원본 검증 상태만 갱신하고 런타임 호환 검증으로 격상하지 않음.
- 실제 검증 로그: `R009-Test-Results.txt`. 정적 유효성·변경 보존 및 문서 검사와 C# 빌드·게임 실행을 엄격히 구분.

## D. 다음 회차 우선순위

1. **기존 한국어 728개 전수 의미 검수**: 11개 발견 사례를 시작점으로 조건 ID·수량·무기·장소·화자와 대조. 검수하지 않은 717개를 통과로 판정 금지.
2. **새 번역 보류 4개**: 실제 완료 조건과 UI 원문이 다른 이유·제작자 의도를 원본 관련 분기 또는 사용자의 실행 증거로 확인한 뒤 정확한 안내로 확정. **영어만 보고 확정 금지.**
3. **Black Division 선택 영어 3개**: 설치·활성·WTT CommonLib 등록 순서와 최종 로케일 확인. 검증 없이 `source_variants` 추가하지 않음.
4. **SPT 4.1.6 최종 언어 병합·게임 확인**: 부모 SPT-KR 2.1.1(4.1.5 자료)와 현장 설치 차이를 구분해 원문 스냅샷·번역/원본 기능 회귀 수행.

## E. 작업 종료 문서 점검

| 문서 | 조치 |
|---|---|
| `docs/번역작업안내서.md`·Prompt·공통 규칙 | 현행 규칙 변경 없음 |
| `docs/records/work-history/QuestBackport-0.4.0/R009/` | R009 수정 내역·증거·검사·인계 추가 |
| `docs/records/versioning/` 대장과 근거 CSV | R009의 버전 0.4.0 유지 및 정적 검증 범위 갱신 |
| `note/README.md`·`note/번역지원모드목록.md` | 설치 방법/지원 버전 변경 없음 (지원 목록 자동 생성 시 정합성만 점검) |
| `note/update.md` | 아직 신규 모드 전체 완성·실제 게임 적용 미확인이므로 R009 과정 일지를 공개 노트에 추가하지 않음 |
| C# 소스·배포 ZIP | C# 코드 변경 없음, 소스 누적 ZIP만 생성하며 실제 설치용 배포물 아님 |

**R009 상태:** 실사용 번역 데이터 138행 추가 및 정적 검사 수행; 4개 실제 조건 불일치 보류, 기존 한국어 728개 의미 전수 검수와 게임/빌드 미실시. 최종 완료 아님.

**인계 hash 주의:** schema 2 `baseline`은 R001 기준으로 QuestBackport 번역 프로필이 없는 시점이므로, R009 `changes.before`는 R008 소스 해시를 baseline이라고 오인하지 않도록 `null`로 둡니다. 별도로 R008 원본 소스 ZIP의 `translations/QuestBackport.json` SHA256은 `f6b7bc140cb1d8d7349ffa575541bb562f0105735c2d72895d892b8a1d581267`이고, R009의 첫 843행 해시와 `test_questbackport_r009.py`가 누적 내용 보존을 검사합니다.
