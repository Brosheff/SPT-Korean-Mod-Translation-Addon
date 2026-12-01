# Russian SF Pack 2.0.2 — R003 검증·인계

## 실제 조사·검수한 범위
- 기준: R002 누적 소스 + 사용자가 첨부한 `Russian-SF-Pack-2.0.2.zip`, `docs/AGENTS.md` 진입점 및 현행 지침.
- 3개 현행 원본 JSON: VSSK 9종, ORSIS 8종, 12.7×55 STs-130PT/VPS 탄약 2종 = 19종/57필드.
- 완전 source 일치 52필드, `source_variants` 허용 원문 VKS 2필드, SVCh/ORSIS 동일 ID 충돌로 다른 원문 3필드. 원문 유지 14필드, 나머지 정상 매칭 40필드는 실제 한국어 번역 본문을 갖춤(변형 2필드 포함).
- R001(20종/60행) 및 R002(21종/63행) 검수 결과 유지, 이번 scope의 ID-원문-번역 57개는 `02-item-field-review.csv`와 `03-manual-meaning-review.md`에 항목별로 연결.
- 확정 의미 오역 0건. 등록된 `source_variants`가 현재 VKS 원문을 처리할 가능성은 정적 확인. 실제 게임/서버에 적용됐다고 주장하지 않음.

## 핵심 미해결 문제
- ORSIS 총열 `6aa1c6a6a10e3944e7f07fd8`의 Name/ShortName/Description과 SVCh 450mm 총열이 같은 키를 사용하지만 서로 다른 제품입니다. 현재 프로필은 SVCh 원문을 보유함. WTT 서버 최종 등록 결과가 없으므로 자동 alternatives/fallback을 추가하지 않음. R005의 SVCh 검토 시 추가 조사 필요.
- `bin/Debug/-1.0.0/VSSK.json`은 구형 영어를 포함하지만, 루트와 `-1.0.1` 사본 4개는 동일. 구버전 참조만 보고 현재 번역을 일괄 수정하지 않음.
- 서버 최종 영어 로케일, WTT 등록 우선순위, 실제 C# DLL 빌드, SPT 게임의 한영병기/한국어 표시: 미확인.

## 변경 범위
- `src/`, `server-src/`, `translations/`, `config-ui/`, `build/`, `note/` 파일 **변경 없음**.
- R003 검수·후보 연결·인계 기록과 전용 정적 회귀 검사기만 `docs/records/work-history/Russian-SF-Pack-2.0.2/R003/`, `docs/tools/`에 추가.
- 사용자가 제공한 원본 ZIP 내용과 누적 번역·실행 코드, 기존 R001/R002 기록 모두 보존.

## 인계 스키마 상태
- `handoff.json`의 기존 대상 123개는 상태를 보존함. 이번 회차 원본에서 **정확 일치 52개 위치를 추가 연결**하고, VKS 2개·충돌 3개는 증거 부족으로 blocked. 이는 R003 57개 필드의 개별 검수 여부와 schema 2의 형식상 완료 상태를 구별한 것입니다.
- 원본 전체 자동 추출 후보 21,149개 중 현재 손실 없이 보존된 정적 연결 대상 175개, blocked 20,974개. blocked에는 빌드 메타데이터·내부 로직·조건·DLL 등 다양한 범위가 포함되며 **미번역 20,974개를 뜻하지 않음**.
- 일반 schema 2 인계 정합성 검사: 통과. `--require-complete`: 미통과(후속 원본 전수 조사·출력·실행 검증 남음).
- 빌드·게임: not_run. 소스 ZIP 무결성 검증과 설치 DLL 생성은 구별.
