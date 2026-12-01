# 세 모드 R007 — 원본 기반 공급원·출력 경로 재감사

## A. 이번 회차의 기준
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-WTT-Legends-1.0.1-R006-Source.zip` (사용자가 직전 턴에 제공한 최종 누적본).
- 원본: `Hawks-The-Judge-Shotgun-main.zip` (`74ed20ac4b601002ad039d6ebba37978c570465caf4deccde5b7b7aa7fa68eee`), `Lots-of-Ammo-2.0.0.zip` (`613777f8a437f430f2269d92fc2d369310b91a3a91cfd68162ded303a68afa3c`), `WTT-Legends-main.zip` (`549212e9f04932b2f65b21c4c43a91a230c913c6b8a1cff90c054cac6f0a5856`). SHA-256은 재계산함.
- 실제 확인 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`.
- 목표: 기존 세 모드의 R001~R006 작업 결과와 후보 추출을 최신 누적본 기준으로 역대조. 신규 번역·소스 훅은 **확정된 결함이 있을 때만** 변경.

## B-0 / B-1. 공급원·연결부와 정확한 적용 경계
| 경로 ID | 원본 파일·호출 | 입력과 표시/등록 | 애드온 소비와 현재 행 | 실행에서 남는 경계 |
|---|---|---|---|---|
| J-LOC | `Server/Judge.cs:Judge.OnLoadAsync` → `wtt.CustomItemServiceExtended.CreateCustomItems` → `Package/db/CustomItems/thejudge.json` | 19개 ID의 `locales.en.name/shortName/description` → `<ID> Name/ShortName/Description` | `src/AddonBridge.cs:AfterMerge`, `src/ClientLocaleModOverlay.cs:Apply`, `translations/Hawks The Judge Shotgun.json`: 57개 locale | 서버 영어·최종 한국어 스냅샷 없음 |
| J-UI | `Client/JudgeIronSights.cs:JudgeViewmodel.OnGUI/DrawWindow/DrawControls/Axis.Draw` | F9 `GUILayout` UI 및 F12 CustomDrawer, 최초·매 GUI 이벤트 갱신 | `src/HawksTheJudgeUiHooks.cs`, `src/Plugin.cs`, 47개 small_ui, `config-ui/team.aminus.thejudge.client.json`: 1개 F12 항목 | Harmony 실제 적용·한글 글꼴·포즈 저장·입력 보존 미실행 |
| J-PRESET | `Server/Judge.cs:Judge.OnLoadAsync`, `GlobalTable.ItemPresets[...].Name` | `The Judge Shotgun`, `Mordida Venenosa` 두 프리셋의 저장된 표시명 후보 | **현재 전용 Preset.Name 번역 연결 없음**; 등록 및 표시 호출자의 런타임 화면 미확인 | 실제 프리셋 이름 화면 소비자를 확인하기 전 키를 발명하지 않음 |
| L-BASE | `Server/LotsOfAmmoLoader.cs:OnLoadAsync` → `CreateCustomItems(assembly)` → `Server/db/CustomItems/*.json` | 일반 탄약 34종·탄약 팩 2종의 108개 로케일 원문 | `translations/Lots of Ammo.json` 108개 locale 및 공통 로더 | 실제 서버 Locale 생성·SPT 화면 미실행 |
| L-SHARED | 같은 `OnLoadAsync`, `loadedMods.Any(... MsgaGuid)` 분기 | MSGA 부재 시만 `SharedItems/msga` 16종 및 `SharedLocales/msga` 호출; MSGA 있으면 바로 반환 | `translations/Make Shotguns Great Again!.json`의 48개 키와 영어가 정확히 일치. 모드 설치 여부에 따라 프로필이 비활성화되지는 않음 | 출처명 `Make Shotguns Great Again!`이 MSGA 없이도 표시될 가능성; 서버 실측 없음 |
| L-CALIBER | `SharedLocales/msga/en.json` → `CreateCustomLocales` | `Caliber410g: ".410"` 1개(조건부). 아이템 Name/Description이 아닌 독립 로케일 | 원문 유지 필요 여부는 정적 검토. `.410` 자체는 보통 단위/규격 표기이므로 임의 한국어 치환 안 함 | 실제 다른 모드·바닐라 병합 결과 미확인 |
| W-LOC | `WTTLegends.cs:OnLoadAsync` → `CreateCustomItems(assembly)` → `Resources/db/CustomItems/{AWM,Howa_Type_64}.json` | 21개 ID·63개 Name/ShortName/Description | `translations/WTT Legends.json` 63개 locale 및 공통 로더 | WTT 의존 서비스의 SPT 4.1.6 실제 실행 미확인 |
| W-QUEST | `Helpers/EcoQuestHelper.cs:ModifyQuests` | `questHelper.AddWeaponsToKillCondition` 12회. 기존 퀘스트의 사살 조건 허용 무기 확장, 별도 제목·대사 제공 없음 | 신규 퀘스트 번역을 만들지 않음 | 실제 퀘스트 조건 성공·서버 동작 미검증 |
| W-PRESET | `Resources/db/CustomItems/*.json`의 `weaponPresets[]._name` | `L115`, `TYPE64` 모델 식별용 문자열 | 번역 행 없음, 원문 유지 | 프리셋 표시 소비자는 게임에서 미검증 |

## B-3. 출력 진입점에서 역으로 한 확인
- EFT의 아이템 이름·단축명·설명 소비 경로에 대응하는 3개 결과 키를 원본 등록 함수부터 조사하고, `ClientLocaleModOverlay.Apply`의 **raw key 존재 조건·병합값 보존·영어 원문 검사**를 함께 확인했다. 프로필 JSON만 존재하는 사실로 실제 적용 성공을 판단하지 않았다.
- Judge의 F9/F12는 `JudgeViewmodel.DrawControls`가 표시 문자열을 `GUILayout`에 전달하므로 일반 로케일이 아닌 UI 훅이 필요하다. 내부 자세 ID, F9/F12 설정 저장 키, 원래 입력 처리는 그대로여야 한다.
- Lots의 공유 탄약은 `MsgaGuid`로 인한 서버 등록 분기를 확인한 후 기존 MSGA 프로필의 정확히 동일한 ID·원문을 대조했다. 기존 48행을 복사하지 않았다.
- WTT의 `EcoQuestHelper`는 사용자 화면에 직접 쓸 텍스트가 없고, `Quests` 사살 조건을 수정한다. 퀘스트 표시명·목표에 대한 가짜 locale 키를 만들지 않았다.

## B-4. 예상 언어·보존 조건 / 검증 수준
- 한국어 및 한영병기: 현재 로케일 행과 `LocaleDisplayRules.Select` 설정에 따른 표시를 **정적으로 예상**한다. 아이템 설명의 원본 이름 머리말·출처 표시는 로더가 생성하므로 JSON에 직접 쓰지 않는다. 영어 모드: 원문 유지가 기대 동작.
- 프리셋·F9 UI·사살 조건은 위 로케일 키와 별개의 소비 경로로 다룬다.
- 원본 JSON 필드/키/상인·퀘스트 조건/서버 아이템 등록·GUI 입력 이벤트는 이번 회차에 수정하지 않았다.
- 실제 서버 원문, 설치 모드 분기별 최종 한국어, 게임 내 글꼴·버튼 동작은 **미확인**이다. 기존 정적 회귀 검사 통과로 대체하지 않는다.
