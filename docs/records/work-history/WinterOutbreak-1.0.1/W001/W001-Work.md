# Winter Outbreak 1.0.1 — W001 작업 기록

## 기준 및 변경

- 기준 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-TushonkaTerritories-R003-Source.zip` (입력 원본 직접 해제).
- 모드 원본: 사용자 `WinterOutbreak-1.0.1.zip` / `docs/reference-data/WinterOutbreak-1.0.1/WinterOutbreak-1.0.1.zip` / `WinterOutbreakPlugin.PluginVersion = 1.0.1` / GUID `com.harmonyzt.winteroutbreak`.
- 원본 소스에는 83개 파일(77 C# 포함), ZIP에는 디렉터리를 포함해 89개 항목입니다. F12 설정 44개와 7개 분류, enum 2개 표시값을 확인했습니다.
- 신규 데이터 `config-ui/com.harmonyzt.winteroutbreak.json`의 `entries` 44개는 각 설정명과 설명을 모두 번역하고, `categories` 7개 및 `Snow Quality`의 High/Low 표시값 2개를 번역했습니다.
- 변경된 `build/build_supported_mods.py`는 `com.harmonyzt.winteroutbreak`를 F12 전용 지원 모드로 명시합니다. 다른 GUID 매핑을 바꾸지 않았습니다.
- 갱신: `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`, `note/번역지원모드목록.md`.
- 원본 모드 코드, 시스템 F12/설정 로더 C#, 기존 번역 JSON, 다른 모드의 GUID/기본값, 업데이트 노트 `note/update.md`는 변경하지 않았습니다.

## 범위 구분

- W001 구현 범위: 일반 F12 설정과 선택값만. 원본의 레이드 알림 6개 호출/동적 입력 및 상태 효과 5개 이름은 W002·W003에서 조사/적용.
- 자동 문자열 후보 `inventory.json`은 전체 모드의 코드·로그·에셋 이름도 추출하므로 W001의 번역 누락 수로 해석하지 않습니다. Handoff 후보를 삭제·미확인에서 완료로 변경하지 않았습니다.
- 저장 키 `section`/`key`, ConfigEntry 기본값, enum 내부 High/Low 및 값 이전 로직은 원본 소스에서 한 글자도 변경하지 않았습니다.
- 한글화 프로필은 애드온 재실행 후 읽히는 것이 전제이며, 작성만으로 게임 내 실제 로드를 확인하지 않았습니다.

## B-0/B-3/B-4 및 조사 범위

- [W001-B0-B3-Display-Routes.md](W001-B0-B3-Display-Routes.md) 참조.
- 설정별 원문·번역·기본값·파일·라인은 [W001-F12-Audit.csv](W001-F12-Audit.csv) 참조.
- 전수 조사 중 W001 밖의 경로에 해당하는 후보를 임의로 비대상 처리하지 않았습니다.

## 문서 갱신 F 절

- 현행 공통 작업 지침/번역 Prompt: 변경 없음(기존 규칙 준수).
- `docs/records/work-history/WinterOutbreak-1.0.1/W001/`: 작업·인계 기록과 테스트 근거 추가.
- 버전 대장·근거 CSV: 사용자 제공 모드 1.0.1의 플러그인 선언 및 원본 SHA-256 신규 등록.
- `note/번역지원모드목록.md`: F12만 번역하는 모드에 Winter Outbreak 1.0.1 추가.
- `note/update.md`: 현행 v1.0.7 중간 W001 회차이므로 배포 변경점과 섞지 않고 미수정.
- `note/README.md`: 설치 방식·필수 의존성 변경 없으므로 미수정.
- 실제 빌드/인게임 게임 실행 및 설치 패키지: 실시하지 않음.
