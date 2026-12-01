# Lots of Ammo 2.0.0 / R003 검증 및 인계

## 기준 및 실제 변경 범위
- 기준 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-The-Judge-Shotgun-0.1.0-R002-Source.zip`.
- 원본 ZIP: `Lots-of-Ammo-2.0.0.zip` (SHA-256 `613777f8a437f430f2269d92fc2d369310b91a3a91cfd68162ded303a68afa3c`).
- 신규 `translations/Lots of Ammo.json`: 이번 회차 20종 × 3필드=60개 로케일 항목. 설명 20개와 상자 Name 2개를 번역, 일반 탄약 Name 18개와 전체 ShortName 20개는 현행 탄약 번역 규칙에 따라 원문을 유지.
- 기존 버전 대장 및 근거 CSV, 공개 지원 목록 3개 파일만 갱신. 기존 실행 코드, 모든 기존 번역 프로필, 공개 업데이트 노트는 그대로 유지.
- 신규 `docs/reference-data/Lots-of-Ammo-2.0.0/`에 사용자 원본과 핵심 C# 원본을 참조 자료로 보존. 신규 `docs/tools/test_lots_of_ammo_r003.py` 및 R003 회차 기록 저장.

## 실제 검증
| 항목 | 실제 실행 결과 | 판정 범위 |
|---|---|---|
| `python -B docs/tools/test_lots_of_ammo_r003.py` | PASS | 원본 20 ID·60 en 원문, 번역 형식, R004·R005 제외 ID 독립 대조 |
| `python -B build/validate_translations.py` | PASS, 159 profiles / locale 30018 | 전체 번역 JSON 구조 및 규칙 검증 |
| `python -B build/audit_locale_integrity.py` | PASS | 장탄수·동일 원문 충돌 정적 검사 |
| `python -B build/verify_release.py source` | OK | 애드온 소스/F12 정적 검사 |
| `python -B build/check_csharp_delimiters.py` | OK | C# 구문 구분자 사전 검사. 컴파일 아님 |
| `python -B docs/tools/verify_workflow.py documents` | OK | docs 구조 검사 |
| `python -B docs/tools/verify_workflow.py handoff --manifest docs/records/work-history/Lots-of-Ammo-2.0.0/R003/handoff.json --original /mnt/data/Lots-of-Ammo-2.0.0.zip --inventory docs/records/work-history/Lots-of-Ammo-2.0.0/R003/inventory.json` | OK | 진행형 schema 2 증거 일치. 완료 승인 아님 |
| The Judge R001, R002 검사 | OK | 관련 선행 번역 회귀 검사 |
| L115 AWM R001, R002 검사 | PASS | 관련 선행 번역 회귀 검사(원본 경로를 각각 디렉터리/ZIP으로 제공) |
| BTDH R003 검사 | OK | 관련 선행 UI 번역 정적 회귀 검사 |

## 완료하지 않은 범위 및 부정 증거
- `--require-complete`: **최종 완료로 판정하지 않음.** 원본 자동 추출 후보 2,435건 중 이번 회차 60건을 대응시키고 2,375건은 원문 조사·추가 회차 대상으로 보류. 나머지는 반드시 전체 미번역을 뜻하지 않으며 package-lock 메타데이터 등 포함.
- R004: `ammo_10x25`, `ammo_1163x40`, `ammo_1163x53r`의 일반탄약 16종×3필드=48개 남음.
- R005: `db/SharedItems/msga` 공유탄 16종×3필드=48개 남음. 동일 원문/ID 기존 MSGA 프로필과 충돌하지 않는지, MSGA 설치/미설치 시 조건부 공급원 확인 필요.
- `dotnet` CLI 실행기가 없어 실제 C# 컴파일 미실시. 실제 SPT/WTT 서버 등록, 게임 표시, 양 언어 모드, 아이템 생성·동작은 검증하지 않음.
- 원본의 서버 또는 게임 실행 결과를 확보하지 못하여 현재는 **정적 연결 검증만 완료**.

## 다음 회차 전달
- 기준 파일은 이번 R003 누적 소스 ZIP.
- R004는 일반탄약 남은 16종을 원본 문장 단위로 번역, 기존 60개 보존 후 역대조.
- R005는 공유탄 16종을 기존 Make Shotguns Great Again! 프로필과 원본 소스·모드 설치 조건별로 비교. 프로필 중복 및 우선순위를 추측으로 변경하지 말 것.
