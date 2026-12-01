# Hawks RoN Shields 0.5.0 — R001 아이템 로케일 구현·인계

## A. 작업 기준과 증거

- 기준 애드온: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-Nicotine-0.1.2-R004-Source.zip`. 이 소스를 그대로 풀어 작업 시작 시 `baseline.json`을 기록했습니다.
- 원본: 사용자 제공 `Hawks-RoN-Shields-0.5.0.zip` (SHA-256 `74961c9d55a37b1d308ce0ef98f1e15bacb733e972b00452f3cae6e292869428`); 원본 사본 `docs/reference-data/Hawks-RoN-Shields-0.5.0/`.
- 원본 버전: `Server/ModMetadata.cs`의 `ModGuid="com.hawks.ronshields"`, `Version=0.5.0`, `SptVersion="~4.1.6"`; ZIP 파일명만 근거로 삼지 않았습니다.
- 원본 미변경. 사용자 요청은 이전 계획의 R001: 방패 2종·부품 2종 × Name/ShortName/Description 12행과 프리셋 이름 사용처 조사. R002(자체 상세 UI), R003(오류/알림), R004(전체 역검증)는 제외하고 보류.
- 매뉴얼 재확인: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md` 2-3·2-5·3·7절, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `배포_업데이트노트_작성지침.md`, `DISTRIBUTION_LAYOUT.txt`, `tools/VERIFY_WORKFLOW.md`.
- 원본 에셋·비문자 자료와 회차 밖 UI는 이번 회차 전체 검수 완료로 판정하지 않음. 추출기 `inventory.json`은 94개 원본 파일과 362개 문자열 후보를 포함하지만 이 숫자는 화면 표시 후보와 다름.

## B-0. R001 연결·편집 설계의 실제 구현

| 경로 | 원본 등록·처리 | 애드온 등록·콜백·데이터 | 보존·예외 및 미검증 |
|---|---|---|---|
| R001-L1 방패 2종 | `Server/Shields.cs`: `Shields.OnLoadAsync` → `Register()` → `CustomItemService.CreateItemFromClone` (Preload+1); `Locales`는 en/ch/jp만 제공 | `translations/Ready or Not Shields.json`의 6개 `locale` 행; `HawksRonShieldsLocales.OnLoadAsync` (Preload+90004)에서 GUID=0.5.0 설치 확인, `templates.Items` 4개 ID 확인, 프로필 검증 후 `LocaleTable.Global`의 kr/kr-en에 `AddTransformer` 연결 | 다른 모드/버전, 미등록 템플릿, 다른 기존 텍스트, 원문 변경 시 무개입. 서버 값 최종 표시값은 미검증. |
| R001-L2 부품 2종 | `Server/Shields.cs`: `RegisterArmorPart()` → `CreateItemFromClone`로 plate ID 2개와 en/ch/jp Name·ShortName·Description 설정 | 같은 신규 프로필의 나머지 6개 `locale` 행과 동일한 한국어 transformer | 방탄판 내구도·장갑 등급·속성·슬롯을 변경하지 않음. |
| R001-P1 프리셋 2종 | `Server/Shields.cs`: `RegisterPreset()` → `globals.ItemPresets[key].Name`에 전달된 `en` 이름 저장 | 이번 회차 **번역 코드 미작성**. 기존 아이템 이름 로케일과 별도 필드이므로 일반 locale 행이 이를 자동 변경한다고 주장하지 않음 | `ItemPresets`의 SPT/게임 쪽 소비자 호출이 원본 ZIP에 제공되지 않아 표시 여부 미확인. 프리셋 식별·저장 이름 변경 위험 때문에 그대로 보존. R004 실게임 확인 대상으로 인계. |

**구현 규칙:** 서버 후처리기는 기존 애드온 `HoxtonLocales.cs`의 `IReadOnlyList<SptMod>`·`LocaleTable.Global` 등록 방식과 `CotiLocales.cs`의 소스 가드를 참고했지만, 실제 Hawks 원본 `Preload+1`과 다른 ID·등록 함수를 개별 대조했습니다. 후처리기 및 데이터는 새 DLL 빌드가 필요한 변경이며, DLL과 번역 JSON을 동시에 배포하지 않는 한 인게임 적용되지 않습니다. 현재 원본 어셈블리나 별도 설치 패치는 수정하지 않았습니다.

## B-1. 공급원·후처리 순서

- 방패 ID `692340510000000000000001`, `692340510000000000000002`; 부품 ID `692340510000000000000011`, `692340510000000000000012`.
- 영어 원문은 원본 `CreateItemFromClone` 인수와 4개 `Register`/`RegisterArmorPart` 호출 및 `Locales["en"]` 대입에서 직접 확인. 필드별 12키와 번역은 `R001-item-audit.csv`에 한 건씩 기록.
- 원본에서 `kr/kr-en` 직접 공급 없음. 원본 로드와 등록 이후에 한국어 선택기에서 기존 값이 **없거나** 현재 값이 등록된 영어 원문/키 자체와 정확히 일치한 경우만 작성. 값이 다른 경우 다른 한국어/후처리/변형된 원문으로 간주하여 보존. 원본 값이 중국어나 일본어 fallback으로 먼저 공급된 환경은 현재 일치하지 않으므로 번역 불가·미확인으로 유지.
- 기존 `ClientLocaleModOverlay`가 이 프로필을 읽을 수 있으나, 클라이언트의 `seed_missing`은 사용하지 않음. 신규 없는 한국어 키는 위 설치·버전·실제 템플릿 조건 아래 서버 전용 후처리기가 보완함. 다른 프로필이 같은 키를 제공하면 우선순위는 실제 locale 스냅샷 확인 전 미확정.
- 원본 이후 등록 순서 정적 근거: 원본 `[Injectable(TypePriority = OnLoadOrder.Preload + 1)]`, 애드온 `[Injectable(TypePriority = OnLoadOrder.Preload + 90004)]`. 실제 SPT 서버 환경에서 호출 순서/transformer 누적 최종값은 실행 검증 필요.

## B-3. 실제 출력 조사 ↔ 공급원 대조

| 실제 소비 경로 | 공급원 | R001 결과 |
|---|---|---|
| 아이템 사전 `<ID> Name` / `<ID> ShortName` / `<ID> Description` → 게임 로케일 → 아이템 상세·이름 표시 | 원본 `CreateItemFromClone.Locales` en/ch/jp | 4개 아이템 × 3필드 = 12행 작성, 설치/원문 가드 서버 후처리기 작성. 화면 실제 출력 미확인. |
| 프리셋 화면으로 전달될 가능성이 있는 `ItemPresets[key].Name` | 원본 `RegisterPreset()` (2개 문자열) | 게임 내부 최종 소비자 소스 없음. 별도 번역 여부 미확인; 원본 값 보존. |
| 방패 자체 속성 UI의 `Local(en,zh,ja)`와 직접 `SetItemTypeText` | 원본 `Client/ShieldItemPreview.cs` | 별도 경로, R002로 인계. |
| 방패 조작 관련 직접 알림·실패 콜백 | 원본 `Client/Shields.cs` | 별도 경로, R003으로 인계. |

이번 회차의 데이터 ID 추출과 원본의 등록 진입점 검토는 별개로 수행했습니다. `R001-item-audit.csv`에는 12키의 이름/영어/번역/필드 분류를 보관하고 원본 추출 ID는 `inventory.json`으로 보존합니다. 원본 ZIP의 362개 자동 문자열 후보를 모두 화면 문구로 분류·처리했다고 주장하지 않습니다.

## B-4. 출력 포맷·정적 확인

| 항목 | kr 기대 출력 | kr-en 기대 출력 | en 기대 출력 |
|---|---|---|---|
| `Ballistic shield Name` | `방탄 방패` | `방탄 방패\n(Ballistic shield)` | `Ballistic shield` |
| `Shield viewport ShortName` | `방패 관측창` | `방패 관측창` | `Shield viewport` |
| `Ballistic shield Description` | `[Ballistic shield]\n장착하면 NIJ 레벨 IV ...\n(Ready or Not Shields)` | kr와 동일한 구성 | 원본 설명 |
| 부품 2종 설명 | `[Shield body]` 또는 `[Shield viewport]` 머리말 + 해당 한국어 + `(Ready or Not Shields)` | kr와 같은 구성 | 원본 부품명 |

위 `\n`은 기대 줄바꿈을 문서에서 표현한 것입니다. 번역 프로필 본문에 원문 이름과 모드 출처를 수동 삽입하지 않았습니다. 이 결과는 원본과 문서 정책에서 계산한 기대값이고, 서버 DLL 실행 결과나 게임 캡처가 아닙니다.

## 원본 기능 보존·음성 조건

- 원본 `Server/Shields.cs`에서 아이템 등록·슬롯·가격·내구도·Flea 조건·기본 프리셋·트레이더 블랙리스트 등의 로직을 변경하지 않았습니다.
- 신규 서버 클래스가 변경하는 것은 `LocaleTable`의 한글 `Name/ShortName/Description` 문자열 12키뿐이며, 영어·중국어·일본어는 무개입입니다.
- **보존 경계:** 0.5.0 모드 미설치/버전 차이/아이템 누락/프로필 누락/알 수 없는 원문/기존 한국어/중복 변환의 경우 기존 값을 유지하도록 설계했습니다. 실제 C# 런타임 음성 사례 실행은 미실시입니다.
- 프리셋은 `ItemPresets.Name` 값을 바꾸지 않았습니다. 게임 화면에서의 별도 영어 프리셋 표시는 여전히 가능하며 확인이 필요합니다.

## 변경 파일과 검증

- 신규 `translations/Ready or Not Shields.json` 12행.
- 신규 `server-src/SPT_Mod_Korean_Server/HawksRonShieldsLocales.cs` (선택적/버전 제한 서버 translator).
- 갱신 `note/번역지원모드목록.md`, `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`.
- 신규 `docs/reference-data/Hawks-RoN-Shields-0.5.0/`의 사용자 제공 원본 사본 및 검토된 C# 참조 파일, `docs/tools/test_20261126_hawks_r001.py`, R001 인계·검사·감사 기록.
- `note/update.md`는 실제 공개 버전과 확정 차이 자료가 없어 수정하지 않았습니다.
- `tests/LocaleDisplayContract`·`tests/ServerDisplayContract`·SPT 인게임 DLL·실제 서버 로케일 스냅샷이 없으며, `dotnet` 실행파일이 없는 환경에서 C# 컴파일 및 실게임 검증을 수행하지 않았습니다.

**정적 감사와 게임 검증의 경계:** 12행의 원본/번역과 코드 보호 분기, 버전 대장 동기화 및 C# 괄호 사전검사는 시험할 수 있습니다. 원본 SPT 서버가 이 클래스의 메서드를 실제 호출하는지, 설치된 DLL에 포함되는지, 영어 외 fallback/후처리와 충돌하지 않는지, 게임 화면에서 올바르게 표시되는지는 이 결과로 입증되지 않습니다.

## R002~R004 인계

1. R002: 원본 `Client/ShieldItemPreview.cs`의 속성 4종 `Local()` 반환 처리와 `Gear > Shields` 직접 대입의 별도 재표시·언어 전환 처리.
2. R003: `Client/Shields.cs`의 알림 1종, 실패 콜백 문자열 7종의 화면 소비 여부를 확인하고 표시값만 제한적으로 번역.
3. R004: 프리셋 `ItemPresets.Name`의 실제 UI 소비 경로/기본 로케일 개입 여부, 원본 후보 362개 전수 분류, C# 빌드·서버/인게임 최종값 및 같은 후처리 경로의 회귀 검사.
