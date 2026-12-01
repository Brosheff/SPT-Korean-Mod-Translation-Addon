# Winter Outbreak 1.0.1 — W004 원본 역대조 및 경량 누적본 인계

## A. 실제 기준과 범위

- 사용자 재전달 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-WinterOutbreak-W003-Source.zip` (약 7.3MiB, ZIP 729개 항목).
- 검증 원본: `docs/reference-data/WinterOutbreak-1.0.1/WinterOutbreak-1.0.1.zip` SHA-256 `f4f8ad137d6238f83a7898e8710cb362dfde2759a59a4f37de5b397da5158b35`.
- `WinterOutbreakPlugin.cs`: GUID `com.harmonyzt.winteroutbreak`, 버전 `1.0.1`. SPT 4.1.6 애드온의 버전 근거 및 기존 프로필 `mod_version=1.0.1` 유지.
- 원본 ZIP 83개 실제 파일 중 C# 77개. 원본 파일별 해시·자동 검색 표지자는 `W004-Original-File-Survey.csv` 참조. 이 표는 수동 전수 의미 검사의 완전성 증명이 아님.
- docs: `AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md` 및 문서·배포 규칙 확인.

## 경량본과 이전 W003 원본 대조

- 이전 W003 작업 디렉터리에 보존된 파일 3,044개와 사용자 재전달 ZIP의 729개를 SHA-256으로 대조: **유지된 729개 모두 내용 일치**.
- 빠진 2,315개는 모두 `docs/records/` 안의 기록. `src`, `translations`, `config-ui`, `build`, `note`, 현행 매뉴얼, 참조 원본을 제외/수정한 파일은 발견되지 않음.
- 규칙/검사에 필요한 최소 28개만 **이전에 실제 작성된 W003 작업 디렉터리에서 그대로 복구**: 버전 대장·근거 CSV(2), 끊어진 현행 문서 링크가 가리키는 과거 감사 기록(1), W001~W003 관련 기록(25). 프로젝트 전체 2,315개 기록은 복구하지 않았음.
- Winter Outbreak 및 다른 모드 번역/실행 코드·F12 프로필 변경 없음. W004는 조사 검사기와 인계 증거만 추가.

## B-0 / B-3 — 출력 경로의 독립 재추적

| 경로 | 원본 공급·호출 | 현행 애드온 소비 | 판정 |
|---|---|---|---|
| W-F12 | 원본 77개 C#의 `BindSetting` 44건, 7개 설정 분류, `SnowShaderQuality` 2개 값 | `config-ui/com.harmonyzt.winteroutbreak.json` → `ConfigManagerProfiles` → `ConfigurationManagerHooks` | 원문·키·설명·표시 규칙 정적 일치 / 게임 미검증 |
| W-NOTICE | `WinterOutbreakPlugin.cs` 1곳, `Bonfires.cs` 3곳, `FrozenFood.cs` 1곳, `BonfireExposure.cs` 1곳: `NotificationManager.Display*Notification` 총 6곳 | `src/DisplayHooks.cs:BeforeNotification`에서 BepInEx GUID별 `notifications` 선택 → `translations/Winter Outbreak.json` 10가지 규칙 | 고정·템플릿 수치·호출자 조건 정적 일치 / 런타임 콜스택 미검증 |
| W-EFFECT | `StormExposure.cs:RegisterEffect<T>`에서 5가지 `EffectOptions.DisplayName` 등록 | `src/WinterOutbreakEffectLabels.cs` → 등록 객체·소유자·원문 검사 후 `EFTEffectManager.EffectsManager.DisplayNames` 갱신, 언어변경·해제 시 처리 / `small_ui` 5건 | 정적 구조 대조 / 외부 EFTEffectManager DLL 및 게임 미검증 |
| W-FROZEN-RESULT | `FrozenFood.cs:FrozenFoodHandsPatch.Prefix`에서 `Result<IMedsController>(null, FrozenMessage)`를 `Callback<IMedsController>`로 전달 | 일반 알림 훅은 `Result` 콜백에 개입하지 않음 | **미연결 유지**. 외부 EFT 콜백 소비자 소스/실행 확인 필요. 새로운 전역 훅 추가하지 않음 |
| W-FIKA | `FikaAddon/WinterOutbreakFikaPlugin.cs` 및 `WinterPacket.cs` | 동기화의 패킷 `Text`와 `WinterPacketKind`, 경고 로그는 UI 번역 대상 아님 | 프로토콜 변경 없음 / Fika 실행 미검증 |

부가 조사: `FrozenFood.cs`의 아이템 위에 덮는 빙결 아이콘은 렌더링용 Sprite이며, 본문 텍스트를 그리는 자체 GUI 경로는 검색되지 않음. `Logger.Log*` 문구는 게임 내 표시 텍스트와 분리했음. 원본 에셋·외부 게임 DLL/모드 로더의 텍스트는 확인 가능한 범위 밖.

## B-4 — 표시 정책 및 기능 보존

- `kr`, `kr-en`: F12/알림/효과 상태 이름은 한국어 본문만 사용. `en` 등은 원문 유지. 미확인 화면은 확인하지 않은 것으로 판정.
- 모닥불 한도 `{count}` 및 노출도 `{with}`, `{hidden}`, `{again}`의 삽입값은 변환하지 않으며 기존 검증에 0·양수·소수점·쉼표 예시 포함.
- F12 원본 저장 GUID·section·key·enum 및 겨울 날씨 계산·동상 피해·모닥불 소모·Fika 패킷은 변경하지 않음.
- `W-FROZEN-RESULT`는 별도 경로로 보류: 알림 번역 적용을 이 콜백의 최종 화면 번역으로 일반화하지 않음.
- 훅/결과물의 실제 DLL·SPT 앱에서의 표시, 언어 변경·재접속·모드 미설치 경로는 인게임 증거 미확보.

## 파일 변경과 공개 문서

- 추가: `docs/tools/test_winter_outbreak_w004.py`, 본 `docs/records/work-history/WinterOutbreak-1.0.1/W004/` 검사·증거 파일.
- 최소 이력 복원 외 **기존 파일 수정/삭제 없음**. 원래 2,315개 기록을 복구했다고 주장하지 않음.
- `note/update.md`: 아직 동일 v1.0.7의 개발 중간 단계이므로 미수정. 기존 지원 모드 목록과 `mod_version` 유지.
- 정적 검사 통과가 C# 실제 빌드·게임 적용 성공을 의미하지 않음.

## 추가 발견 — 독립 C# 사전 검사기의 루트 계산

`build/check_csharp_delimiters.py`의 단독 진입점은 상위 폴더를 실제 프로젝트보다 한 단계 높게 잡는 문제가 있습니다. 이번에는 스크립트를 변경하지 않고 `build/verify_release.py source`의 정상 경로 및 `check_sources(실제 프로젝트 루트)`를 이용하여 C# 원본 검사 0건 오류를 확인했습니다. 단독 명령을 제대로 수정·회귀 검증하는 작업은 별도 범위입니다.
