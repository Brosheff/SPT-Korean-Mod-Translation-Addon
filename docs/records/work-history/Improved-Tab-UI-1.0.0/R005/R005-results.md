# Improved Tab UI 1.0.0 — R005 결과 (분석/인계 회차)

## 확인한 원인과 범위
- R004 보류 11개는 서로 동등한 사용자 표시 문구가 아닙니다. 소스 분기에서 `IsVanilla`의 8개 비교 상수는 화면 문자열이 아닌 내부 분류용이며, `StableId/CleanKey`의 3개 문자열은 이름 조회 실패 시 조건부로 UI에 도달할 수 있습니다.
- **확인된 결함:** R004 감사가 분류용 문자열 8건까지 게임 화면 fallback처럼 통합 보류한 것은 **분류 근거가 너무 넓었다는 문제**였습니다. R005에서는 이 8건을 원본 코드로 확인해 `non_target`으로 수정했습니다. 게임 내 미번역이 실제로 해결된 것은 아닙니다.
- 동적 F12는 기존 `TabSettings.Rename` 갱신과 애드온 `ConfigurationManagerHooks` 표시 객체 캐시가 관여합니다. GUI 라이브러리·실행 조건이 없으므로 표시명 변경 실패 **미확인**. 원본 이름·저장 ID 불변.
- R004 현행 498개 후보 상태: `non_target 428, translated 41, blocked 29` → R005 `non_target 436, translated 41, blocked 21`. 보류 21건 = 위의 조건부 fallback 3 + R004의 동적 F12 3 + 원본 한국어 사전 재사용 15. 후자의 18건은 현행 handoff 증거 스키마 한계에 따라 보류 유지하며, 영어 미번역 18건을 뜻하지 않습니다.
- 기존의 `config-ui/com.hj.improvedtabui.json`, `translations/ImprovedTabUI.json`, `src/ImprovedTabUiHooks.cs`, `src/ConfigManagerProfiles.cs`, `src/ConfigurationManagerHooks.cs`는 변경하지 않았습니다.

## 인계상 보존할 기능
- 원본 모드의 탭 내부 ID, F12 설정값, 단축키, 탭 정렬/저장, 자체 영어·한국어 사전, 외부 모드가 소유한 이름/로케일을 바꾸지 않음.
- 변경된 문서는 `docs/records/work-history/.../R005/` 아래에서만 관리하며, **새 정적 검사기 한 개**는 `docs/tools/test_improved_tab_r005.py`에 추가함.
- `note/update.md`는 배포 전 기능 변경이 없어 수정하지 않음.

## 검증 수준
- `R005-static-checks.txt`에 실제 명령·결과 기록.
- C# 빌드/런타임 계약 실행·게임 UI 렌더·설정 재열기·한영 전환 미실시. 누락·기능 손상 없음의 최종 판정은 보류.
- 소스 ZIP은 누적 작업 기록 포함용이며 설치·배포 ZIP이 아님.

## 누적 애드온에서 발견한 인계 증거 노후화
- R004에서 참조한 `src/Plugin.cs` 해시가 BodyCamera R004 누적본과 달라 41개 `translated` 대상의 최초 schema 2 검사가 실패했습니다. 현재 등록부를 다시 열어 `ConfigManagerProfiles` 생성과 `ConfigurationManagerHooks.Enable` 및 Improved Tab UI 자체 훅 호출을 확인한 뒤 R005 인계에서 **증거 해시 41건을 갱신**했습니다. 번역 내용 변경이나 실제 게임 검증으로 계산하지 않습니다.

## R005 실제 실행한 정적 검사
- `test_improved_tab_r001.py`, `r002.py`, `r003.py`, 신규 `r005.py`: 전부 종료 코드 0. 원본 설정/사전/고정 제목 및 조건부 fallback 분기와 애드온 연결을 **정적** 대조.
- `build/validate_translations.py`: 현재 누적 소스의 155개 프로필 JSON 검사 통과 (R004 과거 기록의 153개와 분리). 기존 기능의 실제 게임 출력은 시험하지 않음.
- `build/verify_release.py source`: 런타임 소스/F12 정적 검사 통과.
- `docs/tools/verify_workflow.py documents`: GPT 문서 구조 검사 통과.
- schema 2 `handoff`: 현재 원본 후보 498개, 분류·파일별 근거·전후 해시의 정합성 검사 통과.
- schema 2 `handoff --require-complete`: **예상된 실패** (보류 21개, 필수 미완료 단계 8개; 총 오류 보고 29건). 미완료 상태를 인위적으로 완료 처리하지 않음.
- `dotnet` SDK 및 SPT 게임 환경 부재: C# 컴파일, 실제 F12/훅 동작, 인게임 화면·조작·언어 왕복 검증 미실시.
- 상세 실행 명령과 실제 결과: `R005-static-checks.txt`.
