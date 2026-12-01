# QuestBackport 0.4.0 — R012 기존 한국어 원문·조건 개별 의미 검수와 한정 보정

## A. 작업 범위와 소스 기준

- 기준 누적 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R011-Source.zip` (865개 파일).
- 사용자가 제공한 설치용 `ShinnisQuestsBackport-0.4.0.zip` SHA256: `413fbd67fef2476273bf9f2252593897a42c2e47d84081818821e6de31558cd3`. 배포본의 실제 퀘스트 443개, `Locales/en.json`·`Locales/kr.json` 총 1,937개 키 및 `Quests/quests.json`의 `AvailableForFinish` 조건을 비교.
- `docs/AGENTS.md`에서 지정한 현행 작업 절차·오류 판정·번역 구현·프로필 규격·문체·검수·인계·배포 문서를 읽고 기존 R010·R011 인계와 대조. 원본 모드와 SPT-KR 부모 데이터는 수정하지 않음.
- 검사 범위: `R010-728-Native-Korean-Reaudit.csv`의 **인덱스 214~463**, 총 250개 (R011 0~213에 이어짐). 개별 영어·한국어 문구를 직접 읽고 퀘스트 ID, 상인 ID, 조건 ID·종류·원문 수량, 해당되는 FIR/장소/대상 정보를 대조. 실제 인게임 화면을 관찰한 것은 아님.

## B-0. 원본 등록·변환 경로와 편집 지점

- 배포본 `db/CustomQuests/<traderId>/Quests/quests.json`과 `Locales/{en,kr}.json` → WTT CommonLib `CreateCustomQuests` → 서버 글로벌 로케일 → 게임 퀘스트 제목/목표.
- 클라이언트 `AddonBridge.AfterMerge → ClientLocaleModOverlay.Apply`는 이미 한국어인 값을 보호하므로, 기존 한국어 오역의 개선만으로는 번역 JSON이 적용되지 않음.
- 기존 R010부터 있는 `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs`의 `IOnLoad.OnLoadAsync`와 `PostLoad+105` 트랜스포머 안에서 **동일한 정확한 원문 검사 규칙**을 연장. 27개 목표 키를 `OriginalKorean` 목록에 추가하고 `translations/QuestBackport.json`의 `channels.locale`에 각각 정확한 0.4.0 영어 `source`·한국어 본문·`match_mode: exact`·`display_type: quest_objective`를 추가함.
- 기존 영어 source와 배포 한국어가 정확하게 일치할 때, 언어가 `kr/kr-en`일 때만 원본 값을 교체하도록 기존 보호 분기를 보존. 다른 번역자의 한국어, 다른 버전 원문, 다른 언어, 조건 ID와 모드가 불일치할 때는 원본 값을 보존하도록 설계. 퀘스트 진행 상태, 조건·지역·보상·발행자 ID·모드 DLL은 변경하지 않음.
- 수치/영어 병기는 기존 서버 보정 경로의 `한국어 본문 + 줄바꿈(원문)` 출력과 기존 클라이언트 규칙을 분리해 검사. **실제 C# 빌드·서버 등록·표시·캐시 재생성은 실행하지 못했으므로 예상 동작**임.

## B-1. 250개 개별 의미 검수 판정

| 판정 | 개수 | 처리 |
|---|---:|---|
| `READ_AND_RETAIN` | 217 | 원문·조건과 비교한 이번 범위에서 명백한 수정 근거 미확인, 기존 한국어 유지 |
| `CORRECTED_EXACT_GUARD` | 27 | 원문과 실제 완료 조건의 정확한 키에 한정해 보정 행과 기존 서버 트랜스포머 가드 확장 |
| `ALREADY_CORRECTED_R010` | 4 | FIR 조건이 빠졌던 제출 문구 네 개는 R010에서 이미 수정됨; 중복 번역 등록 금지 |
| `KEEP_PENDING_SOURCE_OR_CONDITION` | 2 | 영어 설명/실제 조건·효과 의미가 불명확한 문구는 기존 값 보호, 보류 기록 |

수정 근거·원문·기존/수정 한국어·퀘스트/상인/조건 ID·target·zone·FIR·파일 근거는 `R012-27-Native-Korean-Corrections.csv`에 기록했습니다. 250개 전체 판정은 `R012-250-Individual-Meaning-Reviews.csv`에 기록했습니다.

### 새 보정 27개의 유형과 확인된 현상

- **표식 대상 식별:** 노란색 미니버스라는 실제 영어의 색상 조건이 빠진 3개(`215~217`). `PlaceBeacon.zoneId` 3개를 각각 유지.
- **특정 장소 누락:** 등대 샬레 별장 테니스장 3개(`247/248/268`), 예거 방의 Shoreline(`328`), 해안선으로 파견된 일행 3개(`346~348`), 세니타의 검안경 Shoreline(`349`), 리저브 벙커의 방폭문 5개(`355~359`), 삼림 USEC 캠프(`376`), 지휘 벙커 사무실 내 군사 문서 3개(`396/399/400`). 원문의 장소를 복원하고 실제 condition ID/zone/target 보존.
- **장소·명칭 오역:** cottages *by*를 별장 내부로 옮긴 의료품 표시 1개(`368`), duty room을 의무실로 잘못 번역한 1개(`393`), 타길라 BOSS 모자의 소유자 이름 누락 1개(`403`).
- **목표 의미 오류:** 헬기 주변 *any target*을 모든 적으로 확대하고 water treatment plant 위치를 잘못 명명한 1개(`436`), *group of fuel tanks*를 유조차로 바꾼 1개(`438`), 펌프·펌프장 운영 자료의 목적어 누락 2개(`439/448`).

### 기존 R010 보정 중복 방지

- 인덱스 `340/370/371/404`의 `HandoverItem.onlyFoundInRaid=true`는 원본에 있지만 기본 한국어에는 레이드 발견 조건이 빠졌습니다. 해당 4개는 **R010 기존 보정에 이미 포함**되므로 새 항목을 만들지 않았습니다. 전체 이전 번역 1,001개와 서버 메일 규칙 1개도 원형 보존했습니다.

### 이번 회차 신규 보류 2개

1. 인덱스 229 `Railway Exfil exit` 문구는 배포 조건에서 `Interchange`와 `ExitStatus(Survived/Transit)`만 확인됐습니다. Railway Exfil 고유 출구를 강제하는 조건을 확인하지 못했으므로 문구만 `특정 출구에서 탈출`로 수정하거나 원본 완료 조건이 정상이라고 단정하지 않았습니다.
2. 인덱스 324 `Stun` 상태는 한국어의 `섬광 수류탄에 의해 눈이 먼`과 기술적으로 같은 게임 상태인지 확정되지 않았습니다. 실제 상태 효과 기준 재확인 전 보류했습니다.

## B-2. 잔여 범위와 원본 차이

- R011에서 기존 한국어 의미검수 미완료로 계산한 **503개**에는 R010에서 이미 수정했던 10개 중 **4개**가 인덱스 214~463에 들어 있습니다. 이번 250개 검수 중 새로 다룬 것은 246개이며, **남은 개별 검수 대상은 257개**(인덱스 464~727에서 R010 기보정 6개 및 EN/조건 상충 1개를 제외)입니다.
- R011 보류했던 아이템 명칭 4개는 계속 보류. R012에서 추가로 분리한 2개도 미확정.
- R010의 영어 처치수 20 vs 완료 조건 10 한 건과 R009의 영어/실제 조건 불일치 4개(총 5건), 선택적 Black Division 대체 원문 3개, 양 언어 로케일이 없는 퀘스트 목표 2개는 여전히 해결하지 못함.
- 원본 0.4.0 설치용 데이터에서 확인한 사실과, 서버 로딩/훅/게임 클라이언트의 **실제 표시**는 구분함. 새로운 정적 번역을 100% 적용이라고 주장하지 않음.

## B-3/B-4. 역대조와 언어별 기대 동작

- source가 일치한 정확한 27개 키에서 `kr`/`kr-en`의 기존 0.4.0 한국어 또는 영어값은 제한 보정 본문과 자동 영문 표시로 대체할 것으로 예상함.
- 변경된 영어 source, 임의 제3자 한국어, 다른 언어, 해당 퀘스트 미등록·다른 버전은 원본 보존. 조건 일치 판단이 실패하면 해당 행은 미적용.
- 기존 `QuestBackportLocales.cs`는 0.4.0 DLL, 신규 퀘스트 ID, 전체 443개 정의 및 47개 조건 ID를 먼저 확인. 실제 DI/라이프사이클/트랜스포머 실행, B&B 동시 적용, 게임의 한국어/한영병기/영어 출력은 **미실시**.

## C. 실제 변경 및 검사

- 변경: `translations/QuestBackport.json` 27개 locale append(1,001→1,028), `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs` 원래 한국어 가드 20→47개. `docs/tools/test_questbackport_r011.py`의 과거 회차 보호 범위를 1,001개 접두로 고정했고 `test_questbackport_r012.py`를 추가. 나머지 프로젝트 코드/원본 모드/다른 프로필은 보존.
- 테스트: 새 R012의 원본 영어·한국어·ID·conditionType·value·FIR, 47개 기존/신규 가드, 제3자 원문 보호, 신규 27개와 다른 프로필의 충돌, 의도적 키/source/translation 오류 검출.
- 기존 R001~R011 회귀와 전체 150 프로필 형식 검사, `build/verify_release.py source`, C# 괄호 사전 검사, `docs/tools/verify_workflow.py documents` 및 진행형 schema 2 인계 검사 결과는 `R012-Test-Results.txt`에 기록할 예정이며 모두 실제 실행 결과로 판정합니다.
- .NET 10 컴파일러/PowerShell/SPT 게임 실행 환경이 없으므로 실제 빌드·런타임 계약·최종 화면 검증 불가. 완료 게이트는 계속 미완료로 둡니다.

## D. 다음 회차 인계

- 기존 한국어 인덱스 **464~727** 중 제외 처리한 R010 보정 6개 및 영어 20/완료 10 충돌 1개를 구분하고, 개별 미검수 **257개**를 대상으로 의미 검수를 이어갑니다.
- 기존 아이템명 검토 보류 4개, R012 신규 불일치/게임 효과 보류 2개, 별도 원본 충돌 5개, 선택적 원문 3개, 무로케일 조건 2개를 의미·호출 경로 확인 전 미완료 유지.
- 모드 프로필의 `mod_version` 0.4.0은 배포본 SHA 근거와 유지, 버전 기록 CSV·대장만 이번 근거로 동기화. 미완료이므로 `note/update.md` 변경 없음.
