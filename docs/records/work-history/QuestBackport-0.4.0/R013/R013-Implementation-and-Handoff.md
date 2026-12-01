# QuestBackport 0.4.0 — R013 기존 한국어 최종 잔여 후보 의미 검수 및 제한 보정

## A. 기준과 검수 범위

- 최신 기준: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R012-Source.zip` 873개 파일. 대상은 `ShinnisQuestsBackport-0.4.0.zip`, ZIP SHA256 `413fbd67fef2476273bf9f2252593897a42c2e47d84081818821e6de31558cd3`.
- docs 현행 지침: `AGENTS.md` → `모드번역_작업절차.md` 0·0-A → `응답전_필수확인.md`; 번역작업안내서, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, 인계 양식, `VERIFY_WORKFLOW.md`의 실제 구현 관련 절을 확인함.
- 인덱스 `464~727` 264행: 기존 R010에서 이미 보정한 6행과 실제 영어 `20 PMCs`/완료 조건 `10`의 모순 1행을 제외한 **257개 새 개별 판정 대상**. 실제 설치용 `db/CustomQuests/<traderId>/Locales/{en,kr}.json`, `Quests/quests.json`을 기준으로 영어·한국어·발행 상인·조건 유형·수량·키를 대조함. 기존 `user-supplied-{en,kr}.json`에서 Labrys라는 아이템 고유명도 확인함.
- `R013-264-Individual-Meaning-Reviews.csv`에 해당 인덱스 전건, `R013-25-Native-Korean-Corrections.csv`에 새 수정 25건의 영어 원문·기존 한국어·수정 본문·퀘스트/상인/조건 및 근거를 기록. **게임 화면·실제 서버 런타임은 관찰하지 않았음.**

## B-0 / B-1 / B-2. 공급원, 로더, 편집 지점

1. 원본 `db/CustomQuests/<상인ID>/Quests/quests.json`의 `conditions.AvailableForFinish[].id`는 목표 로케일 키이며, 상인의 `Locales/{en,kr}.json`이 원본 영어 및 기존 한국어를 공급함. WTT CommonLib `CreateCustomQuests`를 통한 서버 등록 후 글로벌 로케일에서 게임 퀘스트 패널로 전달됨.
2. 애드온 클라이언트 `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply`는 이미 한국어인 기존 값의 보존을 우선함. 원본의 기존 한국어 오역을 단순 `locale` JSON 행만으로 고칠 수 없으므로, R010의 `server-src/SPT_Mod_Korean_Server/QuestBackportLocales.cs` 서버 `IOnLoad.OnLoadAsync`가 등록한 `PostLoad + 105` 트랜스포머에 **원문이 검증된 정확한 키만 추가**함.
3. 구체적인 수정 위치: `translations/QuestBackport.json`의 `channels.locale`에 `key/source/translation/match_mode=exact/display_type=quest_objective` 25행 추가. 위 서버 파일의 `OriginalKorean` 사전에 설치용 0.4.0의 기존 한국어 값 25개 추가. 트랜스포머는 0.4.0 모드 DLL/443 퀘스트 정의/키 등록/정확한 설치용 양 언어 원문/기존 한국어 또는 같은 영어/한국어 culture의 조건 아래에서만 동작하도록 **기존 가드를 보존**함.
4. 모드의 목표 로직·지역 코드·아이템 ID·보상·메시지/발화자·영어 언어값은 수정하지 않음. 추가 서버 훅 및 다른 번역 엔진을 만들지 않음. 다른 한국어 값, 변경된 원문, 모드 부재, 다른 언어는 **원본값 보존이 코드상 기대 결과**임. 실제 SPT에서 transformer 실행 순서와 최종 표시가 일치하는지는 **미검증**.
5. `Content Backport - Prestiges.json`에 기존 영어 원문까지 동일한 `Domontovich ushanka hat` 목표 키 (`693c3ab82b0477e3de2b2312`)가 이미 번역되어 있음. 이 행은 `ALREADY_COVERED_CROSS_PROFILE`로 분류해 신규 키 충돌을 만들지 않았으며, 두 프로필의 실제 우선순위는 인게임 미확인.

## B-3. 이번 회차에서 발견한 의미 오류와 수정

| 대표 인덱스 | 원본과 실제 조건의 차이 | 보정 내용 |
|---|---|---|
| 478 | `registered mail`을 단순 봉인된 편지로 옮김 | 등기우편을 찾아 획득하도록 수정 |
| 503 | `on Reserve`, `oneSessionOnly=true` 중 지역이 빠짐 | 리저브 지역 명시 |
| 509 | 위성 안테나 근처 **상자 안** 설치라는 위치가 빠짐 | 상자 위치 명시 |
| 510 | `InZone`으로 ULTRA 몰 내부 제한인데 지도만 표기 | ULTRA 쇼핑몰 내부 명시 |
| 520 | `human experiment room`을 임상 실험실로 번역 | 인체 실험실로 수정 |
| 545, 546 | `any target`을 **모든 목표물**로 옮김 | 임의 표적 처치 목표로 수정 |
| 564 | `paid vehicle extraction`에서 유료 조건 누락 | 유료 차량 탈출구 명시 |
| 583 | `UN Tigr`에서 UN 차량 식별 누락 | UN 티그르 차량 명시 |
| 617, 618 | 별도 물품 `Labrys`를 지명 `Labyrinth`(미궁)으로 오역 | 원본 물품 ID와 부모 아이템명을 대조해 라브리스로 수정 |
| 652 | `FindItem / Obtain`을 건네주기로 옮김 | 획득하기로 수정 |
| 665, 666 | `Facecovers/Headgear`를 마스크/방탄모로 과도하게 한정 | 얼굴 가리개/머리 장비 분류로 수정 |
| 674, 677 | 한국어 로케일에 영어 문장이 남고 영어 원문과 일부 상이 | 원본 영어와 표시 장소·설치 조건을 근거로 한국어 번역 추가 |
| 693 | `BIZARRO fitting rooms`의 탈의실 위치 누락 | 매장 탈의실을 명시 |
| 720 | `Lighthosue` 철자 오류와 생존 표현 부정확 | Lighthouse 및 생존 후 탈출 명시 |

나머지 새 보정은 개별 CSV의 `reason`, `condition_target`/`condition_value`를 참조. 임의 `\n(원문)` 또는 `mod_name`을 `translation` 본문에 넣지 않음. B-4 기대 표시: `kr/kr-en`의 원본 한국어 또는 영어값을 정확히 통과한 목표에 한해 `한국어 목표\n(영어 원문)`; 원문 차이/다른 번역/영어 문화권은 미변경. 단 이 최종 문자열은 **코드상의 예상값**이고 런타임 시험은 미실시.

## C. R013 전체 판정 및 회귀

| 판정 | 행수 | 상태 |
|---|---:|---|
| `READ_AND_RETAIN` | 231 | 이번 원문·조건 의미 검수에서 확정 수정 근거 없음. 게임 검증은 미실시 |
| `CORRECTED_EXACT_GUARD` | 25 | 정확한 0.4.0 원문에 한정한 새 보정 데이터·서버 가드 반영 |
| `ALREADY_COVERED_CROSS_PROFILE` | 1 | 동일 키·원문 타 프로필 번역을 재사용, 중복 등록 안 함 |
| `ALREADY_CORRECTED_R010` | 6 | 기존 보정 재사용, 중복 등록 안 함 |
| `KEEP_PENDING_SOURCE_OR_CONDITION` | 1 | 영어 `20 PMCs`, 실제 완료 수치 `10`; 원본 자체 확인 필요 |
| **검수 인덱스 합계** | **264** | 이번 새 판정 대상은 257개(264-6-1) |

- `translations/QuestBackport.json` locale: **1,028 → 1,053**, server_messages: **1 유지**.
- `QuestBackportLocales.cs` 원본 한국어 가드: **47 → 72**. 기존 R010~R012 가드와 표시는 변경하지 않음.
- R011 214개 + R012 250개 + R013 264개 = 기존 한국어 원문 후보 728개를 인덱스별로 모두 분류했음. **이 기록은 모든 728개가 게임에서 올바르게 표시된다는 의미가 아님.** R011 아이템명 보류 4개, R012 원문/효과 보류 2개, R013 영어 20명/조건 10명 1개는 별도 미완료. 추가로 R009 영어/조건 충돌 4개, Black Division 선택적 원문 3개, 무로케일 조건 2개가 남음.
- `note/update.md`, 다른 모드 프로필, 원본 QuestBackport·SPT-KR 자료 및 게임 로직 변경 없음.

## D. 실행 검사와 미확인

- R013 데이터/서버 가드 키 수·중복·영어/한국어 정확 일치·트레이더/퀘스트 ID·조건 ID/유형/수량·원본 보존·잘못된 한국어/영어/언어에 대한 음성 시험은 `docs/tools/test_questbackport_r013.py`에서 수행한다. `R012` 검사는 누적 확장을 허용하면서 원래 1,028행·47가드만 별도 검증하도록 변경함. 이전 회차 테스트는 각자의 확정 범위와 보존 검사를 유지한다.
- R001~R013 전체 테스트, `build/validate_translations.py`, `build/verify_release.py source`, `docs/tools/verify_workflow.py documents`, schema 2 **진행형** handoff와 누적 ZIP 무결성 검사 결과는 별도 `R013-Test-Results.txt`에 실제 실행 결과대로 기록한다.
- **실제 .NET 빌드·SPT 4.1.6+WTT 서버 시작/트랜스포머 실행·클라이언트 캐시·인게임 문구·다른 언어 왕복 검증은 미실시.** 런타임 가드가 보호할 것으로 예상하는 경우와 실제 검증을 구분한다. final `--require-complete`는 미완료 차단을 유지한다.

## E. 다음 인계

1. 별도 보류 항목(아이템명 4, 원문/상태 2, 영어 20명/조건 10명 1, R009 영어/조건 4, 선택적 Black Division 3, 로케일 없는 조건 2) 해결에 필요한 실행 원문·원본 제작자 근거를 구분한다.
2. 72개 서버 보정이 SPT 4.1.6 환경에서 실제 컴파일 및 QuestBackport 0.4.0 설치 조건 하에 등록·적용되는지 검증한다. 0.4.0 아닌 설치본/기존 타 번역/영어 모드에서 비개입도 확인한다.
3. `mod_version=0.4.0`/배포 ZIP SHA는 그대로 보존하며 버전 대장·근거 CSV의 **번역 검수 완료 상태와 런타임 미검증**을 동기화한다. 실제 인게임 검증이 없으므로 `note/update.md`는 갱신하지 않는다.
