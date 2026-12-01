# Beretta 93R 1.1.3 R001 — 수정 및 정적 검증 기록

## 발견 원인
기존 번역 프로필(`mod_version=1.1.2`)에 93R 장착판 두 개의 아이템 ID가 누락되어 설치본 1.1.3의 이름·약칭·설명에서 영문 출력 후보가 남음. 공급원은 `93r-migration/db/CustomItems/templates.json`의 두 item locales이며 WTT의 `CreateCustomItems`가 로케일 생성.

## 수정 범위
- `translations/93R Migration.json`: 2종×Name/ShortName/Description 6행 추가, 모드 버전 1.1.3 갱신.
- 기존 8종·24행은 순서·키·원문·번역·표시 조건 전부 유지.
- Name 2개·Description 2개 한국어 작성, ShortName 2개 모델 식별 명칭 원문 유지.
- `docs/records/versioning/`의 버전 대장/CSV 2개 원본 해시와 코드 선언·미실행 상태 갱신; 공개 지원 목록 생성기 실행으로 `note/번역지원모드목록.md`의 93R 버전 1.1.3 갱신.
- 원본 93R ZIP, 애드온 C# 코드, 다른 모드 번역은 변경하지 않음. 프리셋 `Auto 9`와 피스키퍼 판매·장착 호환성 런타임 검수는 R002로 남김.

## 검증의 수준과 한계
- 테스트 입력: 사용자 원본 1.1.3 10종/30개 영문 필드, 직전 R003 애드온의 기존 24개 필드.
- `docs/tools/test_20261129_beretta93r_r001.py`: 대상 30개 키·원문 대조와 11개 독립 오류 주입 검사 통과.
- `build/validate_translations.py`: 전체 프로필 JSON 정적 검사 통과.
- `build/verify_release.py source`: 애드온 소스/F12 정적 검사 통과.
- `docs/tools/verify_workflow.py documents`: 문서 구조 검사 통과.
- schema 2 `handoff`: 근거/파일 변경 인계 정합성 검사 통과. 원본 inventory 1,312개 후보 중 R001의 6개만 분류, 나머지 1,306개는 후속 검토 상태 보존.
- `handoff --require-complete`: **실패**. 전체 원본 후보·원본 파일별 조사 및 빌드·게임 검증이 남아 있음. 검사 실패를 완료라고 보고하지 않음.
- 실제 C# 컴파일·SPT 4.1.6 서버 실행·Harmony 훅/인게임 아이템 표시·상인 판매·기능 동작은 **미실시/미검증**.

### 실행 근거 로그
- `R001-targeted-test.log`: anged   negative-10: Name must use inherited item_decorated   negative-11: Korean meaning/model mismatch 727645411b11fbde71515ecb ShortName 
- `R001-release-source-check.log`: OK: runtime source/F12 checks 
- `R001-documents-check.log`: OK: GPT document layout 
- `R001-handoff-check.log`: OK: GPT handoff evidence; NOT proof of build, runtime execution or human review quality 
- `R001-require-complete.log`: uired stage incomplete FAIL: stage delivery: required stage incomplete FAIL: stage handoff: required stage incomplete FAILED: 1371 issue(s) 

## R003 누적본 대비 기존 파일 변경
기존 파일 전체 1491개 보존. 기존 파일 4개만 내용 변경. 새 자료 16개(이 보고서 포함) 추가.
- 변경 4개: `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`, `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `note/번역지원모드목록.md`, `translations/93R Migration.json`
- 기존 파일 삭제 0개.
- C# 실행 코드 수정 0개. 테스트 프로그램/참고용 원본 복사본은 docs 내부에만 저장.

## 후속 작업 및 문서 처리
- R002: 93R `Auto 9` 프리셋 로케일의 실제 등록·조회, 두 프리셋 관련 UI, 피스키퍼 10개 판매 구성, WTT 등록·호환성 및 전체 원본 코드와 영어 표시 문자열 역검토.
- `docs/` 현행 지침과 Prompt의 정책 수정 필요 없음. `note/update.md`는 릴리스 간 변경점이 확정되지 않았으므로 수정하지 않음.
- 실제 설치용 배포 ZIP은 만들지 않음. 이번 결과물은 **누적 C# 소스 ZIP**임.
