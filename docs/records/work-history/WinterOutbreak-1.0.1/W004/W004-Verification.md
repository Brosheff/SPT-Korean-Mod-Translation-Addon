# Winter Outbreak W004 — 검증 기록

검사 원칙: 원본 ZIP / 누적 번역 및 코드 / 선행 W001~W003 기록을 따로 확인함. 정적 검사, 컴파일, 패키징, 인게임 확인을 합산하지 않음.

- 입력 ZIP 729개 전체 CRC: 통과.
- 입력 729개 보존과 전 W003 작업 디렉터리 파일 SHA-256: 729/729 일치. 누락 2,315개는 전부 `docs/records/`.
- 원본 WinterOutbreak ZIP: 83개 파일, C# 77개, ZIP CRC 통과; 원본 파일 해시표 83개 기록.
- 기존 W001 전용 F12 44건/7분류/선택값 2건 검사: 통과.
- 기존 W002 전용 6개 호출자/알림 10개 규칙 검사: 통과.
- 기존 W003 전용 5개 상태효과/등록·언어 갱신 스코프 검사: 통과.
- W004 신규 독립 출력 경로 검사: 통과 (83개 파일의 표시 관련 검색, 6개 알림 호출, 5개 상태효과, 프로필 및 훅 매핑).
- `python -B build/validate_translations.py`: 통과 (149개 일반 번역 프로필).
- `python -B build/verify_release.py source`: 통과 (현행 정적 소스/F12 검사).
- `python -B docs/tools/verify_workflow.py documents`: 통과 (필수 최소 이력 복원 후).
- `python -B docs/tools/verify_workflow.py handoff .../W004/handoff.json --inventory .../W001/inventory.json --original .../WinterOutbreak-1.0.1.zip`: 일반 구조 검사 통과.
- `--require-complete`: 선행 원본 자동 후보·파일별 검토·단계 미완료 때문에 **실패 상태 유지** (선행 936건). 이는 곧 미번역 문구의 개수가 아님.
- C# 실제 빌드: **미실시** (`dotnet`, `csc`, `mcs`, `mono` 부재, EFT·EFTEffectManager 원본 DLL 미제공).
- SPT 4.1.6/게임 UI/Fika 실제 실행 및 설치 ZIP 덮어쓰기: **미실시**.
- 동결 사용 실패 콜백의 최종 소비 화면: **미확인 / 미연결**. 사용자가 제공한 게임 실행 증거 없이 번역 완료로 판정하지 않음.
- 원래 대량 `docs/records` 2,315개를 제거한 경량 소스에는 다른 모드의 장기 감사 증거가 대부분 미포함되어 프로젝트 전체의 이전 전수검수 증명을 재현할 수 없음.

## 부가 검사기 진입점 문제 (W004 발견 · 미수정)

- `python -B build/check_csharp_delimiters.py`를 **단독 실행**하면 검사기가 `Path(__file__).resolve().parents[2]`를 프로젝트 루트로 잘못 선택합니다. 작업 공간의 상위 디렉터리에 다른 `src`가 있으면 그 파일까지 잘못 검사하여 실패할 수 있습니다. 이번 실행에서도 상위 `src/docs/reference-data/TushonkaTerritories-3.0.0-20261125/Client/UI/FactionSelectWindow.cs`를 잘못 검사했습니다.
- `build/verify_release.py source`는 정확한 루트를 명시하여 `check_sources(root)`를 호출하므로 **정상 통과**했습니다. 같은 `check_sources` 함수를 실제 프로젝트 루트로 별도 호출한 결과도 **오류 0건**이었습니다.
- Winter Outbreak 번역과 관계없는 공통 검사기 수정은 이번 W004에서 하지 않았습니다. 직접 명령 실패를 원본 번역 코드 오류로 오판하지 않습니다.
