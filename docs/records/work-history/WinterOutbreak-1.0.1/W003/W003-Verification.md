# W003 — 검증 결과

- W003 원본 효과 등록 5건과 번역 5행·GUID·버전·5개 개별 필드 대응 정적 검사 통과.
- Fika protocol `3`·날씨 preset 네트워크 경로 무변경 정적 검사 통과.
- W001 F12 44개 설정·7개 분류·2개 선택값 회귀 검사 통과.
- W002 NotificationManager 호출 6곳·번역 10변형 회귀 검사 통과.
- 전체 일반 번역 프로필 149개 형식, 전체 소스/F12 정적 검사 통과.
- C# 문자열/구분자 정적 검사 및 docs 배치 검사 실시.
- 최종 엄격 인계는 W004와 원본 파일/자동 후보의 미검수로 통과 불가. 별도 보류를 완료로 바꾸지 않음.
- .NET SDK, EFT 및 SPT runtime, EFTEffectManager 실 DLL 없음. 컴파일/실행/인게임/실제 Fika 연결 미실시.

## 실제 재실행 기록 (2026-11-25)
- `python -B docs/tools/test_winter_outbreak_w001.py`: PASS (77개 C#, F12 44개/7분류/2 열거형)
- `python -B docs/tools/test_winter_outbreak_w002.py`: PASS (알림 호출 6곳/10문구)
- `python -B docs/tools/test_winter_outbreak_w003.py`: PASS (원본 등록 5건 ↔ 번역 5건 ↔ 제한적 C# 표시 사전 수정 경로)
- `python -B build/validate_translations.py`: OK (일반 번역 프로필 149개)
- `python -B build/verify_release.py source`: OK (source/F12 정적 검증)
- `python -B build/check_csharp_delimiters.py`: OK (C# 구분자 검사, 컴파일 아님)
- `python -B docs/tools/verify_workflow.py documents`: OK
- `python -B docs/tools/verify_workflow.py handoff --manifest .../W003/handoff.json --inventory .../W001/inventory.json --original .../WinterOutbreak-1.0.1.zip`: OK (일반 인계)
- `... handoff --require-complete ...`: FAIL 936건 (자동 후보 842개 보류 + 원본 검토 83개 보류 + 단계 11개 보류). 실제 미번역 936개라는 뜻은 아님.
- 실행 환경에서 `dotnet`, `csc`, `mcs`, `mono`, EFT/EFTEffectManager DLL 및 실제 SPT 게임 실행 환경 없음. 인게임 검증 불가.
