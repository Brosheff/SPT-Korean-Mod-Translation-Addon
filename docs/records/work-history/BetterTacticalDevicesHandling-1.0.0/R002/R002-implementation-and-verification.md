# Better Tactical Devices Handling 1.0.0 — R002 자체 UI 출력 연결·정적 검증

## A. 원본·사용자 증거·유효 범위

- 기준 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-BetterTacticalDevicesHandling-1.0.0-R001-Source.zip` (R001의 F12 3행, 분류 3개 보존).
- 원본 `BetterTacticalDevicesHandling-master.zip`, SHA-256 `d1045febe534bb24a4f10bf9e5f81574167b53e19699bc6d349e48f82d48ee18`, 보관 `docs/reference-data/BetterTacticalDevicesHandling-1.0.0/`. `Client/Plugin.cs`의 GUID `com.dmnv.bettertacticaldeviceshandling`, 버전 `1.0.0`, `Client/BetterTacticalDevicesHandling.Client.csproj`의 버전 1.0.0, `Server/ModMetadata.cs`의 SPT 4.1.6 확인.
- 사용자 스크린샷(변경 전): VIS LASER/TAC LIGHT/IR ILLUMINATOR/IR LASER와 GTL 21 · OFF 등이 영문. 사용자가 제공한 실제 출력 증거지만 R002 생성 DLL/실행 결과가 아니므로 적용 성공 여부는 **미확인**.
- 실제 변경 대상은 애드온 `src/BetterTacticalDevicesHandlingUiHooks.cs`, `src/Plugin.cs`, `translations/BetterTacticalDevicesHandling.json`뿐. 원본 DLL·ZIP, 클라이언트 장비 알고리즘, 서버 데이터·게임 상태, 타 모드 훅은 수정하지 않음.

## B-0. 원본 실제 출력 → 수정 지점 편집 명세

| 원본 구동/원문 | 최종 대입·조건 | R002 훅/프로필/갱신·해제 | 유지 기능·검증 기준 |
| --- | --- | --- | --- |
| `DeviceAction.Title` (`PartName`, `Variant`, `Power`, `NextMode`) | `WheelTile.Refresh()`의 `_title.text = action.Title` 후처리 | 정확한 `WheelTile.Refresh():void` Postfix → `_title` TMP_Text만; `Better Tactical Devices Handling/small_ui` | 모드 선택·상태 로직·마우스 조작·슬롯·선택 표시 불변. `MODE {number}` 캡처 보존. |
| `DeviceAction.Footer` (`Name + " · " + ON/OFF`, `NEXT: MODE n`, `Name + " · " + n/m`) | `WheelTile.Refresh()`의 `_footer.text = action.Footer` 후처리 | 동일 Postfix → `_footer`만; 조립 문자열의 마지막 정확한 ` · ON/OFF` 상태 토큰만 번역, NEXT 템플릿; 변형 분수 원문 유지 | EFT 자체 `Device.Name`·장비 모델명·구분자·숫자 불변; `TryGetTarget()`·게임 레이저 상태 불변. |
| `DeviceAction.ChipTitle` (`VIS`, `IR`, `LIGHT`, `ILLUM`, `VAR n/m`, `POWER Mn`, `MODE`)와 `ALL OFF` | `InspectPanel.RefreshChips():void`의 `chip.Label.text = chip.Action?.ChipTitle ?? ChipAllOff` | 정확한 `RefreshChips` Postfix → private `_chips[*].Label`만; `small_ui` 22행 중 해당 원문/동적 템플릿 적용 | Image/Background/IsLit/클릭 콜백 및 서버 저장·F12 재구축 불변. |
| `LabelLockedHint` | `InspectPanel.Rebuild():void`에서 `Text(Row(), "Take the weapon in hands to switch",...)` 생성 | 정확한 `Rebuild` Postfix → 해당 패널 자식 TMP 중 완전 원문 일치만 변환 | `_access == Locked` 판정, 게임 무기 검사 미리보기·접근 조건 불변. |
| `UiFont.Get()`은 `Bender`를 우선 반환 | WheelTile/InspectPanel의 새 TMP 라벨이 영어를 받음 | 원본 `UiFont`나 공유 TMP 전역 setter는 패치하지 않음. 지정 라벨의 번역 전에 Unicode 글리프 전체 확인 → 필요시 로드된 한국어 TMP 폰트 사용/원본 font·material 보관. 폰트가 없으면 원문 유지/경고 | 한국어 글리프 깨짐 방지, 폰트 없는 경우 기존 UI 보존. 실제 설치 게임의 폰트 목록과 폭·잘림은 인게임 미검증. |

공통 조회 `EditableProfiles.Translate(ProfileId, "small_ui", source, LocaleMode.Korean)`를 사용하며, `Plugin.Awake`의 별도 Harmony 소유자 `spt.korean.modtranslation.addon.btdh-ui`에서 등록한다. 어셈블리 `BetterTacticalDevicesHandling.Client`, `[BepInPlugin]` GUID와 버전 문자열, 원본 타입, `Refresh`, `RefreshChips`, `Rebuild`의 **0매개변수/void**와 명시적 TMP 필드를 검사한다. 설치 실패 시 실패한 일부 패치는 전용 Harmony owner로 해제한다. 지연 로딩된 동일 어셈블리는 `AssemblyLoad` 이벤트로 재시도한다. `Plugin`의 언어 변경 경로는 추적된 TMP의 원문에서 다시 선택하며, 종료 시 추적된 원문과 글꼴 복구 후 전용 Harmony 소유자만 해제한다.

## B-3. 공급원 조사와 별개로 수행한 화면 출력 경로 역방향 조사

| 실행 경로 | 출력 메서드의 실제 쓰기·재쓰임 | 원문 공급원 → 분류 | R002 연결/남은 경계 |
| --- | --- | --- | --- |
| 레이드 중 장비 휠 진입 | `Plugin.Update → DeviceWheel.Toggle → Build → new WheelTile → Refresh`; 장비 누르면 `DeviceWheel.Apply`가 각 `WheelTile.Refresh` 재호출 | `DeviceAction.AddFor → Title/Footer`; 고정 8 기능·상태, MODE/VARIANT/POWER 변형과 `Name · ON/OFF` | 두 TMP 최종 대입 후처리. 게임 조작 및 글꼴 실제 출력 미확인 |
| 무기 검사 창 열기/모드 부착/재구축 | `InspectPatches → InspectPanel.Attach/OnModelBuilt/RefreshAll → Rebuild → AddChip → RefreshChips` | `DeviceAction.ChipTitle` 및 `InspectPanel.ChipAllOff` | 칩별 표시 후처리. 모드 갱신·칩 클릭 및 레이드 밖 저장 동작 미확인 |
| 무기 검사 창 잠금 안내 | `InspectPanel.Rebuild`에서 `_access == Locked` 조건에 `Text(Row(), LabelLockedHint, ...)` | `InspectPanel.LabelLockedHint` | 해당 패널의 정확 원문 TMP만 후처리. 실제 Locked 조건 미재현 |
| F12 설정 | `Client/Plugin.Awake` Config.Bind 3종 | R001 config-ui 정확 키·원문 가드 | R001 데이터 보존, R002 코드 변화 없음 |
| 서버 저장·모드 제어 | `DeviceAction.TryGetTarget`, `LightStateStore.Save`, `Server/LightStateRouter` | 상태·키·식별자 비대상 | 전용 훅과 무관, 정적 원본 소스 보존. 게임 실행 미확인 |

공급원 목록만 보면 `Footer`의 동적 최종 이름+상태, 출력 목록만 보면 `Locked` 안내를 놓칠 수 있으므로 별도 결합. 게임/타 모드가 공급한 모델명은 원문 유지. 정확히 같은 현재 게임 DLL/Unity 렌더 확인 전에는 모든 표시 연결을 정적 경로 확인으로만 분류.

## B-4. 기대 문자열·원본 기능 불변 기준

| 원본 UI 입력 | 한국어/한영병기(`kr`, `kr-en`) | 영어 등 다른 문화 | 확인 수준 |
| --- | --- | --- | --- |
| `VIS LASER`, `TAC LIGHT`, `IR ILLUMINATOR`, `IR LASER` | `가시광 레이저`, `전술 조명`, `적외선 조사기`, `적외선 레이저` | 원문 | 번역 프로필·정적 소비 경로 대조 |
| `GTL 21 · OFF`, `LA-5B/PEQ · OFF` | `GTL 21 · 꺼짐`, `LA-5B/PEQ · 꺼짐` | 원문 | 마지막 상태 토큰만 조작하는 코드 정적 대조 |
| `MODE 2`, `VAR 2/3`, `POWER M4`, `NEXT: MODE 3` | `모드 2`, `변형 2/3`, `전원 모드 4`, `다음: 모드 3` | 원문 | TextRules 템플릿 등록·시험 샘플 대조 |
| `ALL OFF`, `Take the weapon in hands to switch` | `모두 끄기`, `전환하려면 무기를 손에 들어야 합니다.` | 원문 | 검사 창 최종 라벨 후처리 구조 정적 대조 |
| `Device.Name`, 설정 저장 키, `DeviceAction.TryGetTarget`, `LightStateRouter` | 원본 그대로 | 원본 그대로 | 이번 소스 diff에서 원본 코드 변경 없음·훅은 텍스트 필드만 취급 |

한국어 폰트가 없어 전체 문자를 표시할 수 없는 경우 영어 원문을 유지하도록 설계(실제 폰트 목록 미확인). 다른 플러그인이 라벨을 덮어쓰면 영어 복구/언어 갱신이 임의로 그 값을 덮지 않도록 마지막 적용값을 비교. C# 컴파일 및 인게임 효과를 모의 Python 테스트 통과로 주장하지 않음.

## 변경·검증·남은 작업

- `src/BetterTacticalDevicesHandlingUiHooks.cs` 새 전용 훅, `src/Plugin.cs` 등록·언어 갱신·해제, `translations/BetterTacticalDevicesHandling.json`의 `small_ui` 22행. 원본 상태 필드/enum/기기 모드/서버 통신에는 번역을 넣지 않음.
- `docs/records/versioning/`의 기존 R001 F12 기록은 보존하고 R002 번역 프로필 1행·변경 기록을 새로 추가함. `note/번역지원모드목록.md`는 실제 UI+F12 데이터 기준으로 재생성함. `note/update.md`는 전체 v1.0.7 공개 버전의 최종 변경점 기록이 아니므로 미변경.
- `python -B docs/tools/test_btdh_r001.py`, `python -B docs/tools/test_btdh_r002.py`, `python -B build/validate_translations.py`, `python -B build/verify_release.py source`, `python -B build/check_csharp_delimiters.py`, `python -B docs/tools/verify_workflow.py documents`는 실행된 결과를 아래 별도 테스트 로그로 확인. `.NET` 실행기 없어서 C# 실제 컴파일 미실시, Unity/레이드/검사 창 인게임 실행도 미실시.
- 원본 22개 파일/78개 자동 추출 후보가 곧 22개 UI 문구라는 뜻이 아님. 동적 조립과 내부 ID·로그를 구분해야 하며 schema 2 전체 완료 검사 및 78개 후보별 결과 분류는 R003 역감사·검증 범위로 남김.
- 실제 게임에서 `kr/kr-en/en` 왕복, 휠 생성·선택·상태 재갱신·닫기, 검사 창 생성·부착 갱신·버튼 기능·저장, 글꼴·줄바꿈·장비 이름/모델명 보존을 직접 확인해야 최종 완료를 판정할 수 있음.
