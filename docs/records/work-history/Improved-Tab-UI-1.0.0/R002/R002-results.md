# Improved Tab UI 1.0.0 — R002 동적 탭 F12 한글화 및 정적 검증

## A. 기준과 범위
- 기준 누적 파일: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R001-Source.zip`.
- 사용자 제공 원본: `Improved-Tab-UI-1.0.0.zip`, SHA-256 `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`. 원본 GUID `com.hj.improvedtabui`, PluginVersion `1.0.0`.
- 현행 docs 검토 범위: `AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, 인계 양식, 업데이트 노트 지침 및 검사 안내.
- R001 고정 설정 18건·분류 4건 보존. R002는 탭 ID별로 생성되는 2종 F12 설정의 원문 설명 및 외부 모드 탭 뒤 ` (mod)` 꼬리표에 한정함. R003 자체 UI·언어 처리와 R004 전체 감사 및 실행 검증은 보류.

## B-0. 원본 생성·표시 경로와 보존
- `Client/Plugin.cs`는 `2. Tab Visibility`, `3. Tab Keys` 분류를 등록함. `Client/Eft/TabRegistry.cs::GetOrCreate` → `Client/Config/TabSettings.cs::Visible/Key` → BepInEx `_config.Bind(section, id, default, Named(...))` → `ConfigurationManagerAttributes.DispName/Description`이 공급원임.
- `Client/Eft/InventoryTabs.cs`는 기본 탭 ID 8개를 구분하고 외부 탭 ID를 `Mod: ` + 안정된 이름으로 생성함. `TabSettings.Label`은 기본 탭 이름을 그대로, 외부 탭 이름에는 ` (mod)`를 덧붙임. `TabSettings.Rename`은 이름 갱신 시 같은 표시명을 다시 지정함.
- 애드온 `src/ConfigurationManagerHooks.cs::AfterBuildSettingList` → `InspectSetting` → `src/ConfigManagerProfiles.cs::Resolve`가 정확한 GUID/Section/Key/원문 표시 필드를 읽고 F12의 `Category/DispName/Description` **표시 속성만** 다시 써 줌. 기존 영어 모드 복원은 `OriginalDisplayState`를 사용함.
- R002 전용 `ResolveImprovedTabDynamic`은 **고정 키 매칭 실패 이후에만** 호출되며 GUID `com.hj.improvedtabui`, 정확한 원본 Section과 Description, 기본 탭 ID 또는 `Mod: ` 외부 탭 ID, 외부 탭 이름의 ` (mod)`를 확인한 경우만 번역함. 원본 모드/외부 모드의 탭 이름 본문·내부 ID·`ConfigEntry.Value`·단축키·기본값·저장 파일·탭 조작 로직은 변경하지 않음.
- 갱신된 탭 이름이 F12 창을 연 상태에서 즉시 반영되는지, 언어 변경·다른 모드 탭 추가/삭제 시 표시가 재생성되는지는 **실행 미확인**.

## B-3. 양방향 공급원과 출력 후보 대조
| 원본 생성식 | 적용 범위 | kr / kr-en 표시 | 영어·비대상 |
|---|---|---|---|
| `Named("Shows this tab on the tab bar.", id, name, order)` | `2. Tab Visibility` 동적 탭 설정 | `탭 바에 이 탭을 표시합니다.` | 원본 설명 유지 |
| `Named("Opens this tab. Empty = no key.", id, name, order)` | `3. Tab Keys` 동적 탭 설정 | `이 탭을 엽니다. 비워 두면 단축키를 사용하지 않습니다.` | 원본 설명 유지 |
| `Label(id,name)`의 외부 탭 `name + " (mod)"` | 위 2개 동적 설정, 외부 탭에 한정 | 기존 탭 이름 + ` (모드)` | 기존 탭 이름 + ` (mod)` 유지 |

- 공급원 추적: `TabSettings.cs` 2개 동적 Bind, `Named`/`Label`/`Rename`, `InventoryTabs.StableId/IsVanilla`, `TabRegistry.GetOrCreate/RefreshNames`.
- 출력 추적: BepInEx 설정 설명·태그 → Configuration Manager 항목 → `AfterBuildSettingList` 표시 필드 → 필터 재구축. 공통 로더의 정확한 원문 복원·타 플러그인 분리 조건을 확인함.
- 차집합: R001 기존 고정 `entries` 18개는 가변 탭 ID를 다루지 않음. R002 데이터 규칙은 동적 2종만 추가하며 R003 자체 창 문자열은 아직 지원하지 않음.

## B-4. 의미·제외·검사 조건
- 한국어 설정 설명은 상황별 동작을 설명하고, 원문 `Empty = no key`를 설정을 비워 두면 단축키가 없다는 의미로 표현함. 외부 모드 탭 꼬리표 ` (mod)`만 ` (모드)`로 변경하여 외부 모드 제공 탭의 고유 이름을 존중함.
- 예: `Gear / GEAR`의 한국어 기본 탭 표시명은 `GEAR` 그대로이고 설명만 번역됨. 외부 탭 `Mod: CustomTab / CUSTOM (mod)`는 한국어 `CUSTOM (모드)`가 되며 키는 `Mod: CustomTab` 그대로임.
- 원본 설명 변경, 다른 Section, 다른 GUID, 다른 탭 ID, 예상 못한 `(mod)` 표기에는 동적 번역을 적용하지 않음. R001 고정 설정과 기존 다른 모드 번역에는 코드로 명시된 전용 가드가 있어야 함.

## R002 수정 대상 및 문서 동기화
R002 수정 대상: src/ConfigManagerProfiles.cs, config-ui/com.hj.improvedtabui.json, build/RuntimeContracts/Program.cs.
- `src/ConfigManagerProfiles.cs`: 단일 GUID 전용 `dynamic_tab_rules` 역직렬화·검증·해석과 한국어 표시명 꼬리표 대체 경로 추가. 모든 동적 대상 키는 원본 그대로 유지.
- `config-ui/com.hj.improvedtabui.json`: 2개 동적 원본 설명/번역·접미사 규칙 추가; R001 고정 18개·분류 4개는 변경하지 않음.
- `build/RuntimeContracts/Program.cs`: 프로덕션 `ConfigManagerProfiles.Resolve`를 사용하는 C# 계약 검사 추가 (kr / kr-en / en 왕복, 기본·모드 탭, 변형/다른 GUID 거부 등). **컴파일·실행 미실시**.
- `docs/tools/test_improved_tab_r002.py` 신규: 사용자 제공 원본 ZIP의 실제 Bind/Label/ID/갱신 흐름과 번역 프로필·C# 가드를 직접 비교하는 정적 검사.
- `docs/TRANSLATION_FORMAT.md`, `docs/번역작업안내서.md`: 전용 동적 F12 규칙의 데이터 형태 및 적용 경계 기술.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 동일 1.0.0 원본을 유지하며 R002 조사 결과 갱신.
- `note/update.md`: 동일 버전 신규 지원 항목에 R002 동적 F12 지원 범위만 추가. `note/번역지원모드목록.md`: 기존 1.0.0 지원 목록 유지. 원본 모드 자체 소스는 변경하지 않음.
- 새 작업 자료 `docs/records/work-history/Improved-Tab-UI-1.0.0/R002/`에 원본 인벤토리, 선행 baseline, 작업 계획, 검사 로그 및 이번 인계를 저장.

## 검증 결과 및 미확인
- `python -B docs/tools/test_improved_tab_r001.py --original ...`: **PASS**, 기존 18개 정확 키와 4개 분류/원문 보존 확인.
- `python -B docs/tools/test_improved_tab_r002.py --original ...`: **PASS**, 원본 동적 2개 Bind·ID/Label 원문과 전용 JSON·C# 가드의 정적 대조 확인.
- `python -B build/verify_release.py source`: **PASS**, 소스/F12 정적 검사.
- `python -B build/validate_translations.py`: **PASS**, 전체 152개 프로필 정적 검사.
- `python -B docs/tools/verify_workflow.py documents`: **PASS**, docs 배치 검사.
- 실제 검사 출력은 `R002-f12-checks.txt` 참조. R002 전용 검사 스크립트에서 작성 중 발견된 Python 구문 오류는 수정 후 최종 검사에서 통과. **원본 번역 로직의 실행 성공을 뜻하지 않음**.
- C# 실제 빌드/계약 테스트 **미실시**: `dotnet`, `mcs`, `csc`, `msbuild` 도구 없음. 실제 SPT/F12 게임 렌더링·설정값 보존 및 연동 모드 **미검증**.
- 원본 문자열 추출 후보 498개 및 39개 파일의 완전 감사는 이번 범위의 완료 근거가 아니며, 인계 미분류 상태 유지. 설치용 dist 배포는 만들지 않았음. 생성 ZIP은 누적 **소스 ZIP**임.
