# Nicotine 0.1.2 — R001 알림 한글화 결과

## 발견한 문제 및 원인
- `Nicotine.Client/Addiction.cs`와 `LighterRule.cs`는 EFT 공통 알림 API에 영어 텍스트를 직접 전달한다.
- 기존 애드온 `src/DisplayHooks.cs`는 이 API를 후킹하지만 `com.nicotine.client` GUID가 `ProfileByPluginGuid`에 없어 Nicotine의 어셈블리에 매칭되는 번역 프로필을 고르지 못한다.
- 서버 설정에서 내려오는 기본 금단 메시지 및 과다 흡연 메시지는 원문 문자열이 동일할 때만 애드온의 `notifications` 채널에서 번역한다.

## 실제 변경
- `src/DisplayHooks.cs`: `com.nicotine.client` → `Nicotine` 한 줄 등록. 알림 엔진·Harmony 패치/호출 조건은 그대로 둠.
- `translations/Nicotine.json`: 새 프로필 `mod_version=0.1.2`, 정확한 영어 고정 알림 16종 및 숫자 두 개를 캡처하는 `regex_segment` 알림 1종. 총 17행.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 0.1.2 검증 원본과 정적 범위 기록.
- `note/번역지원모드목록.md`: 생성기로 지원 목록 갱신. R001은 알림만, F12 및 서버 설명은 미구현.
- `docs/reference-data/Nicotine-0.1.2/`: 원본 ZIP 및 두 클라이언트 출력 경로 C# 파일의 무수정 참고 사본.
- `docs/records/work-history/Nicotine-0.1.2/R001/`: 기준 스냅샷, 원본 후보 목록, schema 2 진행 인계, B-0/B-3/B-4 분석과 문장별 의미 검토.
- `docs/tools/test_20261126_nicotine_r001.py`: 이번 모드 원본↔번역/후크 정적 회귀 검사.

## 근거와 검증 수준
- 원본에는 알림으로 전달되는 **고정 문자열 16종과 동적 보간식 1종**이 있다. `Too many, too fast...`는 클라이언트 `Models.cs`와 서버 `NicotineConfig.cs`에 중복으로 정의되지만 동일한 영어·의미로 1개의 번역 행을 사용한다. schema 2 inventory의 정적 문자열 후보 17곳(원문 중복 포함)은 16개 정확 매칭 행으로 연결했고, 동적 보간식은 자동 후보 문자 그대로와 regex source가 다르므로 전체 완료용 구조 검사는 추후 처리해야 한다.
- 초기 `verify_release.py source`는 지원 목록 재생성 전 불일치로 실패했고, `build_supported_mods.py` 실행 후 재검사 통과.
- `build/validate_translations.py` — 통과.
- `docs/tools/test_20261126_nicotine_r001.py` — 통과: 원본 문자열·GUID·로더 코드·동적 숫자 보존 및 음성 입력 정적 검사.
- `build/verify_release.py source` — 통과(정적 검사이며 C# 컴파일은 아님).
- `docs/tools/verify_workflow.py documents` — 통과(문서 배치 검사).
- `docs/tools/verify_workflow.py handoff` — 진행 인계의 구조·해시·부분 번역 연결 검사 통과. 미완료 후보 322개 및 뒤 회차 범위가 남으므로 `--require-complete`는 실행하지 않음.
- 원본 Nicotine ZIP은 수정하지 않았고, 애드온의 그 외 C# 및 번역 프로필은 변경하지 않았다. 기존 알림 시스템의 코드 구조는 보존했으나 게임 실행 회귀 시험은 미실시.

## 남은 작업과 미확인
- R002 F12 설정 이름·설명·분류 4개.
- R003 서버의 담배 팩 동적 설명을 영어가 아닌 한국어로 덧붙이는 처리.
- 원본 라이터 `callback?.Invoke(Result<IMedsController>(null, "No lighter"))` 실패 문자열은 직접 알림이 아니라 UI 최종 표시 근거가 없어 보류.
- 서버 config.json에서 사용자가 메시지를 바꾸면 기본 정확 매칭 번역은 적용되지 않으며 해당 사용자 문구는 원문 보존.
- C# 실제 빌드, 애드온 DLL 배포, EFT/SPT 게임 표시와 알림 시점/타 플러그인 간섭은 **모두 미실시·미확인**.
- `nicotine.bundle` 바이너리가 사용자 제공 원본 소스 ZIP에 없어 실제 흡연 시나리오 전체 게임 실행 테스트를 수행할 수 없음.
