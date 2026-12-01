# L115 AWM 1.0.0 — R001 원본 대조·로케일 데이터 구현 및 인계

## A. 기준 및 회차 범위

- 사용자 최신 누적 입력: `SPT-Korean-Mod-Translation-Addon-v1.0.7-BetterTacticalDevicesHandling-1.0.0-R003-UpdateNote-Source.zip` (SHA-256 `27a87a7a8472298c7345f29f42735e6de50380ff19845ffa7dbe1ce52d14c1b1`).
- 한글화 원본: `L115-main.zip` (SHA-256 `68ee208f810518114ecbd7fc504aa37a2d22c5910e92aa4f25174065db5f9831`).
- C# `ModMetadata.cs`: GUID `com.l115awm.rifle`, Name `L115 AWM`, Version `1.0.0`, SPT 선언 범위 `~4.1.0`, WTT 의존 `com.wtt.commonlib`.
- 공식 배포 사이트 최신 버전: **미조회**. 게임 설치 및 SPT 4.1.6 호환성: **미검증**. 첨부 원본을 기준으로 한 정적 검토 버전: `1.0.0`.
- 이번 R001 변경 범위: `translations/L115 AWM.json`의 `locale` 9행 + 버전 근거 2종 + 생성된 지원 목록 및 이 회차 검사·기록. 원본의 무기 기능/판매 설정·부모 로케일·서버 코드 변경 없음.
- 다음 R002 목표: WTT 런타임 등록값·타 모드/부모 병합 후 실제 한국어 raw locale의 확인, 언어별 실제 반환과 빌드/게임 재검증.
- 확인한 현행 지침: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`(2-3, 2-4, 2-5 및 새 모드 조사), `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`.

## B-0. 공통 로더 연결 편집 명세

| 경로 | 원본 등록/표시 입력 | 애드온 등록/소비자 | 적용 위치 | 수정 필요성과 기능 보존 |
|---|---|---|---|---|
| 총기·탄창 아이템 Name/ShortName/Description | `ModEntry.OnLoadAsync`가 `wttCommon.CustomItemServiceExtended.CreateCustomItems(asm)`를 호출해 `db/CustomItems/*.json` en locale을 등록 | `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Resolve/NameSource/Select` | 신규 `translations/L115 AWM.json`의 `locale`만 추가; 훅/원본 코드 변경 없음 | 로더는 확인된 정확 키·원문과 한국어 문화에서만 번역, 다른 값이 이미 병합됐으면 보존. 서버의 무기 제작/탄약·탄창 호환/상인 구매는 건드리지 않음 |

**주의:** 이 모드 ZIP의 WTT DLL을 실제 서버에서 구동하지 않았습니다. `docs/번역작업안내서.md` 2-4절이 설명하는 WTT CommonLib 3.0.6의 생성 키/첫 언어 fallback과 모드의 `CreateCustomItems(asm)` 호출을 정적 연결했으나, 사용자의 실제 WTT DLL 버전·런타임 동작·이후 서버 덮어쓰기는 확인되지 않았습니다. 번역 문구는 생성된 키가 실제 raw 한국어 글로벌 로케일에 들어왔고 원문이 같다는 조건에서만 적용될 것으로 판단합니다.

## B-1/B-2. 공급 키 9행 — 원문 입력과 번역 대응

각 ID는 복제 원본 템플릿이 아닌 `db/CustomItems`의 **최상위 사전 키**입니다. 실행 시 WTT가 `locales.en.name/shortName/description`을 `<신규ID> Name/ShortName/Description` 키로 등록한다는 지침을 근거로 합니다. `itemTplToClone`, `newName`, 에셋 번들 이름을 화면 키로 오인하지 않습니다.

| 생성 키 | 공급 파일 | 원문 영어 | 번역 본문 | 표시 종류 |
|---|---|---|---|---|
| `075bf2c90db641beb8b42453 Name` | `db/CustomItems/l115_awm.json` | L115 AWM bolt-action sniper rifle | L115 AWM 볼트액션 저격소총 | `item_name` |
| `075bf2c90db641beb8b42453 ShortName` | `db/CustomItems/l115_awm.json` | L115 | L115 | `default` |
| `075bf2c90db641beb8b42453 Description` | `db/CustomItems/l115_awm.json` | Long-range bolt-action sniper rifle chambered in .338 Lapua Magnum. | .338 Lapua Magnum 탄을 사용하는 장거리 볼트액션 저격소총입니다. | `item_description` |
| `eec8a5a46424c950d2cc58f7 Name` | `db/CustomItems/mag_l115_awm.json` | L115 Standard | 5발, L115 AWM .338 Lapua Magnum 표준 탄창 | `item_name` |
| `eec8a5a46424c950d2cc58f7 ShortName` | `db/CustomItems/mag_l115_awm.json` | L115 Std | L115 표준 | `default` |
| `eec8a5a46424c950d2cc58f7 Description` | `db/CustomItems/mag_l115_awm.json` | Standard 5-round magazine for the L115 AWM. | L115 AWM용 5발들이 표준 탄창입니다. | `item_description` |
| `3a98207c131501610751e6d1 Name` | `db/CustomItems/mag_l115_awm.json` | L115 Large Mag | 10발, L115 AWM .338 Lapua Magnum 대용량 탄창 | `item_name` |
| `3a98207c131501610751e6d1 ShortName` | `db/CustomItems/mag_l115_awm.json` | L115 Large | L115 대용량 | `default` |
| `3a98207c131501610751e6d1 Description` | `db/CustomItems/mag_l115_awm.json` | Large 10-round magazine for the L115 AWM. | L115 AWM용 10발들이 대용량 탄창입니다. | `item_description` |

- `075bf…` 이름·설명은 L115 AWM 볼트액션 저격소총과 .338 Lapua Magnum 탄종을 기술하며, ShortName `L115`는 **의도적으로 원문 유지**합니다.
- 5발·10발 탄창의 사용 수량은 `config.json`의 `magazineCapacity`와 원본 영문 Description을 각각 대조했습니다. 이름의 `.338 Lapua Magnum`은 총기 설명·ammoCaliber 설정에 근거하며 탄창의 동일 총기용을 표시합니다.
- `L115 표준`, `L115 대용량`은 서로 다른 탄창 단축명으로 구분합니다. 설명은 한국어 존댓말로 작성했습니다.
- 원문 문자열의 대소문자/공백/구두점, ID, 장탄수·모델은 변경하지 않았습니다. 번역 본문에 `[원문 이름]` 또는 `(L115 AWM)` 출처를 수동 삽입하지 않았습니다.

## B-3. 후보 공급원과 독립 출력 조사 대조

- 공급원: 원본 `db/CustomItems` 두 JSON의 최상위 ID 3개 × `en.name/shortName/description` 세 필드 9개. 다른 언어 사전은 제공되지 않았습니다.
- 등록 흐름: 원본 `ModEntry.OnLoadAsync` Preload에서 `CreateCustomItems(asm)` 호출, 이후 `Wire`, `AddToTraders`로 호환성/상인 판매 데이터만 처리. 같은 9개 키에 대해 원본 `ModEntry.cs`가 추가 영어 로케일을 덮어쓰는 코드는 확인되지 않았습니다.
- 독립 출력 조사: 클라이언트가 받는 글로벌 아이템 로케일 이름·단축명·설명. `AddonBridge.AfterMerge`가 한국어 병합 후 `ClientLocaleModOverlay.Apply`를 호출합니다. 일치하지 않는 원문과 기존 한국어 병합값은 보존합니다. 이 모드에는 직접 F12·TMP 창·퀘스트·상인 대사가 없습니다.
- **첫 번째 미확인 경계:** 실제 SPT 4.1.6 + 설치 WTT 서버가 반환하는 한국어 raw 로케일 및 영문 글로벌 로케일 값. 게임 스냅샷이 없어서 코드상 예상값을 실게임 관찰값으로 표기하지 않습니다.
- 스캔 인벤토리는 ZIP의 비디렉터리 파일 **44개**, 자동 후보 **1,702건**입니다. 상당수는 C# 내부 ID·진단 문자열 및 NuGet 생성 JSON의 속성, 캐시·에셋·DLL 미해석 자료이므로 번역 문구 수와 동일시하지 않습니다. R001은 세 아이템 9개의 데이터 구현만 수행하며, 전체 자동 후보/바이너리 출력을 완전히 조사했다고 선언하지 않습니다.
- 비교: 루트와 `bin/Release/net10.0`에 중복된 4개 설정/아이템/번들 목록 JSON은 바이트 동일; 3개 Unity `.bundle`은 바이트 비동일. 이 에셋 차이를 번역 버그라고 주장하거나 임의 수정하지 않습니다.

## B-4. 채널·언어별 기대 출력(정적 설계)

| 조건 | 이름 | ShortName | 설명 |
|---|---|---|---|
| `kr` + raw 영문·키 정확 일치 | 한국어 이름 | 한국어 또는 원문 유지 단축명 | `[영어 이름]\n한국어 설명\n(L115 AWM)` |
| `kr-en` + raw 영문·키 정확 일치 | `한국어 이름\n(영어 이름)` (원문과 동일 이름일 경우 중복 금지) | 단축명 자체 | `kr`과 같은 설명 형식 |
| `en` / 기타 언어 | 원문 값 | 원문 값 | 원문 설명 |
| raw 키 누락·원문 불일치·기존 병합 한국어가 별도로 존재 | 변경하지 않음 | 변경하지 않음 | 변경하지 않음 |

`LocaleDisplayRules.Select`의 `item_name`/`item_description` 분기를 확인했으며, `ClientLocaleModOverlay.Apply`의 `presentInRaw`, 기존 병합 번역 보호, `source` 비교가 필요합니다. 이 표는 코드상 기대값이며 실게임 확인 결과가 아닙니다.

## C. 범위와 원본 보존

- 원본 모드의 총기, 탄창 기능, 슬롯/조준경/마운트/장탄수·탄종·상인 매물·서버 로그는 변경하지 않았습니다.
- `db`·config·번들·원본 DLL을 애드온에 설치용 패치로 만들지 않았습니다.
- 루트·bin 중복 JSON을 비교했지만 DLL/Unity 번들의 내부 문자열 전수 해석, WTT 의존성 실제 호출 및 인게임 UI는 미검증입니다.
- `config-ui` F12 추가 없음, `small_ui` 신규 훅 없음. `locale_source_fallback`으로 우회하지 않았습니다.

## D. 단계별 상태 및 다음 회차

- R001 **수행**: 소스/로더 정적 대조, 아이템 9개 번역 데이터 작성, JSON·소스 사전 검사, 버전 CSV·관리 대장·지원 목록 갱신, 원본 해시 참조 사본 등록.
- R001 **미실시**: `.NET` 실제 빌드, WTT 실서버 로케일 추출, 부모/다른 모드 병합 후 관찰, SPT 4.1.6 인게임 언어·표시 확인 및 기능 회귀.
- R002 잔여: 원본 44개 파일별·후보 1,702건 인계 분류/출력 경로 재조사 필요. 중요 비대상 후보도 실제 소비 위치를 확인하고 분류할 것. 클라이언트·서버 설치 가능 환경에서는 원시 영어/한국어 로케일을 추출하여 키와 원문을 대조하고, 어긋나면 수정 범위를 결정합니다.
- 공개 `note/update.md`는 현재 v1.0.7 출시 전의 개별 R001에 불과하여, 문서의 공개본 간 차이 원칙에 따라 이 회차에는 갱신하지 않습니다. 지원 목록은 실제 번역 프로필 기준으로 재생성했습니다.

## E. 실제 검증과 한계

- `docs/tools/test_l115_awm_r001.py --original <L115-main 경로>`: 원본 3ID·9영어·로케일 소스 정확 일치, 장탄수·번역 서식, 버전/지원 목록 연결과 source 변조/행 삭제 탐지.
- `python -B build/validate_translations.py`: 전체 번역 프로필 검사.
- `python -B build/verify_release.py source`: 소스/F12 정적 검사.
- `python -B docs/tools/verify_workflow.py documents`: 현행 docs 구조 검사.
- `python -B docs/tools/verify_workflow.py handoff --original <zip> --inventory <inventory.json> --manifest <handoff.json>`: R001 진행 인계 정합성 검사 (완료 검사가 아님).
- `dotnet`과 `csc` 실행기는 현재 실행 환경에서 발견되지 않았고, 사용자의 실제 게임/서버는 접근할 수 없어 C# 및 인게임 검증은 **미실시**입니다.
