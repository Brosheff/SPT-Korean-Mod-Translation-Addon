# Russian SF Pack 2.0.2 R004 — 검증 및 다음 회차 인계

## 실제 조사·수정 범위
- R003 누적 애드온 및 사용자가 제공한 `Russian-SF-Pack-2.0.2.zip`을 기준으로 PP-2000 11종·PLK 5종의 Name/ShortName/Description 48개 필드를 원문과 직접 비교했습니다.
- 48개 원문이 프로필 `source`와 모두 정확히 일치합니다. 원문 유지 11개(모두 ShortName), 기존 한국어 유지 36개, 번역 수정 1개(먼지덮개 설명)입니다.
- 원본 PP-2000 먼지덮개의 이름·설명 용어가 달랐던 것을 같은 item 내 동일한 `dust cover`에 대한 `먼지덮개`로 통일했습니다. 기존 Russian SF의 다른 총기·부품에서 `노리쇠덮개`로 사용하는 관용 표현은 불필요하게 일괄 변경하지 않았습니다.
- R001(20종/60필드)·R002(21종/63필드)·R003(19종/57필드) 기록과 미완료 항목은 보존했습니다. R003 VKS source_variants 두 건·ORSIS/SVCh 중복 ID 세 필드는 런타임 증거가 없어 그대로 보류합니다.

## 변경 파일·문서
- `translations/Russian Special Forces Pack.json`: PP-2000 설명 `6a9b0c505499040aee890f57 Description`의 `translation` 값 **1개만** 수정; 나머지 365개 행과 모든 source/key/버전 보존.
- `docs/reference-data/Russian-SF-Pack-2.0.2/R004/CustomItems/{PP2000,PLK}.json`: 사용자가 제공한 원본 자료 복사본 2개. 소스 원본은 수정하지 않았음.
- `docs/records/work-history/Russian-SF-Pack-2.0.2/R004/`: 필드별 CSV, 원본 후보 48건 연결, 수동 의미 검토, 경로 분석, 사전 baseline 및 누적 schema 2 인계/검증 기록.
- `docs/tools/test_russian_sf_pack_r004.py`: 원본·번역 48건/연관 의미·기존 365행 보존·정적 로더 연결을 검사하는 회귀 도구.
- `src/`, `server-src/`, `config-ui/`, `build/`, `note/`, 현행 `docs` 매뉴얼·Prompt는 수정하지 않았습니다. 원본 버전이 바뀐 것이 아니므로 `docs/records/versioning/`의 기존 2.0.2 대장·CSV와 프로필을 **변경 없이 1:1 확인**합니다. 공개 업데이트 노트는 실제 공개 버전간 새로운 기능 추가가 아니라 내부 검수의 단일 용어 수정이므로 갱신하지 않았습니다.

## 검증과 미완료
- `docs/tools/test_russian_sf_pack_r004.py`, R001~R003 관련 테스트, 번역 프로필 유효성·소스·문서 검사를 별도로 실행하여 결과를 `05-test-results.txt`에 기록했습니다.
- schema 2 일반 인계: 후보 집합 손실 없음, R004의 48개 현행 JSON 원문과 대응되는 후보를 검수 상태로 연결. Debug 파일의 동일 원문 복사본은 별도 위치로 식별하며 전체 인게임 번역 수량으로 환산하지 않습니다.
- 엄격한 완료 옵션 `--require-complete`: R005~R007 검수·기타 원본 후보·DLL/WTT 실행·게임 검증이 미완료여서 실패 상태로 남깁니다.
- `build`: 실제 .NET 클라이언트·서버 참조 DLL·SPT 환경 없음 → C# 컴파일 미실시. `package`: 설치 DLL 패키징 미실시(소스 ZIP만 제작). `game`: SPT 서버·클라이언트 미실행, raw locale/실게임 표시·언어 전환 및 아이템 조작 미검증.

## 다음 회차
- R005 SVCh/SVDM 20종 및 `6aa1c6a6a10e3944e7f07fd8` 중복 ID의 최종 WTT 등록값 조사. 원본 2.0.2에서만 확인된 공급 영어와 실제 게임 영어를 혼동하지 않을 것.
- R006 VEPR-12 및 레일·총열덮개, R007 퀘스트·상인 판매·누적 회귀 검증. 제공된 누적 R004 ZIP과 원본 2.0.2로 다음 회차 시작.
