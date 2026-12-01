# Russian Special Forces Pack 2.0.2 — R002 AM-17·AMB-17 원본 의미 검수 — 등록/표시 경로

## 이번 회차 범위·버전
- 제공 원본: `Russian-SF-Pack-2.0.2.zip` / `RussianSFPack/Resources/db/CustomItems/AM17.json`(16종), `AMB17.json`(5종).
- 원본 ZIP 메타데이터의 내부 csproj 버전은 1.0.1; 이 원본의 사용자 파일명·기존 프로필은 2.0.2. 실제 실행 DLL의 릴리스 버전 독립 확인은 보류.
- 기준 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Russian-SF-Pack-2.0.2-R001-Source.zip` / `mod_628a0eba3644` / `translations/Russian Special Forces Pack.json`.
- 분리 검수: 두 JSON의 영어 locale 필드 21개 아이템 × 3종 = 63개. 다른 계열·바이너리·원본 후보 전체 검토를 완료로 간주하지 않음.

## 문서 열람
- `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`
- `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`
- `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`, `docs/DISTRIBUTION_LAYOUT.txt`
- R001의 원본·후처리 경로와 60행 의미 검수·인계 문서 재확인.

## B-0/B-2. 현재 소스 호출자와 로더의 연결
- 원본 `RussianSFPack.OnLoad()`가 `CreateCustomItems(assembly)`를 호출해 `Resources/db/CustomItems/`의 WTT 아이템 정의를 읽게 함. `CreateCustomAssortSchemes(assembly)` 및 `EcoQuestHelper.ModifyQuests()`는 이번 이름/설명 번역 63개의 직접 공급 경로가 아님.
- 해당 아이템 정의의 최상위 ID와 `locales.en.name`, `shortName`, `description`을 로케일 키 `<ID> Name`, `<ID> ShortName`, `<ID> Description`에 연결. `itemTplToClone`은 부모 아이템 ID이지 로케일 새 키가 아님.
- 애드온 `src/AddonBridge.cs`의 `AfterMerge` → `src/ClientLocaleModOverlay.cs`의 `Apply` 및 `LocaleDisplayRules.Select`가 기존 `channels.locale`를 읽는 정적 경로를 확인. 로케일 조회는 원본 키와 영어 원문이 일치할 때 적용되고 원문 불일치 시 기존 값을 보존.
- `AM17.json`, `AMB17.json`은 루트 리소스와 `bin/Debug/-1.0.0`, `bin/Debug/-1.0.1` 복사본이 각 파일별 바이트 SHA-256까지 일치. 독립 아이템 63개가 아니라 21종 × 3개 언어 필드이며 빌드 산출물 복사본은 별도 공급 후보일 수 있음.
- 한국어 기대값: Name 한국어; kr-en 이름 한국어+자동 원문 병기; Description `[원문 Name]`+한국어 본문+`(Russian Special Forces Pack)` 자동 표시. 영어는 원문 유지. `translation` 본문에 해당 머리말/출처를 수동 작성하지 않음.
- WTT CommonLib 소스/실서버 결과를 이번 ZIP만으로 실행 재현하지 않았으므로 영어 원문의 최종 서버 병합·캐시/부모 우선순위·게임 표시는 미확인.

## B-3. 독립 출력·공급원 조사
- 공급 조사: 원본 두 JSON의 모든 21개 `locales.en` 레코드에서 63개 사용자 표시 가능한 필드를 독립 추출. 각 source/키/의도된 번역은 `02-item-field-review.csv`에 보존.
- 출력 조사: 원본 `OnLoad`의 WTT 아이템 생성 호출, 프라퍼 판매 및 퀘스트 조건과의 분기, 애드온 클라이언트 locale 병합 후처리를 기존 실행 코드와 대조. AM-17/AMB-17의 Item Name/ShortName/Description 외의 독자 UI·퀘스트 대사 공급원은 확인한 C# 범위에서 없음.
- 원본 두 JSON의 locale 필드 집합과 번역 프로필 키의 차집합: 0개. 이는 게임이 실제로 한국어를 출력했다는 증거가 아니며 외부 공급원과 보류 후보는 미확인으로 유지.

## B-4. 번역 규칙·기능 보존
- 각 Name은 모델/구경/세대/부위/기능을 구분하고 ShortName 약칭은 원본 보존 또는 명시적 단위/부위만 옮김. Description은 원문 수치·역사·구조·용도를 보존한 존댓말.
- 이름/설명 내 정보 차이(5.8/5.7인치 소음기용 총열덮개의 설명에 소음기용 명시 없음)와 AM-17 소음기의 설명에서 소음 저감 미언급은 원본 특징임. 원문에 없는 설명을 새로 넣지 않음.
- 아이템 슬롯/서버 판매/퀘스트 조건/빌드 DLL/설정값은 변경하지 않음. 이번 회차의 확정 오역 0건, 번역 JSON 및 C# 수정 필요 0건.
