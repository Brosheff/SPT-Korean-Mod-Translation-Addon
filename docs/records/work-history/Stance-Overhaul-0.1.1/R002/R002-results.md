# Stance Overhaul 0.1.1 — R002 실제 구현·검사·인계

## A. 기준·발견한 문제와 근본 원인
- 최신 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Stance-Overhaul-0.1.1-R001-Source.zip` (1037개 파일), 원본 `spt-stance-overhaul-0.1.1.zip` SHA-256 `34dd617001f9d4e4c5b028912a9a17318ca96292df46888e5eec78e5f9fb1e5d`.
- 원본 `src/Plugin.cs`의 MOD_GUID `com.fontaine.spt-stance-overhaul`, MOD_VERSION `0.1.1`; 원본 `src/PluginConfig.cs`는 `9. Active Aim.` 27개, `10. High Ready.` 26개를 `Config.Bind`로 등록함.
- 이전 0.0.2 F12 번역 53개는 **구버전 분류 `7. Active Aim` 및 `8. High Ready`를 사용**하여 현행 GUID+section+key 매칭에서 빠지는 근본 문제 확인. 이번 회차 전체 53개를 0.1.1의 정확한 section/source와 연결.
- 추가 의미 결함 1개: `Active Aim Stamina Rate`의 원문은 drain(소모)인데 기존 번역 이름은 `회복률`. `소모 속도`로 정정. 0.1.1의 `Active Aim Keybind` 영어 원문에 기본키 미지정과 자세 선택 휠 내용이 추가됐으나 이전 한국어 설명에는 없었음. 변경된 원문 전체를 정확히 등록하고 한국어 설명을 보완.
- **원본 자체의 모순:** `Active Aim Keybind` 설명에 `Unbound By Default`라고 쓰여 있지만 같은 원본 소스의 `new KeyboardShortcut(KeyCode.Mouse3)`가 기본값. 원문 충실 번역에 따라 원래 문구를 반영하되, 설명의 사실 여부는 별도 미확인/상충으로 기록함. 원본 플러그인 동작을 수정하지 않았으며 게임에서 기본 단축키는 시험하지 못함.

## B-0/B-3. 출력 경로·구현 변경
- 공급원: `Plugin.Awake` → `PluginConfig.InitConfigBindings(Config)` → 각각 53개의 `Config.Bind(section,key,default,ConfigDescription)`.
- 출력 경로: `BepInEx.ConfigurationManager`의 설정 표시 객체가 category/DispName/Description을 제공 → 애드온 `ConfigurationManagerHooks.AfterBuildSettingList`·`InspectSetting` → `ConfigManagerProfiles.Resolve`가 정확한 GUID, section, key, source_display_name, source_description을 비교해 화면용 문자열 선택. `kr`,`kr-en` 한국어, `en` 원문(코드상 예상, 실제 화면 미확인).
- 0.1.1 분류 `9. Active Aim.`/`10. High Ready.`에 맞춰 두 분류와 기존 F12 53행의 section/source 갱신. `config-ui/com.fontaine.spt-stance-overhaul.json`만 번역 구현 변경.
- 이번 53행 중 기존 한국어 이름·설명 47행은 그대로 보존; 6행은 의미/원문 추가/문체 이유로 보완(`Active Aim Keybind, Active Aim Stamina Rate, Active Aim Transition From: Idle, Active Aim Transition To: Idle, High Ready Transition From: Idle, High Ready Transition To: Idle`). 전체 53개 원문 기준 등록, 새 키 0개.
- 원본에 설명이 있는 설정 21개, 설명이 빈 설정 32개. 비어 있는 원본 설명에 임의 설명을 만들지 않음.
- 저장용 `ConfigDefinition`, KeyCode, float/bool 기본값, 숫자 범위, 내부 스탠스 ID, 원본 모드 소스/DLL, 애드온 C# 공통 훅과 다른 모드 프로필은 변경하지 않음.
- R001 77행·9개 분류 완전 보존. R002 53행·2개 분류 신규 정합. 현행 250개 중 정확한 정적 0.1.1 `section+key+source` 연결 **130개**, 아직 120개 보류. 나머지 기존 구버전 번역 111행은 후속 R003/R004를 위해 변경 없이 보존함.

## B-4. 규칙·의미·보존 검토
- 설정명·설명·분류는 F12 일반 텍스트 규칙(원문 자동 병기 없음). `source_display_name`/`source_description`은 원본 그대로. `translation`은 한국어 본문만. `values: []`로 원본 저장값 보존.
- Active Aim의 drain과 High Ready의 regenerate는 별개 용어로 직접 확인. Idle From/To의 전환 방향/이전·다음 자세 없음 의미를 보존하면서 한국어 조사 4건을 정리함.
- Source 설명과 코드 기본값의 상충은 런타임에서 해결하거나 플러그인 값 변경으로 덮지 않음. 게임 UI의 실제 값을 확인하지 못한 상태에서 입력 동작 성공을 단정하지 않음.
- 개별 항목 원문·한국어·판정 기록: `R002-f12-audit.csv` 53행. 사전 코드 명세: `R002-design.md`.

## 변경 파일, docs 및 note
- 기존 파일 변경 3개: `config-ui/com.fontaine.spt-stance-overhaul.json`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`, `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`. 기존 파일 삭제 0개.
- 새 `docs/records/work-history/Stance-Overhaul-0.1.1/R002/`에 기준선, 감사표, 결과, 검증 로그, 인계·inventory. `docs/tools/test_stance_overhaul_011_r002.py` 전용 정적/보존 검사 추가.
- `docs/AGENTS.md` 등 전문 지침, `note/README.md`, `note/update.md`는 지침/설치/최종 공개본 변경이 없는 개발 회차이므로 미수정. `build/build_supported_mods.py` 재생성 후 `note/번역지원모드목록.md`는 기존과 바이트 동일, 0.1.1 표시 유지.
- 버전 JSON `mod_version=0.1.1`, 버전 관리 대장·근거 CSV에 `R001~R002 130/250`과 런타임 미확인 기록을 동기화. 출처·확인일·SHA 보존.

## 실제 수행한 검사 결과
- `docs/tools/test_stance_overhaul_011_r002.py --previous <R001 누적 ZIP>`: **통과** — 53개 원본 source·2개 분류·6개 한국어 보완, 첫 77개 데이터 무변경, 나머지 111개 미이관 데이터 무변경, 정확한 130/250 매칭, version JSON/대장/CSV 일치 확인.
- `build/validate_translations.py`: **통과**, 전체 기존 번역 153프로필(정적 자료 검증).
- `build/verify_release.py source`: **통과**(실제 C# 컴파일 아님).
- `docs/tools/verify_workflow.py documents`: **통과**.
- Improved Tab UI R001/R002/R003 회귀 검사: 초기 명령에서 `--original` 인수가 없어 CLI 사용 오류(exit 2)가 났음. **동일 현재 누적본에 원본 ZIP을 지정해 각각 다시 실행하니 모두 통과**. 이 사용 오류는 코드/데이터 버그가 아님.
- Scope Handjob R001 전용 검사: **통과**.
- R001 역사적 검사 스크립트는 '77개만 이관됨'을 고정한 스냅샷용이며 R002 누적본에는 동일 종료 수량이 아님. 본 회차 R002 검사에서 **R001 전체 77개·기존 9분류의 바이트 수준 보존**을 검사함.
- 보고·개별 로그: `R002-validation.txt`; 엄격 전수 완료는 **보류 120개와 고유 UI·런타임 증거 미확인 때문에 선언하지 않음**.
- C# 실제 컴파일 및 RuntimeContracts .NET 실행: **미실시**(.NET 도구체인 없음). SPT 4.1.6 게임과 ConfigurationManager 화면·언어 변경·기능/단축키 검증: **미실시**. 배포 ZIP 제작 및 설치 비교 검증: **미실시**(소스 ZIP만 인계).

## 다음 작업·완료 조건
- R003: Low Ready/Short-Stocking 50개. R004: Patrol/Left Shoulder/Pistol/Wheel F12 70개. R005: 자체 전술 자세 선택 휠 UI; R006: 원본 전체 문자열 후보 및 기능 회귀 재감사.
- 총 **130/250 F12 정적 번역 연결**, **120개 미이관**, 자체 UI 미구현, 게임 미검증. 전체 모드 번역 완료/게임 내 정상 적용을 주장하지 않음.
- R002 schema-2 후보 inventory 674건은 부분 회차 인계의 ID 완전성을 유지하고, 아직 개별 번역 후보로 분류·연결되지 않은 후보는 blocked/pending으로 남김. 이는 이번 F12 53개 개별 감사표와 별개임.
