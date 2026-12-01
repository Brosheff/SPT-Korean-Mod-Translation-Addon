# R007 검증·변경 파일·인계

## 새로 확인한 내용과 실제 수정
- 번역 데이터 누락·서로 다른 영어 원문의 충돌: **이번 정적 감사 범위에서 신규 확정 0건**. 전체 게임 내 누락이 0건이라는 뜻은 아니다.
- 기존 `translations/`, `config-ui/`, `src/`, `server-src/`, `build/` 및 관련 공개 `note/` 문서는 수정하지 않았다. 원본 모드 ZIP도 수정하지 않았다.
- GPT 작업 자료만 `docs/records/work-history/Three-Mods-R007/`, `docs/tools/`에 추가. WTT 원본 ZIP 사본을 `docs/reference-data/WTT-Legends-1.0.1/`에 근거로 추가.
- `note/update.md`는 현재 공개할 설치형 빌드와 직전 실제 공개 버전의 완전한 차이를 확정하지 못하므로 변경하지 않았다. `note/번역지원모드목록.md`, 버전 대장·근거 CSV도 현재 프로필 버전과 일치하여 변경 없음. 문서 개정 사항 없음.

## 독립 회귀 시험
- `docs/tools/test_three_mods_r007.py`: 3개 실제 원본 ZIP의 SHA-256, 독립 소스 로케일 집합(57/108/48/63)과 애드온 프로필의 **모든 키·source**, 공유 16종 MSGA source 일치, 중복 등록 방지, F9/F12 정적 연결, 등록 코드·퀘스트 조건 12개·프리셋 2개, versioning CSV 일치, WTT Debug 원본과의 바이트 일치 및 설명 숫자 보존 검사.
- 검사기 자체 확인: in-memory 원문 값을 일부러 변경하거나 Judge의 번역 행을 삭제한 상황에서 실패하는지 검증. 실제 프로필은 변경하지 않음.
- R001~R006 기존 6개 검사기, `build/validate_translations.py`, `build/verify_release.py source`, `build/check_csharp_delimiters.py`, `build/audit_locale_integrity.py`, `docs/tools/verify_workflow.py documents` 모두 통과. 출력은 `R007-static-tests.txt`.
- 실제 C# 컴파일, RuntimeContracts 실행, 배포 ZIP 빌드, SPT 서버·클라이언트 인게임 테스트는 수행하지 않음. `dotnet`/`csc`/`mcs` 실행기가 현재 환경에 없음.

## Schema 2 인계와 누적 기준선
- 이전 세 회차의 소스에서 원본 인계를 재검증했다. Judge R002와 Lots R005의 **당시 누적 소스 ZIP에서** 일반 `handoff` 검사는 각각 통과. WTT R006의 일반 검사는 현재 소스에서도 통과했다. 근거: `R007-historical-handoff.txt`, `R007-handoff-status.txt`.
- 이전 Judge R002와 Lots R005의 `handoff.json`을 **더 나중 누적본인 WTT R006**에서 재검사하면 `regression change list mismatch`가 발생한다. 해당 기준선은 이후 회차의 신규 파일과 맞지 않는 역사적 스냅샷이므로, 과거 기록 자체를 새로운 기준선으로 덮어써서 통과시키지 않았다.
- 세 모드의 `--require-complete` 검사는 모두 **미통과**다. 5,278개 blocked 원본 후보, 일부 pending file_reviews와 원본 DLL 등 미해석 파일, 소스/런타임 미확인 단계가 남는다. 과거 상태를 새 회차에서 임의로 완료로 승격하지 않았다.
- 신규 작업 전 `baseline.json`을 작성했다. R007은 기존 소스/번역 동작을 변경하지 않은 **정적 재감사와 기록 보강 회차**이며, 게임/빌드/배포 작업 완료를 의미하지 않는다.

## 이후 필요한 확인과 변경 제한
- 신규 번역을 추가해야 하는 근거가 확인되지 않아 현재는 기존 결과를 보존한다. 특히 다른 모드에 연결된 로케일 ID를 복제하거나 Preset.Name의 미확인 로케일 키를 생성하지 않는다.
- 사용자에게 소스를 제출할 때는 전체 누적 소스 ZIP을 제공하되, 원본 ZIP·참고 자료는 `docs/reference-data/`에만 둔다. 사용자용 설치형 ZIP이라고 표기하지 않는다.
- **남은 검증:** The Judge GUI의 빌드·입력/글꼴/언어, 프리셋 최종 표시; Lots 단독·MSGA 함께 설치 시 공유탄 로케일·출처; WTT 아이템·퀘스트 동작 및 실제 로케일 스냅샷, 바이너리 내부 미확인.
