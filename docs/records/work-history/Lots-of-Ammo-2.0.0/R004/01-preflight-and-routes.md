# Lots of Ammo 2.0.0 / R004 — 원본 경로 및 번역 착수 근거

## A. 기준과 범위
- 기준 누적 소스: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Lots-of-Ammo-2.0.0-R003-Source.zip`. 원본: 사용자 제공 `Lots-of-Ammo-2.0.0.zip` (SHA-256 `613777f8a437f430f2269d92fc2d369310b91a3a91cfd68162ded303a68afa3c`).
- 원본 GUID/버전: `Server/Mod.cs`, `com.vinihns.lotsofammo`, 2.0.0. WTT `com.wtt.commonlib` `~3.0.6`, SPT `~4.1.6`.
- R004 고정 범위: `Server/db/CustomItems/ammo_10x25.json` 4종, `ammo_1163x40.json` 6종, `ammo_1163x53r.json` 6종의 Name/ShortName/Description 48개 필드. 이미 완료한 R003 60개 행은 보존.
- R005 잔여 범위: `db/SharedItems/msga`의 선택적 공유 탄약 16종×3필드=48개. 이 회차에서 생성/수정하지 않음.
- 실제 직접 확인한 현행 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`.

## B-0. 편집 명세 — 원본 호출부터 표시까지
| 후보·출력 | 원본 진입·공급·조건 | 실제 생성 키/소비자 | 기존 애드온 연결/수정 | 보존값 및 시험 |
|---|---|---|---|---|
| LOA-R004-ITEM | `LotsOfAmmoLoader.OnLoadAsync()` → `CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly())`; WTT 기본 `db/CustomItems` | 16개 `locales.en`의 `name/shortName/description` → 각 아이템 ID + ` Name`/` ShortName`/` Description` → SPT 아이템 이름·상세창 | `src/AddonBridge.cs`의 `AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Select`; `translations/Lots of Ammo.json`의 `locale` 48행 추가. 신규/변경 훅·콜백 없음 | 원본 ID, Name, ShortName, 원본 영어, 탄약 수치/탄도·서버 장비 동작 보존. `kr`, `kr-en`: Name/ShortName 원문, Description `[영어 이름]`와 `(Lots of Ammo)` 자동 접두/접미. `en`: 원문. 실제 게임·서버 미실행. |
| LOA-R005-SHARED | `LotsOfAmmoLoader.OnLoadAsync()`에서 `MsgaGuid`가 설치돼 있으면 `CreateCustomItems(..., SharedItems/msga)` 생략 | 선택적 MSGA 공유탄 | R004 변경 없음; 기존 MSGA 프로필과 키/원문은 R005에서 비교 | 중복 ID 및 조건부 원문 덮어쓰기 금지 |
| LOA-LOG | `logger.Success/Info` | 서버 로그 전용 | 번역 비대상 | 게임 내 표시문구로 취급하지 않음 |

## B-1/B-2. 다중 공급원·WTT 등록 조건
- R004 16개 ID는 JSON 최상위 키로부터 생성되며 `itemTplToClone`, 템플릿 `_id`와 혼동하지 않는다. `locales.en`의 세 필드가 실제 입력이다.
- 현행 원본 JSON은 `en`, `po`, `ru` 언어를 제공하고 직접 `kr`은 없다. WTT 3.0.6 `ItemRegistrationHelper.AddToLocaleDbs`의 언어 부재시 첫 언어 선택 규칙을 따른다는 정적 기대만 확인했으며, 서버 실제 `kr`/`kr-en` 값은 수집되지 않았다.
- 같은 신규 16개 ID를 공유탄 ID 및 R003 완료 ID와 대조하여 중복 없음 확인. MSGA가 같은 ID를 다시 주입하는지 여부는 공유탄 처리 범위에서 R005로 분리.
- 애드온의 `AfterMerge`는 한국어 문화에 한해 로케일 후처리를 실행하고, `ClientLocaleModOverlay.Apply`는 원문이 일치하고 기존 번역이 보존된 경우에만 규칙을 선택한다. 로케일 입력이 없거나 원문이 다른 경우 영어/기존 값 유지. 코드 경로 확인과 게임에서의 실행 확인을 구별한다.

## B-3. 독립 조사 대조
- **화면에서 역추적한 소비:** SPT 글로벌 아이템 로케일의 Name/ShortName/Description 세 키를 EFT 아이템 이름/상세창에서 조회한다. 서버 모드는 퀘스트·F12·클라이언트 UI 출력 경로를 만들지 않는다.
- **공급원에서 추출:** 해당 3 JSON 파일의 16개 ID × 3 영어 필드 = 48개. `LotsOfAmmoLoader`의 일반 CreateCustomItems 호출에 연결된다. 새 UI 전용 훅 불필요.
- **서로 대조:** 이 범위의 출력 후보 48/48를 이번 프로필의 행과 매칭할 계획/실행. 데이터 외부의 바이너리·서버 런타임·R005 공유탄은 별도 경계.

## B-4. 번역 규칙 및 기대값
- `docs/prompts/translate_prompt.txt` 1절: 탄약 아이템 Name/ShortName은 원문 그대로 보존하며 설명만 한국어 존댓말. 국제 약어의 의미는 가능한 설명에서 풀어 표시한다. `.458 SOCOM`, `.45-70 Government`, `10mm Auto`, 탄두 그레인 수치·제조사 및 방호·관통의 제한을 삭제하거나 변경하지 않는다.
- `item_name`은 `item_decorated`, ShortName은 `exact`, `item_description`은 `exact`. 각 항목마다 명시하며 키와 원본 `source`는 불변.
- 번역 본문에는 수동 영문 병기·`[원문 이름]`·`(Lots of Ammo)`를 넣지 않는다. `LocaleDisplayRules.Select`가 한국어 두 모드에서 설명 머리말과 출처를 붙인다. 영어 모드는 원문으로 복원한다.
- 대표 기대값: `10mm Auto XTP JHP Description` → `[10mm Auto XTP JHP]\n10mm ... 한국어 설명\n(Lots of Ammo)`; `en` → 원본 영문 설명. 실제 게임 렌더링은 미확인.
