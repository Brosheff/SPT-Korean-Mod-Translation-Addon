# Stance Overhaul 0.1.1 — R005 자체 선택 휠 UI 한글화 결과

## 발견한 오류와 근본 원인
- Stance Overhaul 원본의 `StanceSelectionWheel.ApplyLayout()`은 전술 자세 이름 `HIGH READY` 등 6종을 일반·좁은 슬롯 줄바꿈 형태 총 11개의 영문 리터럴로 생성하여 `Slice.Text.text`에 직접 대입한다.
- 이전 R001~R004의 `config-ui` F12 번역 250개/17개 분류는 이 Unity TextMeshPro 휠에 전달되지 않는다. F12 선택값 42개 번역만으로는 자체 HUD의 영문 라벨이 바뀌지 않는 것이 원인이다.
- 원본 휠은 `bender` TMP 폰트를 선택할 수 있으나 한글 글리프 제공 여부는 보장되지 않는다. 글꼴 검사 없이 한글만 대입하면 사각형 또는 누락 문자로 보일 위험이 있다.

## 조사 범위와 출력 경로
- 원본 `src/SubSystem/Input/StanceSelectionWheel.cs`의 `RunOnAwake → ApplyLayout → Slice.Label → Slice.Text.text`, `Open` 재생성, `UpdateVisuals`의 화면 갱신, 원본 `FindHudFont()`를 확인했다.
- 사용자가 제공한 플러그인 GUID `com.fontaine.spt-stance-overhaul`, 릴리스 `0.1.1`, 실제 어셈블리명 `spt-stance-overhaul`, 원본 `EWheelStance` 열거형과 기존 F12 프로필을 대조했다.
- 원본 휠 내부 `Slice.Name`/선택 이벤트와 열거형·각도·슬롯 크기·단축키·설정 저장값은 번역 대상에서 제외했다.

## 변경 사항
- `src/StanceOverhaulWheelHooks.cs` 신규: 원본 어셈블리·GUID·버전·타입·필드 시그니처가 일치할 때만 `ApplyLayout` 및 `UpdateVisuals` 완료 후 자체 HUD TMP 라벨을 번역한다. `Slice.Label`과 실제 입력·선택·정렬 데이터는 바꾸지 않는다.
- `src/Plugin.cs`: 선택 휠 전용 Harmony 초기화와 OnDestroy 해제를 연결한다. 대상 모드가 없거나 원본 구조가 다르면 선택적으로 건너뛰도록 한정한다.
- `translations/Stance Overhaul.json`: 원본 직접 표기 11개(자세 이름 6종, 일반/줄바꿈형)를 `small_ui`의 정확한 원문 매칭으로 번역했다. 기존 F12에서 사용한 `상향 대기`, `하향 대기`, `능동 조준`, `단축 견착`, `왼쪽 어깨 견착`, `순찰 자세` 용어를 유지했다.
- 한글 모드(`kr` 및 `kr-en`)일 때 화면 라벨만 바꾸고, 영어·기타 언어로 돌아가면 원문과 기존 라벨 글꼴을 복원한다. TMP 글리프가 부족하면 이미 로드된 지원 글꼴을 **해당 라벨에만** 검색·적용하며, 대체가 없으면 영어 원문을 유지하도록 방어한다.
- `build/build_supported_mods.py`의 같은 GUID 별칭을 정리해 UI+F12가 같은 Stance Overhaul 0.1.1 한 행으로 집계되게 하고 `note/번역지원모드목록.md`를 재생성했다.
- `docs/records/versioning/`의 버전 관리 대장과 근거 CSV에 새 UI 프로필 0.1.1 지원 범위를 추가했다. `docs/tools/test_stance_overhaul_011_r005.py`와 R005 조사·인계 자료를 추가했다.
- 기존 `config-ui/com.fontaine.spt-stance-overhaul.json` 250개/17개, 다른 번역 파일, Stance Overhaul 원본 모드, 기존 애드온의 다른 훅은 수정하지 않았다. `note/update.md`는 새 공개 버전 경계가 확인되지 않아 유지했다.

## 검사 결과
- R005 자체 검사: 원본 11개 라벨과 번역 JSON 11행, GUID/버전/어셈블리/타입·후킹 지점, 한국어/영어 조건, 글꼴 대체·복원, F12 데이터 불변 **통과(정적)**.
- R004 전체 250개 F12 원본 일치·17개 분류·R001~R003 보존 검사 **통과(정적)**.
- 기존 Improved Tab UI R003 및 Scope Handjob R001 원본-코드 회귀 검사 **통과(정적)**. 이전 원본 ZIP 경로 오류를 현재 제공된 실제 원본 ZIP 경로로 정정하여 재실행한 결과임.
- `build/validate_translations.py`: 전체 154개 프로필 검사 **통과**.
- `build/verify_release.py source`: 소스/F12 검사 **통과**.
- `docs/tools/verify_workflow.py documents`: docs 구조 검사 **통과**.
- 이전 R004 기준 보호 파일과 비교한 변경: `build/build_supported_mods.py`, `src/Plugin.cs`, `src/StanceOverhaulWheelHooks.cs`, `translations/Stance Overhaul.json`, 총 4개(기존 2개 수정·신규 2개). 버전 대장/근거 CSV·지원 목록의 문서 변경은 별도로 유지·기록.
- 실제 C# DLL 컴파일, Harmony 런타임 패치, 게임 내 TMP 글꼴 표시·레이드 진입·입력·언어 전환·선택 휠 회귀는 **미실시**. 정적 검사를 인게임 완료로 간주하지 않는다.

## 동일 원인 조사 및 남은 문제
- 선택 휠의 화면 라벨 경로 11개는 전부 전용 프로필에 등록되었다. 실행 환경에서 로드 가능한 TMP 글꼴에 한글 글리프가 없는 경우 **영어 원문 유지**로 안전하게 후퇴하므로 실제 한글 표시를 보장하지는 않는다.
- 원본 전체에서 자동 추출된 문자열 후보 674건의 독립 전수 분류, 파일별 검토, strict `--require-complete` 완료 판정은 계획된 **R006**으로 보류한다. R005의 스키마 2 인계에서 기존 `blocked` 상태를 유지한다.
- Unity / SPT 4.1.6 게임과 C# 빌드 도구 및 참조 DLL이 없어 런타임·빌드 테스트는 미실시. 실제 선택 휠 6칸/줄바꿈 및 폰트 출력, 한국어↔영어 전환, 휠 선택 입력은 미확인이다.
