# Hawks's The Judge Shotgun 0.1.0 — R001 분석·편집 명세

## A. 기준 / 문서 게이트
- 사용자 요청: 이전 세 모드 계획의 R001, **The Judge의 아이템 19종 로케일**과 프리셋 2종 표시 경로 조사. F9 고유 UI·F12 구현은 R002로 유보. Lots of Ammo, WTT Legends는 수정하지 않음.
- 기준 누적 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-L115-AWM-1.0.0-R002-Source.zip`.
- 원본: `Hawks-The-Judge-Shotgun-main.zip` SHA256 `74ed20ac4b601002ad039d6ebba37978c570465caf4deccde5b7b7aa7fa68eee`.
- 원본 `Server/ModMetadata.cs`: GUID `team.aminus.thejudge`, Version `0.1.0`, SPT `~4.1.6`, WTT CommonLib `^3.0.6`, MSGA `^1.20.0`; `README.md` 일치. 실제 설치 DLL과 런타임 호환 미확인.
- 현행 지침 경로: `docs/AGENTS.md` → `docs/모드번역_작업절차.md` 0·0-A → `docs/응답전_필수확인.md` → `docs/번역작업안내서.md` 2-4·2-5·3 → `docs/TRANSLATION_FORMAT.md` → `docs/prompts/translate_prompt.txt` → `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`.

## B-0. 원본 등록→애드온 연결 편집 명세
| 경로 | 원본 공급·등록 | 소비자·표시 규칙 | 애드온 연결·이번 수정 | 언어·기능 보존/검증 |
|---|---|---|---|---|
| J-I01: 신규 아이템 정보 19종 | `Server/Judge.cs`, `Judge.OnLoadAsync` → `WTTServerCommonLib.CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly())` → `Package/db/CustomItems/thejudge.json` 최상위 **새 ID** 19개, `locales.en` `name`/`shortName`/`description` | WTT ItemRegistrationHelper.AddToLocaleDbs가 `<id> Name`, `<id> ShortName`, `<id> Description`을 추가(현행 docs 2-4의 3.0.6 서비스 계약); SPT 로케일이 게임 아이템 툴팁으로 전달 | `src/AddonBridge.cs` `AfterMerge` → `src/ClientLocaleModOverlay.cs` `Apply`의 `locale` 후보, `src/LocaleDisplayRules.cs` `Select`; `translations/Hawks The Judge Shotgun.json` 신규 57행. 훅·등록부 수정 불필요, 기존 로케일 브리지 재사용 | kr: 한국어 이름·설명, 원본명 머리말·모드출처 자동 부착; kr-en: 이름은 한국어+원문, 설명은 kr와 동일; 영어: 원문. 아이템 ID/호환성/상인 판매 불변. 실제 원본 영어 server raw 미확인 |
| J-P01: 프리셋 2개 | `Server/Judge.cs` `globals.ItemPresets["485153f8bf0d53866ea5f8c3"]` → `Preset.Name="The Judge Shotgun"`; 다른 ID `79fd91493fe5d3d723e46202` → `Preset.Name="Mordida Venenosa"` | 별도 `GlobalTable.ItemPresets`의 Name 필드. **아이템 locale 키와 무관**. 원본은 `MordidaOffers`가 두 번째 preset의 Items를 상인 매물 구성에 이용하나 Name의 별도 UI 소비자 코드는 첨부 원본에 없음 | 기존 애드온에는 이 프리셋 Name의 확정된 로케일 조회/표시 후처리 훅이 없음. R001에서 임의 `<preset id> Name` 키를 만들거나 데이터베이스 Name을 바꾸지 않음. 조건부 표시 소비자 추가 조사 필요 | 번역안 `더 저지 산탄총`, `모르디다 베네노사`는 기록만. 인게임 표시 여부·번역 연결 미확인. 원본 preset 이름·상인 매물 생성 보존 |
| J-U01: 전용 F9 GUI / F12 | `Client/JudgeIronSights.cs` `OnGUI`·`DrawWindow`·`DrawControls`, `Config.Bind`; 사용자 UI | 실제 UI 직접 그리기와 F12 설정 경로 | **R002 범위**, 이번 회차 수정하지 않음 | F9 조작 및 저장값 유지 여부는 후속 검증 |

## B-2. WTT 공급 경로
- 원본 `Judge.OnLoadAsync`는 **상대 경로 인자를 넘기지 않고** 실행 어셈블리를 `CreateCustomItems`에 넘긴다. 기본 `db/CustomItems` 대상. 제공 소스에는 하나의 `Package/db/CustomItems/thejudge.json` (19 신규 ID).
- WTT 3.0.6 등록 계약(현행 docs 2-4): 객체 `locales.en.name`→`<id> Name`, `shortName`→`<id> ShortName`, `description`→`<id> Description`; `itemTplToClone`은 새 ID 대신 사용하지 않음. 19×3 = 57 행.
- 제공 JSON에서 언어 순서가 en/ch/ja이고 kr 레코드 없음. 문서상 WTT 아이템 서비스가 언어별 레코드가 없으면 첫 레코드 사용. **실제 서버에서 등록된 en/kr 원문은 미실행·미확인**.
- `Server/Judge.cs`는 프리셋 2종을 `GlobalTable.ItemPresets`에 직접 생성. 프리셋에 글로벌 locale `<preset id> Name`을 생성하는 경로는 확인되지 않았으므로 이 이름을 locale 채널에 임의로 넣지 않음.

## B-3. 원본 공급 조사와 출력 독립 조사
- 공급 조사: `Package/db/CustomItems/thejudge.json`의 19개 item ID, 각 3개 en 필드 및 다국어 사전. 서버 `Judge.cs`, `MordidaOffers.cs`, 클라이언트 `JudgeIronSights.cs`·`JudgeReload.cs`·`JudgePreviewAmmo.cs` 검색/본문 판독. 서버의 가격·프리셋 ID·복제 원본 ID·슬롯·상점·로그는 아이템 텍스트가 아님.
- 출력 조사(진입점 기준): `Judge.OnLoadAsync`의 아이템 등록과 `ItemPresets` 등록은 별개. 전자는 글로벌 로케일을 소비하는 SPT 아이템 이름·단축명·설명 경로, 후자는 직접 `Preset.Name` 필드를 채움. `MordidaOffers.OnLoadAsync`는 프리셋의 `Items` 배열로 상인 판매 구성을 만든다. 직접 사용자 표시 함수는 제공된 서버 소스에 없음. `Client/JudgeIronSights.cs`는 F12/IMGUI에 직접 문구를 쓰지만 R002로 보류.
- 대조: J-I01의 57개 로케일 후보와 ID별 키/번역 행 대조 가능. J-P01은 추가 소비자·런타임 미확인. J-U01은 독립 UI 구현 필요이며 R002로 분리.

## B-4. 언어별 기대 출력·보존 계약
- `Name`과 `Description`은 `item_name`·`item_description`으로 선언. kr 이름=`translation`, kr-en 이름=`translation + "\\n("+source+")"`; 설명 둘 다=`"["+원본 Name+"]\\n"+한국어 본문+"\\n(Hawks's The Judge Shotgun)"`. 아이템 ShortName은 default로 한국어 본문만; 원문 유지면 반복 안 함. 영어는 source 보존.
- 실린더(cylinder)는 리볼버의 회전식 약실이지 별도의 박스 탄창이 아니므로 `실린더`로 번역함. Barrel/Grip/Front/Rear/Optic rail과 고유명사·.410·12게이지·연발 수 등 원본 의미 보존. 원본 `locales.en`의 문법 오류(`in the The Judge`)는 `source`에서 수정하지 않음.
- 다른 모드의 같은 원문·다른 locale 키, 원문이 다른 경우, 이미 한국어인 값, en 언어에 대해서는 원래 로더의 보호 조건을 유지. `match_mode`는 이름의 아이템 장식 처리와 나머지 exact를 명시적으로 구분.

## 남은 제한
- Preset.Name이 게임에서 최종 표시되는 소비자·표시 정책 미확인. 임의 서버 저장값 수정 금지.
- F9/F12 자체 UI 번역 R002 미실시.
- 서버 WTT 로케일, 게임 선택 언어, 부품 글꼴, 상인 매물·프리셋 이름 실제 표시, C# 빌드/실행은 미실시.
