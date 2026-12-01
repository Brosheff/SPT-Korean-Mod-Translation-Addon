# Improved Tab UI 1.0.0 R001 — 고정 F12 번역 구현·검증 기록

## 범위 및 변경 근거
- 입력 누적 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-RoN-Shields-0.5.0-R004-Source.zip`.
- 이번 모드 원본: `Improved-Tab-UI-1.0.0.zip` (SHA-256: `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`).
- 실제 버전 출처: 원본 `Improved-Tab-UI-1.0.0/Client/Plugin.cs`의 `PluginGuid=com.hj.improvedtabui`, `PluginVersion=1.0.0` 및 원본 아카이브 이름.
- 작업 전 조사·출력 경로·B-0/B-3/B-4 규칙 대조: `R001-plan-and-source-routes.md`. 기존 애드온 `src/ConfigManagerProfiles.cs`와 `src/ConfigurationManagerHooks.cs`가 정확한 GUID·section·key·source 표시값으로 매칭한 뒤 표시 필드만 대체하는 경로를 확인함. 이는 **정적 코드 근거**이며 실제 게임 내 실행 증거가 아님.
- **R001 변경 파일: config-ui/com.hj.improvedtabui.json; build/build_supported_mods.py.** 전자는 신규 고정 F12 번역 프로필이고 후자는 자동 지원 모드 목록 생성에서 해당 GUID 이름을 명시적으로 인식시키는 데이터 매핑임.

## 구현 및 문서 변경
1. `config-ui/com.hj.improvedtabui.json`: 고정 F12 `Config.Bind` 18개 각각의 원본 section/key/description을 그대로 매칭하고 한국어 이름·설명 등록, 4개 원본 F12 분류의 한국어 이름 등록. `values`는 비워 보존; 내부 설정값·단축키·숫자·저장 문자열을 변경하지 않음.
2. `build/build_supported_mods.py`: `com.hj.improvedtabui|Hj's Improved Tab UI` 이름 매핑 1개 추가. 기존 프로필·공통 C# 로더·원본 플러그인 C#은 수정하지 않음.
3. `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: `config-ui/com.hj.improvedtabui.json`의 원본 버전 `1.0.0`, 사용자 제공 ZIP, 원본의 GUID/Version 및 SHA-256 근거를 1건 기록. 비교 결과: 대상 1개 프로필 대장/CSV/JSON 버전 일치 1건, 불일치 0건, 출처 미확인 0건. 단, 실행 중 플러그인 로드 버전은 미확인.
4. `note/번역지원모드목록.md`: 기존 자동 생성기를 이용해 지원 목록 새 F12 전용 모드를 반영. `note/update.md`: 신규 번역 지원에 이번 **고정 설정만** 추가했음을 명시. 버전 번호 변경·설치 안내 변경 없음.
5. `docs/tools/test_improved_tab_r001.py`: 해당 원본 ZIP에서 원본 F12 고정 키 18개 및 4개 분류를 독립 추출해 JSON 원본 가드와 항목 수를 비교하는 전용 정적 검사 추가. `docs/records/work-history/Improved-Tab-UI-1.0.0/R001/`: 작업 전 계획, 독립 인벤토리, 기준 해시, 검사 로그, 결과 및 인계 자료 저장.

## 검사 결과
- **PASS** `python -B docs/tools/test_improved_tab_r001.py --original <사용자 제공 ZIP>`: 원본 GUID/Version, 고정 18개 section/key·표시 원문·설명 원문, 분류 4개 일치; 동적 탭별 키와 분리됨.
- **PASS** `python -B build/validate_translations.py`: 152 profiles, 로케일/고유 UI/기타 번역 프로필 데이터 검증.
- **PASS** `python -B build/verify_release.py source`: 소스·F12 관련 정적 검사.
- **PASS** `python -B docs/tools/verify_workflow.py documents`: docs 작업 자료 배치 검사.
- 위 검사들의 실제 표준 출력은 `R001-f12-checks.txt`에 보존함. 전용 검사 첫 실행의 `_config.Bind` 탐색 오기는 **검사 스크립트의 오기**였으며 실제 원본 구문으로 바로잡아 재실행 통과. 번역 데이터 오류로 판단하지 않음.
- **실제 C# 컴파일 미실시**: 이 환경에서 `dotnet` 및 원본 SPT 게임의 컴파일 참조 DLL을 실행할 수 없음.
- **실제 인게임 미실시**: SPT 4.1.6 및 BepInEx F12 설정 관리자 실행·설정값 보존·영어↔한국어 왕복은 확인하지 못함. 패키징한 ZIP은 **소스 아카이브**이며 실제 `dist` 설치용 ZIP 아님.
- **R001은 전체 모드 한글화 완료가 아님**: 원본 문자열 후보 498개는 넓은 추출기의 코드 리터럴 등을 포함하며 각 후보/파일에 대한 전체 엄격 감사는 후속 단계. 동적 탭 F12는 R002, 별도 UI 제목/언어 선택은 R003, 전체 역방향 감사와 런타임은 R004. `--require-complete` 기준 완료 검사는 아직 충족하지 않음.

## 검증 경계 및 보존 대상
- 이번 코드 변경은 번역 JSON과 목록 생성기 이름 매핑 한 건뿐. `src/` C# 훅, `server-src/`, 기존 번역 데이터, 원본 Improved Tab UI 소스 및 런타임 설정 필드의 값은 수정하지 않았음.
- 기능 보존은 정적 변경 범위에서만 판단 가능하며, 기존 탭 단축키/탭 이동/휠 동작의 **실행 회귀는 미검증**.
- 동적 `TabSettings.Visible/Key`의 이름은 탭별 ID를 사용하므로 이번 고정 설정 프로필과 구분하여 후속 조사 필요. `NavigatorWindow.BuildHeader()`의 `TAB NAVIGATOR`와 `UiText`의 `kr-en` 처리도 후속 조사 필요.
