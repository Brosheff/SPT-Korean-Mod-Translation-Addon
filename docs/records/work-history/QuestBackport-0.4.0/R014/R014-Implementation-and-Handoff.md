# QuestBackport 0.4.0 — R014 보류 원문·아이템 ID 재조사 및 부모 로케일 보완

## A. 실제 입력과 docs 확인

- 최신 작업 기준: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R013-Source.zip` (기존 880개 파일 보존 대상).
- 확인한 지침: `docs/AGENTS.md`의 진입 순서에 따라 `모드번역_작업절차.md` 0·0-A, `응답전_필수확인.md`, `번역작업안내서.md` 2-5/신규 모드·로더 조사, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`를 실제 원본 코드·JSON과 대조. 문서가 이력을 대체하지 않음.
- 원본: `docs/reference-data/QuestBackport-0.4.0/ShinnisQuestsBackport-0.4.0.zip` (실제 설치용; SHA256 `413fbd67fef2476273bf9f2252593897a42c2e47d84081818821e6de31558cd3`), 사용자 제공 `user-supplied-{en,kr}.json` (각 31,550개 키).
- 원본 설치용 `db/CustomQuests/<상인 ID>/Quests/quests.json`의 퀘스트 443개·`AvailableForFinish` 조건 1,208개 및 상인별 `Locales/en.json`, `Locales/kr.json` 각 1,937개 키를 사용. 코드는 R013 누적본과 원본 모드 제작자의 동작을 비교하며 보존.

## B-0 ~ B-2. 공급원, 호출 경로, 수정 위치

- 모드의 `Quests/quests.json` 조건 ID/타깃 아이템 ID는 목표 문구의 실제 의미 검증 근거. `Locales/{en,kr}.json`에 존재하는 목표만 원본 배포 로케일로 처리. 두 누락 키는 부모 SPT `en.json`·`kr.json`의 값을 별도 입력으로 판정하며 모드 언어 파일이 누락되었다고 한글화 불가능하다고 단정하지 않음.
- 실제 등록/출력의 기대 경로: QuestBackport + WTT CommonLib의 CustomQuests 등록 → 글로벌 로케일 → 애드온 `AddonBridge.AfterMerge`/`ClientLocaleModOverlay.Apply` → 게임 퀘스트 패널. 기존 한국어는 클라이언트 기본 overlay가 보존하므로 R010의 `QuestBackportLocales : IOnLoad` PostLoad + 105 트랜스포머를 통해 **기존 한국어 오역 3건만** exact-source/모드 버전/조건 ID/기존 값/한국어 culture 가드로 보정.
- 변경: `translations/QuestBackport.json`에 `quest_objective` 정확 원문 4개. 서버 `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs`의 `OriginalKorean` 72→75개. 기존 1,053개 로케일·업데이트 시스템 우편 1개·원본 퀘스트 조건·다른 번역 프로필은 수정하지 않음.
- 서버의 일치 검사: 모드 DLL/설치 폴더/퀘스트 443개/대표 퀘스트 등록/조건 ID 모두 일치하고 `en`과 `kr` 공급원 및 현재 값이 정확히 일치할 때 한국어 전용 transformer 적용. 다른 언어, 타 한국어 번역, 원문이 다른 버전은 건드리지 않도록 설계. **이것은 코드상 예상 경로로, 실제 실행/순서 검증이 아님.**

## B-3. 네 건의 물품 명칭 보류 재판정

`R014-Four-Item-Name-Reviews.csv`에서 원본 영어·한국어·quest/trader/condition/target item/부모 EN/KR 아이템명을 행별 대조:

1. `59674fe586f7744f4e358aa2` — `LeaveItemAtLocation.target=591092ef86f7747bb8703422`, 기본 KR 아이템명 `보안 케이스 0022`. 원본 장소/숨기기 동작 유지, 정확한 물품 이름으로 보정.
2. `5969fa4886f7741ddb481544` — `FindItem.target=5910922b86f7747d96753483`, 기본 EN `Carbon case`/KR `카본 가방`; 기존 한국어의 `의료장비`라는 근거 없는 속성을 제거하고 원본 device/case 표현 반영.
3. `596b44b686f77457cb50ecca` — `FindItem.target=593965cf86f774087a77e1b6`, 기본 KR `보안 케이스 0048`; 기존 한국어도 같은 이름을 사용하므로 **보존** (신규 규칙 생성 금지).
4. `5ae9e55886f77445315f662a` — `FindItem.target=5ad7247386f7747487619dc3`, 기본 영/한 아이템명은 영문 `Goshan cash register key`, R013 확정 명칭 `고샨 계산대 열쇠` 반영. 원문에 없는 지도/조건을 덧붙이지 않고 `[고샨 계산대 열쇠] 획득하기`로 보정.

결과: **3개 보정, 1개 보존**. 별도의 아이템 ID 수정·원본 게임 변경 없음.

## B-4. 이전의 모드 로케일 누락 2건 — 부모 출처 판정

1. `66aba85403e0ee3101042878`: 원본 `AvailableForFinish`의 `CounterCreator` → `VisitPlace`, `target=Labs_transits`, `oneSessionOnly=true`. 설치용 모드의 EN/KR 로케일에는 키 부재. 사용자 부모 EN/KR에는 **둘 다 영어** `Locate the passage leading to The Lab on Streets of Tarkov (In one raid)`. 한국어 `타르코프 시내(Streets of Tarkov)에서 연구소(The Lab)로 이어지는 통로 찾기 (한 레이드 내에)`를 정확 원문 로케일에 등록. 부모 글로벌 키가 클라이언트 overlay에 전달될 때만 번역됨. `seed_missing`으로 임의 생성하지 않음.
2. `67dc393c6089aa48050efa02`: 설치 모드 EN/KR 키는 없지만 부모 EN `Go to Woods or Streets of Tarkov`와 KR `삼림 혹은 타르코프 시내로 가기`가 존재. 기존 한국어 의미가 맞으므로 번역 프로필 미등록.

이 두 항목의 SPT에서 최종 등록되는 언어 경로 및 모드와의 우선순위는 실게임에서 미확인. 단순히 설치용 로케일 키가 없다는 이유만으로 `미번역 2개`로 처리한 과거 분류를 교정함.

## C. 기존 코드 보존, 남은 미확인

- 누적 로케일 **1,053→1,057개**, 서버 native Korean 가드 **72→75개**, 우편 1건 유지. 기존 신규 퀘스트 제목/대사, R007-R013 목표, R009에서 보류한 영어·실제 조건 충돌 4건은 변경하지 않음.
- R013에서 보류한 7건 중 **아이템 이름 4건은 3개 수정/1개 유지로 판정**. R012 원문·효과 충돌 2건 및 기존 영어 PMC 20명/실제 10명 충돌 1건은 미해결. 추가로 R009 영어/실제 조건 충돌 4건, Black Division 변형 원문 3건은 미검증.
- 원본 개발 소스 전수 확인 요구사항과 Schema2 완료 검사에서 보류된 199건은 현재까지 완결 판정하지 않음. 문구 판정과 실제 게임 동작을 구분함.
- `note/update.md`, 원본 QuestBackport 데이터, 나머지 번역 프로필 및 기존 퀘스트/보상/실행 로직은 변경하지 않음.

## D. 검증과 보고 제한

- R014 전용 검사 `docs/tools/test_questbackport_r014.py`: 네 아이템의 원본 조건/타깃/부모 아이템 이름, 로케일 누락 2키의 부모 근거, 기존 1,053개 행 보존, 새 4행, native guard 75개, 기존 교차 프로필 중복/보류 4건 보존, 정확 일치 및 다른 버전·다른 한국어·다른 언어 음성 입력에 대한 **정적 조건**을 점검.
- 전체 R001~R014 회귀 검사·프로필 스키마·소스 사전 검사·docs 레이아웃·진행형 인계·ZIP 무결성은 `R014-Test-Results.txt`에 실제 실행 후 기록. 실패는 수정 또는 미통과로 기록하고 과장하지 않음.
- **.NET/C# 컴파일, 실제 SPT 4.1.6 + WTT CommonLib 로더 기동, `LocaleTable.AddTransformer` 호출과 언어 간 우선순위, UI·업데이트 메시지·캐시·역방향 회귀·인게임 번역은 미실시.** C# 구문 사전검사는 컴파일을 대신하지 못함.

## E. 차기 회차

- 실제 서버의 post-load transformer 적용/빌드 및 한국어 원문 변경 여부, 런타임 프로필 경로를 검증.
- 영어·실제 조건 충돌 5건, R012 추가 원문/효과 2건, Black Division 선택적 3건은 원본 제작자 근거나 실제 게임 확인 전 임의 수정 금지.
- Schema2 `--require-complete` 미충족을 유지한 채 R014 누적본을 인계하며, 전체 한글화 완료/실게임 정상 작동이라고 선언하지 않음.
