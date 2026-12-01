# Hideout Posters 0.5.22 — R002 F12 조사·구현 및 인계

## B-0. 사용자 범위, 소스, 실제 로더 연결

- 이전 누적: 사용자 제공 `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R001-Source.zip` 기준. 그 ZIP에서 독립적으로 생성한 R002 사전 `baseline.json` 사용.
- 원본: `HideoutPosters-0.5.22.zip` 안의 `HideoutPosters-0.5.22/HideoutPostersClient.cs` (`BepInPlugin("praedlab.hideoutposters", "Hideout Posters", PostersPlugin.Ver)`, `Ver = "0.5.22"`). `Mod.cs`는 F12 Config.Bind의 클라이언트 소비자가 아니다. 원본 ZIP/원본 설정값·코드는 변경하지 않았다.
- 원본에서 활성 `Config.Bind` 38개, 6개 분류(`Collection`, `Poster`, `Free placement`, `In raid`, `Look`, `Range Day`) 및 단일 선택값 `RangeTV.cLang` 17개, `Look.Fixings` 4개를 확인했다. **원본 Language의 한국어 선택지 `한국어`는 이미 한국어이므로 번역 행을 생성하지 않았다.** 선택지 데이터는 20개(16+4), 게임에서 사용될 실제 enum·문자열 저장값은 원본을 유지한다.
- 이 파일에서 `ConfigurationManagerAttributes`·`CustomDrawer`의 사용자 지정 표시명/드로어 정의는 발견하지 못했다. 따라서 일반 `config-ui` 프로필을 작성하고, 원본 게임/플러그인 설정 그리기 코드는 변경하지 않는다.
- **등록 및 표시 경로:** `PostersPlugin.Awake` 및 `Look.Bind/Glow.Bind/FreePlace.Bind/InRaid.Bind/RangeTV.Bind`의 각 `Config.Bind(section,key,default,description)` → BepInEx ConfigurationManager의 항목 렌더링 → `src/ConfigurationManagerHooks.cs::AfterBuildSettingList`/`AfterObjectToGuiContent` → `src/ConfigManagerProfiles.cs::Resolve`/`ResolveValue` → `config-ui/praedlab.hideoutposters.json`. `Resolve`는 플러그인 GUID+분류/키, 실제 원본 이름/설명 비교 후 화면의 표시 속성만 교체하며 선택값은 렌더링 전용 `ResolveValue`로 처리한다. 원본 ConfigDefinition, ConfigEntry.Value, Config.Bind의 key/section, 단축키, 원본 언어 코드/`RDTranslate.Code`, 설정 파일은 바꾸지 않는다.
- **콜백/갱신/해제:** 기존 `ConfigurationManagerHooks`의 F12 목록 갱신·기본 영어 복원 경로에 데이터만 추가하였다. 새 Harmony 패치 또는 공용 문자열 치환 훅을 만들지 않았다. 한국어↔영어 전환 및 실제 항목 콜백과 원본 기능 보존은 게임 미실행으로 미검증.
- 기준 JSON: `schema_version=1`, `target_spt=4.1.6`, `plugin_guid=praedlab.hideoutposters`, `mod_version=0.5.22`, 38 entries, 6 categories, 20 values. 설정 표시명/설명의 원문 가드는 `HideoutPostersClient.cs` 각 `Config.Bind`의 문자열과 일치한다. 원본 변경 시 가드가 불일치하면 번역이 건너뛰도록 기존 동작을 보존한다.

## B-1. F12 개별 원본 및 한국어 표시명 대조

아래 표는 한국어 이름의 의미 검수 요약입니다. 영어 설명 전체와 번역 전체, 실제 C# 원본 줄 번호는 `R002-f12-source-index.json`과 `config-ui/praedlab.hideoutposters.json`에 유지했습니다.

| 원본 section | 원본 key | 한국어 표시명 | 원본 코드 줄 |
|---|---|---|---:|
| `Collection` | `Collection mode` | 수집 모드 | 150 |
| `Poster` | `Max image size (px)` | 최대 이미지 크기(px) | 152 |
| `Collection` | `Take poster key` | 포스터 떼기 키 | 153 |
| `Poster` | `Size` | 포스터 전체 크기 | 158 |
| `Poster` | `Bug report` | 버그 보고 | 159 |
| `Free placement` | `Placement mode key` | 자유 배치 모드 키 | 513 |
| `Free placement` | `Place key` | 포스터 설치 키 | 514 |
| `Free placement` | `Next image key` | 다음 이미지 키 | 515 |
| `Free placement` | `Previous image key` | 이전 이미지 키 | 516 |
| `Free placement` | `Remove key` | 포스터 제거 키 | 517 |
| `Free placement` | `Poster falls after damage` | 손상 시 포스터 낙하 | 518 |
| `Free placement` | `Back to the list key` | 포스터 목록으로 돌아가기 키 | 519 |
| `Free placement` | `Rotate left key` | 왼쪽 회전 키 | 520 |
| `Free placement` | `Rotate right key` | 오른쪽 회전 키 | 521 |
| `Free placement` | `Light key` | 포스터 조명 변경 키 | 524 |
| `Free placement` | `Repair all posters key` | 모든 포스터 복구 키 | 525 |
| `Free placement` | `Fixings key` | 고정 방식 변경 키 | 526 |
| `Free placement` | `Edit poster key` | 포스터 편집 키 | 527 |
| `Free placement` | `Light switch key` | 포스터 조명 스위치 키 | 528 |
| `Free placement` | `Keys help key` | 조작키 도움말 키 | 529 |
| `Free placement` | `Straighten key` | 포스터 각도 초기화 키 | 530 |
| `In raid` | `Posters in raids` | 레이드에 포스터 등장 | 1790 |
| `In raid` | `Posters per raid` | 레이드당 포스터 수 | 1791 |
| `Look` | `Fixings` | 포스터 고정 방식 | 1966 |
| `Look` | `Curled corner` | 포스터 모서리 말림 | 1967 |
| `Look` | `Light power` | 포스터 조명 밝기 | 2315 |
| `Look` | `Blinking speed` | 조명 점멸 속도 | 2317 |
| `Poster` | `Shooting range TV sharpness` | 사격장 TV 선명도 | 3085 |
| `Poster` | `Shooting range TV in color` | 사격장 TV 컬러 표시 | 3086 |
| `Poster` | `Spotter scope on range TVs` | 사격장 TV 관측경 기능 | 3088 |
| `Poster` | `Spotter scope close-up (cm)` | 관측경 확대 범위(cm) | 3089 |
| `Poster` | `Bullet hole size` | 포스터 탄흔 크기 | 3090 |
| `Range Day` | `Language` | Range Day 언어 | 3092 |
| `Range Day` | `Rewards` | Range Day 보상 | 3093 |
| `Range Day` | `Reward multiplier` | 보상 수량 배율 | 3094 |
| `Poster` | `Shooting range night mode` | 사격장 야간 모드 | 3095 |
| `Poster` | `Ammo card on range TVs` | 사격장 TV 탄약 정보 | 3096 |
| `Poster` | `Spotter scope zoom time (s)` | 관측경 확대 유지 시간(초) | 3097 |

## B-3. 공급원·소비자 역대조 및 보존 판정

- 공급원 조사: `HideoutPostersClient.cs`의 38개 `Config.Bind` 본문에서 `section/key/description`을 각각 추출. 원본 버전·플러그인 GUID는 플러그인 선언과 const에서 확인. 자체 `Range Day` 언어 선택은 `RDTranslate.LangNames`와 `RDTranslate.Code`에서, `Fixings` 허용값은 `AcceptableValueList<string>`에서 검증.
- 출력 조사: F12의 `ConfigurationManagerHooks`는 플러그인 설정 정보를 가져와 화면 표시 멤버만 수정한다. `ConfigManagerProfiles.Resolve`의 정확한 GUID/section/key/source_display_name/source_description 조건과 `ResolveValue`의 표시값 선택을 분리해 조사했다. 동일 값이 제어/선택에도 쓰이므로 원본 C# 리터럴이나 ConfigEntry.Value 자체는 바꾸지 않는다.
- 실제 입력 결과: 원본 필드별 가드를 충족하면 R002 프로필의 표시명/설명이 한국어로 **선택되도록 구성**되어 있다. `Range Day`는 고유 게임 기능 이름으로 분류 이름 원문 유지; 원본 `한국어` 선택값도 이미 한글이므로 원문 유지. 한국어·기타 15개 언어 표시는 실제 저장 코드와 별개다.
- 원본 툴팁의 수치·단위·조작 구분 보존: 512~4096 px 이미지 축소, 레이드 수집/삭제, `Ctrl`+휠, `Q/E` 기울이기, `Shift` 조합, 야간 사격장·탄흔·관측경, 단위 mm/cm/s, `BepInEx/LogOutput.log` 경로, 리워드 배율. 원본 기본값·선택지 코드는 미변경.
- `RangeTV.cLang`의 원본 설명은 자동 언어가 '프랑스어면 프랑스어, 아니면 영어'라고 요약하지만 코드 `RDTranslate.Code`는 지원되는 시스템 언어에 대응하는 리소스도 확인하고 없으면 영어를 선택한다. 한국어 툴팁은 실제 코드와 양립하는 언어 선택 및 지원되지 않는 리소스의 영어 대체를 설명했다. `rd_ko.txt` 자체 문구나 리소스 빌드 여부는 R004 범위다.
- **번역 결과와 기능 보존을 분리:** 이 회차에서는 실제 ConfigManager/Unity 게임을 실행하지 않았고, UI 렌더링·값 저장·단축키 동작·언어 왕복을 관찰하지 못했다. 정적 소스·프로필 검증만 통과했다고 표시 및 기능 보존을 단정하지 않는다.

## B-4. 선택값 및 외형/특수 UI 처리

| 원본 설정 | 원본 선택값 | 표시 번역 정책 |
|---|---|---|
| `Range Day` / `Language` | `Auto`, `Français`, `English`, `Deutsch`, `Español`, `Italiano`, `Português`, `Polski`, `Русский`, `Čeština`, `Türkçe`, `Magyar`, `Română`, `Slovenčina`, `中文`, `日本語`, `한국어` | `한국어` 원문 유지, 나머지 16개만 한국어 언어명으로 표시하며 실제 값 변경 없음 |
| `Look` / `Fixings` | `Random`, `Pins`, `Tape`, `None` | `무작위`, `압정`, `테이프`, `없음`으로 표시하며 실제 값 변경 없음 |

분류 `Range Day`는 고유 기능명으로 그대로 유지합니다. 원본 사용자 지정 이미지 이름·포스터 ID·Range Day 자체 UI를 F12 표시 번역으로 변경하지 않습니다.

## R002 완료 조건·검증·미완료·다음 회차

- 이번 회차 범위: F12 38개 이름·설명, 6개 분류(고유명 원문 유지 포함), 20개 선택값. 새 파일 `config-ui/praedlab.hideoutposters.json`만 추가; 기존 R001 번역 `translations/Hideout Posters.json`과 C# 코드는 내용 불변.
- 검증: `docs/tools/test_20261129_hideoutposters_r002.py`는 원본 소스 38개와 JSON 원문 가드·선택값·로더 연결을 대조하며 11개 오염 입력을 의도적으로 주입하여 거부 여부를 확인한다. 실행 로그는 별도 `R002-checks-output.txt`에 기록한다.
- 버전: `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md` 및 `번역_원본모드_버전_근거목록_20261023.csv`에 F12 프로필 0.5.22 근거 추가. 일반 포스터 프로필 0.5.22 기록은 유지.
- 보류: R003 배치·편집 UI, R004 Range Day 자체 번역·서버 우편, 임의 이미지 동적 포스터, R005 원본 전체 출력 조사와 C# 빌드·게임/F12 실제 동작 검증. 원본 전체 후보 inventory를 이번 F12 전용 검수 완료로 간주하거나 `--require-complete`를 임의 통과시키지 않는다.

## R002 신규 문서·지원 목록·실행 결과 확인

- 신규 `config-ui/praedlab.hideoutposters.json`을 지원 목록 생성기에서 인식시키기 위해 `build/build_supported_mods.py`에 플러그인 GUID 매핑 `praedlab.hideoutposters`를 추가하고 `note/번역지원모드목록.md`를 재생성했다. 실제 표기는 `로케일, F12 설정`이며 이는 기능 추가가 아니라 지원 목록의 프로필 반영이다.
- 기존 번역 `translations/Hideout Posters.json` 및 공용 C# 런타임 파일은 불변이다. `docs/records/versioning/`에 새 F12 프로필 버전 근거를 별도 등록했다.
- `R002-checks-output.txt`의 R001 회귀, R002 38개 원문·20개 선택지 및 11가지 오염 입력 검사, 전체 번역 검증, 소스/F12 정적 검사, docs 배치 검사, 인계 검사는 모두 통과했다. 여기서 '통과'는 실제 컴파일이나 게임 실행 성공을 뜻하지 않는다.
- `R002-strict-summary.txt`에서 `--require-complete`는 미검토 원본 후보 및 남은 회차 때문에 실패했다. 확인되지 않은 대상은 누락 번역 확정 건수로 오인하지 않으며, 이 엄격 검사를 임의로 통과시키지 않는다.
- 실제 DLL 컴파일, SPT 실행, F12 표시·선택값·언어 전환은 미검증이며, 원본 이미지/포스터 생성·Range Day UI·보상 우편 동작은 변경하지 않았다.
