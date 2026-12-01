# Stance Overhaul 0.1.1 — R005 자체 선택 휠 UI 구현 전 설계

## A. 기준 및 원본 조사
- 최신 애드온: Stance Overhaul 0.1.1 R004 누적 소스 ZIP. 원본: 사용자가 제공한 `spt-stance-overhaul-0.1.1.zip` 및 같은 SHA-256의 `docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip`.
- `src/Plugin.cs`의 실제 플러그인 `com.fontaine.spt-stance-overhaul` 버전 `0.1.1`. `.csproj`의 프로젝트 버전 `1.0.0`은 플러그인 릴리스 버전과 다름. 실제 출력 어셈블리명은 `spt-stance-overhaul`.
- 이번 범위는 자체 HUD의 선택 휠 TMP 라벨 6종/원문 형태 11건만. 이전 R001~R004 F12 250개 설정 및 17개 분류, 원본 후보 674건의 R006 전수 감사 보류 상태는 보존.

## B-0. 코드 연결·수명 주기와 수정 명세
| ID | 원본 공급·소비·실행 조건 | 애드온/수정 위치 | 변경값과 보존값 |
|---|---|---|---|
| STANCE-WHEEL-TEXT | `StanceSelectionWheel.RunOnAwake` → `BuildCanvas`에서 `Slice.Text` 생성 → `ApplyLayout()`의 `switch(slice.Stance())`가 영어 `Slice.Label` 11형태 선택 → `slice.Text.text = slice.Label` → `Open()`에서 매번 `ApplyLayout` 재실행 → `UpdateVisuals`로 색만 갱신 → `Close` 비활성화 → `RunOnDestroy`에서 제거 | 새 `src/StanceOverhaulWheelHooks.cs`에 대상 어셈블리·플러그인 GUID·버전·정확한 타입·비공개 `ApplyLayout()`/`UpdateVisuals()` postfix 추가. `src/Plugin.cs` Start 초기 설치 및 OnDestroy 해제. `translations/Stance Overhaul.json` `small_ui` 프로필 11행. | `TextMeshProUGUI.text`만 변경. `Slice.Label`은 영어 원본 그대로 보존하여 매회 다시 공급하게 함. `Stance()` 열거형·`StanceType`·`Toggle`·슬롯 폭/각도/빈 슬롯·선택 결과·마우스 입력·모드 설정값·텍스처는 변경 금지. |
| STANCE-WHEEL-FONT | 원본 `FindHudFont()`가 이름에 `bender`를 포함한 TMP 글꼴을 우선 선택; 한국어 글리프를 지원한다고 보장하지 않음 | 전용 훅 안에서 **해당 선택 휠 라벨만** 글리프 완전성을 검사. 기존 글꼴에서 부족한 경우 이미 로드된 TMP 글꼴에서 필요한 음절을 모두 포함하는 글꼴 검색. | 한국어 글리프를 지원하는 글꼴이 없으면 글자가 사라지는 상태를 만들지 않고 영어 원문 유지·한 번 경고. 영어 모드 복귀 시 원래 글꼴과 머티리얼 복원. 다른 UI 및 공용 TMP 객체 변경 금지. |

- `ApplyLayout` 본문은 원본의 호출 완료 후에 실행되어야 하므로 postfix. `UpdateVisuals` postfix는 **휠이 열린 동안 언어 변경 시** 6개 라벨만 갱신하기 위한 보조 경로이며, 같은 언어의 반복 프레임에서는 재번역하지 않음.
- 한국어 `kr`와 한영병기 `kr-en` 모두 번역 본문만 표시; `en` 또는 기타 언어는 원문 라벨 그대로. 지정 source 외의 텍스트·다른 플러그인은 그대로 보존.
- 한글 표기는 이미 F12의 `EWheelStance` 표시값 `상향 대기/하향 대기/능동 조준/단축 견착/순찰 자세/왼쪽 어깨 견착`과 일치시킴. 원본의 좁은 라벨 5개는 의미를 유지하는 줄바꿈을 별도 번역함.
- 원본 타입·메서드/중첩 필드가 예상과 다르면 훅을 설치하지 않음. 부분 설치 예외 때는 전용 Harmony owner 전체를 해제하여 기존 기능에 영향을 주지 않음. 지연 어셈블리 로드를 처리하되 해제 시 이벤트 구독을 제거함.

## B-3. 독립 공급원 조사와 출력 경로 조사
- 공급원 시작: `src/SubSystem/Input/StanceSelectionWheel.cs`에서 `HIGH READY`/`LOW READY`/`ACTIVE AIM`/`SHORT STOCK`/`LEFT SHOULDER`의 일반·줄바꿈형 10개와 `PATROL` 1개 추출. `Slice.Label` 이외의 `Slice.Name` (`Upper Right` 등)는 GameObject 이름·내부 식별자이므로 비대상.
- 출력 시작: 원본 `Plugin.AddStanceComponentsToPlayer` → `StanceController` → 서브시스템 초기화 및 업데이트 → 휠 `RunOnAwake`, `RunOnUpdate`, `Open`, `ApplyLayout`, `UpdateVisuals`. 최종 소비자는 `Slice.Text.text`. `slice.Label`은 원본 상태 원천이므로 번역하지 않음.
- 양쪽 대조: HUD 라벨 표시 경로 1개, 원문 11개, 같은 매핑의 갱신 경로 2개(매번 Open + 열린 중 언어 변경), 글꼴 선택 경로 1개. 별도 이미지 텍스트가 아니라 TMP이고, 서버·F12 채널을 거치지 않음.
- 외부 범위/보류: 전체 모드 674개 자동 추출 후보의 원본 전수 검토는 계획한 R006에 유지. 실게임 휠 UI 렌더링·폰트/마우스 동작 증거는 없음.

## B-4. 독립 예상값 및 기능 보존 판정
- 좁은 45° 슬라이스: `HIGH\nREADY` → `상향\n대기`, `LOW\nREADY` → `하향\n대기`, `ACTIVE\nAIM` → `능동\n조준`, `SHORT\nSTOCK` → `단축\n견착`, `LEFT\nSHOULDER` → `왼쪽 어깨\n견착`.
- 넓은 슬라이스: `HIGH READY` → `상향 대기`, `LOW READY` → `하향 대기`, `ACTIVE AIM` → `능동 조준`, `SHORT STOCK` → `단축 견착`, `LEFT SHOULDER` → `왼쪽 어깨 견착`, `PATROL` → `순찰 자세`.
- 모두 `kr`/`kr-en`에서 같게 표시하고 `en`에서 원문을 표시해야 함. 원본 표시명/설명/저장된 enum 값 변경 금지.
- 기능 성공 조건: 키 누름 → 휠 표시 → 마우스로 슬롯 선택 → 키 뗌 → 해당 `StanceInputEvents.RaiseToggle*` 호출; 중앙에서 놓으면 모든 자세 취소; 모든 슬롯이 `None`이면 휠이 열리지 않음; 권총 사용 시 차단; 레이드 재진입 때 컴포넌트·캔버스 재생성. 현재 게임 실행 환경이 없어 이 조건들의 실제 회귀는 미검증.
