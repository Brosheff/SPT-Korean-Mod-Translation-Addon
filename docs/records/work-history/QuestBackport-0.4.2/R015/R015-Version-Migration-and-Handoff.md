# QuestBackport 0.4.2 — R015 원본 업데이트·기존 번역 보존·보류 재검사

## A. 범위 및 문서

- 사용자 지정 기준은 **0.4.2**. 최신 애드온은 R014 누적 소스였고, 기존 0.4.0 R001–R014 작업 기록을 삭제하거나 새 버전 실측으로 가장하지 않음.
- 실제로 읽은 현행 지침: `docs/AGENTS.md`, `모드번역_작업절차.md` 0/0-A 및 2-A, `응답전_필수확인.md`, `번역작업안내서.md`의 모드 조사·출력 경로·2-3~2-5, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`; 버전 기록·지원 목록 작성 규칙도 대조.
- 사용자 제공 **배포본**: `docs/reference-data/QuestBackport-0.4.2/ShinnisQuestsBackport-0.4.2.zip`, SHA256 `19865fc81e26d18063ba676e40d98f12875306f6d27a37ae3868b8d3682ecaa4`.
- 사용자 제공 **개발 소스**: `docs/reference-data/QuestBackport-0.4.2/1.0-QuestBackport-0.4.2.zip`, SHA256 `c7361e2fde5bcef54245471f221f99c6ce54e6cfcb35ef88d79045b3c2c6500a`.
- 비교 기준 0.4.0 개발 소스와 배포본은 기존 `docs/reference-data/QuestBackport-0.4.0/`에 보존. 이전 0.4.0 작업 기록의 증거를 소급 수정하지 않음.

## B-0. 실행 구성·공급원·소비 경로

- 개발 소스 `src/Mod.cs`의 메타데이터는 `com.shinniuwu.questsbackport`, `Version("0.4.2")`이며, `WTTServerCommonLib.CustomQuestService.CreateCustomQuests()` 호출 후 선택적 `LoadOptional()`이 대체 퀘스트를 적용. 해금·순서의 `QuestTierPatch`는 0.4.2에서 수정됨. WTT-ContentBackport 서버와 WTT-ClientCommonLib/ContentBackport 클라이언트를 필요로 함.
- 실제 배포 `db/CustomQuests/<traderId>/Quests/quests.json` → 완료 조건 ID/상인 ID, `Locales/en.json`·`kr.json` → 목표·제목·대사 로케일. **기본 로케일과 `db/Optional`의 별도 Black Division 로케일을 합쳐서 비교하지 않음**.
- 애드온 `translations/QuestBackport.json`의 `locale`(목표·제목·대사) 및 `server_messages` 1행은 기존 공용 로더/문자 메시지 경로에서 소비. 기존 한국어 값은 일반 overlay가 보호하므로 `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs`의 `PostLoad+105` `LocaleTable.Global.AddTransformer`에 75개 기존 한국어의 **정확 원문일 때만** 동작하도록 제한한 규칙을 유지함. 다른 언어·기타 한국어·원문이 바뀐 경우 보존. 실제 CommonLib → 글로벌 로케일 병합 → 클라이언트 표시 연결은 게임에서 미확인.
- 이번 회차에서는 기존 텍스트·로더/퀘스트 로직을 재작성하지 않고 `mod_version` 기록, 서버 가드의 프로필 버전 확인 상수, R001~R014 회귀 스크립트의 현재 메타데이터 기대값만 변경. 서버의 `ExpectedQuestCount=443`, `KnownNewQuest`, `OriginalKorean` 75개, `ReadRules`, `AddTransformer` 동작은 수정하지 않음.

## B-1. 0.4.0과 설치용 0.4.2의 차이

- 두 배포본 모두 기본 퀘스트 정의 **443개**, 상인별 기본 영문 **1,937키**·한국어 **1,937키**, 목표 완료 조건 `AvailableForFinish` 동일.
- 기존 퀘스트 정의 13개만 변경되며, 13개 모두 `conditions.AvailableForStart`만 변경됨. CSV `R015-Changed-Quest-Gates.csv`에는 퀘스트 ID·영어 이름·상인·변경 전후 시작 조건 JSON을 보존. `QuestTiers.json`, `QuestSideData.json`, 모드 DLL 등도 변경됨. 이는 해금 조건 구현 변경이며 번역 문구 변경이 아님.
- 개발 소스 `translations/en.csv`도 0.4.0과 0.4.2 모두 **1,713행**(헤더 제외)이고 내용 동일. 개발 소스의 추가 이미지 파일은 빌드 자료로, 번역 문자열이 아니므로 신규 번역으로 계산하지 않음.
- 기존 애드온 `locale` **1,057개 중 1,056개**는 0.4.2 기본 영문 로케일에서 동일 키·동일 영어 원문이 실제 존재. 1개(`66aba85403e0ee3101042878`)는 이전 R014에서 확인한 **SPT 부모 로케일 전용** 키이므로 모드 로케일 부재가 번역 오류라는 뜻은 아님. CSV `R015-1057-Profile-Source-Matches.csv`에서 개별 추적.
- 선택적 Black Division 로케일 3건은 기본 데이터의 `the Goons`/`Knight` 대체 목표와 **영어 원문이 다름**. 해당 3개 키는 `R015-Black-Division-Optional-Sources.csv`에 따로 기록. 기본 0.4.2 번역 1,056개와 혼동하지 않고, 선택적 경로의 한글화는 미검증으로 유지.

## B-2. 보류 5건 재판정

- 기존 R009 영어·실제 완료 조건 충돌 **4개**(`Hunting Trip`, `Counteraction`, `Professional Fitness - Part 2`, `Hold the Lead`)와 R013 기존 한국어 충돌 **1개**(`Job for a Patriot`, AK-12 20명/실제 10명) 총 5개에 대해 원본 영어가 0.4.0과 **문자 단위로 동일**함을 확인.
- 모든 퀘스트의 `AvailableForFinish`가 0.4.0과 0.4.2 사이에 동일하므로, 다섯 건의 불일치가 새 버전에서 수정되었다고 판단할 근거 없음. `R015-5-Held-Conditions.csv`에 정확한 5개 **조건 ID**와 양쪽 원문을 기록. 앞서 작성한 번역 초안 4개는 활성화하지 않음. AK-12 목표 원래 한국어도 임의 수치 수정하지 않음.
- 완료 조건·안내 문구 중 어느 쪽이 제작자의 의도인지 공개 답변/인게임 판정 증거는 없음. 조건 해석에 대한 0.4.2 실제 실행 여부 미확인.

## C. 반영 범위·회귀 위험

- 실제 코드 변경: `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs` `ModVersion` 0.4.0→0.4.2 및 원본 버전 주석. `translations/QuestBackport.json`의 최상위 `mod_version`만 0.4.2로 변경. 번역 행·서버 우편·기존 C# 규칙 본문·QuestBackport 원본 정의는 **전부 보존**.
- 문서: 버전 관리 대장·버전 근거 CSV를 0.4.2 배포본 근거로 갱신. `build/build_supported_mods.py`로 `note/번역지원모드목록.md`의 해당 버전 변경. 미완료 상태이므로 공개 `note/update.md`를 수정하지 않음.
- 이전 R003, R005, R007~R014 검사 도구에서 **프로필과 C#의 현재 기록 버전만 0.4.2를 요구**하도록 수정. 예전 0.4.0 원본 ZIP과 R001–R014 검수 기록은 그대로 사용해 과거 회귀 내용이 소실되지 않게 함.
- 0.4.2 배포본이 확인된 새 입력이지만, 서버 어댑터가 실제 DLL의 배포 버전을 직접 검사하는 것은 아니고 `ReadRules`의 **프로필 메타데이터·443개 퀘스트·75개 원문**을 확인함. 따라서 같은 내용으로 빌드한 다른 버전과의 식별 여부는 미확인. 실제 설치 모드 버전 확인과 WTT 호출·로케일 우선순위/표시가 필요함.

## D. 검증과 한계

- 전용 `docs/tools/test_questbackport_r015.py`는 실제 배포본 0.4.0/0.4.2·0.4.2 개발용 메타데이터·0.4.2 영/한 공급원·75개 실제 조건 ID 및 R014 채널 내용 SHA256·선택적 3개·보류 5개·버전 대장·지원 목록을 검증. 한국어가 이미 교체되었거나, 다른 언어, 원문이 바뀐 경우에는 **적용하지 않아야 한다는 정적 음성 시험** 포함. 모든 결과는 `R015-Test-Results.txt`에 기록.
- 구버전 R001~R014 원본 동작에 대한 Python 정적 회귀를 수행하되 0.4.2의 실제 C# 컴파일/어셈블리 링크는 검증하지 못함. `.NET SDK`가 이 환경에 없으므로 실제 빌드는 미실시. 게임 서버/WTT/Fika/클라이언트가 없어 화면 표시·퀘스트 진행·번역 언어 병합도 미검증.
- 새 원본의 0.4.2 후보 ID/파일 해시가 0.4.0 schema2와 달라 이전 inventory의 동일 ID 집합으로 전부 통과 판정할 수 없음. `R015-Prechange-R014-Baseline.json`은 작업 전 R014 소스에서 생성했고, `inventory.json`·`handoff.json`은 **0.4.2 새 원본 기준으로 진행 상태만** 보존. `round=1`은 새로운 **원본 버전 범위 인계**의 첫 시작을 뜻하며, 전체 프로젝트 작업 R015 번호를 초기화하거나 R001~R014 이력을 지우지 않음. 미검수 원본·런타임 범위는 pending/blocked로 유지하고, 완료 검사는 성공이라고 주장하지 않음.

## E. 다음 확인

1. 실제 빌드·SPT 4.1.6 + WTT-ServerCommonLib/ContentBackport 로딩과 기존 한국어 `PostLoad` 보정 75개가 적용되는지 확인.
2. 선택적 Black Division `Wedge` 로케일 3개는 런타임 해당 원문과 어울리는 번역을 별도 검수. 0.4.2 기본 프로필에 임의로 원문 변형을 추가하지 않음.
3. 보류 5건과 R012 보류 2건은 제작자·실게임 증거 없이는 어느 원문/조건이 옳은지 확정하지 않음.
4. 원본 0.4.2 파일별 기능·UI 출력 경로에 대한 인계 완료 검사와 언어별 게임 표시 증거를 추가 조사.
