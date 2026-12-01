# Russian SF Pack 2.0.2 — R007 상인·퀘스트 원본 구조/번역 경로 재감사

## A. 기준 및 docs 적용

- 입력 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Russian-SF-Pack-2.0.2-R006-Source.zip`, 원본: `Russian-SF-Pack-2.0.2.zip`(동일 제공 버전).
- 현행 지침: `docs/AGENTS.md` → `모드번역_작업절차.md`의 0·0-A → `응답전_필수확인.md`, 이어 `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`, `배포_업데이트노트_작성지침.md`를 확인하고 이 회차에 대조했습니다.
- 원본 프로젝트 코드: `RussianSFPack/RussianSFPack.cs`, `Helpers/EcoQuestHelper.cs`, `Resources/db/CustomAssortSchemes/prapor_assort.json` 원형 사본 및 현재 아이템 원본 17개 JSON을 `docs/reference-data/Russian-SF-Pack-2.0.2/R007/`에 보관. R006 자료는 수정하지 않음.
- 원본 메타데이터: GUID `com.wtt.russiansfpack`, `ModMetadata.SptVersion = ~4.0.13`, `com.wtt.commonlib = ~2.0.24`. 릴리스 2.0.2 및 애드온 SPT 4.1.6 대상과 다른 메타데이터로서 원본의 실제 SPT 4.1.6 작동은 **미확인**. `csproj` Assembly Version 1.0.1을 릴리스 2.0.2 대신 채택하지 않음.
- 대상 애드온 프로필: `translations/Russian Special Forces Pack.json`, `mod_id=mod_628a0eba3644`, `mod_version=2.0.2`, 366 locale 행. 현재 버전 대장 및 근거 CSV의 2.0.2 기록과 일치, 변경 없음.

## B-0/B-2. 등록/출력 경로 및 편집 명세

| 경로 ID | 원본 실제 호출·입력 | 사용자 표시 소비자 / 애드온 경로 | 변경 판단·원본 기능 보존 |
|---|---|---|---|
| RSF-R007-ASSORT | `RussianSFPack.OnLoad` → `CreateCustomAssortSchemes(assembly)` → `Resources/db/CustomAssortSchemes/prapor_assort.json`의 `PRAPOR`/`items`, `barter_scheme`, `loyal_level_items` | 판매된 구성품의 UI 이름·단축명·설명은 아이템 템플릿과 locale를 소비하는 경로. 현행 `AddonBridge.AfterMerge → ClientLocaleModOverlay.Apply → LocaleDisplayRules.Select`에서 원문/키에 맞게 프로필을 선택해야 함 | **판매 데이터에는 독립 영문 UI/대사가 없음.** 가격·충성도·아이템 `_tpl`·구성/슬롯 ID 변경 안 함. 16개 원본 구성의 locale 키 존재/일관성만 확인. 실제 WTT 서버 등록·상점 화면 미확인. |
| RSF-R007-QUEST | `OnLoad` → `EcoQuestHelper.ModifyQuests` → `databaseService.GetTemplates().Quests`; `QuestHelper.AddWeaponsToKillCondition`, `AddWeaponsToFindOrHandoverCondition`, `AddWeaponModToCondition` | 기존 SPT 퀘스트의 조건 객체를 변경하여 기존 게임 UI가 목표를 읽음. 원본 코드에는 새로운 `locales`나 퀘스트 목표 텍스트/화자 대사 대입이 없음. | **ID·대상 무기/부품의 참조만 수정하는 원본 동작.** 외부 QuestHelper 내부 및 4.1.6 부모 quest 조건 구조/텍스트의 실제 결과 미확인. 새로운 locale 행·가공된 목표 문구를 추측 생성하지 않음. |
| RSF-R007-ITEM | `OnLoad`의 앞선 `CreateCustomItems(assembly)`와 `Resources/db/CustomItems` 17개 JSON, `locales.en` | WTT 생성 `<ID> Name/ShortName/Description` → SPT global locale → 현행 `src/ClientLocaleModOverlay.cs`/`LocaleDisplayRules.cs`; 실제 MergeGlobal 수신값은 미확인 | R001~R006 기존 번역 366행 불변 보호. 원본 123개 정의 중 ID 122개, 중복 키는 별도 보류. |

표시 문자열 자체를 만드는 경로가 없는 조건 변경에 `quest_objective` 키를 가정해 만들지 않았습니다. 이 차수는 출력/ID 검증이므로 새 C# 훅의 등록·콜백·언어 갱신·해제가 필요하다는 근거가 없습니다. 기존 글로벌 locale 경로의 실제 게임 연결·언어 왕복은 미검증입니다.

## B-1/B-3. 독립 공급원과 출력 진입점 비교

1. **공급원 추출:** 원본 본문에서 `prapor_assort`의 `items` 119개와 `barter_scheme`/`loyal_level_items` 각 16개, `EcoQuestHelper`의 활성 퀘스트 조작 호출 22개, `CustomItems` 전체 17개 파일의 123개 원본 정의/3개 언어 필드를 별도 수집. `bin/Debug`/`obj` 복사본을 활성 원본으로 추가 계산하지 않음. `R007-trader-assort-audit.csv`, `R007-quest-condition-audit.csv`, `R007-full-item-source-audit.csv` 참조.
2. **출력 역추적:** `OnLoad` 본문을 따라 (1) WTT 아이템 템플릿 등록, (2) 프라퍼 판매 생성, (3) QuestHelper를 통한 기존 퀘스트 조건 수정 순서를 확인. 상점 메뉴·퀘스트 화면은 외부 WTT/SPT 클라이언트가 그리며, 원본의 별도 UI/언어 함수는 발견하지 못함. 원본 C# 코드의 퀘스트 이름 주석은 로케일 키가 아님.
3. **교차 결과:** 판매 구성 최상위 `_tpl` 16개 모두 현재 원본 정의+번역 Name 키에 존재, 거래/충성도 key 집합 16개가 root와 정확히 일치. 119개 assort item instance ID 중 중복 0, 자식 parent 누락/순환 0. 퀘스트 helper 22개 호출(처치 조건 20, 찾아서 건네기 1, 무기부품 조건 1)은 **서로 다른 퀘스트 ID 21개**에 적용. 참조 무기·부품 상수 15개가 모두 현재 원본 템플릿 정의에 존재하고 Name 키도 있음.
4. **번역 필드 전수 차집합:** 17 JSON 원본에는 항목 정의 123개, 유일 ID 122개. 현행 profile에는 122개 ID×3=366개 로케일 행이 있음. 원본과 직접 일치하는 공급 필드 364개, 기존 원본 검증된 VSK/VKS `source_variants` 2개, SVCh/ORSIS 중복 ID로 충돌하는 3개. 이 숫자는 원본 파일 단위 필드 369개를 기준으로 하며, UI/QuestHelper 실행 완료 수가 아님.
5. **미확인 경계:** 실제 WTT CommonLib 2.0.24 구현·SPT 4.1.6 서버의 등록 순서와 결과, 부모 퀘스트 조건 배열/상점 표시·QuestHelper의 조건 수정 성공 여부, 동일 ID를 가진 두 부품 중 어느 쪽이 최종 살아남는지 알 수 없음. 이를 false positive 번역 누락이나 한국어 적용 성공으로 처리하지 않음.

## B-4. 표시 규칙 및 보존 시험

- 아이템은 `TRANSLATION_FORMAT.md`의 `item_name`, `item_description` 규칙을 따름. 예: 원본 `Kalashnikov AM-17 Gen.3 5.45x39 assault rifle` → 한국어는 현행 프로필 이름, `kr-en`은 `한국어명\n(영문 원문)`; 설명은 양쪽 `[원문 이름]\n한국어 본문\n(Russian Special Forces Pack)`이 **기대 출력**. 새 동작을 별도로 작성한 것이 아니라 기존 로더 규칙이며 실제 화면은 확인하지 못함.
- 상인 판매 가격/충성도 숫자와 화폐 ID `5449016a4bdc2d6f028b456f`는 번역하지 않음. 16 root item `_tpl`은 4.1.6 상점에서 사용될 경우 아이템 공용 locale가 표시 이름을 공급할 수 있음(서버 최종 등록 미확인).
- 퀘스트 조건 입력에서 무기 템플릿 ID·소음기 ID·조건 ID는 내부 식별자. 새로운 대사나 `quest_objective` 원문이 원본에 없으므로 인게임 표시 문장과 화자별 번역을 임의 생성하지 않음.
- `src/AddonBridge.cs`의 `AfterMerge`, `src/ClientLocaleModOverlay.cs`의 `Apply`, `src/LocaleDisplayRules.cs`의 `Select`를 R006과 현행 코드에 대조, 이번 수정으로 공통 함수 입력/출력/순서·리셋·문구를 변경하지 않음. 영어 원문 불일치·이미 번역된 값/원본 없는 경우의 로더 정책은 실제 런타임 미검증.

## 문제·근본 원인·보류

- **확정 원본 데이터 충돌:** `CustomItems/SVCH.json`과 `CustomItems/ORSIS_127x99.json`에 같은 `6aa1c6a6a10e3944e7f07fd8` ID가 서로 다른 총열 정의로 존재. Name/ShortName/Description 원문이 3개 모두 충돌. 현재 프로필은 SVCh 쪽 원문을 사용하며, ORSIS 쪽은 런타임 값이 확인되지 않아 계속 보류. R007에서 이 중복을 새 결함으로 오인하거나 `source_variants`로 무단 흡수하지 않음. **근본 원인은 원본 JSON의 동일 ID 재사용**이며 실제 로더의 최종 선택은 미확인.
- **기존 VSK/VKS 원문 차이:** `6ab051dcb07a9b85e5577d0c Name/Description`의 2개 차이는 기존 `source_variants`로 표현되어 있고, 이번에 삭제/변경하지 않음. 실제 게임의 해당 후보 선택 여부도 미확인.
- **SPT/WTT 버전 차이:** 원본은 `~4.0.13`와 `~2.0.24`, 애드온은 SPT 4.1.6 대상. 최신 호환성 판단은 실제 서버/의존 DLL 없이는 불가. 버전 불일치를 해결하려고 원본 프로젝트/의존성 또는 애드온 모드 버전 메타데이터를 바꾸지 않음.

## 다음 단계/기록 상태

- 이 R007은 **소스 정적 전수 대조의 상인·퀘스트 경로 회차**. 원본에 없는 대사/키를 생성하지 않았으며 `translations`, `src`, `server-src`, `note`, 버전 관리 대장 및 근거 CSV 모두 수정하지 않음.
- R001~R006의 361개 누적 분류와 20,788개 `blocked` 자동 후보, schema 2 진행 상태를 유지. `--require-complete` 실패는 알려진 미완료 상태. R007에서 전체 완료로 승격하지 않음.
- 최종 필요한 증거: SPT 4.1.6 + 실제 WTT/모드 설치본에서 서버 상점 판매·퀘스트 조건·원문/한글 UI·ID 충돌의 최종 선택·로더 로그·언어별 출력 확인. 제공되지 않았으므로 빌드/게임 미실시.

## F. 후속 문서 검사

- `docs/AGENTS.md` 및 관련 규정·기술 지침: 새 일반 규칙이나 코드 구조 변경 없음 → 수정 없음.
- 이번 회차 기록/검사 도구: `docs/records/work-history/Russian-SF-Pack-2.0.2/R007/`, `docs/reference-data/Russian-SF-Pack-2.0.2/R007/`, `docs/tools/test_russian_sf_pack_r007.py` 신규.
- 버전 관리 대장/근거 CSV: mod_version 2.0.2와 확인 출처가 기존 기록에 이미 존재, 새 프로필 내용/버전 변경 없음 → 수정 없음. 대상 1/기록 일치 1/불일치 0/미확인 0 (게임 호환성은 별도 미확인).
- `note/README.md`, `note/번역지원모드목록.md`, `note/update.md`: 신규 공개 번역/변경이나 설치법 변경 없음 → 수정 없음.
- 배포물: 이번 전달물은 R007 누적 소스 ZIP, 설치용 DLL ZIP 아님. 원본 실행·실제 게임 확인 전 호환/작동 완료 선언 불가.
