# Lots of Ammo 2.0.0 — R004 검증 및 인계

## 1. 적용 기준과 범위
- 원본 ZIP `Lots-of-Ammo-2.0.0.zip` (SHA-256: `613777f8a437f430f2269d92fc2d369310b91a3a91cfd68162ded303a68afa3c`). 직전 누적 애드온 `SPT-Korean-Mod-Translation-Addon-v1.0.7-Lots-of-Ammo-2.0.0-R003-Source.zip`을 기준으로 수정.
- 원본 `Server/db/CustomItems/ammo_10x25.json` 4종, `ammo_1163x40.json` 6종, `ammo_1163x53r.json` 6종, 총 16종 × Name/ShortName/Description = 48개 로케일 키 추가.
- 신규 48개 중 `Description` 16개는 각 영어 원문과 대조해 한국어 존댓말로 작성, 탄약 `Name`/`ShortName` 32개는 `docs/prompts/translate_prompt.txt` 규칙대로 원문 유지. R003의 20종/60개 필드는 모두 보존. 현재 Lots of Ammo 프로필은 일반 탄약 34종 및 상자 2종의 108개 행.
- R005 범위인 `db/SharedItems/msga` 공유 탄약 16종/48개 로케일은 수정·번역하지 않음. 기존 `Make Shotguns Great Again!` 프로필을 덮어쓰지 않음.

## 2. 실제 변경
- `translations/Lots of Ammo.json`: 48개 행 추가. 기존 60개 값, 순서 및 원문 키는 불변.
- `docs/tools/test_lots_of_ammo_r003.py`: R003 당시 '총 행 수 60개' 조건을 'R003의 첫 60개 불변' 검증으로 수정해 다음 회차의 누적 추가와 양립하도록 보정.
- `docs/tools/test_lots_of_ammo_r004.py`: 신규 16종 ID, 영어 원문 48개, R003 60개 SHA-256, 번역 형식·탄두 중량·제조사·핵심 의미, 원본 로더-애드온 연결 및 공유 탄약 비중복 정적 검사 추가.
- 버전 관리 대장과 근거 CSV의 Lots of Ammo 항목: R003 완료 20종, R004 완료 16종, R005 공유탄 보류로 갱신.
- `docs/records/work-history/Lots-of-Ammo-2.0.0/R004/`에 착수·원문 대조·기준선·인벤토리·인계·본 검증 기록 추가.
- 기존 클라이언트/서버 C# 실행 코드, 다른 모드 번역 프로필, `note/update.md`, 공개 지원 목록의 내용은 변경하지 않음.

## 3. 실제 실행한 검사 (정적 증거에 한정)
| 명령·검사 | 결과 | 의미/한계 |
|---|---|---|
| `python -B docs/tools/test_lots_of_ammo_r003.py` | PASS | R003 20종/60개 원문과 기존 번역 보존 |
| `python -B docs/tools/test_lots_of_ammo_r004.py` | PASS | R004 16종/48개 키 대응, 전체 108개 행 및 번역 기술정보 정적 대조 |
| R004 실패 주입 검사 | PASS | 원문·번역 1건 변경, 한 행 삭제, 기존 R003 행 수정 시 검사 실패 확인 |
| `python -B build/validate_translations.py` | PASS | 전체 159개 프로필, locale 30,066개 |
| `python -B build/audit_locale_integrity.py` | PASS | 로케일 충돌·용량 정적 무결성 |
| `python -B build/verify_release.py source` | PASS | 소스·F12 사전 검사 |
| `python -B build/check_csharp_delimiters.py` | PASS | C# 소스 구분자 사전 검사(컴파일 아님) |
| `python -B docs/tools/verify_workflow.py documents` | PASS | docs 구조 |
| `python -B docs/tools/verify_workflow.py handoff --original /mnt/data/Lots-of-Ammo-2.0.0.zip --inventory docs/records/work-history/Lots-of-Ammo-2.0.0/R004/inventory.json --manifest docs/records/work-history/Lots-of-Ammo-2.0.0/R004/handoff.json` | PASS | Schema 2 일반 인계·증거 일치 (최종 완료 보증 아님) |
| The Judge R001/R002, L115 R001/R002 | PASS | 연관 누적 번역 회귀 검사 (해당 원본 경로를 명시해 실행) |

## 4. 미검증 항목 및 다음 회차
- 원본 문자열 후보 2,435건은 자동 추출 결과이며, 현재 R003/R004에서 연결된 108건 외 2,327건은 완료 판정하지 않았다. 여기에는 서버 로그·메타데이터·사용자 화면 비대상 문자열과 R005 공유 탄약 48개가 함께 포함되며 2,327건을 모두 미번역으로 간주할 수 없다.
- `verify_workflow.py handoff --require-complete`는 원본 후보의 잔여 검토와 후속 검증 단계 때문에 미통과. 보류 데이터를 삭제하거나 완료로 격상하지 않는다.
- `dotnet` 실행기가 없어서 실제 C# 컴파일은 수행하지 않았으며 SPT 4.1.6/WTT 3.0.6 서버 실행과 인게임 로케일 표시, 탄약 생성·기능, 한국어/한영병기/영어 전환은 미검증이다.
- R005에서는 `db/SharedItems/msga` 공유탄 16종과 기존 MSGA 한국어 프로필을 ID·원문·번역값·실제 등록 조건별로 대조한다. 이 검증이 끝나기 전에는 공유 탄약 중복 프로필을 만들거나 기존 모드 데이터의 우선순위를 변경하지 않는다.

## 5. 인계 판정
R004의 한정 범위(남은 일반 탄약 16종 × 3 필드)의 데이터 작성·정적 대조는 완료. 공유 탄약, 남은 원본 후보, 실제 빌드·서버·게임 검증은 미완료 상태로 인계한다.
