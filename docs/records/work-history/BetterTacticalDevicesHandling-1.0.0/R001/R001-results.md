# Better Tactical Devices Handling 1.0.0 — R001 결과 / 검증 범위

사용자 제공 원본의 `Client/Plugin.cs` F12 등록부와 공용 Configuration Manager 로더의 GUID·section/key 매칭을 대조하고, `config-ui/com.dmnv.bettertacticaldeviceshandling.json`에 설정 3개·카테고리 3개를 추가했습니다.

- R001 변경 파일: config-ui/com.dmnv.bettertacticaldeviceshandling.json; docs/records/versioning/번역_원본모드_버전관리대장_20261023.md; docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv; note/번역지원모드목록.md (재생성될 경우).
- 작업 기록: docs/records/work-history/BetterTacticalDevicesHandling-1.0.0/R001/ (계획·UI 초안·원본 목록·진행 중 인계).
- 참조 원본 보관: docs/reference-data/BetterTacticalDevicesHandling-1.0.0/BetterTacticalDevicesHandling-master.zip.
- **번역 실제 로딩 구분:** F12 profile = 데이터 작성 및 공용 로더 경로 정적 확인; Wheel/Inspect = 번역 초안만 작성, 애드온 훅과 활성 translations profile **없음**.
- 사용자가 제공한 레이드 스크린샷은 R001 전 상태의 영어 표시 증거이지 이 회차 수정 후 한글 적용의 근거가 아님.
- R002 전용 UI 구현 및 실제 컴파일·인게임 검증이 남아 있습니다. schema 2 인계 기록의 미완료 항목은 그대로 유지합니다.

## 재현·역대조 체크

- 독립 검증: `python -B docs/tools/test_btdh_r001.py` → PASS. 사용자 원본 `Client/Plugin.cs`의 설정 key·section·description 3개는 결합된 C# 원문과 정확히 일치함. `Client/Wheel/WheelTile.cs`의 `action.Title`/`action.Footer`, `Client/Inspect/InspectPanel.cs`의 `ChipTitle` 실제 소비 코드 재확인. UI 20개 원문은 **번역안으로만** 보존됨.
- `python -B build/validate_translations.py` → PASS: 기존 155개 번역 프로필. 신규 전용 `translations` 프로필 **없음**. 이 검사는 F12 실제 렌더링을 확인하지 않음.
- `python -B build/verify_release.py source` → PASS: source/F12 정적 사전 검사. 실제 C# 빌드가 아님.
- `python -B build/check_csharp_delimiters.py` → PASS: 소스 구문 사전 검사. C# 컴파일 결과가 아님.
- `python -B docs/tools/verify_workflow.py documents` → PASS: GPT 문서 배치 검사. 문서 전문 해석이나 게임 적용의 검증이 아님.
- `python -B build/build_supported_mods.py` → PASS: 지원 목록을 재생성하여 신규 항목을 **F12만 지원**하는 범위로 표시. `build/build_supported_mods.py`의 GUID 매핑을 추가했으며 이는 번역 로더·게임 내부 상태에 영향을 주지 않는 문서 메타데이터임.
- schema 2 후보 인계: R001은 진행 중이며 정적·실게임 전체 완료 검사 대상 아님. 미완성 후보는 `blocked`/`pending`으로 두고, 완료인 것처럼 상태를 올리지 않음.
- 실제 C# 빌드/런타임 계약 테스트/게임 조작/한글 폰트/언어 왕복: **미실시**.

## 문서 변경 기록

- `docs/AGENTS.md` 및 현행 번역 프롬프트/매뉴얼: 변경 없음(이번 원본 전용 데이터·설계만 추가, 범용 규칙 변경 없음).
- `docs/records/work-history/BetterTacticalDevicesHandling-1.0.0/R001/`: 신규 계획·증거·초안·인계.
- `docs/records/versioning/`: 모드 원본 `1.0.0` 증거와 신규 F12 경로 기록.
- `note/번역지원모드목록.md`: 신규 모드를 F12 전용으로 정확하게 재생성.
- `note/README.md`: 변경 없음(기존 설치 방식에 변경 없음).
- `note/update.md`: 변경 없음(한 모드의 1회차 부분 구현이며 공개 완료 기능/배포 버전을 아직 선언하지 않음).
- `src/`, `server-src/`, `translations/`, `native-locales/`: 변경 없음. 이번 결과물은 게임 내 휠·검사 창의 영어 문제를 아직 해결하지 못함.
