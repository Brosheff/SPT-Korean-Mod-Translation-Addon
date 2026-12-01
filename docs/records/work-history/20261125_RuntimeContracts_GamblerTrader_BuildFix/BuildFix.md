# v1.0.7 RuntimeContracts 컴파일 실패 수정 기록 — 2026-11-25

## 사용자 제공 증거

- `BUILD_DISTRIBUTION` 클라이언트 net48 및 서버 net10.0 DLL 컴파일 성공.
- `build/run_runtime_contracts.ps1`가 실행하는 `build/RuntimeContracts/RuntimeContracts.csproj` 컴파일에서 `src/ClientLocaleModOverlay.cs(477,29)`의 `CS0103` 발생: `GamblerTraderOddsLocale` 식별자 미확인.
- RuntimeContracts 컴파일 실패 이후 배포 작업이 중단됨.

## 원인 조사

- `src/ClientLocaleModOverlay.cs`는 동적 도박 확률 설명을 처리할 때 `GamblerTraderOddsLocale.TryRender`를 호출함.
- 실제 구현은 `src/GamblerTraderOddsLocale.cs`에 있으며 네임스페이스는 `SPT.ModKoreanAddon`으로 일치함.
- `SPT_Mod_Korean_Addon.csproj`는 `src\**\*.cs`를 자동 포함하므로 클라이언트 빌드가 가능함.
- `RuntimeContracts.csproj`는 필요한 운영 소스 파일의 명시적 목록을 유지함. 이 목록에서 `GamblerTraderOddsLocale.cs`가 누락되어 전용 빌드에서만 CS0103이 발생함.
- RuntimeContracts에 포함된 운영 소스에서 참조하는, 별도 src 파일에 선언된 다른 로컬 타입을 정적 검색한 결과 추가 누락은 발견하지 못함(정적 검색 범위에 한정).

## 변경 파일

1. `build/RuntimeContracts/RuntimeContracts.csproj`: 운영 소스 목록에 `..\..\src\GamblerTraderOddsLocale.cs` 추가. 실제 번역/확률 로직은 변경하지 않음.
2. `build/verify_release.py`: 사전 소스 검사에 `check_runtime_contract_source_closure` 추가. RuntimeContracts에 포함한 C#에서 호출하는 로컬 타입의 파일 누락과 명시된 소스 파일 부재를 경고함. 이 검사는 C# 컴파일의 대체물이 아님.
3. 본 기록: `docs/records/work-history/20261125_RuntimeContracts_GamblerTrader_BuildFix/BuildFix.md`.

## 실행 검증 및 한계

- `python -B build/verify_release.py source`: 통과.
- `python -B docs/tools/verify_workflow.py documents`: 통과.
- `python -B build/validate_translations.py translations`: 149개 프로필 통과.
- `python -B build/check_csharp_delimiters.py`: 통과.
- `python -B docs/tools/test_build_independence.py`: 12개 독립성/회귀 시험 통과.
- `python -B docs/tools/test_gambler_trader_odds.py`: 30개 기존 상자 정적 검사 통과.
- 사전 검사 음성 시험: 누락 없는 현재 소스 통과, csproj에서 GamblerTraderOddsLocale 참조를 제거하면 감지, 포함 경로를 존재하지 않는 파일로 바꾸면 감지, 복구 후 통과.
- `dotnet build build/RuntimeContracts/RuntimeContracts.csproj` 및 `.NET Framework 4.8` 실행: **미실시**. 현 실행 환경에 dotnet, mono, msbuild가 설치되어 있지 않음.
- SPT 게임 내 표시: 미실시. 사용자 원본 오류 로그는 확인했으나 수정 후 사용자 Windows 재빌드 결과는 아직 확보되지 않음.

## 작업 범위 및 보존

- 원본 사용자 전달 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-UpdateNote-Source.zip`.
- `translations/`, `config-ui/`, `src/`, `server-src/`, `note/update.md` 및 그 외 기존 파일은 수정하지 않음.
- 초기 오류는 검증 프로젝트의 소스 목록 누락이므로 원본 번역 JSON이나 호환 대상 모드 기능을 변경할 근거가 없음.
