# W001 정적 검증 기록 — Winter Outbreak 1.0.1

## 입력 근거

- 누적 기준 `SPT-Korean-Mod-Translation-Addon-v1.0.7-TushonkaTerritories-R003-Source.zip`: SHA-256 `0244ab7afa1fe4e09ea9dbea3604570c1e486c44766aa780acbf5b99acc5ad51` / 3,012 항목.
- 대상 `WinterOutbreak-1.0.1.zip`: SHA-256 `f4f8ad137d6238f83a7898e8710cb362dfde2759a59a4f37de5b397da5158b35` / 83 실제 파일, 77 C# (원본 아카이브 엔트리 89개, 디렉터리 포함).
- 애드온 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md` 및 관련 배포 문서의 적용 조건 확인.
- 원본 영어 설정/설명 검증: [W001-F12-Audit.csv](W001-F12-Audit.csv), 각 행 파일·라인 근거.

## 실행된 검증 및 증거 범위

| 검사 | 실제 결과 | 판정 범위 |
|---|---|---|
| 사용자 입력 ZIP 전체 CRC | 통과 | ZIP 압축 및 해제 가능성 |
| `python -B docs/tools/test_winter_outbreak_w001.py` | 통과 | 원본 C# 77개, F12 44개 원문·설명, 7개 category, 2 enum 선택값, 설명 숫자 보존 및 버전·목록 대조 |
| `python -B build/validate_translations.py` | 통과(일반 번역 148 프로필) | 기존 locale/UI JSON 형식; 별도 F12 검사가 필요함 |
| `python -B build/verify_release.py source` | 통과 | 소스/F12 정적 조건, C# 빌드 아님 |
| `python -B build/check_csharp_delimiters.py` | 통과 | C# 구분자 정적 확인, C# 컴파일 아님 |
| `python -B docs/tools/verify_workflow.py documents` | 통과 | 작업 문서 배치 규칙 |
| `python -B build/build_supported_mods.py` | 통과 | 지원 목록에 F12 전용 Winter Outbreak 1.0.1 1항목 추가 |
| `python -B docs/tools/verify_workflow.py handoff ...` | 통과 | schema 2 진행 인계 정합성 검사, 전체 완료 판정 아님 |
| `python -B docs/tools/verify_workflow.py handoff ... --require-complete` | 실패(의도한 보류 유지) | 전체 모드의 자동 추출 후보 842개와 파일별 검토 83건, 단계 증거 미완료; 실제 누락 한글화 개수와 다름 |
| C# 실제 빌드 / BepInEx F12 화면 / 한국어·한영병기·영어 왕복 | 미실시 | `dotnet`, `csc`, `msbuild`와 SPT 게임 실행 환경 없음 |

## B-4 검수

- 영어 source의 숫자 값은 한국어 설명에서 동일하게 유지하는 전용 검사를 수행했습니다. `0`, `1`, `25 HP`, `22:00~04:00`, `40~150m` 등 원문 기계값 유지. 해당 값을 게임 설정값으로 직접 기록하는 행은 없습니다.
- `High/Low`는 원본 `SnowShaderQuality` 두 멤버의 **표시값만** 번역합니다. 저장된 enum은 그대로입니다.
- F12 source guard가 GUI에서 원본과 다른 실제 문자열을 받으면 번역을 건너뛰는 경로가 있으므로, 게임 스크린샷/실제 GUID 및 설정 표시값이 없는 상태에서 인게임 완전 적용을 선언하지 않았습니다.
- W002/W003 원본 알림과 상태 효과는 이번 W001 범위가 아니므로 원문 그대로 남아 있습니다.

## 현행 완료 상태

- 원본 설정 공급/번역 데이터 작성: W001 범위 정적 완료.
- 적용 소비자 코드 확인: 일반 BepInEx ConfigurationManager 코드를 확인했지만 실행/후속 화면 갱신 경로 미검증.
- 실제 DLL 및 게임 적용: 미실시.
- schema 2 `handoff.json`의 후보 blocked/pending 판정은 유지(842 candidates, 83 file_reviews), `--require-complete` 미통과.
