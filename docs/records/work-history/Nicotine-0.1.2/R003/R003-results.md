# Nicotine 0.1.2 — R003 실제 변경·검증 기록

- 원본: `docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip` (원본 변경 없음). 누적 입력: R002 ZIP.
- 실제 서버 구현: `server-src/SPT_Mod_Korean_Server/NicotineLocales.cs` 신규. Nicotine 0.1.2 서버 GUID 및 버전 확인 후 Preload+80101에 한국어 로케일 transformer 등록. `config.json`에서 `enabled`, `packs.describe`, 팩 ID를 읽기 전용으로 확인. 원본이 생성해 기존 설명 **끝에 덧붙인** 고정·동적 영문 문단이 검증된 구조와 일치할 때 그 suffix만 교체. 원문 불일치, 미확인 설정/버프 표현, 모드 미설치·다른 버전, 비한국어, 비활성/설명 끔에서 원래 값을 보존하도록 코드 작성. 같은 한국어 문단의 중복 후처리 방지 분기 작성.
- 원본 문구를 분리하지 못하는 일반 locale 정확 원문 매칭의 제약 때문에 기존 `translations/Nicotine.json`과 다른 모드의 JSON 프로필은 변경하지 않음. 신규 채널, JSON의 허위 전체 `source`, 범용 훅, 원본 모드 패치를 만들지 않음.
- 버전 기록: 관리 대장과 근거 CSV에 R003 전용 서버 후처리 정적 조사 결과 추가. 프로필 버전 0.1.2 자체는 불변.
- 정적 검사: `docs/tools/test_20261126_nicotine_r003.py`, 기존 R001/R002 시험, build/validate_translations.py, build/verify_release.py source, docs/tools/verify_workflow.py documents. 각각의 명령별 실제 출력은 `static-checks.txt`에 보관.
- 본 환경에 `dotnet`, `msbuild`, 실제 SPT 4.1.6 서버/게임 클라이언트가 없어 **C# 컴파일 및 실제 인게임 검증 미실시**. 기본/사용자 지정 설정에서 실제 동적 영어 결과가 클라이언트까지 전달되는지 최종 스냅샷이 없으며, 버프 외 사용자 임의 스킬명은 보호 차원에서 원문 유지될 수 있음.
- R001 알림 17행 및 R002 F12 4개는 소스 파일 미변경, 기존 정적 검사 재실행. R004 전수 후보·사용 실패 콜백·게임 회귀 확인은 진행하지 않음.
