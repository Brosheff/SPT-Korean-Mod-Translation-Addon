# Beretta 93R Raffica 1.1.3 — R001 원본·표시·한글화 검수

## A. 기준 / 범위
- 사용자 요청: 기존 R003 GEN-12 누적 애드온에 93R 광학장비 장착판 **2종·6필드만** 우선 적용. R002 프리셋·상인 추가 검수는 보류. 원본 모드와 게임 로직 수정 금지.
- 애드온 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SocomMSGAGen12-1.1.1-R003-Source.zip`.
- 원본: `93R-Migration-r4-1-6.zip`, SHA256 `8e536ca998d29ddfcf7fb5e67ad94d17261b6f8ba853749ca3b939531b1613ba`, 원본 `93r-migration/Metadata.cs` `Version=new("1.1.3")`, GUID `com.zincropes.beretta93r`, SPT `~4.1.6`, WTT `~3.0.6`.
- 기존 프로필: `translations/93R Migration.json` / `mod_id=source3.93r_migration` / 기존 `mod_version=1.1.2` / 기존 8종·24행.
- 적용 프로필 버전: **1.1.3**. 사이트 최신 버전 및 인게임 검증 버전을 증명하는 자료로 사용하지 않음.
- 현행 지침 확인: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, 문서 갱신 지침 및 배포 폴더 규칙.

## B-0. 코드 편집 명세 / 원본 기능 보존
- 원본 `93r-migration/Mod.cs::Beretta93RPreload.OnLoadAsync`: `TemplateTable`에서 기존 ID 등록 상태 확인 → `wttCommon.CustomItemServiceExtended.CreateCustomItems(assembly)` 실행. JSON은 `db/CustomItems/templates.json`이며 10종 정의.
- WTT CommonLib 3.0.6 `ItemRegistrationHelper.AddToLocaleDbs` 규칙: `locales.en.name/shortName/description` → `<newId> Name` / `<newId> ShortName` / `<newId> Description`. 한국어 언어 데이터가 없는 항목은 영어 원문 fallback.
- 애드온 클라이언트: `src/AddonBridge.cs::AfterMerge` → `src/ClientLocaleModOverlay.cs::Apply`, `src/LocaleDisplayRules.cs::Resolve/Select`. 기존 프로필의 `channels.locale`에서 키와 정확한 원문을 선택. Name은 `item_name`, Description은 `item_description` 자동 표시 규칙 적용; `kr` 및 `kr-en`만 한국어로 선택. `EditableProfiles.Translate` 일반 small_ui 경로는 이번 대상에 사용하지 않음.
- 편집: `translations/93R Migration.json`의 `locale` 6행 추가·`mod_version` 갱신. 등록부·콜백·그 외 C# 수정 없음. 지연 생성/갱신/해제: 공용 locale 병합 후 처리의 기존 경로 유지, 재진입·실게임 언어 전환 미시험.
- 보존 조건: 원본 `Mod.cs`의 93R 광학장비 슬롯·트레이더 목록/가격·조준경 `Filter`·메서드 실행 순서와 원본 ZIP 불변. 한국어 적용 실패/그 외 언어는 원본을 보존. 바닐라 및 다른 모드의 번역은 변경하지 않음.

## B-1/B-2. 원문 공급·후처리
- 신규 아이템 **3293f0a8287d4ab48682b517**, **727645411b11fbde71515ecb**의 원문은 `db/CustomItems/templates.json` 내부 `locales.en`에 존재하며 다른 언어 항목은 없음. 동일 키에 대한 별도 등록 함수·후처리 변경은 조사한 본문에서 미발견.
- `Beretta93RPreload`는 WTT `CreateCustomItems`를 호출한다. 코드 기준 최종 영어 원문은 신규 번역 행의 `source`와 동일. 실제 사용자 서버의 raw locale 스냅샷 없음 → 실제 최종 영어 및 프로필 선택은 미확인.
- `Mod.cs::RegisterPresetLocale`은 **별도 프리셋 ID** `65f6ebe432bcdc33bef6bc13`에 `Auto 9`를 넣으며 신규 장착판의 `Name`/`Description` 값을 건드리지 않음.

## B-3. 공급원↔출력 경로 양방향 검토
| 경로 | 공급원 조사 | 출력 경로 조사 | 회차 판정 |
|---|---|---|---|
| 93R 장착판 2종 이름·약칭·설명 | `templates.json` 2 IDs × 3 locale strings | WTT `CreateCustomItems()` → SPT Global locale → `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply` → 아이템 정보 UI | 6행 번역 입력·정적 연결 대조, 게임 미검증 |
| `Auto 9` 프리셋 | `Mod.cs::RegisterPresetLocale`, `db/presets.json` | `LocaleTable.Global["en"]` transformer 및 프리셋 표시 소비 | R002 사용 여부·최종 로케일 검증 보류 |
| 런타임 로그·예외·필터 | `Mod.cs`, `TraderIntegration.cs` 등 | 로더 진단·게임 로직·내부 ID | R001 비대상; 2회차 전체 검수에서 재평가 |

## B-4. 규칙별 검토
- Name: `93R SM M9/SM 220-239` 모델 코드 유지, 일반명사 `Optic Plate`는 `조준경 장착판`으로 번역. 기존 Name 영어 자동병기는 번역 본문에 수동 기입하지 않음.
- ShortName: `93R SM M9` 및 `93R SM220`을 모델 식별 약칭으로 원문 유지. 이는 의도된 영문 유지 2건이며 미번역 실패 수에 산입하지 않음.
- Description: `A Beretta 93R...`의 마운트 계열·ACRO 지원 범위와 `proven`의 검증된 의미를 유지한 존칭체. `SM M9`와 `SM 220-239` 호환성을 서로 섞지 않음. 원문에 없는 장착성능·가격·지원 사격 모드 추가 없음.
- 아이템명·설명 자동 원문/모드명 표시는 `LocaleDisplayRules`의 기존 로직을 사용하고 번역문에 수동 병기하지 않음. 실제 최종 화면은 미검증.
- `source` 영문은 원본 로케일과 동일하게 유지. `match_mode=item_decorated`는 기존 프로필의 모드 선택을 유지. 내부 Filter/ID/원본 기능은 무수정.

## C. 검토 수와 보류
- 원본 10종×3=30개 영어 필드. 기존 8종×3=24개는 원문 일치·그대로 보존; 신규 2종×3=6개는 이름 2개/설명 2개 한국어, 모델 약칭 2개 원문 유지.
- R002 보류: 2개 프리셋의 실제 로케일 소비, `Auto 9` 별도 transformer와 표시, 피스키퍼 판매 10개 구성의 런타임 등록 및 93R 슬롯/조준경 호환성 게임 검증.
- C# 빌드·SPT 4.1.6 서버 실행·게임 아이템 표시·기능·모의 설치 검증은 이번 회차 미실시. `--require-complete`를 전체 완료로 보고하지 않음.

## D. 문서·배포 영향
- 현행 지침/Prompt: 변경 없음(규칙 변경 아님).
- 번역 데이터와 버전 기록 대장·CSV: 변경.
- `note/번역지원모드목록.md`: 빌드 도구로 현재 프로필 버전 반영.
- `note/update.md` 공개 배포 노트: 동일 v1.0.7의 개발 단계이므로 변경하지 않음.
- `note/README.md`: 설치 구조·필수 애드온 의존성 변경 없음.
- 다음 회차 시작: 이 누적 ZIP + 원본 1.1.3 ZIP + R001 기록.

## 실제 수정 파일·내용 및 회귀 기준
- `translations/93R Migration.json`: mod_version 1.1.2→1.1.3, 위 두 장착판의 원본 ID에 연결된 이름·약칭·설명 6행 신규 추가. 기존 24행은 수정·삭제하지 않음.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md` / `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 최신 사용자 원본 1.1.3의 코드 버전과 ZIP 해시·검증 단계로 갱신.
- `note/번역지원모드목록.md`: 공식 빌드 지원목록 생성기로 93R 1.1.3 표기 반영. 다른 모드의 번역 행은 변경 금지.
- `docs/tools/test_20261129_beretta93r_r001.py`: 사용자 원본 10종의 전체 locale ID·영문 원문, 기존 24행 보존, 11개 의도적 오류 시험으로 정적 검증.
- 원본 C#·JSON 증거 복사본은 `docs/reference-data/Beretta93R-1.1.3/R001/`에 보존하며 원본 ZIP은 수정하지 않음.
