# R002 — 93R 프리셋 누락 키의 설치 확인 및 spt-mods 출력 경로 재조사

## A. 기준·범위·문서

- 사용자 요청: R001에 이은 다음 회차 진행. 기준 누적 소스는 `SPT-Korean-Mod-Translation-Addon-v1.0.7-93R-M1873-Steyr-R001-Source.zip`이다.
- 원본: `93R-Migration-r4-1-6.zip`(Beretta 93R 1.1.3), `M1873-main.zip`(1.0.0), `SteyrTMP-SPP-main.zip`(1.0.0), `spt-mods-main.zip`(복수 모드). 이번에는 원본 ZIP을 변경하지 않았다.
- 현행 지침: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`를 실제 파일에서 재확인했다.
- 기존 R001 작업 기록 `docs/records/work-history/20261130_93R_M1873_Steyr_R001/review.md`와 4개 원본 inventory/인계 현황을 대조하였다. R001의 번역 데이터는 유지한다.

## B-0 · B-1 · B-3 — 원본의 프리셋 공급원과 실제 조회 경계

| 후보 ID | 원본 공급원 → 예상 소비 | 애드온 등록·콜백과 현행 상태 | 이번 변경 | 미확인 경계 |
|---|---|---|---|---|
| R002-93R-AUTO9 | `93r-migration/Mod.cs`의 `Beretta93RMod.RegisterPresetLocale`가 `LocaleTable.Global["en"]` transformer에 키 `65f6ebe432bcdc33bef6bc13`=`Auto 9`를 등록. 프리셋 등록은 `Beretta93RPresetRegistration` 및 `db/presets.json`에서 별도 수행 | `src/AddonBridge.cs::AfterMerge`는 한국어 raw 사전과 부모 병합 result를 `ClientLocaleModOverlay.Apply`로 전달. `translations/93R Migration.json`의 해당 단독 ID 키는 `seed_missing:true`·`exact`·`default`, 번역 `오토 9` | **93R 무기 이름 또는 약칭 키가 서버 raw 사전에 존재할 때에만** Auto 9 누락 키 seeding 허용하도록 `src/ClientLocaleModOverlay.cs::Apply` 제한 | SPT 사용자 화면의 프리셋 표시·en 단독 등록과 kr fallback 순서·다른 모드의 transformer 순서 등 런타임 자료 없음 |
| R002-93R-ITEM-ANCHOR | `93r-migration/Mod.cs`에서 WTT `CustomItemServiceExtended.CreateCustomItems`; `db/CustomItems/templates.json`에 무기 ID `668c6ff6f33192aa270aa53a`의 `locales.en` | WTT의 `ItemRegistrationHelper.AddToLocaleDbs` 경로가 언어에 맞는 레코드, 없을 경우 첫 언어 레코드에서 `<id> Name/ShortName/...`를 등록. 기존 93R 아이템 30행은 raw 키가 존재하면 기존 `locale` 경로로 처리 | 이름 `668c6ff6f33192aa270aa53a Name` 또는 `... ShortName`를 **설치 앵커**로 참조만 함. 아이템 키·영어·번역·원본 데이터를 변경하지 않음 | WTT 3.x와 원본 93R이 실제 함께 로드될 때 어떤 한국어 raw 키가 생성되는지 SPT 미실행으로 미확인 |

### 결함 및 적용 규칙

- R001의 원래 `Auto 9` 행은 `seed_missing:true`다. 기존 `Apply`는 `raw`에 대상 로케일 키가 없을 때도 그 키의 영어 원문을 직접 넣어 `result[key]`에 한국어를 쓸 수 있다. **모드 미설치 상태에서 프리셋 키가 결과에 나타나는 경우**가 코드상 가능한 상태였다. 이는 인게임에서 관찰한 오류가 아닌 정적 코드 분석에 따른 재현 가능 결함이다.
- 수정 지점은 93R의 `Auto 9` 키와 기존 `source3.93r_migration` 프로필에만 걸리는 분기다. 영어 preset 키에 대해 raw 한국어 키가 비어 있으면 93R의 실제 무기 Name/ShortName 등록을 먼저 요구한다. 둘 다 없으면 seeding을 하지 않는다.
- 일반 locale 기존 값과 비한국어 언어를 건드리지 않는다. `Gambler Trader`의 별도 English 확인 분기 및 기존 전체 locale 매칭/장식 규칙도 그대로 둔다.
- 이 조건은 **설치 확인을 위한 보수적인 정적 게이트**다. 실제 등록 순서에서 item raw가 비어 있는 경우에는 이 프리셋 번역을 생략할 수도 있으므로 게임 실증 없이는 적용 성공이라 판정하지 않는다.

### B-4 — 입력별 기대값

| 조건 | 기대 코드 동작 | 게임 확인 |
|---|---|---|
| kr/kr-en, `Auto 9` 키가 raw에는 없고 93R 무기 Name/ShortName도 없음 | 해당 후보 키 시드하지 않음(모드 미설치시 ghost 방지) | 미실시 |
| kr/kr-en, 93R 무기 Name/ShortName 중 적어도 하나가 raw에 존재, `Auto 9` 프리셋 raw 키 없음 | `seed_missing` 처리 계속하되 source exact 및 기존 결과 보존 조건 통과 시만 `오토 9` 선택 | 미실시 |
| kr/kr-en, 프리셋 raw 키가 있음 | 추가 게이트 적용하지 않고 기존 exact 매칭 사용 | 미실시 |
| en 또는 93R 외 profile / Gambler Trader | 기존 `Apply` 조건·독립 seeding 규칙을 유지 | 미실시 |
| 프리셋 ID에 기존 제3자 한국어 값이 존재 | 기존 값과 원문이 다르면 exact 원문 검사에서 갱신 거절 | 미실시 |

## C. `spt-mods-main`의 독립 등록 구조 재조사

- 이번 제공 ZIP은 총 115개 파일이고, `.cs` 37개, `.csproj` 32개, `.md` 36개이며 `db/CustomItems`, `db/CustomLocales`, `subs` 및 실제 `json` 파일은 없다. `README.md`도 실제 아이템 데이터·자산은 배포 ZIP에 있다고 명시한다.
- **독립 7개 모드:** `DSR1/server/Mod.cs`는 `CreateCustomItems`와 판매 데이터 등록을 호출하고, 클라이언트 6개 파일에서 탄창/재장전/애니메이션을 처리한다. `FAMAS/server/Porting.cs`, `L85A2/server/Porting.cs`, `Striker12/server/Porting.cs`, `Type64/server/Porting.cs`는 WTT 아이템 등록과 조건부 `CustomLocales`를 사용한다. `M1014/server/ManeraItaM1014.cs`는 아이템/판매 데이터 경로를 사용한다. `KSG12/server/ManeraItaKSG12.cs`는 `CreateCustomLocales`를 호출하며 `CQB` 및 `Lucky Shooter` 프리셋 이름을 주석으로 명시한다. 그러나 **그 키·영어 원문이 담긴 파일은 첨부되어 있지 않다.**
- DSR1의 `client/AvvisoBundle.cs`에 있는 이탈리아어 문장은 BepInEx warning 로그이며, 현재 코드에서 사용자용 게임 텍스트 렌더링으로 연결됐다는 근거가 없다. FAMAS/L85A2/M1014 `client/ShaderFix.cs`의 문자열도 로그 출력이다. 이를 임의로 `small_ui`나 `locale` 데이터로 넣지 않는다.
- **Massivesoft 20개 하위 모드:** `AMMO`, `BAL27`, `CQA`, `DG56`, `FSSH`, `GRAU`, `ISO`, `ISOH`, `JAK12`, `KATANA`, `KATT`, `LONGBOW`, `MHG`, `QBZ03`, `QBZ97`, `SUPERI46`, `T725`, `TR76`, `TYPE64SMG`, `V308`. 각각의 `server/ManeraIta-MS-*.cs`는 설치 폴더 `subs/*/db/*.json`을 런타임에서 읽어 `MassivesoftCore.AdvancedCreateItemFromClone`에 넘긴다. 그 JSON은 제공되지 않았다.
- `Massivesoft/Core/server/MassivesoftCore.cs::AdvancedCreateItemFromClone`에서 `details.AdditionalLocales`가 있으면 `AddAdditionalLocales`로 전달하며, 이 함수는 언어별 `LocaleTable.Global`에 transformer를 등록한다. **배포 데이터에 지정된 언어별 원문·키를 모르면 적용 가능한 `source`를 확정할 수 없다.**
- 원본 `.cs`의 코드상 문자열 중 오류·디버그·서버 로그와 사용자 이름을 구분했다. DLL/런타임 파일과 실제 서버 payload 미포함으로 인해 그 외 인게임 표시 경로의 존재/수량은 미확인이다. 애드온 프로필은 이번 회차에 생성하지 않았다.

## D. 작업·검사·회귀 판정

- 변경 파일: `src/ClientLocaleModOverlay.cs`(93R Auto 9만 제한), `docs/tools/test_20261130_93r_auto9_presence_r002.py`, 본 작업 기록, 93R용 schema2 진행 인계 자료.
- 번역 프로필 (`translations/*.json`)·F12·서버·원본 C#·상인/무기/퀘스트 데이터는 변경하지 않았다. 버전 대장·근거 CSV·지원 목록·`note/update.md`도 변경하지 않았다. 변경 프로필이 없고 공개 배포본 대비 차이가 확정되지 않았기 때문이다.
- C# 구문 균형 사전 검사, 번역 프로필 전체 검사, docs 구조/배포 소스 검사를 실행한다. `test_20261130_93r_auto9_presence_r002.py`는 C# 소스 문자열과 93R 기존 프로필이 예상 조건을 유지하는지 확인하는 **정적 계약 검사**일 뿐 실제 컴파일/실행은 아니다.
- **미확인:** .NET CLI 미보유로 C# 컴파일·RuntimeContracts 미실시. 실제 SPT 4.1.6에서 93R 설치/미설치, 다른 모드와의 공존, 원본 프리셋 및 한/영 표시 미시험. spt-mods 대상 릴리스 데이터 없어서 전체 원문 후보·번역 지원 보류. schema2 `--require-complete` 미통과 예상(기존 blocked 후보와 아직 조사 보류된 경로).

## E. 다음 회차 인계

- 제공된 원본의 파일 이름·버전과 R001 번역 프로필은 그대로 보존한다.
- 93R: 실제 WTT 실행 raw 한국어 로케일에서 무기 Name/ShortName, `Auto 9` ID, 한/영병기, 별도 `_name` 프리셋이 어떻게 표시되는지 확인해야 한다.
- M1873: WTT `CustomLocaleService`의 `Standard` 한국어 fallback 최종값 및 프리셋 실제 표시를 확인해야 한다.
- Steyr: `_name` 자체가 프리셋 로케일로 등록되는지 확인되지 않았으며, 별도 locale 키를 추측 생성하지 않는다.
- spt-mods: 7개 독립 모드의 실제 배포 `db/CustomItems`, `db/CustomLocales`와 Massivesoft 20개의 `subs` 원본이 확보되어야 원문 기반 신규 번역 프로필을 만들 수 있다.
