# Improved Tab UI 1.0.0 — R006 작업 결과·검증·R007 인계

## 발견 문제와 근본 원인 판정
1. R005에서 남은 **조건부 fallback 표시 가능 위치 3개**는 원본 `InventoryTabs.DisplayName`이 로케일과 TMP 표시명을 모두 얻지 못할 때만 나타나는 안정 ID 조각이다. 현재 제공된 게임 화면·외부 탭 이름이 없어 실제 번역 오류로 **확정되지 않았다**. 저장 ID를 한글화하지 않았다.
2. 동적 F12 설정 갱신의 잠재적인 캐시 불일치: 원본 `TabSettings.Rename`은 F12 메타데이터를 갱신하고, 애드온은 Configuration Manager 표시 객체가 최초 생성될 때 원문 표시명을 캐시한다. **동일 UI 객체를 재사용하면서 원본 메타데이터만 변경할 경우** 기존 이름이 재적용될 가능성이 있다. 설치된 Configuration Manager DLL과 실행 재현이 없어 조건 충족 및 실제 결함 여부 **미확인**.
3. 한글화가 필요한 새로운 표시 문자열 또는 실행 오류를 이번 소스 검토에서 **확정하지 못했다**. `없다`고 증명한 것이 아니며, 인게임 실행·동적 객체 생명주기 확인 전 완료 판정은 보류한다.

## 조사한 파일과 영향 범위
- 원본: `Client/Eft/InventoryTabs.cs`, `TabRegistry.cs`, `InventoryTab.cs`, `UI/QuickAccess.cs`, `NavigatorRow.cs`, `RadialMenu.cs`, `WheelEditor.cs`, `Config/TabSettings.cs`, `Plugin.cs`를 다시 직접 대조. 원본 39개 파일 해시 유지 확인.
- 누적 애드온: `src/ConfigManagerProfiles.cs`, `src/ConfigurationManagerHooks.cs`, `src/ImprovedTabUiHooks.cs`, `config-ui/com.hj.improvedtabui.json`, `translations/ImprovedTabUI.json`, 현재 로더/훅 등록부와 R001~R005 인계 근거.
- 발생 위치 감사의 분모: 498개, 현행 인계 상태 `translated=41`, `non_target=436`, `blocked=21`; 게임에서 실제로 확인한 표시 문자열 498개를 뜻하지 않는다.
- R005 보류 11개 중 내부 비교 상수 8건은 `non_target`, 조건부 fallback 3건은 `blocked`. 추가로 동적 F12 3건과 원본 내장 한국어 15건은 증거 도구 한계/실행 미확인으로 blocked 유지.

## 수정한 파일
- `docs/tools/test_improved_tab_r006.py`: 원본 39개 ZIP SHA-256·최초/언어 갱신 표시 경로·다중 UI 소비·동적 F12 GUID/원문/섹션/접미부 정확성·저장 ID 보존·F12 캐시/영어 복원 지점을 **독립 정적 검사**하도록 새로 추가.
- `docs/records/work-history/Improved-Tab-UI-1.0.0/R006/baseline.json`: 변경 전 보호 파일 baseline.
- `docs/records/work-history/Improved-Tab-UI-1.0.0/R006/R006-source-contract-and-decision.md`: 원본 경로 분석, B-0/B-3/B-4, 실제 구현하지 않은 이유와 미검증 분기.
- `docs/records/work-history/Improved-Tab-UI-1.0.0/R006/handoff.json`: R005 인계 498개와 39개 파일별 검토 보존, R006 이전 인계·baseline 참조 갱신, 진행 상태 보류 유지.
- `docs/records/work-history/Improved-Tab-UI-1.0.0/R006/R006-static-checks.txt`: 모든 실행 명령과 실제 종료 코드.
- 본 작업 결과 문서.

**변경하지 않은 파일:** `src/`, `server-src/`, `build/`, `config-ui/`, `translations/`, `note/` 및 사용자 원본 모드 ZIP 전체. 따라서 새 한글화 코드가 추가·수정된 회차라고 보고하지 않는다.

## 실행 검증
| 검사 | 실제 결과 | 무엇을 검증했는가 |
|---|---|---|
| R001/R002/R003/R005/R006 정적 원본 검사 | 모두 종료 코드 0 | 기존 고정 F12, 동적 F12, 자체 사전·탐색 제목, ID/이름 분기, 신규 경로 회귀 |
| `build/validate_translations.py` | 종료 코드 0, **155 프로필** | 현재 전체 번역 JSON과 형식·정적 계약 |
| `build/verify_release.py source` | 종료 코드 0 | 현재 애드온의 런타임·F12 빌드 사전 정적 검사 |
| `verify_workflow.py documents` | 종료 코드 0 | docs 현행 폴더·규격 구조 |
| `verify_workflow.py handoff` | 종료 코드 0 | schema 2 인계 구조·원본·근거 해시 일치 |
| `verify_workflow.py handoff --require-complete` | **종료 코드 1 (미완료)** | blocked 21건 + pending 8단계 = 문제 29건; 완료 조건 미충족 |
| C# 컴파일·RuntimeContracts·패키징·실게임 실행 | **미실시** | SDK/실제 모드 런타임 미제공. 게임 화면과 기능보존은 검증하지 않음 |

## 버전·회귀·업데이트 노트
- 이번 대상 F12·일반 번역 프로필 2개 모두 원본 1.0.0과 버전 관리 대장·근거 CSV 값 일치. `2/2`, 미확인 버전 0. 원본 1.0.0에 대한 정적 버전 일치 검사이며 인게임 성공과 무관하다.
- protected 파일 변경이 0개이므로 기존 설정키, 탭 순서, 단축키, 외부 탭 이름, 영·러 등 기존 언어 자료는 소스 수준에서 동일하다. 실행 회귀는 미확인.
- 새로운 빌드·배포 기능이나 공개 변경 사항 없음: `note/update.md` 갱신 불필요. docs 현행 규칙 개정 필요 없음.

## R007 인계 및 남은 미확인
- 확인할 정확한 경계: 설치된 Configuration Manager의 `BuildSettingList` 객체 생성/재사용, 원본 `TabSettings.Rename` 호출 이후 F12 표시 객체 상태·재열기·언어 왕복.
- 실제 게임에서 확인할 항목: 외부 탭의 정상/없음 이름, F12 동적 표시/단축키 두 영역, 탐색 창/원형 메뉴/휠 편집기, `kr`/`kr-en`/`en` 왕복, 탭 추가/제거 및 순서/단축키 설정 저장·복원.
- 확인되지 않은 21건과 8개 완료 단계는 임의로 해제하지 않는다. 실제 실패가 확인되면 화면에 표시되는 **최종 문자열의 한정된 지점**을 수정하되 내부 ID·저장값은 유지하고 같은 F12 훅을 사용하는 다른 프로필도 회귀 검토한다.
- 이번 산출물은 **누적 소스 ZIP**이며 게임 설치용 DLL·배포물은 아니다.
