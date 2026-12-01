# Stance Overhaul 0.1.1 — R004 작업 결과·인계

## 발견한 오류와 근본 원인
- 기존 0.0.2 F12 프로필의 순찰/왼쪽 어깨/권총 61개 행은 구버전 분류로 등록되어 있어 0.1.1의 정확한 GUID+section+key 매칭에서 탈락함. 0.1.1의 신규 키 9개도 아예 번역 데이터가 없었음.
- 기존 `Left Shoulder Stamina Rate`의 '회복률'은 원본 `Stances/LeftShoulder.cs`가 `EStanceStaminaType.Drain`을 사용한다는 기능과 불일치함.
- 기존 Idle 자세 진입/복귀 설명 6개에 `(으)로` 형태 또는 불필요하게 분리된 괄호가 있었음. 권총 속도 보정 3개 이름의 '진입 시'도 실제 원문 설명의 '권총 자세일 때'와 의미 차이가 있어 수정함.

## 변경 사항
- `config-ui/com.fontaine.spt-stance-overhaul.json`: 순찰 26, 왼쪽 어깨 23, 권총 13, 선택 휠 8 등 70개 F12를 현재 원본의 section/key/source에 맞춰 갱신함. 기존 61개 이관, 신규 9개 번역; 기존 12개 한국어 설정의 이름·설명 일부를 실제 기능과 용어 기준으로 수정함. 기존 R001~R003 설정 180개는 그대로 보존함.
- 분류 4개를 현행 0.1.1의 `13. Patrol Stance.`, `14. Left Shoulder.`, `15. Pistol Stance.`, `16. Stance Selection Wheel.`로 등록. 250개 설정·17개 분류의 정확한 매칭 상태 확보(정적).
- 선택 휠의 6개 F12 칸 설정에 `EWheelStance` 원본 열거형 7종의 표시용 번역 행 각 7개, 합계 **42개 표시값 규칙**을 추가함. JSON의 source 값, 원본 enum 및 실제 저장값은 변경하지 않음.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `번역_원본모드_버전_근거목록_20261023.csv`: R004의 정적 검증 범위, 소스 버전 근거, 실행 미검증 상태로 갱신.
- `docs/records/work-history/Stance-Overhaul-0.1.1/R004/`: 원문 대조 CSV 70개, 이번 회차 B-0/B-3/B-4 설계 기록, 결과·검사·기준선·인계 자료 추가. `docs/tools/test_stance_overhaul_011_r004.py`: 전용 소스·기존 행 보존·선택값 정적 검증 추가.
- 기존 애드온 C# 구현/다른 모드의 번역/원본 모드 파일은 수정하지 않음. `note/update.md`는 새 버전의 실제 공개·배포 시점이 아직 확인되지 않아 기존 공개 노트를 보존함. 지원 모드 목록은 `build/build_supported_mods.py` 재생성 및 일치 검사만 수행하며 버전 0.1.1 표기가 같으므로 내용 변경 없음.

## 검증 범위와 미확인 항목
- R004 전용 검사는 원본 250개 `section/key/source_description`과 17개 분류, 신규 9개·기존 61개 및 선택 휠 42개 표시값 규칙을 검증함. 실제 번역 의미는 `R004-f12-audit.csv`와 `R004-design.md`의 원본 사용처 확인을 근거로 검토함.
- R001~R003의 180개 행과 13개 분류는 직전 누적 ZIP의 데이터와 동일함. `docs`의 검사/인계, 전체 번역 프로필, 소스 정적 검사는 별도 결과 로그에 기록함.
- 자동 추출 후보 674건의 최종 분류, 전체 파일의 독립 출력 경로 조사, 고유 전술 자세 선택 휠의 TMP 텍스트 한글화는 미완료. schema 2의 `blocked`/`pending`은 남겨두며 전체 `--require-complete` 통과로 보고하지 않음.
- 현재 환경에 dotnet·MSBuild·SPT 실행 환경이 없으므로 C# 실제 빌드, RuntimeContracts 실행, 실제 ConfigurationManager의 enum 선택값 표시, 저장/재시작·언어 왕복, 인게임 휠 렌더링·입력 보존은 미실시.
- 다음 R005: 자체 선택 휠 UI 한글화. 다음 R006: 원본 후보 독립 역감사, 회귀 검증, 엄격 완료 조건 점검.
