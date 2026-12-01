# QuestBackport 0.4.0 — R002 한국어 재사용 조건·동일 키 충돌 조사

## A. 소스 기준 및 실제 수정 범위

- 기준 애드온: 이전 회차 사용자에게 전달한 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R001-Source.zip`; R001 인계·baseline·inventory 및 원본 보존 ZIP을 포함한 **누적본**에서 새 작업 시작.
- QuestBackport 원본: `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip`; SHA-256 `86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e`; `com.shinniuwu.questsbackport` / 0.4.0. 원본 게임 파일·모드 파일 변경 없음.
- 이번 회차: R002. 원본 번역 후보 1,713개와 현재 애드온의 **전체 `translations/*.json` 채널에서 동일 키**를 비교하고, 언어 선택과 표시 가드를 실제 구현 본문으로 대조함.
- 지침: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md` 2-4·2-5·3·6절, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`의 이번 경로. 관련 코드와 R001 기록을 재확인함.
- 작성 파일: `docs/tools/audit_questbackport_r002.py`, `docs/tools/test_questbackport_r002.py` 및 이 R002 기록·정적 검사 출력·진행 인계. `src/`, `server-src/`, `translations/`, `config-ui/`, 기존 `note/`는 수정하지 않음.

## B. 검증 가능한 후보 규모와 판정

원본 `translations/en.csv`와 R001의 키/영어를 독립 재대조한 결과 **1,713개 ID / 1,713행 / 모두 원문 일치**. 해당 수치는 사용자에게 보이는 것으로 확인된 숫자가 아니라, `build.py`가 생성한 번역용 CSV 후보 수다.

| 분류 | 후보 | R002 판정 |
|---|---:|---|
| `quest_title` | 443 | `build.py:patch_quest` 또는 `new_quest`가 생성하는 키; 최종 db·서버 한국어 원문 확인 전 번역 확정 보류 |
| 목표 후보 (`objective_candidate`) | 1,198 | 실제 조건 ID와 유효·건너뛰기 상태를 확인할 생성 db/기본 SPT DB 필요 |
| 기존 타 모드와 동일 소스의 목표 | 4 | 기존 `Content Backport - Prestiges` 원문과 일치. 기존 한국어가 표시되는지 및 다른 모드 병합 우선순위 미확인 |
| 기존 타 모드와 다른 소스의 목표 | 4 | `Black and Blue`와 같은 키이나 영어 조건이 다름. 다른 원문을 임의로 같은 번역으로 병합하지 않음 |
| 신규 퀘스트 설명·완료 대사 | 64 | 위키 원문 32쌍. 화자 `traderId`를 확인할 생성 정의·`tasks_pve.json`이 없어 번역 문체 확정 보류 |
| **합계** | **1,713** | **한국어 실제값 대조 미실시 / 번역 미작성** |

- 별도 `tools/overrides.json`의 목표 텍스트 8개는 `en.csv`와 모두 같은 것으로 재확인함. 위 1,713개의 부분집합이므로 추가 합산하지 않음.
- R001의 자동 `inventory`가 검출한 159개 문자열 후보는 **CSV의 1,713행과 다른 추출 단위**이며, 159개를 게임 UI의 번역 규모로 환산하지 않음.
- `translations/kr.csv`, 생성 `db/CustomQuests`, `data/tasks_pve.json`, `data/tasks_pve_en.json`, `data/tasks_pve_ko.json`, `data/wtt_ids.json`, 설치 SPT `templates/quests.json`·`locales/global/kr.json`·`en.json`이 이 업로드 소스에는 없음.

## B-0/B-1. 실제 로더와 한국어 선택 경로

1. `tools/build.py:main`에서 SPT 기본 퀘스트 존재 여부로 `patch_quest`(기존 ID 재사용) 또는 `new_quest`(신규 생성)를 선택한다. **`patch_quest`가 변경 없음으로 처리한 퀘스트는 로케일 생성 대상에서 빠짐**. 0.4.0 README에는 411개 패치+32개 신규로 설명돼 있으나 제공된 개발 소스만으로 실제 빌드 결과의 행 단위 연결을 재현할 수 없음.
2. `write_template` → `write_locales`가 `tools/translations.py:localize`를 호출한다. 순서는 **해당 언어 CSV의 직접 번역 → 동일 영어의 1.0 번역 → 동일 영어의 SPT 기존 번역 → 영어 원문**. `kr.csv`가 없으므로 한국어 로케일은 제공된 SPT `kr.json` 및 `tasks_pve_ko.json`에 의존한다.
3. `src/Mod.cs:OnLoadAsync` → WTT CommonLib `CreateCustomQuests(assembly)`로 생성한 로케일을 공급한다. 선택적 Black Division / Manimal Icebreaker 경로는 별도 `db/Optional` 및 `LoadOptional` 조건을 타므로 기본 키의 표시가 모든 조건에서 같다고 확정할 수 없음.
4. 부모 글로벌 로케일 병합 후 `src/AddonBridge.cs:AfterMerge` → `ClientLocaleModOverlay.Apply`가 `kr`/`kr-en`에서만 작동한다. **이미 부모나 이전 병합이 서로 다른 한국어 값을 만든 경우에는 보존**하고, 후보의 영어 `source`와 실제 `incoming`이 맞지 않는 경우도 그대로 둔다. 소스 비교는 정확 일치가 우선이므로, CSV의 영어 값이 현재 서버 원문임을 확인해야 함.
5. 제목은 `LocaleDisplayRules.QuestTitle`, 목표는 **실제 조건 ID를 확인한 경우만** `QuestObjective`, 설명은 `QuestDescription`, 완료 대사는 `Default`가 규칙상 맞음. 이는 아직 추가하지 않은 프로필의 **적용 명세**이며 실제 로더 호출 성공이나 인게임 출력 증거가 아님.

### B-1. 기존 프로필과 동일 로케일 키 8개

`translations/*.json`의 모든 채널을 키 대소문자 무시 비교했으며, 현재 일치 후보는 `locale` 8개다.

| 로케일 ID | 기존 프로필 | 소스 대조·처리 |
|---|---|---|
| `5c1b713486f77413bc250406` | `Black and Blue.json` | 영어 원문·목표 변경; 기존 번역을 신규 목표에 유용하면 안 됨 |
| `5c1b713f86f774719c22e8a0` | `Black and Blue.json` | 영어 원문·목표 변경; 기존 번역을 신규 목표에 유용하면 안 됨 |
| `5c1fd66286f7743c7b261f7b` | `Black and Blue.json` | 영어 원문·목표 변경; 기존 번역을 신규 목표에 유용하면 안 됨 |
| `65e08aa9f5879b2586d5fd4c` | `Black and Blue.json` | 영어 원문·목표 변경; 기존 번역을 신규 목표에 유용하면 안 됨 |
| `693c3a908ad994118b846d63` | `Content Backport - Prestiges.json` | 동일 영어; 기존 번역은 재사용 가능성만 정적 확인 |
| `693c3a9fc17c9edbfc58325a` | `Content Backport - Prestiges.json` | 동일 영어; 기존 번역은 재사용 가능성만 정적 확인 |
| `693c3aacf0cd3ec97007f2c1` | `Content Backport - Prestiges.json` | 동일 영어; 기존 번역은 재사용 가능성만 정적 확인 |
| `693c3ab82b0477e3de2b2312` | `Content Backport - Prestiges.json` | 동일 영어; 기존 번역은 재사용 가능성만 정적 확인 |

**4개 불일치의 의미:** `Black and Blue`는 UN 제복(UNTAR 헬멧·방탄복·M4A1) 조건을 영어 원문으로 사용하지만, QuestBackport CSV는 UNTAR 장비와 5.56×45 UN 무기 및 추가 지역 조건을 사용한다. 기존 번역을 새 목표로 그대로 옮기는 것은 조건 의미가 달라 잘못됨. 반대로 실제 로케일이 여전히 기존 값이면 신규 원문의 `source`를 강제로 적용해서도 안 됨.

**4개 일치의 의미:** `Content Backport - Prestiges`는 퀘스트 목표 ID와 영어 원문이 같다. 기존 번역을 보호해야 하지만 SPT 서버에 어떤 모드가 해당 키를 실제 등록하는지는 아직 미확인. 동일 영어라도 각각 다른 번역이 존재할 때 우선 선택된 값이 달라질 수 있음.

CSV 전문 및 양쪽 한국어/영어와 프로필 JSON pointer는 `R002-Cross-Mod-Locale-Collisions.csv` 참조. R002 표는 기존 번역을 삭제·수정하지 않는 **검토 목록**이다.

## B-2/B-3. 외부 입력 확보 가능성 및 최종 값과의 차이

- QuestBackport 원본의 `tools/fetch_data.py`는 `json.tarkov.dev`에서 퀘스트 데이터를 내려받고 WTT-ContentBackport 설치 경로에서 `wtt_ids.json`을 만든다. `tools/build.py`는 `SPT_Runtime/SPT_Data/database/templates/quests.json`와 `locales/global/en.json` 등을 읽는다. 현재 제공된 ZIP에는 해당 **최종 빌드 입력 또는 결과물이 없다**.
- 원본 코드만으로 입증되는 것은 **localize 분기와 선택 조건**이지 각 키에 선택된 최종 한국어가 아니다. 원본/환경에 없던 부모 한국어 값을 추측하거나 공개된 최신 게임 DB를 SPT 4.1.6의 실제 병합 스냅샷으로 가장하지 않는다.
- 제목 443: 후보 영어는 확인했지만 실제 해당 quest의 등록 여부, 최종 `kr` 값 및 다른 모드 부가 번역 미확인.
- 목표 1,206: candidate ID가 퀘스트 조건에 실제 남는지, `patch_quest` 분기로 제거/대체/건너뛰는지 미확인. `LocaleDisplayRules.Select(QuestObjective)`를 적용하려면 조건 ID 증거 필요.
- 대사 64: wiki에 해당 대사 문자열은 확인됐지만 wiki는 화자를 제공하지 않는다. `tasks_pve.json` 또는 생성된 퀘스트 정의의 `traderId` 없이 Ref 등의 말투를 추측하지 않는다.
- 직접 시스템 우편: `src/LoginNoticePatch.cs` → `MailSendService.SendSystemMessageToPlayer`라는 **CSV 밖 독립 경로**. 일반 `server_messages`는 원본 발신 모드 정보를 전달받지 않으므로, R005에서 변수를 포함한 원문 매칭·다른 모드 영향 범위를 검사한다.
- 선택적 모드: Black Division은 기본 목표를 바꾸고, Manimal Icebreaker는 9개 stand-in 퀘스트를 다른 ID로 대체한다. 실제 사용자 설치 여부 미확인, 두 조건을 한 가지 로케일 경로로 완결했다고 판정하지 않는다.

## B-4. 언어별 출력 기대 / 미검증 상태

| 기능 | `kr` / `kr-en` 기대 | `en` 기대 | 상태 |
|---|---|---|---|
| 퀘스트 제목 | 번역이 필요한 실제 영어만 `한국어 (English)` | 영어 그대로 | 코드상 출력 규칙 확인; 입력·렌더 미확인 |
| 퀘스트 목표 | 확정된 조건 ID만 `한국어\n(English)` | 영어 그대로 | 조건 ID 미확인 |
| 신규 설명 | 화자에 맞춘 번역 본문 + 코드가 `\n(Shinni's 1.0 QuestsBackport)` 표시 | 영어 그대로 | 화자/런타임 미확인 |
| 완료 대사 | 화자에 맞춘 한국어 대사만 표시 | 영어 그대로 | 화자/런타임 미확인 |
| 기존 한국어·다른 모드 원문 | 정상 한국어 유지, source 미일치 시 원문 보존 | 원문 유지 | C# 가드와 분기 확인, 실제 병합 미시험 |

번역문에 수동 한영 병기/출처 추가 금지, 원본 quest ID·objective ID·보상·지역·선행 조건·인게임 메시지 변수 불변. R002는 코드를 건드리지 않으므로 새 번역·훅에 대한 빌드·회귀/인게임 성공을 주장하지 않음.

## C/D. R002 검증 및 다음 작업 인계

1. `python -B docs/tools/audit_questbackport_r002.py` — 1,713개 원본 키와 R001 목록의 대응, 원본 ZIP SHA, 타 프로필 전체 키, 8개 동일 키, 8개 override 검사. 재실행용 코드와 각 행 판정 표 저장.
2. `python -B docs/tools/test_questbackport_r002.py` — **원본 `translations.localize` 선택 함수의 실제 실행**: 수동/1.0 한국어/SPT 한국어/영어의 순서 및 불일치 시 영어 유지, 8개 충돌 수, R001 보호 파일 해시 회귀 확인. 네 가지 분기 시험은 임의 입력 기반이며 게임의 실제 한국어 적용 시험이 아님.
3. 버전: 현재 프로필 미신설. 0.4.0 버전 근거는 원본 `src/Mod.cs` 및 README·R001에 그대로 보존. 신규 프로필을 만드는 첫 회차에 `mod_version`, 버전 대장·근거 CSV, 지원 목록, `note` 규칙을 함께 적용한다.
4. C# 빌드, WTT CommonLib 로더 실제 등록, SPT 실행, 한국어 로케일 스냅샷, 상인 화자 및 목표 키 실제 연결 검증: **미실시**. `--require-complete`는 아직 통과할 수 없음.
5. R003 권장 순서: **(가)** 설치된 기준 SPT DB 및 QuestBackport `db/CustomQuests`/그 생성에 사용한 다운받은 데이터가 제공되거나 확인 가능하면, `kr/en`으로 1,713개 키의 최종 값 대조 → 정확한 조건·화자 매핑 및 번역 필요 행 판정. **(나)** 미확보 시 확인된 source/표시 유형 그룹만 근거대로 제한적 준비; 동일 키 8개는 별도 보호 집합으로 유지. **(다)** 실제 검증된 아이템/목표/제목부터 분할 번역하고 유효한 프로필을 작성, 오류·미검증 상태는 인계에서 누락하지 않음.

**R002 결론:** 소스 수준 1,713행 전수 대조와 8개 타 프로필 충돌 분류는 수행. 실제 필요 번역 수, 퀘스트 정의·상인 화자·게임 적용은 미확정. 이 미확정 범위를 완료나 비대상으로 전환하지 않음.
