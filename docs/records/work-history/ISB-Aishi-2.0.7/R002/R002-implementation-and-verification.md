# ISB Aishi 2.0.7 R002 — 수정·검증·인계

## 확인된 문제/근본 원인
- 설치본의 `db/CustomItems/aishi_plateminus_bd_multicam.json`에서 프리셋 ID `44b646f420b423a825fd5451`의 `_name`은 `... (Black Division)`인데 기존 프로필 원문은 `... (MultiCam)`으로 달라 정확한 원문 비교에서 누락 가능성이 있었습니다. 이전 진단 보고서에서는 실제 서버 `current_text`가 `Black Division`으로 기록됐습니다.
- 설치본의 `db/CustomItems/aishi_plateminus_chaos_insurgency.json` (4개 ID)와 `aishi_weapon_modified_glock17.json` (2개 ID)의 프리셋 이름 6개가 `translations/ISB Aishi.json`에 누락되어 있었습니다. 기존 아이템 이름 번역은 존재하므로 동일한 용어를 재사용했습니다.

## 실제 수정
- `translations/ISB Aishi.json`: 원문 1개와 한국어 번역 1개 정정, 신규 `locale` 6행 추가. 기존 5,605행 → 5,611행. 기존 5,604행 및 모든 other-channels의 전체 JSON 객체가 유지됨을 R001 ZIP과 비교했습니다.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv` 및 `번역_원본모드_버전관리대장_20261023.md`: 실제 설치본과 소스의 2.0.7 버전 근거를 보존하면서 R002의 ID·검수 범위·미실시 게임 확인 사실을 기록했습니다. `mod_version` 값은 변경하지 않았습니다.
- `docs/tools/test_isb_aishi_207_presets_r002.py`: 설치본·C# 원본의 프리셋 원문, 기존 행 보존, 신규 7개 및 오류 주입 시험을 추가했습니다.
- `note/번역지원모드목록.md`는 도구로 재생성했으나 R001 대비 동일했고, 공개 `note/update.md`는 미출시 회차 기록을 추가하지 않도록 변경하지 않았습니다. 기존 C# 및 원본 모드는 변경하지 않았습니다.

## 검사/경계
- 설치본과 소스 각 403 고유 프리셋 ID의 공급 영어 원문이 일치했습니다. `CustomLocales/en.json`의 선행 정의(25 ID) 및 3개 충돌 ID는 구별해 검사했습니다. 이번 신규 6개 및 정정 1개에 대한 데이터 매칭은 통과했습니다.
- R001 307벌·921로케일 키 회귀 검사는 R002 이후에도 통과했습니다. R002 오류 주입 6가지(구버전 원문, 원문·번역 불일치, display_type, 누락 키, 기존 행 손상)를 모두 거부했습니다.
- `python -B build/verify_release.py source`, `python -B build/audit_locale_integrity.py`, `python -B docs/tools/verify_workflow.py documents`, `python -B build/build_supported_mods.py` 통과. 실행 결과는 `R002-static-checks.txt`에 저장했습니다. 이는 정적 검사이며 전체 출력 경로 검증은 아닙니다.
- SPT 서버, WTT CommonLib 서비스, C# DLL 컴파일, kr/kr-en 실제 출력은 **미실시**. TEMP1~3 복수 출처의 실제 서버 최종 원문은 미확인. 원본 전체 135,919개 자동 추출 후보의 문맥 검수도 완료하지 않았으므로 schema 2 엄격 완료는 불가합니다.
- 다음 회차 R003는 Aishi C# 직접 출력 `(Charged)`/`Change Tape` 및 의상 UI 훅, R004는 관련 출력 경로의 누적 검증입니다.
