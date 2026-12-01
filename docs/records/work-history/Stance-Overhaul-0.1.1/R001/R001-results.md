# Stance Overhaul 0.1.1 — R001 실제 결과·검증·인계

## 작업 기준 및 원본
- 원본 ZIP: `spt-stance-overhaul-0.1.1.zip` / SHA-256 `34dd617001f9d4e4c5b028912a9a17318ca96292df46888e5eec78e5f9fb1e5d`; 원본 소스 `src/Plugin.cs`의 `MOD_VERSION = "0.1.1"`, `MOD_GUID = "com.fontaine.spt-stance-overhaul"` 기준.
- 누적 시작점: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Scope-Handjob-1.0.3-R002-Source.zip`.
- 착수 전 docs/AGENTS.md, 작업 절차, 응답 전 필수 확인, 번역작업안내서, TRANSLATION_FORMAT, translate_prompt, 인계 양식, 배포/업데이트 노트/검증 지침 확인. 작업 범위의 세부 설계는 R001-design.md.
- R001 대상: PluginConfig.cs의 첫 아홉 분류(`0. Dev.`~`8. Controls.`)에서 `Config.Bind` 77개와 F12 분류 9개. 전 건 개별 대조 기록 `R001-f12-audit.csv`.

## 근본 문제 및 실제 수정
- 이전 프로필 `com.fontaine.spt-stance-overhaul.json`은 0.0.2 기준 229개 설정·14개 분류. 0.1.1의 250개 설정·17개 분류와 분류명 번호/마침표가 달라 0.1.1의 정확한 `section + key`에 일치하는 항목이 0개였음.
- 이번 77개 중 기존 번역 62개는 **한국어 이름과 설명을 원문/의미 대조한 후 그대로 유지**, 새 키 15개는 이름·설명 신규 한국어 번역. 새 원문 표시 이름/설명과 분류 정확히 저장.
- 원본 0.1.1에 없는 과거 전용 키 3개(`Enable Alternative ADS`, `Enable Stance Stamina And Movement Effects`, `Idle Stam Drain Modifer`)를 현재 프로필에서 제외. 다른 회차 대상 **기존 구버전 164개 행은 보존**하며 0.1.1용 일치/지원 여부를 보장하지 않음.
- 활성 프로필은 R001의 정확한 0.1.1 설정 77개 + 미이관 기존 164개 = **241행**; 분류는 새 9개 + 기존 다음 회차 보류 7개 = **16개**. 0.1.1의 나머지 **173개는 미처리**.
- 기존 공통 F12 로더, C# 코드, 원본 플러그인, 설정 저장 키/값, 단축키, 게임 동작 미수정. `kr`/`kr-en` 한국어와 `en` 원문 표시는 기존 훅 동작에 대한 **정적 예상**이며 실제 게임에서는 미확인.

## 파일별 변경 범위
- `config-ui/com.fontaine.spt-stance-overhaul.json`: R001 설정·분류와 부분 버전 갱신.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 원본 ZIP·플러그인 버전 근거와 부분 작업 상태 갱신.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: 현행 버전·R001만 구현·미검증 범위 동기화.
- `note/번역지원모드목록.md`: 현행 지원 목록 생성기 재실행, 부분 지원 사실 표시.
- `docs/reference-data/Stance-Overhaul-0.1.1/spt-stance-overhaul-0.1.1.zip`: 출처 보관.
- `docs/records/work-history/Stance-Overhaul-0.1.1/R001/`: 설계·원본 후보 재고·기준선·R001 감사·인계·검사 결과 기록.
- `docs/tools/test_stance_overhaul_011_r001.py`: 설정 매칭·구버전 보존·로더/버전 근거 검사기.
- `note/update.md`: **미변경**. 현행 배포 업데이트 노트 규칙상 누적 개별 회차 임시 변경사항을 최종 공개 노트에 삽입하지 않음.
- `note/README.md`, docs 전문 지침·프롬프트: **미변경**. 원본 문서 규칙 변경이 아닌 기존 규칙 내 새 모드 번역.

## 실행한 검사와 결과
- R001 전용 검사: 77개 `section/key/source_description` 일치, 9개 분류 일치, 15개 신규·62개 한국어 보존, 미이관 164개 보존, 원본 없는 3개 키 제외 확인: **통과**.
- 전체 번역 JSON 검사 `build/validate_translations.py`: **통과**.
- 소스/F12 정적 검사 `build/verify_release.py source`: **통과**.
- docs 구조 검사 `docs/tools/verify_workflow.py documents`: **통과**.
- Improved Tab UI R001/R002/R003, Scope Handjob R001: **현재 누적본에서 통과**.
- Scope Handjob R002의 과거 기준선 검사는 현재 누적본에서 실패함. **원인**: 이전 회차 이후 활성 JSON이 변경되지 않았다고 가정하는 `protected_files` 전체 해시 검증. **과거 누적 ZIP에서 검사 재실행은 통과**, 현재 누적본의 Scope Handjob R001 F12 원문 매칭은 통과함. 이를 새로운 Scope Handjob 번역 결함으로 판정하지 않으며, 현재 보호 대상 전체의 추가 변경은 이 R001 원본과 대조해 구분함.
- C# 실제 빌드, RuntimeContracts 실행, ConfigurationManager F12 화면, SPT 인게임 UI/제어·다른 모드 연동 검증: **미실시**(실행 환경과 EFT 참조 DLL 부재).

## 아직 해결되지 않은 범위 / 다음 회차
- R002 액티브 에임·하이 레디 53개; R003 로우 레디·단축 견착 50개; R004 순찰 자세·왼쪽 어깨·권총 자세·선택 휠 F12 70개. 합계 173개.
- R005 전술 자세 선택 휠의 독립 UI 표시 11종을 별도 경로 분석·구현; R006 원본 전체 문자열 감사·회귀/실행 가능 범위 검사.
- 이 R001 인계의 schema-2 문자열 후보 674개·원본 파일 전체 경로는 후속 회차까지 **미완료/보류**. 이번 F12 77개 개별 감사 CSV와 전체 완료 판정은 구별하고 엄격 완료를 주장하지 않음.
- 게임 내 사용자 확인 없이 **0.1.1 전체 번역 완료/인게임 정상 적용**이라고 보고하지 않음.

## 회차 확인 및 문서 대조
- 요청 범위 밖의 C# 및 기존 164개 구버전 번역은 보존. 추가 동작, 설정값 변경, 새 기능, UI 훅 없음.
- 이번 누적본은 개발 소스 ZIP이며 배포용 빌드 아님.
