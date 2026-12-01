# QuestBackport 0.4.0 — R007 누적 번역 확대 및 미확인 범위 인계

## A. 기준, 원본 및 현행 docs
- 기준: 이전 R006 누적 소스 818개 파일과 사용자 제공 QuestBackport 0.4.0 개발 ZIP. R006 `handoff.json`의 이전 회차 해시를 보존한다.
- docs 단일 진입점은 `docs/AGENTS.md`이며 현행 작업절차·응답전 확인·번역 구현·포맷·문체·인계·검증 지침을 적용했다.
- 대상 GUID `com.shinniuwu.questsbackport`, 모드 버전 `0.4.0`, SPT `4.1.6`. 원본 변경하지 않음.

## B-0. 원본 기능·클라이언트 등록·원본 보호
- 원본 `tools/build.py`가 `data/tasks_pve_en.json`, `data/wiki.json`, `translations/en.csv`, 한국어 원본/기존 SPT 한국어를 결합해 퀘스트 `name`, `description`, `successMessageText`, 조건 ID 등을 생산. `tools/convert.py`와 `patch_quest`는 원본 목표 ID를 보존하면서 대체 조건을 구성한다.
- 생성된 `db/CustomQuests`를 WTT CommonLib `CreateCustomQuests`에서 등록한다. 애드온의 기존 `ClientLocaleModOverlay`가 `channels.locale`의 정확한 키/영어 `source` 대응 후 덮어쓰며 이미 존재하는 한국어 값은 보존한다. 시스템 우편은 서버 `SendSystemMessageToPlayer` 후크에 R005부터 템플릿 번역 1규칙.
- 추가 C#/Harmony 구현 없음. 원본 조건·보상·상인·퀘스트 등록 로직, 다른 모드 데이터, 외부 대사 및 메시지 변환 처리 구조 전혀 수정하지 않음. 따라서 기능 회귀는 코드 해시 보존까지 확인했으며 **실행 보존 확인 아님**.

## B-2. WTT 서비스 공급 경로와 미확인
- 0.4.0 소스의 호출자는 `src/Mod.cs`의 `CreateCustomQuests`, 입력은 생성할 퀘스트별 locale 자료. WTT ServerCommonLib 3.x 의존, 클라이언트용 ContentBackport/ClientCommonLib 설치 조건은 원본을 따름.
- `data/tasks_pve.json`, `data/tasks_pve_en.json`, 생성 `db/CustomQuests/.../Locales/kr.json`, SPT 부모 한국어 로케일은 제공되지 않아 실사용 키/원문/우선순위의 최종값을 단정할 수 없다.

## B-3. 공급원 CSV 1,713개와 출력 경로 역방향 대응
- 원본 `translations/en.csv`는 서로 다른 키 1,713개: 신규/기존 제목 443, 목표 1,206, 신규 퀘스트 설명 32, 성공 대사 32.
- R003 제목 32, R006 설명/성공 60, R005 시스템 우편 1은 전부 내용·표시 유형 보존.
- R007: 동명·동일-ID 외부 퀘스트 자료에서 `Akimbo`·`Sisyphus`를 래그맨 의뢰로 확인하고(공식 0.4.0 생성 데이터는 아님) 설명/성공 4개 활성화. 32퀘스트 설명/성공 총 64개가 번역 프로필에 존재한다.
- R007 목표 419개 추가: `R007-Objective-Semantic-Review.csv` 267개, `R007-Additional-Objective-Review.csv` 152개. 원본 `en.csv` 목표 ID(`24 hex`)·영어 원문·명확한 고정 패턴 및 번역 본문을 1대1 검사하고 `match_mode=exact`, `display_type=quest_objective`를 명시했다. 정적 공급 키는 `tools/build.py:locale[o["id"]]`, `tools/convert.py` 조건 `id=oid`, 생성 후 변경 시 `patch_quest`의 해당 조건 처리. **실제 생성 DB에서 그 ID/영문이 선택됐다는 증거는 아직 없다.**
- R002 동일 키 충돌 8개 중 영어가 다른 `Black and Blue` 4개는 임의 덮어쓰지 않았고, 같은 원문 4개도 기존 프로필 보존. 추가 로케일 419개에 다른 번역 프로필과 동일 키 충돌 0개.
- **미확인 1,198개**: 기존 퀘스트 제목 411개(게임 기본 한국어 재사용 여부 미확인), 복잡한 위치·무기·상태·방식 등 조건 목표 787개(실제 조건/원문 선택 확인 필요). 이 숫자는 단순히 게임 내 영어 잔존 수가 아니다.

## B-4. 한국어/영어 표시, 문체, 영향 범위
| 경로 | 한국어·한국어+영어 코드상 기대 | 영어 코드상 기대 | 보호·미검증 |
|---|---|---|---|
| 신규 제목 32 | `quest_title` 부모 규칙에 따른 한국어 | 원문 보존 | 제목·작업 R003 결과 보존, 실제 화면 미확인 |
| 설명 32 | 상인별 말투 + `quest_description` 부모 규칙; 본문에 모드명 수동 삽입 없음 | 원문 보존 | 외부 동일-ID 상인 정보로 문체 잠정 작성, 실제 생성 상인 DB 미확인 |
| 완료 대사 32 | 상인별 평문 | 원문 보존 | 원본 조건·보상 로직 변경 없음, 게임 미확인 |
| 목표 419 | `quest_objective` 부모 출력 규칙; 본문에 임의 영문 병기 없음 | 영어 원문 | 단순 템플릿에 한정, 원문/ID 정적 대응만 확인, 실제 조건 ID 미확인 |
| 버전 우편 1 | 원래 버전 변수·URL 보호 및 한국어 메시지 | 기존 원문 | 기존 R005 번역 코드 유지, 서버/게임 미확인 |

## C. 실제 변경, 검사, 남은 문제
- 변경 코드/번역: `translations/QuestBackport.json` locale `92 → 515`, 신규 423(대사 4, 목표 419) 추가. 기존 첫 92행 SHA-256 및 R006 60대사 대조, R003 최초 32제목 SHA 대조. 다른 번역·F12·퀘스트 로직 C# 미변경.
- 신규 기록 `R007-Activated-Dialogue.csv`(4), `R007-Objective-Semantic-Review.csv`(267), `R007-Additional-Objective-Review.csv`(152), 충돌 제외 기록, 후보 상태. 버전 근거 대장·CSV QuestBackport 0.4.0에 R007 정적 검증 상태를 기록. `note/update.md`는 전체 완료되지 않아 편집하지 않음.
- 정적 회귀: R001~R007 테스트, 신규 키/번역/원문 1:1 대응, 다른 프로필 충돌, 잘못된 원문·중복·표시 종류·비활성 초안 변조 음성 시험, 전체 프로필 형식, 코드 소스/문서 구조, schema 2 진행형 인계를 실행한다. 실제 기록 결과는 `R007-Test-Results.txt`.
- **미실시:** .NET C# 실제 빌드, WTT CommonLib/서버 플러그인 로딩, 실제 한국어 부모 데이터, 각 로케일의 최종 게임 표시, 기능 회귀. 1,198개 후보와 원본 `overrides.json` 특수 대체 8개도 실사용 연결을 미확인으로 남긴다. `--require-complete` 통과를 주장하지 않는다.

## D. 다음 작업 인계
- 사용자 제공 `0.4.0` 설치용 배포본 또는 생성된 `data/tasks_pve.json`와 `db/CustomQuests` 및 kr 로케일이 있으면, 현행 515개 정확한 영어 원문 선택·실제 조건 키/상인 ID를 독립 재대조한다.
- 기존 퀘스트 제목 411개가 타르코프/S PT 한국어를 재사용하는지를 검증한다. 실제 영어 잔존인 경우에만 검증한 원문으로 보강한다. R002 이종 프로필 키 충돌 4개는 별도 우선순위 검사 전까지 덮어쓰지 않는다.
- 남은 목표 787개는 실사용 조건과 의미를 하나씩 확인해 묶음으로 번역한다. 일부 원본 목표는 새 퀘스트 1.0 버전에서 조건 자체가 대체·삭제될 수 있다. 설치·인게임 시험은 이 환경에서 미확인이다.
