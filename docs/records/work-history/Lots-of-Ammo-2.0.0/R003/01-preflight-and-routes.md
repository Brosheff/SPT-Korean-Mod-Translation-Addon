# Lots of Ammo 2.0.0 / R003 — 번역 착수 전 B-0~B-4 원본 경로 대조

## A. 기준과 범위
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-The-Judge-Shotgun-0.1.0-R002-Source.zip` (모든 기존 번역·코드 보존).
- 원본: 사용자 제공 `Lots-of-Ammo-2.0.0.zip`, `Server/Mod.cs`: GUID `com.vinihns.lotsofammo`, version `2.0.0`, SPT `~4.1.6`, WTT CommonLib `~3.0.6`.
- 대상: 일반탄약 파일 `ammo_9x19`, `ammo_300blk`, `ammo_357mag`, `ammo_338lapua`, `ammo_762x51`, `ammo_556x45`, `ammo_50ae`, `ammo_127x42_beowulf` 및 `ammo_boxes_556x45`, 총 20 아이템×3 필드=60.
- R004: 아직 번역하지 않는 일반탄약 16종(10mm Auto, .458 SOCOM, .45-70); R005: MSGA 선택적 공유탄 16종 및 기존 프로필 충돌·설치 조건 검사.
- `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`, `배포_업데이트노트_작성지침.md` 및 원본 README/C#을 직접 확인함.

## B-0. 원본 등록부에서 로더까지 공통 코드 편집 명세
| ID | 원본·실제 등록 경로 | 최종 소비자/입력 | 애드온 경로 | 수정 선택/언어·기능 보존 |
|---|---|---|---|---|
| L-01 | `LotsOfAmmoLoader.OnLoadAsync()` (Preload+1) → `WTTServerCommonLib.CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly())` → `db/CustomItems/*.json` `locales.en` | WTT 3.0.6 `ItemRegistrationHelper.AddToLocaleDbs`는 각 바깥 키(ID)에 `Name`, `ShortName`, `Description` 생성; 게임 아이템 정보 패널/툴팁 | `src/AddonBridge.cs:AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Select`, 신규 `translations/Lots of Ammo.json`, `locale` | 소스/상태/숫자/탄약 성능/저장 로직 변경 없음. Name과 ShortName 원문 유지, Description만 번역(탄약 18종), 탄약 상자 Name/Description 번역, ShortName 원문 유지. 신규 C# 불필요. `kr`, `kr-en`에서 설명 머리말·출처 코드는 기존 로더; `en` 원문. 서버/게임/언어 왕복 미실행. |
| L-02 | 원본 `db/SharedItems/msga/`는 `loadedMods.Any(MsgaGuid)`이면 건너뛰고 그 외에만 CreateCustomItems/Locales 호출 | MSGA와 동일 ID의 공유 탄약 데이터 | 기존 `translations/Make Shotguns Great Again!.json`에 공유 키 존재 | R003 미수정. 동일 source/ID의 프로필 우선순위, MSGA 미설치 시 등록·번역 경로 R005 확인. |
| L-03 | `Server/LotsOfAmmoLoader.cs`의 logger.Success/Info | SPT 서버 로그, 클라이언트 인게임 UI 경로 아님 | 없음 | 내부 로그 번역하지 않음. |

## B-1 / B-2. 공급원과 WTT 경로
- 입력 데이터: `Server/db/CustomItems/{9개 파일}`의 바깥 키 = 24자 신규 ID. `locales.en.name/shortName/description`를 각각 `<ID> Name/ShortName/Description`으로 등록하도록 WTT 3.0.6 가이드 2-4 및 `CreateCustomItems(assembly)` 기본 경로를 대조.
- 각 원본 JSON에는 `en`, `po`, `ru`가 있으며 한국어 직접 등록 없음. WTT 아이템 서비스가 대상 언어가 없으면 첫 언어(en)를 선택하는 정적 규칙. 실제 서버 `kr`/`kr-en` 최종 영어 값과 타 모드 후처리는 미확인. 다른 로케일에 먼저 한국어가 있다면 애드온은 덮어쓰지 않음.
- 애드온 `ClientLocaleModOverlay.Apply`는 `locale` 키와 영어 `source`가 맞아야 번역함. `LocaleDisplayRules`는 `Description` 머리말 `[원문 Name]`과 출처 `(Lots of Ammo)`를 자동 생성함. 한국어 Name=source인 탄약은 중복 병기하지 않음.

## B-3. 독립 출력 조사와 원문 공급원 대조
- 출력 조사: 서버 모드 `OnLoadAsync` 등록 → WTT 로케일 DB에 세 필드 생성 → EFT 아이템 이름/툴팁. 20개×3 필드 = 60개 소비 후보.
- 공급원 조사: `db/CustomItems` 9개 JSON 원본의 `locales.en` 60개 필드; 해당 스코프와 일치. `SharedItems`의 별도 원문은 R005, 나머지 3개 `CustomItems` 파일은 R004로 분리함.
- 원본 `Server/Mod.cs`, `LotsOfAmmoLoader.cs`에는 클라이언트 UI, 퀘스트, 상인 대사, 별도 F12 없음. 서버 로그/설정/내부 아이템 템플릿 키는 로케일 후보 아님.
- 마지막 게임 표시값/서버 원시로케일/다른 모드 동시 설치 결과는 미확인. 테스트 가능한 적용 연결만 정적 검토.

## B-4. 번역 규칙과 기대 출력 (구현 이전 정의)
- 원본 `docs/prompts/translate_prompt.txt` 1절: 탄약 Name/ShortName 원문 유지, Description 충실한 한국어 존댓말. 제조사·탄환 종류·탄도 성능·그레인 무게·탄피/탄두 소재를 임의 삭제/추가하지 않음.
- 탄약 팩은 `5.56x45mm M855 탄약 팩 (420발)` / `(1200발)`이며 ShortName 원문 유지. 각 팩 설명은 강철 탄약통/나무 상자의 차이를 보존.
- `kr`/`kr-en` 설명 예측: `[<해당 아이템 영어 Name>]\n<한국어 설명>\n(Lots of Ammo)`. UI `en`은 원문. 실제 게임 출력은 미실시.
- `.300 Blackout`의 일반 명칭이 설명 문맥에 등장할 경우 `.300 블랙아웃` 사용; 키·원문·모델 코드 수정 금지.
- MSGA 공유탄은 기존 번역/원문 ID 충돌 방지 전 R005에서 별도 분석. 기존 프로필이나 런타임 코드 변경 없음.
