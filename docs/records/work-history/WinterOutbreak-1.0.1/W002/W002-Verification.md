# Winter Outbreak 1.0.1 — W002 검증 기록

## 수행한 정적 검사

- `python -B docs/tools/test_winter_outbreak_w001.py`: 통과. 기존 F12 44개, 7분류, 선택값 2개 보존. 지원 모드 목록의 W002 GUID 묶음 허용 검사 조건만 추가.
- `python -B docs/tools/test_winter_outbreak_w002.py`: 통과. 원본 알림 6곳, 분기별 10규칙, 날씨 3종, 설치 제한 숫자 0/1/6/30, 재료 3분기, 노출도 수치 세 조합(점·쉼표·음수), 영어 유지·원문 불일치·비대상 원문 모형 검사.
- `python -B build/validate_translations.py`: 149개 일반 번역 프로필의 형식 검사 통과. JSON 스키마/변수 일치가 실행을 의미하지는 않음.
- `python -B build/verify_release.py source`: 런타임 소스/F12 정적 검사 통과.
- `python -B docs/tools/verify_workflow.py documents`: 문서 배치 검사 통과.
- `python -B build/build_supported_mods.py`: 기존 F12와 신규 알림을 Winter Outbreak 1.0.1 단일 항목으로 출력, `알림·오류, F12 설정`.

## 검증 한계와 남은 문제

- 애드온에 추가한 GUID 매핑이 실제 BepInEx/Mono `StackTrace`에서 호출자 WinterOutbreak로 판정되는지는 실행 미확인. 일반 함수 출력을 범용으로 무제한 치환하지 않았음.
- 동결 음식 알림은 원본 `NotificationManager` 경로에 연결했으나 `Result<IMedsController>` 콜백 오류 문자열은 **미연결**. EFT UI의 오류 결과 소비 지점을 원본 ZIP과 현재 참조 파일만으로 특정하지 못하여 위험한 전역 훅·원본 수정은 수행하지 않았음.
- `StormExposure.cs` 상태 효과 이름 5개 및 Fika 사용자 표시 경로는 W003, 전체 원본 사용자 표시 역대조는 W004 대상.
- .NET CLI/C# 컴파일러와 실제 게임 환경이 확보되지 않아 실제 컴파일, 배포 ZIP, 실게임 알림·F12 화면, 설정 저장/복원 시험은 실시하지 않음.
- W001 inventory의 추출 후보 842개 및 원본 83개 파일의 선행 미검토 상태는 해소되었다고 주장하지 않음. 인계의 `--require-complete`는 차단되어야 함.

## 판정

`NotificationManager` 경로의 번역 데이터와 연결 정적 검사는 통과. W002 범위 중 `Result<IMedsController>` 콜백은 미완료이며 전체 게임 한글화/엄격 인계는 미완료.
