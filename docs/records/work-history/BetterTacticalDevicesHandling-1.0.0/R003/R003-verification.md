# Better Tactical Devices Handling 1.0.0 — R003 테스트 기록

정적 분석과 실제 실행을 구분합니다. 다음은 실제 프로젝트 작업공간에서 실행한 검사이며, Python의 문자열 변환 모의 결과를 C# 실행 결과로 주장하지 않습니다.

| 명령 | 실제 결과 | 제한 |
|---|---|---|
| `python -B docs/tools/test_btdh_r001.py` | 통과 | F12 원본 3개·분류 3개·버전·지원 목록 정적 대조 |
| `python -B docs/tools/test_btdh_r002.py` | 통과 | 전용 UI 22행·3개 Harmony Postfix·12개 대표 출력 모의 대조 |
| `python -B docs/tools/test_btdh_r003.py` | 통과 | 원본 22개 파일 해시/후보 ID 78개, 27개 직접 연결 및 51개 별도 분류, 4 동적 템플릿, F12 합성 설명, 3 화면 대입 지점/후처리 정적 역대조 |
| `python -B build/validate_translations.py` | 통과 | 전체 번역 프로필 JSON/스키마 검증. small_ui 6573건 포함(애드온 전체) |
| `python -B build/verify_release.py source` | 통과 | 런타임·F12 빌드 사전 검사. 실제 컴파일 아님 |
| `python -B build/check_csharp_delimiters.py` | 통과 | C# 구문 구분자 사전 검사. 실제 컴파일 아님 |
| `python -B docs/tools/verify_workflow.py documents` | 통과 | 현행 docs 구조 검사 |

**미실시:** `dotnet`, `csc`, `mcs` 명령이 작업 환경에 없어 C# 클라이언트 빌드와 런타임 계약 시험을 실행하지 못했습니다. SPT 4.1.6 실제 실행·BepInEx 플러그인 설치·Harmony 패치 유효성·TMP 한글 글꼴/줄바꿈·레이드 휠 조작·무기 검사 창 조작·서버 저장은 확인하지 못했습니다. 패키징된 게임용 배포판도 만들지 않았습니다. 누적 소스 ZIP을 별도로 작성해 압축 무결성 검증을 진행합니다.

**원본 기능 보존:** R002의 `src/`, `translations/`, `config-ui/`, `build/` 보호 파일은 R003에서 변경하지 않았습니다. R003에서는 `docs/records/work-history/` 감사 자료와 `docs/tools/` 검사기, `docs/reference-data/` 원본 경로 사본만 추가했습니다. 실제 기능 회귀 여부는 인게임 미검증으로 유지합니다.

**R003 버전 근거 오류:** 최초 Schema 2 강제 완료 검사에서는 R002의 근거 CSV와 대장 표 불일치로 `version ledger mismatch` 1건을 발견했습니다. R003에서 버전 대장의 누락된 프로필 2행을 추가하여 재검사합니다.

**최종 인계:** `python -B docs/tools/verify_workflow.py handoff --original /mnt/data/BetterTacticalDevicesHandling-master.zip --inventory docs/records/work-history/BetterTacticalDevicesHandling-1.0.0/R003/inventory.json --manifest docs/records/work-history/BetterTacticalDevicesHandling-1.0.0/R003/handoff.json --require-complete`를 다시 실행해 `OK: GPT handoff evidence; NOT proof of build, runtime execution or human review quality`를 확인했습니다. 진행 단계 11개의 **정적 인계**와 후보 78건의 형식·근거 정합성 확인이며 빌드/게임·실제 작업 품질을 자동 보장하지 않습니다.
