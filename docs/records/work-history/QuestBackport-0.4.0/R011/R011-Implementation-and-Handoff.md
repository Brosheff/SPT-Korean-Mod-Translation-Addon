# QuestBackport 0.4.0 — R011 기존 한국어 문구 및 실제 조건 의미 검수

## A. 출발점과 범위

- 원본 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R010-Source.zip` (857개 항목). 원본 배포본: `docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip` (SHA256 `413fbd67fef2476273bf9f2252593897a42c2e47d84081818821e6de31558cd3`).
- 현행 문서 `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `DISTRIBUTION_LAYOUT.txt`, `배포_업데이트노트_작성지침.md`, `tools/VERIFY_WORKFLOW.md`를 재확인했습니다. 변경은 이 작업 범위에 제한했습니다.
- R010 보류 717개 중 `R010-728-Native-Korean-Reaudit.csv`의 인덱스 **0~213(214개)**를 대상으로 영어 원문·기존 한국어를 개별 비교하고 실제 443개 퀘스트 DB의 `_id`, `traderId`, 목표 조건 ID·`conditionType`·`target`을 확인했습니다. 각 행의 원문·한국어·조건·판정은 `R011-214-Individual-Meaning-Reviews.csv`에 보존했습니다.

## B-0. 원본 출력 경로와 개입 지점

- 원본 `ShinnisQuestsBackport/db/CustomQuests/<traderId>/Locales/{en,kr}.json` → CommonLib `CreateCustomQuests` 서버 등록 → 글로벌 로케일 → 게임 퀘스트 목표. 각 목표의 `AvailableForFinish[].id`는 원본 `Quests/quests.json`에 직접 대조했습니다.
- 애드온 클라이언트 `ClientLocaleModOverlay.Apply`는 이미 번역된 기존 한국어를 보호합니다. 따라서 기존 한국어 문구를 덮어쓰는 단순 JSON 행은 표시를 보증하지 않습니다.
- 기존 R010의 `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs` (`IOnLoad.OnLoadAsync`, `LocaleTable.Global[kr/kr-en].AddTransformer`) 안에 **정확한 기존 원문 가드**를 10개 더했습니다. 별도 새 로더/훅을 추가하지 않았습니다. `translations/QuestBackport.json`에 대응하는 영어 원문과 한국어 보정 본문 10행을 추가했습니다.
- 해당 퀘스트 443개와 목표 ID가 일치하고, 기존 한국어/정확한 영어 원문일 때만 교체하며, 다른 한국어·다른 문화권·원본 미설치·다른 모드·영어 source 변형은 건드리지 않습니다. 원본 수행 조건·아이템 ID·위치 ID·보상·DLL은 수정하지 않았습니다.
- 실제 `PostLoad + 105` 등록·값 적용·영어/한국어 최종 출력·언어 전환·캐시·B&B 동시 설치는 아직 실행되지 않았습니다.

## B-1. 수정 판정 10건

| 키 | 기존 문제 | 새 번역 본문 |
|---|---|---|
| `5979fc2686f77426d702a0f2` | deputy chief를 부장으로 잘못 승격한 의미 오류 | 세관(Customs)에서 보안 부책임자의 과거에 관한 정보 찾기 |
| `5a044a6c86f7747370402d91` | 원문 Shoreline 지역 누락 | 해안선(Shoreline) 헬스 리조트에서 폐쇄된 구역의 열쇠 획득하기 |
| `5a3fbab086f77421593d9bf0` | 원문 Customs 누락 | 세관(Customs)에서 배달부가 화물을 숨긴 장소 찾기 |
| `5a3fbabc86f774231d75afbe` | 원문 Customs 누락 | 세관(Customs)에서 배달부의 시신 찾기 |
| `5a3fbdb086f7745a554f0c31` | 원문 Gain access를 단순 확인하기로 약화 | 공장(Factory) 3층 사무실 복도의 잠긴 방에 들어가기 |
| `5a3fc03286f77414d64f9941` | 원문 Gain access를 방법 찾기로 오역 | 세관(Customs)의 기숙사 214호에 들어가기 |
| `5a68760f86f7743cc55d8709` | 원문에 명시된 west wing 누락 | 해안선(Shoreline) 헬스 리조트 서관에서 테라그룹 연구 관련 자료 입수하기 |
| `5ae9e1c786f77403fb3f9674` | 원문 sawmill docks on Woods 누락 | 삼림(Woods) 제재소 부두에 [쉬마그 (초록색)] 숨겨두기 |
| `5ae9e2a286f7740de4152a0a` | 원문 sawmill docks on Woods 누락 | 삼림(Woods) 제재소 부두에 [레이벤치 힙스터 리저브 선글라스] 숨겨두기 |
| `5b478cb586f7744d1a393fb5` | 원문 Interchange 지역 누락 | 인터체인지(Interchange)의 지정된 장소에 [BNTI Gzhel-K 방탄복] 숨겨두기 |

`R011-10-Native-Korean-Corrections.csv`의 각 건은 원본 퀘스트·상인·조건 ID, 내부 목적지, 배포 en/kr 원문, 기존/새 한국어를 함께 보존합니다. `source`는 수정하지 않았고, 한영병기는 C# 표시 경로에서만 생성합니다. 제목·메일·비교 대상 외 기존 로케일은 손대지 않았습니다.

## B-2. 의미 검수 판정 및 보류

| R010 보류 717개 중 R011 범위 | 수량 | 상태 |
|---|---:|---|
| 기존 번역 유지 | 200 | 영어·한국어 문구와 직접 등록 퀘스트·조건을 대조, 이 회차에서 수정할 명백한 오류 미확인 |
| R011 원문 한정 보정 | 10 | 새 번역 행과 기존 서버 처리기 보강; 정적 검사만 통과 |
| 아이템 표시명/추가 문맥 보류 | 4 | 표현을 무리하게 교체하지 않고 미해결 유지 |
| 아직 개별 의미 검수하지 못한 기존 한국어 | 503 | 다음 회차 대상으로 유지 |

**별도 보류:** 원래 728개 중 `64f5deac39e45b527a7c4235`는 영어 20명 vs 실제 완료 10명으로 R010에서 보류한 1개이며 R011의 717개 분모에 포함하지 않습니다. R009 보류한 영어/완료 조건 충돌 4개, 선택적 Black Division 원문 대체 3개 및 원본 무로케일 조건 2개도 상태를 그대로 유지합니다.

## B-3 / B-4. 표시 동작·보존 규칙

- 한국어 `kr`, `kr-en`: 정확한 0.4.0 원래 한국어/영어 값 → 한국어 보정 본문 `
(원문 영어)` 기대; 그 외 현재 값은 보존. 대상에 없거나 퀘스트 등록 전이라면 무변경.
- 영어 및 기타 언어는 원본 유지. 조건 숫자·지역·장비 모델명·FIR·레이드 제한은 실제 완료 조건과 대조할 때만 변경합니다.
- **정적 확인의 한계:** C# 실행/컴파일 및 WTT CommonLib의 마지막 후처리·실게임 화면은 확인하지 않았으므로 최종 표시값은 예상치이며, 인게임 구현을 통과로 보고하지 않습니다.

## C. 추가 검증과 범위 영향

- `R011-214-Individual-Meaning-Reviews.csv`는 214개를 원본 영어/한국어·등록 ID·조건으로 역추적합니다. 자동 ID 대조 자체를 모든 뉘앙스 검수의 증거라고 주장하지 않습니다.
- `docs/tools/test_questbackport_r011.py`는 새 번역 10개/기존 991개 보존/원본 0.4.0 정확 비교/20개 서버 원문 가드/다른 프로필 신규 키 충돌 없음/의도적 오류 주입을 정적으로 검사합니다. `test_questbackport_r010.py`는 R010의 **기존 991행/10개** 기준 검사를 누적 버전에서도 유지하도록 범위를 제한했습니다.
- 기존 다른 프로필 및 원본 모드 파일은 변경하지 않았습니다. 443개 퀘스트의 원래 완료 조건도 변경하지 않았습니다.
- `dotnet`/PowerShell 없음: 실제 .NET 10 빌드·DLL 로드·서버 트랜스포머 호출·인게임 검증 **미실시**.

## D. 다음 인계

- 아직 의미 검수가 남은 원래 한국어 503개, 아이템명 문맥 보류 4개를 대상으로 작업합니다. 다음 차수는 R010 감사표 인덱스 214 이후부터 시작하고 R011 완료 행을 중복 수정하지 않습니다.
- 영어/실제 조건 충돌 5개, 선택적 Black Division 공급원 3개, 로케일 없는 목표 2개, `kr`/`kr-en` 다른 번역 우선순위 및 실제 서버 빌드는 계속 보류.
- `mod_version`은 0.4.0 그대로이며 버전 근거 대장·CSV 동기화를 검증합니다. `note/update.md`는 최종 공개 변경점이 확정되지 않아 미수정, `note/README.md`도 설치 방식 변경 없음. 현행 docs 지침 자체는 개정하지 않았습니다.
