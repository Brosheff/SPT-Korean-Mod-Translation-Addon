# WTT Legends 1.0.1 / R006 — 원본 경로·편집 명세 및 분기 조사

## A. 사용자 요청 및 원본
- 요청: WTT Legends의 아이템 21종 로케일(63필드), 프리셋 2건, 퀘스트 변경의 실제 텍스트 경로 조사. 다른 두 모드·원본 게임 코드 변경 금지.
- 기준 누적 소스: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Lots-of-Ammo-2.0.0-R005-Source.zip`.
- 원본: 사용자 제공 `WTT-Legends-main.zip` / SHA256 `549212e9f04932b2f65b21c4c43a91a230c913c6b8a1cff90c054cac6f0a5856`.
- 버전: `WTT-Legends/WTT-Legends.csproj`의 `<Version>1.0.1</Version>`와 Debug 경로 `-1.0.1`; `WTTLegends.cs` ModMetadata.Version은 실행 assembly의 `GetName().Version?.ToString(3)`을 읽으므로 현재 첨부 빌드 DLL 런타임 메타데이터 확인은 보류. SPT `~4.1.6`, GUID `com.wtt.legends`, WTT CommonLib `~3.0.8`.
- 읽은 지침: `docs/AGENTS.md`, `모드번역_작업절차.md` 0~9절, `응답전_필수확인.md`, `번역작업안내서.md` 새 모드 절차·2-3/2-4/2-5·3·검증, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`, `배포_업데이트노트_작성지침.md`.
- 참조 원본: `docs/reference-data/WTT-Legends-1.0.1/`에 코드·아이템 JSON·csproj를 원문 그대로 보관(바이너리/빌드물 원본 불변).

## B-0. 공통 코드/편집 명세
| 표시 경로 | 원본 등록→유저 표시까지 | 애드온 재사용·변경 | 기대 기능 및 시험 |
|---|---|---|---|
| WL-ITEM | `WTTLegends.OnLoadAsync` → `CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly())` → `Resources/db/CustomItems/AWM.json`·`Howa_Type_64.json` (en Name/ShortName/Description) → WTT 로케일 DB | `src/AddonBridge.cs:AfterMerge` → `src/ClientLocaleModOverlay.cs:Apply` (`locale` channel, exact key/source match) → `src/LocaleDisplayRules.cs:Select`; 신규 `translations/WTT Legends.json` 63행만 필요. 기존 등록/훅 소스 변경 없음. | 인게임 아이템 이름·단축명·설명. `kr` 이름=한국어, 설명=`[영어 이름]\n한국어 설명\n(WTT Legends)`; `kr-en` 이름=한국어+영어 괄호, 설명은 같은 방식; `en` 원문; 실제 게임 확인 미실시. |
| WL-ASSORT | `OnLoadAsync` → `CustomAssortSchemeService.CreateCustomAssortSchemes(assembly)` → Peacekeeper/Jaeger 판매 상품과 참조 ID | 기존 아이템 번역 경로를 통해 상품 이름만 적용. 상인 대사/직접 메시지 없음; 가격·잠금·충성도·상품 저장값 번역 비대상 | 판매 화면에 아이템 텍스트 사용 추정. WTT 서비스 실제 적용 미실시. |
| WL-PRESET | `Resources/db/CustomItems/*.json/weaponPresets[]/_name` (`L115`/`TYPE64`) → WTT 프리셋 객체 (아이템 `locales` 아님) | `locale`의 `<ID> Name`과 다른 필드이며 프리셋 이름 소비자·키 확인 불가; 새 `locale` 키 추측 생성 금지 | 프리셋 이름 원문 유지, 실게임 표시 미확인. |
| WL-QUEST | `WTTLegends.OnLoadAsync` → `EcoQuestHelper.ModifyQuests` → `QuestHelper.AddWeaponsToKillCondition(quests, questId, [weaponId])` 12회 | 새 제목·설명·목표·대사 문자열을 등록하지 않음. 퀘스트 번역 데이터·서버 훅 불필요 | 기존 퀘스트 목표/완료 조건 데이터 보존. 사용자 게임 내 실제 조건 갱신 확인은 별도. |
| WL-LOG | `EcoQuestHelper` 주입 logger와 내부 enum/ID/소스 경로 | 신규 사용자 UI가 아닌 서버 디버그/구성 문자열, 한국어 로케일 비대상 | 코드 변경 없음. |

### B-1/B-2. WTT 서비스/원문 공급원 구분
- `CreateCustomItems(asm)`는 기본 `db/CustomItems`에 해당하는 JSON을 읽는다고 기존 `docs/번역작업안내서.md` 2-4절의 WTT 3.0.6 근거가 설명함. **이번 원본의 의존성은 3.0.8**이므로 최종 등록 함수의 실제 DLL 내부 구현은 별도 검증 필요.
- 21개 고유 바깥 키(아이템 ID)의 `locales.en.name/shortName/description` 63필드 → `<ID> Name/ShortName/Description`을 공급하는 것으로 정적 추론. 세부 ID·영문·번역·공급 파일은 `02-item-locale-audit.csv`에 63행 전부 기록.
- 원본 `Resources` JSON 4개와 `bin/Debug/-1.0.1/Resources` JSON 4개는 원문 바이트 동일. 아이템 로케일 중복 파일은 다른 ID나 다른 원문 공급을 뜻하지 않음.
- 루트 자료는 `en` 로케일을 확인했으나 실제 서버의 한국어 값은 확보하지 못함. 다른 모드가 같은 키에 쓰는 경우, 로딩 순서/로케일 변경 여부 역시 미확인.
- `CustomAssortSchemes`의 `jaeger_assort.json`, `peacekeeper_assort.json`은 아이템 참조/가격/충성도 레벨을 정의하며 독자적인 대화 원문이 없음.
- `EcoQuestHelper.ModifyQuests`가 등록하는 퀘스트 ID 12개를 원문 코드에서 확인. 신규 퀘스트 JSON/문자열은 없음. 각각 `HOWA_TYPE_64` (District Patrol 1) 또는 `L115A3` (Connections Up North, Psycho Sniper, Shooter Born in Heaven, Tarkov Shooter 8).
- `_name=L115`, `_name=TYPE64`는 프리셋 표시 가능성이 있는 **직접 저장 필드**이나 일반 `<ID> Name`의 원문이 아님. WTT 프리셋 표시 메서드가 없으므로 보류하고 이름을 바꾸지 않음.

### B-3. 독립 공급 후보와 표시 경로
- 공급 쪽: 아이템 로케일 63필드(21ID×3); 프리셋 2개; `EcoQuestHelper`의 12개 퀘스트 조건(문구 없음); 상인 판매 목록(문구 없음); 내부 코드/구성/빌드 아티팩트.
- 소비 쪽: 서버 아이템 등록을 통해 EFT 이름/단축명/상세 설명이 표시될 수 있음, 판매 화면에서 동일 아이템 로케일을 재사용; 프리셋 `_name`은 별도 저장, 퀘스트 완료 조건은 기존 퀘스트 표시 DB에서 처리.
- 서로 대응한 경로: ITEM 1(63필드), ASSORT 1(기존 아이템 참조), QUEST 1(대사 없음). 프리셋 1경로는 소비/번역 키 미확인.
- 동적 문자열 생성/독립 F12/클라이언트 UI/새 NPC 메일 확인 없음. DLL·bin·obj·WTT 3.0.8 최종 서비스/실행 스냅샷 해석은 미완료임. 자동 추출 후보 총수는 `inventory.json`에 보존하며 63개 키 검사만을 전수 출력 조사의 증명으로 쓰지 않음.

### B-4. 로케일 표시 및 내용 보존 검토
- `Name`: 사용자 확정 제조사·무기 부위·구경 표기, 5·7·20발 탄창의 **장탄수+쉼표** 규칙. 원본 아이템 ID·영어 문자열 불변.
- `ShortName`: `L115A3`, `IMUNS-C` 같은 모델 약어 유지. 부품 FS/RS/Side/Bottom은 가늠쇠·가늠자·측면·하부의 뜻을 표시, `Type 64`는 64식.
- `Description`: 전부 존댓말, 20/27/32인치와 508/686/813mm, IMUNS-C의 1.375인치·12.0온스, 호와 소총의 7.62×51mm·20발·1989~1990년·30정, L115A3의 SSIP·2008년 5월·600m/1,100m·8.59mm 등 보존.
- **원본 불완전 문장:** L115A3 설명이 `over extremely`에서 끝남. 본문 뒤가 없는 상태에서 없는 거리·환경·탄도 사실을 추가하지 않았으며 한국어도 미완 종결형 `극도로…`로 표시하고 인게임 표현 검토 보류.
- `kr`/`kr-en`의 아이템 설명 머리말/모드 출처는 `LocaleDisplayRules.Select`가 자동 생성해야 하므로 JSON 본문에 삽입하지 않음. `en`과 원문 불일치 시 값 보존, 다른 아이템/다른 모드 프로필 변경 없음.
