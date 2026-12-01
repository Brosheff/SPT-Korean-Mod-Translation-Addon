# Nicotine 0.1.2 R003 — 서버 담배 팩 설명 한글화 편집 명세 (수정 전)

## A. 원본과 이번 범위
- 입력: 사용자 제공 R002 누적 소스, `docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip` (직전 회차 원본 버전 0.1.2). 원본 실행 소스 및 ZIP 변경 금지.
- 이전 R001 알림 17행, R002 F12 네 설정 및 분류 유지. R003은 서버 설명 로케일 추가 문단만 처리하며 원본 템플릿, 중독/버프 설정을 수정하지 않는다.
- 지침: docs/AGENTS.md → 모드번역_작업절차.md → 응답전_필수확인.md; 번역작업안내서.md 2-5-C/D/M/O, TRANSLATION_FORMAT.md, prompts/translate_prompt.txt, 번역대상_인계기록_양식.md, VERIFY_WORKFLOW.md.

## B-0. 정확한 입력·표시 경로·개입 위치
| 경로 | 원본 공급·등록·소비 코드 | 기존 애드온 경계 | R003 개입과 불변 조건 |
|---|---|---|---|
| NIC-DESC | `Nicotine.Server/NicotineDatabase.cs::OnLoadAsync` (Preload+80100)→`RegisterDescriptions`→각 언어 `LocaleTable.Global.Values.AddTransformer`→`strings[$"{id} Description"]` = 기존 값.Trim() + `\n\n` + `Details(config)` | 클라이언트 `AddonBridge.AfterMerge`→`ClientLocaleModOverlay.Apply`는 전체 원문 정확 비교만 지원하고 이미 조합된 동적 문단의 부분 번역이 불가능. 서버 기존 `*Locales` 클래스의 검증된 언어별 transformer 등록 패턴 확인. | `server-src/SPT_Mod_Korean_Server/NicotineLocales.cs`의 `IOnLoad`에서 Preload+80101에 두 한국어(`kr`, `kr-en`) 사전에만 후속 transformer 등록. 서버 원본 GUID `com.nicotine.server`, 버전 `0.1.2`, `config.json`의 `enabled/packs.describe/packs.ids` 확인. 출력 값은 문자열 자체만. 모드 아이템/버프/설정/ID/원본 모드 변경 금지. |
| NIC-CUSTOM-PACK | 원본 `config.Packs.Ids`는 사용자 변경 가능, `Details()`는 `Packs`, `BuffSets`, `Relief` 설정에 따라 달라짐 | 기존 클라이언트 일반 로케일은 suffix source를 별도 조립하지 않음 | 설정파일에서 팩 ID만 읽고 실제 로케일 키의 예상 영문 Nicotine suffix가 문법상 **끝까지 정확히 일치**해야 갱신. 자동 장비 이름 추정·전체 설명 재번역·영어 모드 변경 금지. |

## B-1·B-3. 독립 공급원·출력 조사
- 공급원 조사: `NicotineDatabase.Details`의 헤더, 선택적 라이터 문장, Per-cigarette 수치/진통 효과, 고정 효과 설명, 선택적 니코틴 부스트/후유증·반복 억제, 습관 형성 마지막 문장. `Describe`는 버프 종류별 정해진 문구를 생성하며 미인식 버프 종류는 설명에서 제외한다. `Time`은 초/분, `Signed`·`Number`는 수치와 부호를 보존한다. `PackConfig.Ids` 기본 ID 네 개 및 사용자 지정 가능.
- 출력 조사: 서버에서 기존 모든 언어의 `{id} Description` 뒤에 **동일한 영어 Details 전체**를 덧붙인다. `config.Enabled=false`, `config.Packs.Describe=false`인 경우 서버에 해당 transformer를 설치하지 않는다. 언어별 Get/Merge 최종 값과 다른 번역기의 순서는 인게임·실제 서버 자료가 없어 미확인.
- 기존 바닐라 담배 아이템 설명, 기존 번역·모드 출처 형식 및 다른 모드의 추가 문단은 보존 대상으로 분류한다. 전체 문자열을 새 item_description 행으로 덮으면 원문 불일치와 기존 한국어 파손 위험이 있으므로 기존 `locale` 프로필에 허위 `source`를 만들지 않는다. 이번 회차의 별도 서버 C# 문자열 템플릿은 **Nicotine 생성 세부 정보에만 한정**된다. 기존 `translations/Nicotine.json` 알림 17행은 그대로 유지한다.

## B-4. 예상 출력·기능 보존·음성 조건
- `kr`, `kr-en`: 기존 설명은 바이트 단위로 보존하고 `\n\nSmokable:...Habit-forming:...`으로 끝나는 검증된 Nicotine suffix **만** 한국어 치환. 원본 수치/부호/단위 의미, 선택적 라이터·진통/니코틴·금단 설명을 보존. 마지막에 추가 문단의 출처 `(Nicotine)` 표시; 기존 모드 출처·영문 머리말은 중복 생성하지 않는다.
- `en` 및 다른 언어: 이 어댑터는 transformer를 전혀 등록하지 않음. 니코틴 모드/버전이 없거나 비활성, Describe=false, 키/영어 원문 변형, 다른 번역기가 이미 작성한 한국어, 미확인 버프 문구: 원래 값을 유지.
- 검증된 원본 영어 문장 전체가 suffix에 있지 않으면 변환하지 않는다. 이미 R003 변환된 suffix에 원본이 다시 붙는 재진입 시 기존 R003 변환 문단 중복을 제거하되 그 밖의 문단은 보존한다.
- 실제 원본 item's `[원문 이름]` 머리말과 전역 아이템 표시 규칙의 일치 여부는 기본 아이템 설명과 서버/클라이언트 병합 결과의 런타임 자료가 없어 미확인. 모드가 **기존 아이템에 추가하는 문단**만 처리하며 확인되지 않은 원문 이름을 하드코딩하지 않는다.
- 원본 기동/게임 UI 직접 실행은 이 작업 환경에 `dotnet`/SPT Runtime이 없는 경우 미실시로 기록. 정적 원본-코드 비교·반례·번역 의미 검수 및 다른 지원 파일 회귀 검사 수행.
