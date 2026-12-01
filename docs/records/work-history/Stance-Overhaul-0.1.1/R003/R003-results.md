# Stance Overhaul 0.1.1 — R003 작업 및 인계 결과

## A. 발견한 문제와 원인
- 실제 0.1.1 `PluginConfig.cs`는 `11. Low Ready.`에 26개, `12. Short-Stocking.`에 24개 F12 설정을 등록하지만 R002 누적 프로필의 해당 50행은 구버전 `9. Low Ready`, `10. Short-Stocking`에 등록되어 있음. 현재 애드온은 정확한 GUID+section+key로 조회하므로 화면용 번역이 조회에서 탈락하는 구조적 원인을 확인함.
- 기존 번역 50개와 원본 설명을 비교한 결과, 신규 키 0개·영어 원문 변경 0개. `Idle` 전환 한국어 설명 4개에서 부자연스러운 조사/괄호 표현을 확인하여 이전 R002의 유사 항목처럼 의미를 보존하며 수정함.

## B-0/B-3/B-4. 코드·자료 적용 근거
- `src/Plugin.cs:Awake` → 원본 `src/PluginConfig.cs:InitConfigBindings`의 50개 `Config.Bind` → `ConfigurationManagerHooks.AfterBuildSettingList` → `ConfigManagerProfiles.Resolve`의 `plugin_guid/section/key/source_display_name/source_description` 조건 → 설정 관리자 표시 문자열 수정.
- 개별 원문·기존 번역·새 section 및 변경 사유는 `R003-f12-audit.csv` 50행에 저장. 한영병기 추가/설정값 변경 없음. 두 한국어 모드에 한국어, 영어 모드에서 원문 복원은 로더 코드로 정적 검토했으며 화면 실행은 하지 않음.
- 새로운 애드온 훅이나 원본 플러그인 코드는 필요하지 않아 변경하지 않았음. 기존 130개 행 및 나머지 61개 구버전 행, 다른 모드 프로필은 그대로 보존.

## 변경 사항
- 기존 `config-ui/com.fontaine.spt-stance-overhaul.json`: Low Ready 26개·Short-Stocking 24개 section을 현재 원본에 일치시킴. 두 category의 원문명과 번역 분류 번호 변경. 번역 이름 50개 기존 그대로 보존, `Low Ready Transition From: Idle`, `Low Ready Transition To: Idle`, `Short-Stock Transition From: Idle`, `Short-Stock Transition To: Idle` 설명 4개를 문맥상 자연스럽게 수정.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`와 `번역_원본모드_버전_근거목록_20261023.csv`: `R001~R003 180/250, 13/17 분류`, 나머지 70개 및 UI·게임 미검증 상태로 갱신. 원본 ZIP SHA256과 `mod_version=0.1.1` 보존.
- `docs/records/work-history/Stance-Overhaul-0.1.1/R003/`: 원본 조사, 50행 감사 CSV, schema 2 inventory/부분 인계, 기준선과 시험 결과를 저장. `docs/tools/test_stance_overhaul_011_r003.py`: 현재 원본·이전 R002 기준선·다른 행 보존 및 원문 매칭 검사 추가.
- `docs/AGENTS.md`와 전문 매뉴얼은 규칙 변경 없으므로 유지. `note/README.md`/`note/update.md`는 설치/공개 버전 확정 변경이 없어 유지. `note/번역지원모드목록.md`는 모드 0.1.1 기록이 이미 존재하여 재생성 후 동일함.

## 검증 상태와 한계
- 원본 50개 section/key/영문 설명과 한국어 50개, 분류 2개 대조 및 변경 설명 4개 정적 검사 통과. 기존 R001·R002 130행/11개 분류 및 R004 보류 61행/3개 분류는 이전 누적본과 비교하여 보존.
- 정적 원본 매칭: 180/250개. 아직 70개 설정이 0.1.1 기준으로 연결되지 않음. 원본 전체 674개 자동 문자열 후보는 최종 표시 판정 전이므로 schema 2의 blocked/pending을 보존하고 `--require-complete` 통과를 주장하지 않음.
- 애드온 전체 데이터/소스/문서 검사와 관계 모드 회귀 검사의 실제 결과는 `R003-validation.txt` 참조. C# 실제 컴파일·RuntimeContracts .NET 실행·배포 설치용 ZIP·SPT 인게임 동작은 미실시. 이유: 이 실행 환경에 .NET/mono, SPT 게임 환경이 없고 이번 산출물은 소스 ZIP임.
- 다음 R004: Patrol/Left Shoulder/Pistol/Wheel의 70개 설정. R005: 자체 선택 휠 라벨/UI. R006: 원본 후보 전수 역감사 및 회귀 검사. R003 자체를 전체 모드 한글화 완료로 판정하지 않음.
