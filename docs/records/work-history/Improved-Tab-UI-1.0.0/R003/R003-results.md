# Improved Tab UI 1.0.0 — R003 자체 UI 한글화 구현 및 검증 기록

## 기준 원본·지침·분할 범위
- 기준 누적 소스: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R002-Source.zip` (SHA-256 `9006c8fb00e3ed90611f3bab9d985e65c4ed3fa2b981f29eeca2086bd5be0c15`). R002의 기존 소스 파일 990개 보존, 신규 R003은 이 ZIP에서 분기.
- 원본 모드: `Improved-Tab-UI-1.0.0.zip` (SHA-256 `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`). GUID `com.hj.improvedtabui`, C# 플러그인 버전 1.0.0, 어셈블리 `ImprovedTabUI`.
- 현행 `docs/AGENTS.md`에 명시된 작업절차·응답 전 검사·번역작업안내서 2-5절·TRANSLATION_FORMAT·번역 프롬프트·인계 양식·업데이트 안내·검사 안내 확인. 세부 원본 출력/수정 명세는 `R003-source-and-plan.md` 참조.
- R003은 자체 UI의 `kr-en` 시 영어 fallback 및 고정 `TAB NAVIGATOR`의 미번역만 처리함. R004 전체 후보 역감사·C# 실제 빌드·인게임 검사는 이번 회차에서 완료 처리하지 않음.

## 원인 및 실제 출력·번역 연결
- `Client/UI/UiText.cs`의 `Get(int)`는 `LocalizationManager.Instance.Culture`로 사전 조회하며 미지원 값이면 `Languages["en"]`을 반환함. 원본은 `kr` 15개 문구를 모두 포함하나 `kr-en`은 별도로 정의하지 않음. 결과 반환값이 원본 `Languages["en"][key]`과 일치하며 부모 문화가 `kr-en`일 때만 **원본 `Languages["kr"][key]`**로 교체하는 전용 Harmony Postfix를 추가. 다른 언어/원문 변경/예상 밖 인덱스에서는 원래 반환값 보존.
- `Client/UI/NavigatorWindow.cs`의 `Create` → `BuildHeader(RectTransform)`에서 `Body/Header/Title` `TextMeshProUGUI`에 `TAB NAVIGATOR`가 직접 전달되며 `ApplyLanguage()`는 제목을 갱신하지 않음. 두 함수의 Postfix에서 해당 GameObject의 제목 라벨만 찾고 원문/기존 번역과 일치할 때 `EditableProfiles.Translate("com.hj.improvedtabui", "small_ui", "TAB NAVIGATOR", "kr")`를 사용. 한국어·한영병기 제목 `탭 탐색 창`, 영어 등은 원문.
- 초기화 `src/Plugin.cs::Start`에서 버전/GUID/어셈블리/메서드 시그니처 일치 후 독립 Harmony 소유자 등록. 지연 로드 시 AssemblyLoad 검사; `OnDestroy`에서 언어 훅 구독 해제·소유자 UnpatchSelf. 패치 중 일부만 설치되다가 실패하면 동일 소유자의 후크 롤백.
- 원본 모드 소스, 기존 `config-ui` 설정 키·섹션·설정값, 탭 이름/내부 ID·순서, 단축키, 탭 선택·드래그·원형 메뉴 구성, 타 모드 언어 사전은 변경하지 않음. 이들 기능의 실제 런타임 보존은 별도 검증 필요.

## 코드·데이터·문서의 변경 범위
이번 회차의 실제 **빌드 입력** 변경:
- `src/ImprovedTabUiHooks.cs`: 신규 Improved Tab UI 전용 3개 Harmony Postfix, 사전 재사용, 제목 라벨과 언어 이벤트 대응, 버전/가드/해제.
- `src/Plugin.cs`: `ImprovedTabUiHooks.Enable` 및 `Disable` 등록·정리.
- `translations/ImprovedTabUI.json`: `small_ui`의 `TAB NAVIGATOR` 한 행 신규 추가, 기록 버전 1.0.0.
- `build/RuntimeContracts/Program.cs`: 실제 `EditableProfiles.Translate`를 사용하는 언어별 제목·원문 변형·타 플러그인 분리 계약 선언. C# 미실행.
- `build/build_supported_mods.py`: 신규 UI 프로필과 기존 F12 프로필의 동일 GUID로 병합하여 중복 목록 항목 방지.

문서/검증 변화:
- `docs/tools/test_improved_tab_r003.py`: 원본 ZIP 1.0.0과 애드온 프로필·버전 가드·3개 반환 후크·생성/갱신 경로·계약 선언을 대조.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 일반 번역 `ImprovedTabUI.json` 원본 근거 신규 1행.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: 일반 번역 프로필 표의 버전 1.0.0 항목 및 R003 근거 추가.
- `note/번역지원모드목록.md`: 생성기로 UI+F12를 하나의 모드로 합쳐 **총 218개(게임 내 지원 153, F12만 65)** 표시.
- `note/update.md`: 동일 v1.0.7 신규 모드 지원 불릿의 자체 UI 범위를 보완. 별도 R003 항목이나 개발 로그를 공개 노트에 붙이지 않음.
- `docs/records/work-history/Improved-Tab-UI-1.0.0/R003/`: 구현 전 조사, 소스 후보 인벤토리·R002 기준 베이스라인, 스키마 2 인계, 정적 검사 로그 및 현 결과 기록.

## 검증·원본 파일 보존
- `python -B docs/tools/test_improved_tab_r001.py --original ...`: **통과**. 기존 고정 18개·분류 4개 원본 대조.
- `python -B docs/tools/test_improved_tab_r002.py --original ...`: **통과**. 기존 동적 2종 규칙과 보호 가드 원본 대조.
- `python -B docs/tools/test_improved_tab_r003.py --original ...`: **통과**. `UiText` 내장 한국어 15개, 별개 제목 1개, 제한된 Harmony 패치·언어 갱신·소스 일치·중복 지원목록 방지 정적 감사.
- `python -B build/verify_release.py source`: **통과**. 소스/F12 구조·로더 정적 검사.
- `python -B build/validate_translations.py`: **통과**. 전체 일반 번역 프로필 153개.
- `python -B docs/tools/verify_workflow.py documents`: **통과**. docs 위치·참조 일관성.
- 테스트 출력: `R003-checks.txt`. 원본 ZIP SHA-256과 이전 R002 ZIP 바이트 기준을 보존. R002의 기존 파일 삭제 없이, 변경되는 기존 코드와 문서는 위 범위에 한정함.
- 498개 보수적 문자열 발생 후보/39개 원본 파일을 분류한 최종 스키마 2 인계는 **미완료**. 이번 회차에서 확인한 2개 경로만 구현했으며 인벤토리의 다른 후보를 검사했다고 주장하지 않음.
- `.NET` SDK 및 C# 컴파일러, Unity/EFT/SPT 실행 환경과 사용자 저장·F12 화면이 없어 **C# 컴파일, Harmony 후크 실제 설치, TextMeshPro 렌더링, 사용자 언어 왕복, 게임 입력·탭 기능 회귀, 인게임 실제 표시 모두 미검증**. 계약 테스트는 소스에 선언했으나 실행하지 않음.

## 인계
다음 R004에서 원본의 UI·F12·게임 표시 문자열 후보 전체를 역감사하고 보류/번역/원문 유지/비대상으로 분류. 실제 빌드·게임 로그가 없으면 런타임 검증은 보류 유지. 이 결과를 R003 정적 연결의 보존된 기반으로 사용함.
