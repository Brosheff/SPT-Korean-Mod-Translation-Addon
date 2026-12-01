# Beretta 93R Raffica 1.1.3 R002 — 프리셋·판매·장착 경로 검수

## A. 출발점·적용 범위
- 이전 누적 소스: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Beretta93R-1.1.3-R001-Source.zip` (현재 작업의 protected baseline).
- 원본: 사용자 `93R-Migration-r4-1-6.zip` (해시와 추출 파일 경로는 `docs/reference-data/Beretta93R-1.1.3/R002/reference-provenance.json` 참조). 원본 `Metadata.cs`: GUID `com.zincropes.beretta93r`, 버전 `1.1.3`, SPT `~4.1.6`, WTT `~3.0.6`.
- 현재 `translations/93R Migration.json`은 기존 R001의 10종×3=30행, `mod_version=1.1.3`. 본 회차에 번역 행 및 C#을 바꾸지 않는다. 93R 기존 번역의 영문/한국어/표시 규칙은 모두 보존한다.
- 목적: R001에서 보류한 프리셋 `Auto 9`의 공급/소비 조건, 피스키퍼 판매 10개 묶음, 신규 광학장비 장착판의 장착 필터, 퀘스트/PMC 연계·회귀 점검. 사용자 게임 런타임 미제공.

## B-0. 수정 전 원본 기능·애드온 연결 / 편집 명세
- `Mod.cs::Beretta93RPreload.OnLoadAsync` (Preload+1) → `CustomItemServiceExtended.CreateCustomItems(assembly)` (신규 아이템 10종), 등록·검증 후 베이스라인 캡처.
- `Mod.cs::Beretta93RPresetRegistration.OnLoadAsync` (Preload+2) → `RegisterPresets()`, 아이템 정의·프리셋 루트·부모/슬롯 필터 검증 뒤 `GlobalTable.ItemPresets`에 기존 정의가 없는 경우만 추가. UI에 직접 출력하는 함수가 아니다.
- `Mod.cs::Beretta93RMod.OnLoadAsync` (PostLoad+2): `RegisterPresetLocale(localeTable)` → `RegisterMastery` → `TraderIntegration.Register` → `QuestIntegration.Register` → `PmcIntegration.Register`.
- `RegisterPresetLocale`는 `localeTable.Global.TryGetValue("en", out var english)`와 `english.AddTransformer`만 사용하고 `65f6ebe432bcdc33bef6bc13` 키에 영어 `Auto 9`를 기입한다. `kr`, `kr-en`용 등록 코드 및 실제 게임의 프리셋 표시 소비자는 제공된 코드에 없다.
- 글로벌 아이템 번역은 기존 `src/AddonBridge.cs::AfterMerge` → `src/ClientLocaleModOverlay.cs::Apply` → `src/LocaleDisplayRules.cs::Select`를 그대로 사용한다. 이 경로는 서버 로케일의 원문·키를 검증한다. 이번 회차에는 프리셋 전용 번역행을 무작정 등록하지 않는다.
- 피스키퍼: `TraderIntegration.Register`는 정확한 ID `5935c25fb3acc3127c3d8cd9`를 선택하고 `ValidateData` 후 `RegisterOffers`에서 기존 등록과 완전히 동일하면 보존, 누락만 추가, 충돌하면 예외. 상인 Assort 전체를 덮어쓰지 않는다.
- 조준경 장착판: `templates.json`의 sightless slide `mod_sight_rear`가 두 장착판 ID를 허용하며 각 장착판의 `mod_scope`가 다른 조준경 필터를 포함한다. 내부 `Filter`, 거래 ID·가격·선택 로직은 번역 대상이 아니므로 변경하지 않는다.
- 사용자 표시의 정확한 최종 소비가 확보되지 않은 `Auto 9`는 키만 생성하거나 미검증 `seed_missing`을 추가하지 않는다. **이번 회차는 C#/JSON 번역 데이터 수정 0건**, 조사·검증·인계 문서와 검사기만 추가한다.

## B-1/B-2. 프리셋 소스와 소비 구분
| 프리셋 ID | presets.json `_name` | `_changeWeaponName` | 원본 특이점 | 판정 |
|---|---|---|---|---|
| `65f6ebe432bcdc33bef6bc13` | `M93R Auto 9` | `true` | `RegisterPresetLocale()`가 **영어 사전만** bare ID에 `Auto 9`로 등록 | 소스·등록 위치 확인, 한국어 최종 조회 미확인 |
| `65f6ebf8be47381f6d559201` | `M93R Stock` | `false` | 별도의 bare ID locale 생성 호출이 없음 | 프리셋 데이터 확인, 게임 표시 미확인 |

- 기존 아이템 약칭 행 `668c70752db121f327e3856c ShortName = M93R Stock`과 프리셋 `M93R Stock`은 **서로 다른 원문 공급원**이다. 같은 문구라는 이유로 프리셋 번역 적용을 주장할 수 없다.
- `kr.json`, `kr-en.json` 로케일 진단에서는 두 프리셋 ID가 수집되지 않았다. 이는 로케일 최종값 부재의 증명이 아니라, 현재 보고서에서 검증할 수 없다는 뜻이다.
- 한국어 키를 의도적으로 생성하거나 `locale_additions`로 채우면 미설치 모드에도 유령 키가 나타날 가능성이 있다. 명확한 인게임 소비 증거 없이 새로운 행·훅을 만들지 않는다.

## B-3. 피스키퍼/부품 공급↔출력 경로 대조
| 경로 | 데이터 및 코드 근거 | 정적 검사 결과 | 실행 검증 |
|---|---|---|---|
| 피스키퍼 판매 | `db/trader.json` → `TraderIntegration.ValidateData/RegisterOffers` | 10개 최상위 판매 구성 / 18개 아이템 인스턴스 / root-가격-충성도 집합 일치 | 미실시 |
| SM M9 장착판 판매 | root `7e5ada710000000000000002` / tpl `3293f0a8287d4ab48682b517` | $55, 충성도 2, 수량 25 (원본 데이터) | 미실시 |
| SM 220-239 장착판 판매 | root `7e5ada710000000000000003` / tpl `727645411b11fbde71515ecb` | $55, 충성도 2, 수량 25 (원본 데이터) | 미실시 |
| 기타 8 판매 구성 | 트리 8개 / 원본 `barter_scheme` | 충성도 1, 원본 구성/가격 존재 | 미실시 |
| 조준경 장착 | sightless slide `mod_sight_rear` → 두 장착판 → 각 `mod_scope` Filter | 두 장착판 정의/장착 허용 ID 일치; SM M9 및 SM220의 광학장비 필터는 서로 다름 | 미실시 |
| 93R 퀘스트·PMC | `QuestIntegration.Register`, `PmcIntegration.Register` | 원작자 스크립트 `validate_quest`, `validate_pmc` 통과 | 미실시 |
| 아이템 한국어 로케일 | WTT 아이템 등록 → 글로벌 locale → 애드온 `AfterMerge/Apply` | 10종×3=30개 원문 키·기존 번역 보존 | 최종 병합·UI 미검증 |

## B-4. 실제 화면 기대값·판정
- 한국어 `kr`, `kr-en`: 두 장착판 `Name`·`Description`은 기존 R001에서 검수한 한국어 본문 및 아이템 표시 규칙을 사용해야 한다. `ShortName`의 원문 유지 두 항목은 모델 식별자다. 원본 게임 `en` 입력은 그대로 유지해야 한다.
- 프리셋 `Auto 9`: 영어만 등록되는 bare ID 존재. 실제 한국어 최종값/어떤 화면의 텍스트인지 증거 없음. 임의 한국어 표기나 seed/영어 fallback 추가는 **보류**.
- 피스키퍼 판매·장착: 가격·충성도·재고·프리셋 트리·장착 필터·퀘스트 조건은 번역/게임 로직 구분상 수정하지 않음. 원본 기능을 실제로 실행했다는 주장도 하지 않음.

## 원본 C#/정적 검증
- `docs/tools/test_20261129_beretta93r_r002.py`: 프리셋 2개·Auto 9 영어 transformer·피스키퍼 root 10개/인스턴스 18개·새 장착판의 가격/충성도/필터·R001 30행 보존을 검사. 의도적 오류 주입 14건 모두 탐지.
- R001 기존 회귀 검사(11개 음성 사례), 전체 번역 구조 검사(161개 프로필), 프로젝트 source 검사, docs 구조 검사 통과.
- 원작자 검사: `validate_presets_mastery`, `validate_trader`, `validate_quest`, `validate_pmc`, `validate_lifecycle`, `validate_object_ids`, `validate_flea_default` 통과.
- 원작자 `validate_core`는 **실패** (`bundle manifest/files differ`): 개발 ZIP에 Unity 자산 번들의 실제 파일이 없어 검사 완수 불가. `validate_sight_release`는 **실패** (`ModuleNotFoundError: UnityPy`): 실행 환경에 의존성 없음. 두 실패는 수정 완료나 런타임 작동으로 해석하지 않음.
- `dotnet` 명령 미설치. C# 컴파일·SPT 4.1.6 서버·클라이언트 실행·최종 로케일 표시·실제 상인/장착 동작·설치 배포 검증 미실시.

## 역방향 검사 및 다음 단계
- 번역 프로필 30행은 R001 ZIP과 구조적으로 동일하며, 독립적 원본 아이템 로케일 10종×3에 모두 대응한다. R001 신규 6개 번역행 유지.
- 변경한 번역 또는 C# 실행 코드 **없음**. 스크립트와 문서, 원본 읽기 전용 스냅샷만 `docs/` 하위에 추가.
- R001 inventory 후보 1,312개와 6개의 이전 심사 상태를 보존하며, R002 정적 검수만으로 나머지 후보를 임의 완료하지 않는다.
- `--require-complete`는 미검토 후보/원본 전체 코드 및 실제 빌드·게임 검증이 남아 있으므로 실패하는 것이 올바르다.
- 다음 원본/게임 증거: 실제 서버 `kr`·`kr-en`의 preset ID 키 및 화면 `M93R Auto 9`/`Auto 9` 조회 결과, 별도 상인/장착 인게임 상태. 해당 증거가 없으면 미확인 유지.
- `docs` 현행 지침·Prompt·`note/README.md`/`note/update.md`/`note/번역지원모드목록.md` 변경 필요 없음(버전·지원 범위·설치 방식·실제 번역 데이터 변동 없음). R002 인계 기록만 추가.
