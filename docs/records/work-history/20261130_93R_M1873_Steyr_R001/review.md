# 2026-11-30 93R / M1873 / Steyr TMP-SPP / spt-mods — R001 조사·구현·정적 검증

> 기준 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R005-Source (2).zip` (원본 1590파일). 작업 대상은 이 누적 애드온 내부이며, 원본 모드 ZIP을 수정하지 않았다. **SPT 런타임, 실제 C# 컴파일, 실게임 화면, 전체 후보의 schema 2 완료 인계는 검증되지 않았다.**

## 1. 문서·공통 코드 및 보존할 기능 (B-0)

- `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`(2-3·2-4·2-5 포함), `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `배포_업데이트노트_작성지침.md`, `docs/tools/VERIFY_WORKFLOW.md`를 확인하고 해당 지침에 따름.
- 기존 `src/AddonBridge.cs`의 로케일 병합 호출 → `src/ClientLocaleModOverlay.cs`의 `locale` 키+영문 원문 일치 및 한국어 문화 조건 → `src/LocaleDisplayRules.cs`의 이름·설명 표시 규칙을 재사용. `mod_id`는 기존 프로필 식별자로서 WTT ModGuid와 동일해야 한다는 로딩 조건이 없음. 기존 93R `source3.93r_migration` 유지.
- `locale`는 일반 아이템 및 명시적 글로벌 로케일 키만 처리한다. WTT `CustomItemServiceExtended.CreateCustomItems`의 `locales.en` 입력에서 `<item ID> Name`, `ShortName`, `Description`를 공급한다. 등록 이후 다른 언어·다른 모드의 값으로 덮어쓰거나 최종 클라이언트 로케일이 달라지는 경로는 실제 서버 데이터 미제공으로 검증 못함.
- 원본 아이템 모델·무기 성능, 구동·탄약·판매/프리셋 구성, 상인 가격, 기존 훅·다른 모드 프로필, 클라이언트 UI/서버 실행 기능은 **미변경**. 번역 `source`는 원본 영어와 정확히 일치하도록 작성. `kr-en` 이름 병기와 아이템 설명의 `[원문 이름]`/출처는 애드온 공통 로더가 처리하도록 번역 본문에는 수동 삽입하지 않음.

### 모드별 데이터 공급 → 최종 표시 경로 (B-0/B-1/B-2/B-3/B-4)

| 모드 | 실제 출처와 등록 | 출력 키/유형 | 등록·번역 조치 | 기대 한국어/한영병기/영어 출력 | 미확인 경계 |
|---|---|---|---|---|---|
| 93R 1.1.3 | `93r-migration/Metadata.cs`, `Mod.cs` `Beretta93RMod.OnLoadAsync` → WTT `CreateCustomItems`; `db/CustomItems/templates.json`의 10종 `locales.en` | `ID Name/ShortName/Description` 30키 | 기존 `translations/93R Migration.json` 30행 보존, 동일 원문 30/30 | 아이템 이름 `kr` 한국어, `kr-en` 한국어+원문, 설명 원문 이름 및 `mod_name` 자동 출처, `en` 원문 | WTT 실제 서버 최종 병합·게임 표시 |
| 93R Auto 9 | `Mod.cs` `Beretta93RMod.RegisterPresetLocale`: 전역 영어(`en`)의 `65f6ebe432bcdc33bef6bc13`에 `Auto 9` 등록; `db/presets.json` `_id` 일치 | 프리셋 글로벌 로케일 ID 하나 | `locale` 한 행 `source: Auto 9`, `translation: 오토 9`, `match_mode:exact`, `display_type:default`, `seed_missing:true`. 원본 `en`에만 등록된 로케일의 한국어 키 미존재 시 애드온 로더가 공급. 다른 언어/기존 번역값은 보존 | `kr`/`kr-en`: `오토 9`, `en`: `Auto 9` (정적 기대값) | 원본 부재 시 `seed_missing`의 글로벌 유령 키 생성 가능성; 인게임 렌더링 미검증. `M93R Stock` 프리셋의 일반 로케일 키 공급은 찾지 못함 |
| M1873 1.0.0 | `M1873-main/Mod.cs` → WTT `CreateCustomItems`, `CreateCustomWeaponPresets`, `CreateCustomLocales`, `CreateCustomAssortSchemes`; `db/CustomItems/trapdoor_weapon.json` 아이템 4종 | 12개 일반 아이템 locale | `translations/Vini's M1873 Trapdoor.json` 새 프로필 12행 | 이름 한국어/한영 자동 병기, 설명 원문명 머리말·모드 출처, 영어 원문 보존 | Lots of Ammo 2.0.0, WTT CommonLib 3.0.6 실행 확인 불가 |
| M1873 프리셋 | `db/CustomWeaponPresets/trapdoor.json` 프리셋 ID `1ae7164d2dc65ef23986cff0`; `db/CustomLocales/en.json`의 해당 ID 값 `Standard` | 프리셋 글로벌 로케일 1키 | 동일 프로필에 `Standard` → `기본형` 정확 일치, `default` 표시 한 행 추가 | `kr`·`kr-en`: `기본형`; `en`: `Standard` | 실제 WTT `CreateCustomLocales`의 언어 fallback·전역 프리셋 렌더링 미검증. raw 한국어 키 미존재 시 `seed_missing` 없이 해당 항목 미적용 가능 |
| Steyr TMP/SPP 1.0.0 | `SteyrTMP-SPP-main/src/SteyrTmpMod.cs` → WTT `CreateCustomItems`, `CreateCustomAssortSchemes`; `mod/db/CustomItems/steyr_tmp.json` 아이템 12종 | 36개 일반 아이템 locale | `translations/Steyr TMP & SPP.json` 신규 프로필 36행 | 이름 한국어/한영 자동 병기, 설명 원문명 머리말·출처, 영어 원문 보존 | 원본 SPT 선언 `~4.1.0`, WTT 의존성 `~3.0.0`; 4.1.6 실제 호환성 미검증 |
| Steyr 프리셋 | `steyr_tmp.json`의 `addWeaponPreset` true 두 개; `_name: Steyr TMP`, `_name: Steyr SPP` | 프리셋 등록 객체의 `_name` 속성 | 번역 새 키 **미생성**; WTT 프리셋 표시 로케일 등록 방식 미확정 | 원문 유지 가능 | 소스에서 별도 프리셋 locale 키 공급을 확정하지 못함 |
| spt-mods 통합 저장소 | `spt-mods-main/README.md`, 개별 `server/*`, `client/*`, `Massivesoft/Core/server/MassivesoftCore.cs`, `Massivesoft/*/server/*` | WTT 일반 locale 및 Massivesoft Core `subs`와 `additionalLocales` | **번역 프로필 생성 안 함** | 원문을 임의로 작성하지 않음 | README대로 실제 배포용 `db/CustomItems`, 모델, 텍스처 및 `subs` 데이터 미포함; 직접 표시되는 아이템 키·원문 확인 불가 |

### 원본 기능·비대상 구분

- 93R `Metadata.cs`, `Mod.cs`, `db/CustomItems/templates.json`, `db/presets.json`, 자체 소스 `AGENTS.md`, 기존 프로필 대조. 기존 10종·30행 모두 원본 `locales.en`과 일치. 새 영어 프리셋명 `Auto 9`의 소스·키를 직접 확인.
- M1873 `Mod.cs`, `db/CustomItems/trapdoor_weapon.json`, `db/CustomWeaponPresets/trapdoor.json`, `db/CustomLocales/en.json`, `db/CustomLocales/po.json`, `db/CustomAssortSchemes/{trapdoor,ammo_4570}.json`, README 및 프로젝트 메타데이터 조사. Jaeger 판매 스킴과 탄약 공급 모드(Lots of Ammo)는 중복 아이템 로케일로 번역하지 않음. `_name: Springfield M1873`는 프리셋 객체의 내부 속성으로 `Standard` 글로벌 로케일과 구별.
- Steyr `SteyrTmpMod.cs`, `mod/db/CustomItems/steyr_tmp.json`, `mod/db/CustomAssortSchemes/peacekeeper_assort.json`, README/프로젝트 조사. 판매는 Peacekeeper, 독립 대화·F12·UI 텍스트 없음(제공된 파일에서 확인한 범위). Steyr TMP/SPP 프리셋 2개의 `_name`은 그 자체로 locale 키를 생성했다고 단정하지 않음.
- `spt-mods-main`의 독립 7개 모드(DSR1, FAMAS, KSG12, L85A2, M1014, Striker12, Type64)와 Massivesoft Core·개별 20개 하위 모드의 코드 구조 조사. 원본 C#에서 발견한 이탈리아어 경고·로그 메시지는 게임 UI가 아닌 BepInEx/서버 로그이므로 번역 대상으로 임의 선언하지 않음. 필요한 실제 영어 `db`·`subs` 항목 미동봉; 패키지 설치 동작은 범위 미확정. 하위 모드 배포본 원본이 있어야 추가 처리 가능.

## 2. 이번 구현 파일

| 경로 | 상태 |
|---|---|
| `translations/93R Migration.json` | 기존 30행·`mod_id`·버전 유지, `Auto 9` 글로벌 로케일 1행 추가 |
| `translations/Vini's M1873 Trapdoor.json` | 신규 프로필, 아이템 12행 + `Standard` 1행 |
| `translations/Steyr TMP & SPP.json` | 신규 프로필, 아이템 36행 |
| `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md` | 2026-11-30 작업 버전·경로·미검증 사항 기록 |
| `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv` | 원본 ZIP SHA-256·버전·프로필·확인일 3건 대응 |
| `note/번역지원모드목록.md` | `build/build_supported_mods.py`에서 새 메타데이터로 자동 생성 |
| `docs/records/work-history/20261130_93R_M1873_Steyr_R001/` | 초기 baseline, 원본 ZIP 후보 inventory, 4개 미완료 schema 2 인계, 이 기록 및 검증 보고 |

`src/` 및 `server-src/`의 실행 코드는 수정하지 않음. `note/update.md`는 실제 공개 배포 전후 차이가 확정되지 않았으므로 자동 수정하지 않음. docs 현행 규칙 개정 필요 없음.

## 3. 원본 역대조·검증 요약

- 실제 원본 JSON `locales.en` 필드에 대한 아이템 번역 **10종/30행 + 4종/12행 + 12종/36행 = 26종/78행** 키·영문 원문 정확 일치 확인.
- 신규 프리셋 locale: 93R 1행 원본 `Mod.cs` en transformer, M1873 1행 `db/CustomLocales/en.json` 실제 키 일치 확인. 총 이번 추가 **50행** (93R 1 + M1873 13 + Steyr 36). 93R의 기존 30행 유지.
- 새/변경 프로필 3건의 내부 중복 키 및 나머지 모든 번역 프로필의 locale 키 충돌 없음. 수동 영문 병기·아이템 설명 머리말·모드 출처 삽입 없음. 다른 프로필 수정 없음.
- 버전 기록 3개 프로필의 JSON↔CSV↔원본 ZIP SHA256↔대장 일치, 불일치 0, 미확인 버전 0. 버전 증명은 게임 호환/표시 적용 증명이 아님.
- `python -B build/validate_translations.py` 통과: 164 profiles. `python -B build/build_supported_mods.py` 재생성 성공: 260 lines. `python -B build/verify_release.py source` 통과. `python -B docs/tools/verify_workflow.py documents` 통과.
- 별도 독립 Python 대조에서 이번 대상 78개 필드와 두 프리셋 원문, 3개 프로필 버전 근거 일치. 원본 4 ZIP 후보 inventory 생성(93R 1312, M1873 219, Steyr 703, 통합 저장소 1205개 보수적 후보). 이 후보 수는 미번역 수가 아님.
- `verify_workflow.py prepare`로 schema 2 인계 4건 생성. `--require-complete`는 아직 blocked 후보/미검토 파일/미실시 단계로 **실패**하며 완성 판정하지 않음. 이 미분류 상태를 허위로 reviewed·non_target로 채우지 않음.
- .NET CLI (`dotnet`)가 이 실행 환경에 없어 C# 실제 컴파일과 RuntimeContracts 실행 **미실시**. 사용자 설치본 SPT 서버 원본·한국어 병합 로케일, 실제 게임, 프리셋·상인 화면·언어 전환·기능 보존 실행 증거 **없음**.

## 4. 이후 검증 및 보류

1. WTT CommonLib 실제 설치 버전과 서버 언어 병합 결과: `kr`, `kr-en`, `en`에서 각 키의 raw/final 값을 캡처하고, 예상값과 대조. 특히 93R 영어 단독 프리셋의 `seed_missing` 시 미설치 상태 처리와 M1873 `Standard` 한국어 fallback 확인.
2. 원본 독립 모드와 Massivesoft 모드의 실제 배포 `db/CustomItems`, `db/CustomLocales`, `subs`를 확보한 뒤 7+20 하위 모드별 아이템/프리셋/팝업 출력 전수 조사. 현재 소스만으로는 정확한 영어 원문, 프리셋 매핑, 본문 번역을 확정 못함.
3. 각 inventory 후보를 기능·비대상·원문 유지·번역·미확인으로 전수 검토하고 schema 2 인계를 보완. 정적 구현 연결이 보이는 일부 키만으로 완전 통과를 주장하지 않음.
4. 빌드 가능한 환경에서 소스 프로젝트 빌드 및 RuntimeContracts를 실행하고, 사용자 실제 SPT 4.1.6에서 각 무기·아이템·프리셋 표시와 이전 기능 회귀 검사.
