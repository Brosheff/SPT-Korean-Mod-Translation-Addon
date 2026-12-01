# Russian Special Forces Pack 2.0.2 — R001 검수·인계 결과

## 이번 회차 및 원본 근거
- 원본 ZIP: `Russian-SF-Pack-2.0.2.zip`; 누적본 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Three-Mods-R007-UpdateNote-Source.zip`.
- 검수 범위는 AK-15·AK-200·AK-205·A-762·ADS의 원본 `Resources/db/CustomItems/` 5개 JSON, 총 20종의 Name/ShortName/Description 60개 필드입니다.
- 각 원문과 현행 `translations/Russian Special Forces Pack.json`의 `source` 60건이 일치했습니다. 45건은 한국어 번역을 가지고 있고, ShortName 15건은 모델 식별자로 원문을 유지하는 정책입니다.
- 실제 항목별 어휘·의미·구경·제조사·부품 유형을 대조한 결과, 이 범위에서 확정된 오역은 발견되지 않았습니다. 확정되지 않은 용어 통일 검토: AK-15의 '먼지덮개'와 AK-200의 '노리쇠덮개'는 같은 `dust cover` 계열이지만 어느 한쪽을 무조건 잘못이라고 판정할 근거는 없어 수정하지 않았습니다.
- 원본 모드의 전체 21,149개 자동 추출 후보는 대상 60건과 그 외 21,089건으로 분리했습니다. 후자는 R001의 검증 대상 밖으로 보류했으며 모두 미번역이라는 의미는 아닙니다.

## 파일 변경
- `src/`, `translations/`, `config-ui/`, `build/`, 기존 `note/` 등 런타임·배포 입력: 변경하지 않았습니다.
- 신규 원본 참조: `docs/reference-data/Russian-SF-Pack-2.0.2/R001/` 아래 JSON 5개와 서버 C# 1개.
- 신규 R001 기록: `docs/records/work-history/Russian-SF-Pack-2.0.2/R001/` 아래 후보 목록, 원본별 항목 대조·의미 검수, 등록 경로, 검증 로그, 인계 스키마 2 등.
- 신규 정적 회귀 검사: `docs/tools/test_russian_sf_pack_r001.py`.
- 이미 존재하는 러시아 특수부대 팩 2.0.2 버전 대장 및 지원 목록은 변경하지 않았습니다. 새 지원 모드가 아니고 실제 번역 변경도 없어 공개 업데이트 노트도 변경하지 않았습니다.

## 실제 수행한 검사
- 신규 R001 원본 5개·ID 20개·원문 60개·정책적 약칭 유지 15개: 통과.
- 전체 번역 프로필 160개와 로케일 항목 30,129개: 기존 프로필 검증 통과.
- `build/verify_release.py source` 런타임 소스/F12 정적 검사: 통과.
- `docs/tools/verify_workflow.py documents` 문서 구조 검사: 통과.
- `docs/tools/verify_workflow.py handoff` 스키마 2 일반 진행 인계: 통과.
- `handoff --require-complete`: **미통과**. R001 범위 밖 원본 후보 21,089개가 보류 상태이고 실제 서버/게임 단계가 완료되지 않았기 때문입니다. 이 상태를 강제로 완료 표시하지 않았습니다.
- C# 실제 컴파일: 미실시(작업 환경에서 `dotnet` 실행기 없음).
- SPT 4.1.6 서버/게임 내 등록·글꼴·표시·기능 보존: 미실시.

## 원본 표시 경로와 한계
- `RussianSFPack.OnLoad` → WTT CommonLib `CreateCustomItems(assembly)` → 원본 아이템 영어 로케일 후보 → 애드온 `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply`의 코드상 연결을 조사했습니다.
- WTT CommonLib의 실제 런타임 등록 결과와 게임 화면의 원문 입력값은 확보되지 않았습니다. 정적 일치만으로 인게임 적용을 확인했다고 주장하지 않습니다.
- SVCh/ORSIS 중복 아이템 ID, VSSK/VKS source_variants 및 다른 계열의 번역 의미 검수는 다음 회차별 과제입니다.

## 후속 작업
- R002: AM-17·AMB-17 계열 검수. 나머지 계열은 기존 계획에 따라 회차별 검수합니다. 수정은 확정 오류가 발견된 항목에 한정합니다.
