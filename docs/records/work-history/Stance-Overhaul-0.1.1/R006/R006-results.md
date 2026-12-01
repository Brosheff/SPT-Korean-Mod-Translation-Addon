# Stance Overhaul 0.1.1 — R006 전수 역감사·회귀검증 결과

## 원본·기준
- 대상 원본: `spt-stance-overhaul-0.1.1.zip` (파일 59개), 업로드된 실제 원본에서 전건 재추출한 인벤토리와 SHA-256 대조.
- 수정 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Stance-Overhaul-0.1.1-R005-Source.zip`.
- 현행 지침: `docs/AGENTS.md` 및 연결된 번역 절차·기술 안내서·번역 규격·검증 워크플로.
- 원본의 사용자 표시 경로와 내부 식별·데이터 사용 경로를 구분. 원본 특정 파일·라인·문맥과 후보별 이유는 `R006-candidate-audit.csv`, `R006-file-audit.csv`에 기록. 출력 경로와 로더의 연결은 `R006-output-routes.md`에 기록.

## 발견과 판정
- 자동 추출한 674개 문자열 발생 위치를 후보별로 검토: F12 설정명 250, 실제로 내용이 있는 설명 133, 분류 17, 게임 내 휠 라벨 11 = **411곳 정적 연결**.
- 원래 내용이 없는 F12 설정 설명 117, 게임 로직·애니메이션·리플렉션·로그·식별자 등 146 = **263곳 비대상**. 이를 한글화한 문구 수나 게임 UI 적용률로 오인하지 않음.
- F12 원본의 `EWheelStance` 선택값 7개 × 6개 슬롯 = 42개 렌더용 값 번역 매핑은 문자열 발생 위치 674개와 별도로 검토.
- 이번 회차에 추가 수정이 확정된 게임 출력 문자열은 없음. 기존 번역 프로필 250개 설정·17개 분류와 선택 휠 11개 원문, 두 번역 채널을 보존.
- 원본 모드 소스와 애드온 실행 코드, F12/자체 UI 번역 데이터 **수정하지 않음**. 변경은 `docs`의 감사 기록·검사 도구 및 기록 최신화에 한정됨.

## 실제 수정 및 추가
- 기존 기록 보완: `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`.
- 신규 검사 도구: `docs/tools/test_stance_overhaul_011_r006.py`.
- 신규 원본 참고 복사: `docs/reference-data/Stance-Overhaul-0.1.1/PluginConfig.cs`, `StanceSelectionWheel.cs`.
- 새 감사 자료: 이 디렉터리의 `R006-candidate-audit.csv`, `R006-file-audit.csv`, `R006-output-routes.md`, `baseline.json`, `inventory.json`, `handoff.json`, `R006-validation.txt`, 이 결과 문서.

## 실행 검증 — 전부 정적 검사
- `build/validate_translations.py`: 통과, 전체 번역 프로필 154개.
- `build/verify_release.py source`: 통과, 소스/F12 정적 검사.
- `docs/tools/verify_workflow.py documents`: 통과, docs 파일 구조.
- R004 전용 설정 검사(이전 R003 누적본 인수), R005 원본 휠 UI 검사, R006 신규 감사 검사: 통과.
- R006 인계 스키마2 `--require-complete`: 통과. **정적 후보별 증거가 모두 판정되었음을 뜻할 뿐 실제 실행, 게임 표시 또는 번역의 인적 의미 검수 완벽성을 입증하지 않음**.
- R005 ZIP과 실제 런타임 소스·번역 프로필 6개 해시 대조: 동일.
- 명령 및 출력 전문: `R006-validation.txt`. 소스 ZIP 압축·이전 누적본 파일 보존 결과는 별도 패키징 검사에서 확인.

## 미확인 범위
- Windows/게임용 DLL 참조 및 SPT 실제 환경이 없어 C# 전체 빌드와 Unity 게임 실행을 실시하지 못함.
- 게임 내 한국어 글꼴 표시, 휠 열기/닫기·선택 시 동작 보존, `kr`/`kr-en`/`en` 전환, F12 enum 저장·복원 기능, Harmony의 실제 훅 설치 및 실행 시 예외는 **미검증**.
- 정적 원본 대조에서 새 누락은 확정되지 않았지만, 실행 환경에서만 발생할 수 있는 미번역·오표시는 배제하지 못함.
