# Hawks's .50 Beowulf 0.1.0 — R001 분석·구현·검증 기록

## A. 기준 및 파일
- 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R006-Source.zip`; 변경 전 167개 일반 번역 프로필.
- 원본: `hawks-beowulf-0.1.0.zip`, SHA-256: `1fce7cb6a6abfd9b33ad6451c381c16034199dbd67c2ea4c32cfd0d87eb19e29`.
- 공식 게시 버전은 별도 조회하지 않음. `Server/ModMetadata.cs` 원본 버전 0.1.0 및 SPT ~4.1.6 확인.
- 이번 번역 범위는 Hawks's .50 Beowulf 한 모드. 기존 Sankese Arms·Lots of Ammo 등 다른 프로필을 수정하지 않음.
- 작업에 적용한 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`.

## B-0. 실행 경로별 편집 명세 (번역 행 작성 전 확인)
| 경로 | 원본 등록·소비 | 기존 애드온/접근 | 범위·보존 |
|---|---|---|---|
| BEOWULF-ITEMS | `Server/Beowulf.cs`의 `OnLoadAsync → WTTServerCommonLib.CustomItemServiceExtended.CreateCustomItems(assembly)`가 `Staging/db/CustomItems/beowulf.json`의 6개 항목을 로드. WTT item 서비스의 `locales.en.name/shortName/description`에서 `<item_id> Name/ShortName/Description` 생성 | `src/AddonBridge.cs`의 `AfterMerge → src/ClientLocaleModOverlay.cs` `Apply → src/LocaleDisplayRules.cs.Select`; `translations/Hawks Beowulf.json`의 `channels.locale`, 첫 행 `item_decorated` | 아이템 ID 6개/로케일 18개. `translation`에 인위적 원문 병기·모드 출처 금지. 가격/재장전/상인 판매/탄종/F12 설정 불변. 실제 WTT 서버 로케일 스냅샷 미확보 |
| BEOWULF-PRESET | `Server/Beowulf.cs`에서 `globals.ItemPresets[id] = new Preset { Name = preset.GetProperty("name")... }`, `Staging/beowulf-preset.json`의 `name=Default` | 프로필 `locale`에서 읽는 실제 글로벌 로케일 키와 소비자를 특정하지 못함 | `17bc51aba16ee07d5f6e68b2` 프리셋 정의 ID는 확인. 임의 키 생성/seed_missing 금지; 실제 게임 프리셋 이름 출력 및 로케일 조회 경로 조사 보류 |
| BEOWULF-TRADER | `AddPeacekeeperOffer`에서 피스키퍼 `5935c25fb3acc3127c3d8cd9`에게 조립된 소총 한 정 판매, 충성도 3 | 상인 Assort 판매 데이터는 게임 UI가 아이템 로케일 소비, 새 상인 대사 없음 | 상인 판매 품목, 가격 계산, 템플릿·상인 ID 변경하지 않음 |

## B-1. 공급 원문과 최종 후보
- `Staging/db/CustomItems/beowulf.json`의 바깥 24자리 ID 6개가 새 아이템 ID. 각 `locales.en`에 name/shortName/description 3개 존재. 기타 `ch`/`jp` 언어는 일부 항목에만 있어 한국어 입력은 WTT의 영어 fallback 예상. 실제 `kr` 서버 사전은 미확인.
- `build_item_templates.py`에도 같은 아이템 생성용 문자열이 있으나 배포 `Staging`의 무기·총열 설명이 다름. Python 스크립트는 개발·빌드 도구이며 실행 서버는 파일 위치의 `db/CustomItems`를 WTT로 로드하므로 Staging의 정확한 문자열을 프로필 source로 사용. 이후 재빌드된 설치본은 원문 재대조 필요.
- 기존 Lots of Ammo의 `.50 Beowulf` 탄약은 별도 모드 공급원. 그 번역은 유지하고 새 Beowulf 프로필에 중복 작성하지 않음.
- 서버 코드는 `Missing Beowulf preset template` 예외 문자열을 가질 수 있으나 내부 등록 실패에만 쓰이며, 별도 사용자 UI 출력이나 번역 소비자는 확인되지 않음(비대상 진단 문자열).

## B-2. WTT 항목 등록
- WTT 서비스: `CustomItemServiceExtended.CreateCustomItems(assembly)`; 입력 `db/CustomItems/beowulf.json`, 영어 `locales.en`, 6개 itemTplToClone은 복제 원본 ID로서 새 로케일 키로 사용하지 않음.
- 항목 6종의 `<ID> Name`, `<ID> ShortName`, `<ID> Description` 생성 경로는 기존 작업안내서 2-4 및 현재 로더 소스를 대조한 정적 근거. WTT 실제 참조 DLL 실행과 서버 한국어 로케일 생성 최종값은 미확인.

## B-3. 공급원/출력 독립 조사
- 공급원 조사: Server/ModMetadata.cs 및 Server/Beowulf.cs, Staging/db/CustomItems/beowulf.json, Staging/beowulf-preset.json; build_item_templates.py 재생성 및 개발 스크립트·Unity Editor는 빌드용이며 게임 UI 입력으로 연결되지 않음.
- 출력 조사: Server OnLoadAsync에서 WTT CreateCustomItems → 게임 글로벌 아이템 로케일/인벤토리·상점 표시; 글로벌 프리셋 사전 → 프리셋 선택 이름 표시 가능(표시 소비자 미확인); Peacekeeper Assort → 상점 판매 아이템의 기존 로케일 소비.
- 아이템 18개 로케일 필드와 공용 로더 연결은 정적 검토. 프리셋 `Default` 1개는 출력·조회 경로 미확정. 자체 클라이언트 DLL, Config.Bind/F12, 독립 UI, 퀘스트/대사·직접 메일은 원본 실행 코드에서 확인되지 않음.

## B-4. 표시 규칙별 기대값
- 아이템 Name: `kr` 번역명; `kr-en` 번역명 + `\n(정확한 실제 영문 이름)`. 번역 본문에 수동 병기 없음.
- 아이템 Description: 두 한국어 언어 모두 `[정확한 실제 영문 이름]\n한국어 존칭 설명\n(Hawks's .50 Beowulf)`; 영어는 원문 그대로. 설명의 source는 실행 시 WTT가 공급하는 원문과 exact 비교되어야 함.
- ShortName: 한국어만 표기, 모델 식별/장탄수/부품명 정확히 구분. 탄창은 `20발, ... 탄창` 순서, 총열/총구제퇴기 등 기술 용어 및 피카티니 확정 표기 사용. 원본의 `.50 BEOWULF` 각인은 문자 그대로 보존.
- 로더가 영어 원문과 다른 값을 받은 경우 번역하지 않는 기존 방식을 유지. 기존 다른 한국어 번역을 덮지 않음. 원본 게임 기능·아이템 ID·판매 등록·가격·로케일 영어/중국어/일본어 데이터는 그대로.

## 범위·보류·검증 상태
- 단일 일반 번역 프로필 `translations/Hawks Beowulf.json` 6종/18행 생성. F12/전용 훅 추가 없음.
- 원본 ZIP 총 35개 엔트리(디렉터리 포함), Python 도구 16개+Unity Editor·서버 C#은 빌드/개발 단계와 게임 런타임을 구분해 검토. `docs/tools/verify_workflow.py inventory`는 내부 식별자/경로/타 언어까지 넓게 추출하므로 이를 미번역 수로 해석하지 않음.
- 프리셋 `Default` 및 실제 WTT 등록 뒤의 서버 로케일 최종값, C# 컴파일, SPT 인게임 표시 미확인.

## G. 보호 파일 변경·버전 근거와 정적 검사
- `translations/Hawks Beowulf.json`: 신규 단일 번역 프로필, 원본 아이템 6개 × 이름·약칭·설명 18행, 원본 ID와 영어 문자열 정확히 일치.
- `note/번역지원모드목록.md`: 생성기를 이용해 Hawks's .50 Beowulf 0.1.0 한 모드 추가.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: 원본 `Server/ModMetadata.cs` 버전과 프로필 등록 근거 갱신.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 사용자 제공 원본 0.1.0, ZIP SHA-256, 경로·검증 상태 기록.
- 원본 `docs/AGENTS.md` 및 현행 작업 지침을 읽었고, `src/AddonBridge.cs`, `src/ClientLocaleModOverlay.cs`, `src/LocaleDisplayRules.cs`, `src/EditableProfiles.cs`의 현재 로더 구조를 조사했습니다.
- 소스 사전 검사(`build/verify_release.py source`), 전체 프로필 검사(`build/validate_translations.py`), 표시 정책 검사(`build/audit_locale_integrity.py`), docs 구조 검사(`docs/tools/verify_workflow.py documents`) 통과.
- 실제 C# 컴파일, 게임 인벤토리/F12/Harmony 출력 시험은 실행하지 않았으며, 프리셋 `Default` 글로벌 로케일 출력도 확인되지 않았습니다.
- 인계 후보 inventory는 내부 ID·파일 경로·프로그램 리터럴까지 포함해 보수적으로 477건 모두 보류합니다. 18행의 직접 대조는 위의 별도 검증 근거이지만 정적 인계 스키마의 후보별 분류·경로 증거는 아직 완결하지 않았습니다.
