# QuestBackport 0.4.0 — R010 기존 한국어 직접 검수와 한정 보정

## A. 파일 기준 및 문서 준수

- 최신 누적본: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R009-Source.zip`. 다른 원본·프로필을 덮지 않고 증분 수정.
- 실제 모드 배포본: 사용자 제공 `ShinnisQuestsBackport-0.4.0.zip` (`413fbd67fef2476273bf9f2252593897a42c2e47d84081818821e6de31558cd3`). 개발용 ZIP과 별도 사용.
- 현행 `docs/AGENTS.md`, `모드번역_작업절차.md` 전체, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `DISTRIBUTION_LAYOUT.txt`, `배포_업데이트노트_작성지침.md`, `tools/VERIFY_WORKFLOW.md` 검토. 원본의 quest locale + WTT CommonLib 경로, 애드온의 클라이언트 MergeGlobal/Overlay와 서버의 기존 LocaleTable 트랜스포머 방식을 대조.
- 작업 범위: R009에서 별도 분리한 기존 한국어 728개의 연결 구조 재대조. 명확히 입증된 10개만 수정하고 1개 영어/조건 충돌을 보류. 나머지 717개는 의미검수 미완료를 유지.

## B-0. 원본 출력 경로 → 애드온 수정 지점 → 원본 기능 보존

| 경로 | 실제 입력·소비 함수 | R010 적용 | 미확인 경계 |
|---|---|---|---|
| 원본 QuestBackport 서버 | 설치용 `db/CustomQuests/<traderId>/Quests/quests.json`, `Locales/{en,kr}.json` → 원본 CommonLib `CreateCustomQuests` → 글로벌 로케일 | 443개 퀘스트, 1,208개 조건 ID 직접 수집. CSV에는 조건 ID 1,206개(두 개는 언어 키 없음) | CommonLib 실제 런타임 등록·최종 병합 순서 미실행 |
| 애드온 기존 클라이언트 | `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply`는 raw/merged 값과 프로필 영어 원문이 일치해야 처리하며, 이미 한국어인 기존값은 보호 | 원래 한국어 728개를 locale 728개로 강제 덮지 않음 | 다른 모드 로더 우선순위·kr→en 왕복 게임 확인 미실행 |
| **R010 서버 보정 10개** | `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs`의 `IOnLoad.OnLoadAsync` → `LocaleTable.Global[kr/kr-en].AddTransformer` → 값 확인 후 정확한 키만 교체 | 기존 `translations/QuestBackport.json`의 `locale` 뒤에 영어 source/한글 body 10개 추가. 설치 QuestBackport 모드 실체·등록된 신규 퀘스트·443개 정의·10개 조건 ID·프로필 모드 ID/버전·원본 영어와 원래 한국어·현재 한국어 값까지 확인. 다른 한국어/영어 이외 언어/없는 키/다른 모드에는 미개입 | 서버 C# 미컴파일, DI 등록 순서·다른 번역기 후처리/실제 게임 표시 미실행 |
| Black and Blue 동일 키 | `65e08aa9f5879b2586d5fd4c`는 B&B 3.0.1 프로필과 키 동일, **원문·조건은 별개** | 기존 별도 영어 공급값을 변경하지 않음. 서버 보정은 설치 QuestBackport의 원래 한국어 또는 정확한 영어와 일치할 때만 적용. R006/R007 회귀는 각 회차 접두 범위를 검증, R010에서 키 충돌 1건 별도 검사 | 두 모드를 동시에 설치한 상태에서 최종 로더 순서 인게임 미확인 |

### B-1. 확인한 11개 원인과 실제 수정 상태

`R010-10-Corrected-Native-Objectives.csv`에 각 키의 원문 영어·기존 한국어·수정 한국어·연결 퀘스트·상인·조건을 기록. **4건**은 `HandoverItem.onlyFoundInRaid=true`가 번역에서 누락됨. **2건**은 `Location.target`에 있는 맵 조건이 누락/손상됨. **2건**은 `oneSessionOnly=true`인 처치 목표의 한 레이드 제한이 누락됨. **1건**은 `Kills.bodyPart=[Head]` 헤드샷 조건이 누락됨. **1건**은 `MS2000 Marker`를 `MS200`으로 잘못 표기.

**보류 한 건:** `64f5deac39e45b527a7c4235`는 원본 EN이 "Eliminate 20 PMCs"라고 하지만 완료 조건 `CounterCreator.value`는 `10`. 한국어에서 숫자를 임의로 확정하지 않음. 두 값 모두 참으로 볼 수 없어 번역 미반영 및 0.4.0 원본 동작 미변경.

서버의 한정 보정은 영어 `source`를 수정하거나 원본 영어/한국어 파일을 변경하지 않는다. `quest_objective` 표시는 한국어 본문 + 줄바꿈 `(원문)`을 코드에서 생성하고 번역문에는 수동 병기를 추가하지 않음. `kr/kr-en` 이외 언어는 전혀 변경하지 않음.

### B-2. 기존 한국어 728개 및 후보 전수 재대조

- `R010-728-Native-Korean-Reaudit.csv`의 728개 키를 배포본의 영어/한국어 `1937`키와 대응하고, 제목 269개는 실제 퀘스트 `_id`, 목표 459개는 `AvailableForFinish` 조건 ID와 연결·재대조.
- 기존 한국어 728개 중 **10개 보정 등록 / 1개 영어-조건 충돌 보류 / 717개 개별 의미검수 미완료**. 717개를 의미검수 통과로 보고하지 않음.
- 자동 패턴·문구 검출은 구조·위험 후보를 찾는 보조 검사이며 `oneSessionOnly=true`만으로 탐색 목표의 번역에 `(한 레이드 내에)`를 일괄 추가하지 않음. R010 전체 파일을 의미 검증했다는 뜻이 아님.
- R009에서 영어 원문/실제 조건이 충돌하여 보류한 목표 4개는 이번 회차에서 변경하지 않음.
- 선택적 Black Division 3개 대체 영어는 `source_variants`로 강제 등록하지 않고 미확인 유지.
- **독립 재추출에서 발견한 추가 차이:** 배포 정의의 `AvailableForFinish` 고유 조건 ID는 1,208개이지만 CSV의 명시 목표는 1,206개. 차이 2개 `66aba85403e0ee3101042878`, `67dc393c6089aa48050efa02`는 배포 `Locales/{en,kr}.json`에 **둘 다 없음**. 표시 fallback/동적 조건 여부는 런타임 확인 전 미완료로 유지; `R010-2-Unlocalized-Condition-Ids.csv`에 기록.

### B-3/B-4. 적용 시 기대 출력 및 실패 사례

- 원래 QuestBackport 한국어와 정확히 일치하는 해당 10개 키 → 새 번역 본문 + `(원문 영어)`. 본문·영문 병기 자체는 R010의 C# 로직이 담당.
- 해당 키의 영어가 정확히 일치하며 KR 서버에 영어가 남은 경우에도 같은 출력 기대.
- 다른 번역자가 이미 바꾼 한국어, 다른 버전/영어 원문, 모드가 없거나 신규 퀘스트 미등록, 로케일 키 없음 → **원래 값 유지**. 영어 문화권은 원본 값 유지.
- R009 영어 등록 981개와 메일 1규칙은 전부 보존. 애드온 프로필은 `981→991` locale, `server_messages=1`.
- **정적 검사와 실제 실행은 구분:** R010 신규 C#은 미컴파일이며 퀘스트 등록·화면 렌더·언어 전환·공통라이브러리 합성/다른 모드 동시 실행은 미실시. 따라서 '실게임 수정 완료' 아님.

## C. 영향 범위·기존 작업 보존 및 확인할 테스트

변경 파일은 `translations/QuestBackport.json` (10개 append), `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs` (신규 한정 서버 등록), `docs/tools/test_questbackport_r010.py` (신규 정적 데이터/코드 검증), `docs/tools/test_questbackport_r006.py`·`test_questbackport_r007.py`·`test_questbackport_r009.py` (R010 누적 후에도 **각 과거 회차의 보호된 접두 범위를 계속 검증**하도록 보정), `docs/records/versioning/` 버전 근거 기록, `docs/records/work-history/QuestBackport-0.4.0/R010/` 감사·인계.

**원본 모드 파일, 다른 번역 프로필, 클라이언트 공통 로더, 기존 서버 공통 훅, 설치용 배포본을 변경하지 않음.** 기존 프로필 981행·시스템 우편 규칙의 값과 순서 보존을 해시로 검사.

### 주의: 실제 코드 빌드/게임 실행이 필요

현재 컨테이너에 `dotnet`·`pwsh` 도구가 없어 C# 실제 컴파일 또는 `build/run_runtime_contracts.ps1` 실행은 못 함. Python의 원본 키/조건 검증 및 코드 문자열의 구조 검사는 통과하더라도 동작 보증이 아님. 신규 서버 DI 인젝터 `PostLoad+105`가 WTT 등록 후 실행되는지, `LocaleTable.AddTransformer`가 현재 사용자의 SPT 런타임에서도 실제 게임 표시보다 먼저 적용되는지 확인 필요. 특히 B&B가 같이 있는 경우 실제 병합 순서에서 원문 보존/정정 여부를 스냅샷으로 검증해야 함.

## D. 후속 회차

1. 남은 기존 한국어 717개 **개별 의미 검수**(원문·조건·상인·수치·지도/무기 장비 문맥). R010 728개 구조 검사가 완료라는 뜻이 아님.
2. 영어 원문/조건 상충 5건(기존 20 대 실제 10 한 건 + R009 목표 4개) 제작자 의도·설정/인게임 기준 확인.
3. Black Division 대체 로케일 3개, 생성 DB 2개 무로케일 조건의 표시 경로 조사.
4. C# 서버 빌드/로더 실행/실게임 언어별 확인 및 원본 퀘스트 진행 기능 회귀 시험.
5. 최종 완료/배포 단계 전까지 `note/update.md` 수정하지 않음. R010은 **정적 확인·미빌드 구현**으로 기록.
