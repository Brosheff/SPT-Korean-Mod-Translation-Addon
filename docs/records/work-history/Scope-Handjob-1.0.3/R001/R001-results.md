# Scope Handjob 1.0.3 — R001 검증 및 인계 보고

## 변경의 실제 범위
- 기준 원본: `Scope-Handjob-1.0.3.zip` SHA-256 `3505b5394aefd8dbd3758ea648561a3f11611e6ad8adfa438954966453301c64`.
- 기존 누적 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R004-Source.zip`.
- 이번 R001 작업: `config-ui/scopehandjob.spt416.json` F12 16개 각 영어 원문/한국어 표시명/한국어 설명, 분류 4개. 설정 내부 키/범위/기본값을 변경하지 않음.
- 정적 원문 검증: `docs/tools/test_scope_handjob_103_r001.py`가 원본 `Settings.cs`의 `Config.Bind`에서 실제 section, key, ConfigDescription 원문을 재구성하고 등록 JSON의 모든 16개 행과 대조. `Lens Cover Speed`(2.5), `Shake Strength`(1)의 문자열 결합식을 포함.
- 버전 근거는 `Plugin.cs`와 `ScopeHandjob.csproj`의 1.0.3 직접 대조이며, CSV/대장/신규 프로필의 1개 대상 모두 일치.
- 원본 F12 표시와 로더 연결 조사: `docs/records/work-history/Scope-Handjob-1.0.3/R001/review.md` 참고.
- 추가 애드온 C# 훅/공통 로더 변경 없음. 기존 1008개 파일 삭제 없음.

## R001 변경 파일 (기존 누적본과 실제 비교)
- `build/build_supported_mods.py`: 수정
- `config-ui/scopehandjob.spt416.json`: 신규
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 수정
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: 수정
- `docs/records/work-history/Scope-Handjob-1.0.3/R001/baseline.json`: 신규
- `docs/records/work-history/Scope-Handjob-1.0.3/R001/inventory.json`: 신규
- `docs/records/work-history/Scope-Handjob-1.0.3/R001/review.md`: 신규
- `docs/reference-data/Scope-Handjob-1.0.3/Plugin.cs`: 신규
- `docs/reference-data/Scope-Handjob-1.0.3/README.md`: 신규
- `docs/reference-data/Scope-Handjob-1.0.3/ScopeHandjob.csproj`: 신규
- `docs/reference-data/Scope-Handjob-1.0.3/Settings.cs`: 신규
- `docs/tools/test_scope_handjob_103_r001.py`: 신규
- `note/번역지원모드목록.md`: 수정

## 이번 회차에서 실제 실행한 검사
- `python -B docs/tools/test_scope_handjob_103_r001.py --original /mnt/data/Scope-Handjob-1.0.3.zip` : PASS (원본 ZIP/참조 데이터/설정 16개/카테고리 4개/로더 경로/근거/지원 목록)
- `python -B build/validate_translations.py` : PASS (전체 번역 데이터 검증)
- `python -B build/verify_release.py source` : PASS (코드·F12 정적 검사)
- `python -B docs/tools/verify_workflow.py documents` : PASS (docs 구조)
- `python -B build/verify_quartermaster_contracts.py` : PASS (기존 계약 정적 검사)
- `python -B docs/tools/test_improved_tab_r001.py --original /mnt/data/Improved-Tab-UI-1.0.0.zip` : PASS (기존 F12)
- `python -B docs/tools/test_improved_tab_r002.py --original /mnt/data/Improved-Tab-UI-1.0.0.zip` : PASS (기존 동적 설정)
- `python -B docs/tools/test_improved_tab_r003.py --original /mnt/data/Improved-Tab-UI-1.0.0.zip` : PASS (기존 UI)
- 인계 `--require-complete`는 R002 전체 후보 판정 이전이므로 완료를 주장하지 않음.

## 보류 및 검증 한계
- 총 원본 파일 23개에서 자동 추출된 문자열 발생 후보 1103건은 전부 사용자 표시 문자열이 아님. R001은 `Settings.cs` 실제 F12 공급원 16개와 4개 카테고리까지만 구현·정적 확인했으며, R002가 나머지 소스 후보·표시 경로를 역감사할 차례.
- 현재 이 환경에서 .NET/PowerShell/C# 실제 컴파일 및 SPT 인게임 실행을 수행하지 못함. 따라서 C# 로더 계약 실행·실제 F12 한국어 표시·kr-en/영어 복귀·기존 기능 보존은 미검증.
- `Lens Cover Speed`의 런타임 영어 설명은 문화권별 실수 표기가 달라질 수 있음. 코드상의 `.ToString()`에 따라 `2,5`가 되면 영어 설명 원문 가드가 불일치할 수 있으며, 게임 환경 관찰 없이 대응했다고 주장하지 않음.
- `docs` schema-2 인계는 원본 후보 집합을 보존하되 미분류 1103건을 `blocked` 처리하고 완료로 위장하지 않음.
- 소스 ZIP은 빌드된 설치용 아카이브가 아님.
