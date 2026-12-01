# Hawks's The Judge Shotgun 0.1.0 — R002 F9/F12 원본 실행 경로 및 최소 수정

## 현행 docs와 범위
- 현행 docs 지침: docs/AGENTS.md, 모드번역_작업절차.md, 응답전_필수확인.md, 번역작업안내서.md, TRANSLATION_FORMAT.md, prompts/translate_prompt.txt, 번역대상_인계기록_양식.md, tools/VERIFY_WORKFLOW.md. 이전 R001 기록을 연계하되 현행 지침이 우선.
- 기준: Hawks's The Judge R001 누적 소스. 원본 ZIP `Hawks-The-Judge-Shotgun-main.zip`, SHA256 `74ed20ac4b601002ad039d6ebba37978c570465caf4deccde5b7b7aa7fa68eee`.
- 원본 클라이언트 플러그인: `Client/JudgeReload.cs` 의 `[BepInPlugin("team.aminus.thejudge.client", "Hawks's The Judge Shotgun", "0.1.0")]`, 어셈블리 `Hawks.TheJudge.Client`.
- 작업 범위: F9 자세 조정 창 및 동일 렌더러를 재사용하는 F12 설정 UI. 19종/57개 기존 로케일 번역은 R001 그대로. 서버·무기 작동·프리셋·다른 모드 코드는 수정하지 않음.

## B-0. 원본 공급원 → 출력 소비 → 애드온 번역/글꼴 개입
| 대상 | 공급 원본 | 실제 렌더링 소비자 | R002 개입 | 키/기능 보존 |
|---|---|---|---|---|
| F9 창 제목/닫기 | `JudgeViewmodel.OnGUI` 의 `Judge Viewmodel`, `DrawWindow` 의 `Close` | `GUILayout.Window` / `GUILayout.Button` | `HawksTheJudgeUiHooks.TranslateOnGui`, `TranslateDrawWindow` Transpiler가 `GUILayout` 호출을 반환형 동일한 표시 래퍼로 리다이렉트 | `GetInstanceID`, 윈도우 위치, `SetOpen(false)` 그대로 |
| F9/F12 폼 | `JudgeViewmodel.DrawControls`: `Current pose: `, `Use custom action offset`, 안내, `Save offsets`, `Reset this pose`, `Saved ` | `GUILayout.Toggle`/`Label`/`Button` | `TranslateDrawControls`는 UI 호출 시점의 표시 텍스트만 번역; 원본 `pose`는 별도 표시 복사본으로 변환 | `custom.Value`, `moveArms.Value`, `settings.Save`, `profiles[pose]` 보존 |
| F9/F12 축 조정 | `JudgeViewmodel.Axis.Draw`: `Step`, `minus`, `plus`, `axis.Setting.Value` | `GUILayout.Label`/`Button`, `GUILayout.Toolbar` | `TranslateAxis`에서 텍스트 UI 호출만 번역, `Toolbar`는 숫자 선택이므로 비개입 | `step`, `Adjust(-Steps[step])`, 설정의 Key 및 Float 보존 |
| 기본 F12 설정 | `BindProfiles`: `config.Bind("Judge Viewmodel", "Move arms with weapon", true, ConfigDescription("Move both arms with the weapon model.",..., CustomDrawer = _ => DrawControls()))` | BepInEx Configuration Manager 기본 항목 및 `CustomDrawer` 공용 UI | `config-ui/team.aminus.thejudge.client.json` 한 항목과 분류 번역 + 위 `DrawControls/Axis.Draw` 공유 훅 | F12 ConfigDefinition 원문 유지; `Browsable=false` 수십 개 자세 설정은 UI 생성 비대상 |
| 한글 글꼴 | Unity IMGUI `GUI.skin.label/button/toggle/window` | 컴포넌트 렌더링 | 해당 호출에만 한국어 글리프 검사 및 임시 대체 글꼴 적용 후 `finally`에서 원복; 대체 글꼴 찾지 못하면 영어 원문 표시 | 타 모드의 GUI skin을 영구 변경하지 않음 |

## B-3 원본에서 시작한 출력 독립 확인
`Client/JudgeIronSights.cs`의 `OnGUI`, `DrawWindow`, `DrawControls`, 중첩 클래스 `Axis.Draw` 및 `BindProfiles()`에서 모든 텍스트 대입과 최종 `GUILayout` 호출을 역추적했습니다. 소스 원본 두 개를 `docs/reference-data/Hawks-The-Judge-Shotgun-0.1.0/Client/` 아래에 동일 바이트로 보존했습니다.

- `OnGUI`: `GUILayout.Window` 1회, `DrawWindow`: `GUILayout.Button` 1회, `DrawControls`: `GUILayout.Toggle` 2회·`GUILayout.Label` 5회·`GUILayout.Button` 2회(합계 9회), `Axis.Draw`: `GUILayout.Label` 2회·`GUILayout.Button` 2회(합계 4회). 패치는 기대 개수 불일치 시 예외 처리하고 해당 번역 훅을 해제하는 안전 장치를 둠.
- 19개의 자세 이름과 추가 `Full reload`, `Single reload`는 코드의 분기와 상태 저장 키로 계속 영어 사용. 화면 표현만 소스 문자열에 맞는 exact 규칙으로 번역.
- 문자열 합성: `Current pose: `+영어 pose → 표시용 pose 번역 → 원본의 `{pose}` 템플릿으로 변환. `Saved `도 같은 방법. 원본 상태 `saveStatus`는 영어로 보존.
- F12의 하나의 표시 설정 항목과 F9·F12 공용 그리기 코드를 분리해 적용 경로를 확인. 별도 퀘스트/상인 발화나 독립 서버 UI 없음.

## B-4 언어별 예상 출력과 제한
| 원문 | kr 예상 | 원래 키/동작 |
|---|---|---|
| `Judge Viewmodel` | `더 저지 시점 조정` | 카테고리/창 제목의 표기만 변경 |
| `Move arms with weapon` | `무기에 맞춰 팔 움직이기` | Boolean 설정 키 불변 |
| `Current pose: Standing ADS` | `현재 자세: 서서 조준` | `Standing ADS` 내부 PoseNames 키 불변 |
| `Saved Prone` | `엎드린 자세 보정값 저장됨` | `saveStatus` 내부 상태 보존 |
| `Step` / `Save offsets` | `조정 간격` / `보정값 저장` | 버튼 이벤트 반환값 불변 |

영어 언어에서는 원문을 유지합니다. 글꼴 후보 확보에 실패하면 글자 깨짐을 방지하도록 영어로 대체하며, 해당 경우를 번역 성공으로 판정하지 않습니다. Harmony 패치 IL 구조와 게임 GUI 이벤트·글꼴 렌더링은 **실제 C# 컴파일 및 게임 테스트 미실시** 상태입니다.
