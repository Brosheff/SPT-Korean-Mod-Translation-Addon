# Stance Overhaul 0.1.1 — R006 독립 출력 경로 역감사

## 원본 식별 및 조사 한계
- 입력: 사용자 제공 `spt-stance-overhaul-0.1.1.zip` (BepInEx GUID `com.fontaine.spt-stance-overhaul`, `Plugin.MOD_VERSION` = 0.1.1).
- 조사: 원본 inventory의 59개 실제 파일, 674개 자동 추출 문자열 위치, 원본의 UI/F12 생성 및 호출 코드, 250개 설정, 11개 휠 라벨. 기존 JSON 목록에서 출발하지 않은 별도 UI 호출 검색도 수행.
- 원본 `docs/STANCE.md`는 기능 설명 참고이며 현재 소스의 함수 본문과 다를 수 있음. 원본 전체는 현행 ZIP 그대로 보존.
- **정적 조사만 수행**: DLL 실컴파일, 설치/실행, TMP 글꼴 렌더링, 게임 내 조작/언어 전환의 실제 결과는 미확인.

## B-0/B-3: 출력 → 공급원 독립 조회와 대조
| 출력 ID | 사용자 동작 / 게임 출력 | 실행 경로(원본 코드) | 값 공급원 | 애드온 등록→조회→표시 연결 | 정적 결과 |
|---|---|---|---|---|---|
| F12-A | F12 설정 패널 열기 / 분류 17개 | `Plugin.Awake` → `PluginConfig.InitConfigBindings` → `Config.Bind`의 `section` | `PluginConfig.cs`의 17개 분류 문자열 | `ConfigurationManagerHooks.AfterBuildSettingList` → `ConfigManagerProfiles.Resolve` → `config-ui/com.fontaine.spt-stance-overhaul.json/categories` | 17/17 원문 일치; UI 실행은 미확인 |
| F12-B | F12 설정 목록 / 설정 이름 250개 | 같은 `Config.Bind(section, key, default, ConfigDescription)` | 원본 `PluginConfig.cs`의 정확한 `key` 250개 | `ConfigurationManagerHooks.AfterBuildSettingList` → `ConfigManagerProfiles.Resolve` → F12 `entries` | 250/250 원문 일치; ConfigEntry.Key 불변 |
| F12-C | F12 설정 설명 툴팁 / 비어 있지 않은 133개 | `new ConfigDescription(text, ...)` → F12 데이터 | `PluginConfig.cs`의 정확한 설명 원문 133개 | 동일 공통 설정 표시 훅 → `translation_description` | 133/133 원문 일치; 원본 빈 설명 117건은 설명을 만들어내지 않음 |
| F12-D | 자세 선택 휠 슬롯 F12 선택값 6개 × 7종 | 원본 `EWheelStance` 열거형을 `Config.Bind`에 등록 → F12 구성 | `EWheelStance` 멤버 7개 (internal enum) | `ConfigurationManagerHooks.AfterObjectToGuiContent` → `ConfigManagerProfiles.ResolveValue` → `entries[].values` | 42개 표시 매핑 정적 확인; 저장 enum과 실제 드롭다운 동작 미확인 |
| WHEEL-A | 레이드 중 휠 열기, 6개 중 활성 슬롯의 라벨 | `StanceInputListener` → `StanceSelectionWheel.Open()` → `ApplyLayout()` → `slice.Label` → `slice.Text.text` | `StanceSelectionWheel.cs`의 `HIGH READY` 등 일반/줄바꿈 11개 리터럴 | `Plugin.cs` → `StanceOverhaulWheelHooks.Enable` → `AfterLayout` → `ApplyLabels` → `translations/Stance Overhaul.json/small_ui` | 11/11 원문 일치, 표시 라벨만 후처리; Harmony 적용/글꼴 미검증 |
| WHEEL-B | 언어 변경/조작 중 휠 재표시 | `RunOnUpdate` → `UpdateVisuals`; 재열기 때 `ApplyLayout` 다시 실행 | 재계산된 `Slice.Label` | `AfterVisuals`의 언어 변경 감지 / `AfterLayout` 후 재적용 | 정적 경로 확인, 실제 매 프레임 갱신·언어 왕복·대체 폰트 미확인 |

별도의 아이템/퀘스트/상인/우편/서버 UI/화면 알림 등록, IMG GUI, 별도 JSON 로케일 로더는 원본 진입점·문자열 소비자 조사에서 확인되지 않았습니다. 게임 자체의 UI 또는 RealismCommonLib가 생성하는 표시가 있다면 본 원본만으로는 그 내용을 검증할 수 없습니다.

## 원본 후보와 UI 출력의 차집합
- 원본 `PluginConfig.cs` 517개 추출 위치 = 분류 17 + 키 250 + 설명 250 (설명 중 공백 117).
- 자체 휠에서 실제 표시하는 라벨 11개는 `StanceSelectionWheel.ApplyLayout`에서 `TMP_Text.text`까지 연결됨. 휠의 `Slice.Name` 여섯 개는 슬롯 식별자로만 사용.
- F12 선택값 42개는 C# 문자열 리터럴로 추출되지 않는 `EWheelStance` 열거형 멤버 7개의 UI 렌더링이며 별도 검증 대상; 기존 R004 JSON의 `values`가 이를 보유한다. 새로운 문자열 후보 ID를 원본 inventory에 임의 삽입하지 않았음.
- `curves.json`은 애니메이션의 수치 커브 데이터로 문자열 잎값이 없고, 곡선 키는 코드의 동작 식별자임.
- `StancePatches.cs`의 `$"..."` 문장 3개는 `Logger.LogWarning`을 사용하는 진단 로그임. 게임 HUD 출력으로 연결되지 않음.
- `Mouse Scroll`은 입력축 이름, `VIS_`/`IR_`는 장치 필터, 무기 템플릿 해시와 `_ikPosition` 등은 게임 객체·리플렉션 이름으로 보존.
- 원본 59개 파일의 UI 출력/비대상 근거는 `R006-file-audit.csv`, 674개 후보별 소스 코드 줄·분류는 `R006-candidate-audit.csv`에 연결함.

## B-4: 언어별 기대 출력·원본 동작 보존
- **F12**: `kr`/`kr-en`에서 번역된 분류·이름·설명, 영어에서는 정확한 영어 원문. 빈 설명은 양쪽 모두 빈 값. `ConfigDefinition(section,key)`, `ConfigEntry.Value`, enum 및 기본값 변경 없음. 실제 F12 UI 렌더링/언어 왕복은 미검증.
- **전술 휠**: 일반·줄바꿈형 11개를 `kr`/`kr-en`에서 한국어로 표시, 영어에서는 `Slice.Label` 원문을 표시해야 함. 대상 메서드는 `ApplyLayout():bool`, `UpdateVisuals():void`이며 번역 후에도 슬롯 `InUse`, `StartAngle`, `Width`, `StanceType`, `Toggle`, 마우스 축/입력 전환 및 해제 동작은 원본과 동일해야 함.
- **한글 TMP 폰트**: R005 훅은 글리프 없는 경우 영어 폴백을 설계함. `Resources.FindObjectsOfTypeAll<TMP_FontAsset>()`에서 게임 내 실제 사용할 폰트를 찾는지 정적으로 입증 불가. 텍스트 사각형/폰트 깨짐 및 슬롯 너비 검증은 인게임 필요.
- **일반 텍스트**: 아이템 설명/퀘스트/화자 규칙은 본 모드의 확인된 출력 경로에 해당 없음. 원본 ID·이벤트명·모드 GUID를 한국어로 바꾸지 않음.

## 보류/테스트 경계
실제 클라이언트 로드 및 C# 컴파일, F12 GUI 이벤트, Harmony postfix 설치, 전투 자세 UI 폰트·잘림, 휠 열기/재열기/언어 왕복, 각 슬롯 선택 시 원본 자세 전환 기능은 수행하지 못했습니다. 정적 일치 검사를 인게임 적용 성공 또는 원본 기능 보존 완료로 간주하지 않습니다.

## 버전 기록 및 문서 동기화
- `config-ui/com.fontaine.spt-stance-overhaul.json`과 `translations/Stance Overhaul.json`의 `mod_version` 0.1.1을 원본 플러그인 상수, 버전 근거 CSV, 버전 관리 대장과 대조했습니다. 두 프로필의 출처 ZIP/SHA-256과 확인일은 일치했습니다.
- 기존 버전 관리 문서에 남아 있던 R006 역감사 미완료 문구를 이번 **정적 역감사 완료 / 빌드·게임 미검증**으로 바로잡았습니다. 새 공개 버전의 변경 항목이 아니므로 `note/update.md`는 변경하지 않았습니다.
