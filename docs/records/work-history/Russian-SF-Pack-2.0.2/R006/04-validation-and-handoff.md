# Russian SF Pack 2.0.2 — R006 검증 결과 및 R007 인계

## 1. 발견한 문제와 근거

- R006 대상: `VEPR12.json` 23종 / 69필드, `Attachments/Rails.json` 2종 / 6필드, `Attachments/handguards.json` 2종 / 6필드. 원본 `locales.en.name`, `shortName`, `description`과 한국어 프로필의 대응 문자열 27종/81필드를 JSON 포인터 단위로 검토했습니다.
- 원본 Dissident Arms MOD2 M-LOK / MOD2 Keymod / MOD1 Tubular 총열덮개 3건에서 `the longest and highest quality`는 품질이 가장 높다는 원문 내 주장인데 기존 한국어는 `...품질을 지향합니다`로 번역되어 진술 의미가 약화되었습니다.
- 총기/부품 이름, 구경, 길이, 탄창 용량, 브랜드/제품 식별자와 장착 인터페이스를 원본과 대조했습니다. 자체 인게임 UI/F12 화면은 세 파일에 없습니다.

## 2. 근본 원인

- 영어 원문의 최상급/단정 표현을 한국어로 옮기는 과정에서 의지나 목표를 표현하는 문장으로 변환한 **번역 의미 오류**입니다. C# 로더 오류나 데이터 누락으로 확인된 문제는 아닙니다.
- 추가로 기존 R004 검사는 수정 대상 한 행을 제외한 365행을, R005 검사는 프로필 전체 366행을 해시로 고정하였으므로 후속 회차의 합법적인 수정조차 오탐했습니다. 이번 회차에서 **R004 362개 비대상 행**, **R005 60개 해당 행**으로 이전 검사기의 보호 범위를 명시하고, R006 검사가 별도 **363개 비변경 행 + 지정 수정 3개**를 보호하도록 했습니다.

## 3. 원본·코드 조사 범위

- R005 ZIP의 현행 `docs/AGENTS.md`와 필수 docs 지침, R001~R005 검수 기록/검사기 및 R005 검수 인계 명세를 확인했습니다.
- 별도 제공된 원본 ZIP 내 `RussianSFPack/Resources/db/CustomItems/VEPR12.json`, `Attachments/Rails.json`, `Attachments/handguards.json`의 영어 원문을 SHA-256 대조 후 `docs/reference-data/.../R006/`에 원형 보존했습니다.
- 원본 `RussianSFPack.OnLoad`에서 WTT `CreateCustomItems` 호출, 애드온의 `AddonBridge.AfterMerge` 및 `ClientLocaleModOverlay.Apply` 문자열 적용 경로를 정적 추적했습니다. 상인과 퀘스트 호출의 상세 조건은 후속 R007 대상으로 남겼습니다.
- 후보 대조 증거: `02-item-field-review.csv` (81행), `02-candidate-linked-review.md` (R001 inventory 후보 ID 81개), `03-manual-meaning-review.md` (27개 아이템의 원문/한글문), `handoff.json` (21,149 전체 후보 중 이번 81개 처리 상태 누적).

## 4. 실제 수정한 파일

- `translations/Russian Special Forces Pack.json`: 기존 Source/Key/MatchMode 및 363개 다른 행을 유지하고, 세 개 Description Translation의 `높은 품질을 지향합니다`를 `품질이 가장 뛰어난 제품입니다`로 수정.
  - `6aa728ec8877550fb7ea7c69 Description`
  - `6aa72a4a8877550fb7ea7c6d Description`
  - `6aa72a998877550fb7ea7c6f Description`
- `docs/tools/test_russian_sf_pack_r004.py`, `docs/tools/test_russian_sf_pack_r005.py`: 이전 검수 회차가 보호할 행을 명확히 하고 R006의 독립 보호 검사와 연동.
- `docs/tools/test_russian_sf_pack_r006.py`: 이번 회차 27종·81필드의 Source 일치, 단정 표현 3건, 약칭 원문 보존 22건, 비변경 363행 보호, 모델·규격 의미 앵커를 검사.
- `docs/reference-data/Russian-SF-Pack-2.0.2/R006/`의 원본 3개 보존 파일과 `docs/records/work-history/Russian-SF-Pack-2.0.2/R006/`의 기록 및 인계 파일을 신규 추가.
- 그 외 모드 등록 코드, 장비 데이터, 상인 판매·퀘스트 조건, 애드온 지원 버전, 공개 업데이트 노트는 수정하지 않았습니다.

## 5. 같은 원인·유사 결함 추가 검사

- 품질 단정문을 공유하는 세 Description을 모두 찾아 동일하게 수정했습니다.
- R001~R005에서 검수된 부분을 포함하여 프로필의 다른 363개 행이 바뀌지 않았음을 R006 해시로 확인했습니다.
- 원본 3개 파일의 item ID 중 상호 중복과 현행 다른 CustomItems 파일의 동일 ID를 조사한 결과 새 충돌은 확인되지 않았습니다. 기존 SVCh/ORSIS ID 충돌 1개는 이전의 보류 상태 그대로입니다.
- 문구의 품질 주장 자체가 실제 제품 사실이라는 검증이 아니라 원본 문장에 대한 충실한 번역입니다.

## 6. 시행한 검사와 결과

- R001·R002·R003·R004·R005·R006 정적 소스/의미 앵커/프로필 회귀 스크립트: **6개 모두 PASS**.
- `python -B build/validate_translations.py`: **PASS**, 프로필 및 전체 지원 데이터 파싱 검증.
- `python -B build/check_csharp_delimiters.py`: **PASS**, C# 구문 사전 검사 (실제 컴파일 아님).
- `python -B build/verify_release.py source`: **PASS**, 런타임 소스/F12 검증.
- `python -B docs/tools/verify_workflow.py documents`: **PASS**, docs 위치·버전/공개 지원 목록의 정적 일관성.
- `python -B docs/tools/verify_workflow.py handoff --original <원본 ZIP> --inventory <R001 inventory> --manifest <R006 handoff>`: **PASS**, 원본 재추출 일치/후보-ID/연속 회차/번역·출처·출력 연결/누적 변경 해시 확인.
- 의도적인 가짜 번역문/변경된 원문/무관한 번역 행 훼손 3가지 음성 테스트: **각각 검출 PASS**.
- 동일 명령의 `--require-complete` 옵션: **예상대로 FAIL** (21,149개 누적 보수적 후보 중 20,788개 `blocked`, 다른 단계도 아직 `pending` 상태). 이 실패는 R006 작업의 오작동이 아니라 전수 완료 상태로 선언하면 안 된다는 뜻입니다.

## 7. 범위와 미검증 사항

- 보수적 후보 21,149개 중 누적 상태: `translated` 274, `source_kept` 87, `blocked` 20,788. 이 가운데 일부 후보는 내부 코드 문자열/데이터로 실제 번역 대상이 아니므로 `blocked`를 그대로 번역 누락 20,788건으로 해석하지 않습니다.
- WTT CommonLib DLL 내부와 SPT 4.1.6 서버의 등록 결과, 원본 충돌 ID의 최종 로케일, 게임 장비창의 Name/ShortName/Description, 장착 및 판매·퀘스트 동작을 게임에서 확인하지 않았습니다.
- `dotnet`/SPT·EFT 의존 DLL 부재로 실제 C# 빌드 및 배포 DLL 패키징을 진행하지 않았습니다. 소스 ZIP만 전달합니다.
- Debug `-1.0.0`, `-1.0.1`의 빌드 사본이 현재 실행 시 어느 공급 경로로 사용되는지 검증하지 않았습니다.
- 향후 R007 범위: `CreateCustomAssortSchemes`, `EcoQuestHelper.ModifyQuests`, 원본/애드온 출력 소비 경로의 최종 점검, 누적 회귀 및 실행 환경에서의 미검증 조건 정리. **새 기능·대량 번역을 추측으로 추가하지 않습니다.**
