# Nicotine 0.1.2 — R002 F12 한글화 실제 작업 결과

## 원본·규칙 확인과 원인
- 입력 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Nicotine-0.1.2-R001-Source.zip`; 번역 대상: `nicotine_spt-0.1.2.zip`.
- 현재 지침: `docs/AGENTS.md` 진입점과 현행 번역·형식·검증·인계·배포 문서 전부 재대조. 과거 작업 기록을 현재 규칙 대신 사용하지 않음.
- 원본 `src/Nicotine.Client/NicotinePlugin.cs`에서 `Config.Bind("General",...)` 설정 네 개의 공급원·최종 설명을 확인. 네 번째 설정의 설명은 C# 문자열 세 개가 결합되어 실제 화면에는 하나의 설명으로 전달됨.
- R001에서는 Nicotine 알림만 추가되어 F12 전용 프로필이 존재하지 않았음. 기존 애드온은 `ConfigManagerProfiles`와 F12 훅을 통해 GUID/분류/키/영어 원문 검증 후 화면용 텍스트를 대체할 수 있음. 공통 훅의 기능 변경은 불필요.

## 수정 파일·보존 조건
1. `config-ui/com.nicotine.client.json` 신규: GUID `com.nicotine.client`, 버전 `0.1.2`, 분류 `General`→`일반`, F12 설정 `Enabled`, `Notifications`, `Smoke info`, `Look down while smoking` 네 개의 표시명·설명을 원문 보호 조건과 함께 한글화. 내부 키, 섹션, 불리언 및 설정값 변경 없음.
2. `build/build_supported_mods.py`에 `com.nicotine.client|Nicotine` 등록. 신규 F12 프로필은 있었으나 기존 지원 목록 생성기에서 신규 GUID 명칭을 인식하지 못하던 문제를 해결.
3. `config-ui/README.md`의 지원 프로필 통계 현행화; `note/번역지원모드목록.md` 생성기에 따라 재생성(알림·오류, F12 설정으로 표기).
4. `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md` 및 `번역_원본모드_버전_근거목록_20261023.csv`에 F12 원본 버전 근거 추가.
5. 원본 증거 파일 `docs/reference-data/Nicotine-0.1.2/NicotinePlugin.cs`, R002 분석·원문별 의미 검토·인벤토리/기준 해시·schema 2 인계 문서 및 `docs/tools/test_20261126_nicotine_r002.py` 추가.
- R001의 `src/DisplayHooks.cs`, `translations/Nicotine.json` 및 원본 Nicotine 모드의 실행 코드는 수정하지 않음. `note/update.md`는 새 릴리스 선언이 없어 변경하지 않음.

## 시험·검증 성격
- R002 검사는 원본 C#과 JSON 4개 항목, 분류 및 소스 설명 결합 결과, 출처·버전, 기존 F12 공통 훅 참조 및 음성 입력, R001 알림 보존을 정적으로 대조함.
- 기존 R001 전용 알림 검사, 번역 JSON 전체 검사, 배포용 소스 검사, docs 구조 검사, schema 2 인계 검사를 함께 수행함. 실제 출력은 별도 기록인 `static-checks.txt`에 남김.
- 현재 실행환경에는 `dotnet`, `msbuild`, 실제 SPT/Unity 클라이언트가 없으며 C# 컴파일·게임 실행·설정 변경/언어 전환 관찰을 수행하지 못함. 정적 검사만으로 인게임 적용 성공을 선언하지 않음.
- 전체 원본 후보 중 311개는 추후 서버 동적 설명·기타 경로/제외 판정의 증거 보강이 필요해 인계에서 보류. 이 숫자를 곧바로 미번역 UI 311개로 해석하지 않음.

## 후속 잔여 작업
- R003: Nicotine 서버가 기존 담배 아이템 설명에 붙이는 영문 문단을 기존 번역을 손상하지 않고 처리, 실행 순서·중복 처리 검증.
- R004: 전체 후보 원본 역대조, 남은 `No lighter` 실패 콜백 표시 경로 검증, 회귀·배포 문서 동기화, 가능한 환경에서 실제 빌드 및 게임 테스트.
