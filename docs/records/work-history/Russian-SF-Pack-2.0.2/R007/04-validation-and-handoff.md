# Russian SF Pack 2.0.2 — R007 검증 및 누적 인계

## 1. 발견 사항·문제 원인

- `RussianSFPack.OnLoad`가 WTT 아이템 등록 → 프라퍼 판매 구성 등록 → 기존 퀘스트 조건 수정 순서로 호출함을 원본 C#과 JSON으로 확인했습니다.
- 프라퍼 `prapor_assort.json`은 119개 item instance와 최상위 판매 구성 16개로 구성됩니다. 최상위 16개 항목은 모두 원본 아이템 ID에 연결되며, 가격 `barter_scheme`·충성도 `loyal_level_items`의 집합과 일치합니다. 중복 인스턴스 ID, 부모 누락 또는 순환은 확인되지 않았습니다.
- `EcoQuestHelper`는 활성 퀘스트 변경 호출 22개(무기 처치 20, 인도 1, 부품 1), 서로 다른 퀘스트 ID 21개를 포함합니다. 참조하는 무기/부품 상수 15개는 원본 정의 및 기존 한국어 아이템 이름 키에서 모두 확인했습니다.
- 원본에는 판매/퀘스트용 신규 메시지·상인 발언·목표 텍스트가 없으므로 새 번역 데이터를 추정해 만들 필요가 없습니다. 판매 가격, 충성도와 퀘스트 조건의 작동은 원본 그대로 유지했습니다.
- 원본 두 파일 `SVCH.json`과 `ORSIS_127x99.json`의 동일 아이템 ID `6aa1c6a6a10e3944e7f07fd8` 충돌은 재확인했습니다. 이 ID의 Name·ShortName·Description 원문 3개가 충돌하고, 최종 등록 내용은 WTT/SPT 실행 확인 없이는 판정할 수 없습니다. 기존 VSK/VKS 원문 변형 2개는 `source_variants`에 보존되어 있습니다.

## 2. 조사 범위 및 원본 증거

- 최신 R006 누적본의 `docs/AGENTS.md` 및 작업·출력·한글화·인계·검증·업데이트 노트 지침을 읽고 적용했습니다.
- 별도 전달된 원본 ZIP에서 `RussianSFPack.cs`, `Helpers/EcoQuestHelper.cs`, `prapor_assort.json`, `CustomItems` 17개 JSON(123 정의, 122 고유 ID)을 추출해 `docs/reference-data/Russian-SF-Pack-2.0.2/R007/` 아래 보관했습니다.
- `01-source-and-output-audit.md`의 등록·표시 경로, `R007-trader-assort-audit.csv`(16개), `R007-quest-condition-audit.csv`(22개), `R007-full-item-source-audit.csv`(369개)를 원본과 대조했습니다.
- 애드온 `translations/Russian Special Forces Pack.json`은 366개 locale 행으로, 전원 원본 또는 기존 검증된 `source_variants`·ID 충돌 보류 중 하나로 분류됩니다. **게임의 실제 출력까지 확인했다는 뜻은 아닙니다.**

## 3. 실제 수정한 파일

- **런타임/번역 변경 없음:** `translations/`, `src/`, `server-src/`, 기존 `note/`, 원본 모드의 판매/퀘스트/리소스, 버전 대장과 공개 업데이트 노트 모두 보존했습니다.
- **새 분석·검증 자료만 추가:** `docs/reference-data/Russian-SF-Pack-2.0.2/R007/` (원본 스냅샷), `docs/records/work-history/Russian-SF-Pack-2.0.2/R007/` (3종 전수 비교 CSV, 보고서, baseline, handoff, 시험 로그), `docs/tools/test_russian_sf_pack_r007.py`, `docs/tools/test_russian_sf_pack_r007_negative.py`.
- 새 검사기의 가격 정보 누락과 퀘스트 무기 상수 누락 조건에는 오류 원인을 명시하는 실패 메시지를 넣었습니다. 초기 음성 검사 시 오류 메시지 예상값이 불일치한 것은 **검사기 테스트의 예상 메시지 문제**였으며, 조건별 진단을 명확하게 수정한 후 최종 검사를 다시 통과시켰습니다. 실제 모드 파일 변경은 없었습니다.

## 4. 수행한 테스트

- R001~R007 원본·번역·회귀 정적 검사 7종: **통과**.
- R007 음성 검사 4종(존재하지 않는 자식 부모, 정의 없는 최상위 `_tpl`, 판매 가격 항목 누락, 퀘스트 정의 없는 무기 상수): **4개 모두 오류 검출 통과**. 테스트는 임시 복제 파일만 변형하여 프로젝트 파일을 변경하지 않았습니다.
- `build/validate_translations.py`: **통과, 160개 프로필**.
- `build/check_csharp_delimiters.py`: **통과, C# 컴파일은 아님**.
- `build/verify_release.py source`: **통과, 정적 검사**.
- `docs/tools/verify_workflow.py documents`: **통과**.
- `docs/tools/verify_workflow.py handoff` 원본/인벤토리/누적 근거 대조: **통과**.
- 같은 인계 검사의 `--require-complete`: **실패(예상)**. 기존 누적 후보의 `blocked` 20,788개와 단계 `pending`이 남아 있어서 전수 완료로 선언할 수 없습니다. 이는 단순히 게임 화면의 번역 누락 20,788건이 확인되었다는 의미는 아닙니다.
- 상세 명령 및 출력은 `05-test-results.txt`를 참조합니다.

## 5. 보류 및 인계

- `SVCH.json`/`ORSIS_127x99.json` 충돌 1 ID와 영어 원문 충돌 3개 필드는 **보류**. 원본 데이터를 임의 수정하거나 두 원문을 한글화 성공으로 처리하지 않았습니다.
- 원본은 SPT 버전 `~4.0.13`과 WTT CommonLib `~2.0.24` 의존성을 선언하므로 SPT 4.1.6 환경에서의 실제 호환성은 **미확인**입니다.
- 실제 `dotnet` CLI, WTT/SPT 실행 DLL 및 게임 구동 환경이 없어 C# 컴파일·게임 구동·상인 화면·퀘스트 조건 적용·언어별 표시 검증은 **실시하지 않았습니다**.
- R001~R006의 361개 누적 결정(`translated` 274, `source_kept` 87)과 `blocked` 20,788개, 인계 단계의 미완료 상태를 그대로 유지했습니다.
- R007은 소스·번역·상인·퀘스트 **정적 전수 연결 검증 회차**입니다. 이후 완료를 주장하려면 실제 SPT 4.1.6+WTT 서버/게임에서 등록 결과와 ID 충돌의 최종값, 상점 구성·퀘스트 조건, 한국어/영어 출력을 확인해야 합니다.
