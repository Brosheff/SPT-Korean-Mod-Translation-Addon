# R002 정적 검증 / 회귀 / 미확인 범위

## 실행한 검사 및 관측
- `python -B build/validate_translations.py`: OK 158 profiles; locale 29958; small_ui 6620. 신규 번역 프로필 중 UI 채널 47개 및 기존 아이템 57개.
- `python -B build/verify_release.py source`: OK runtime source/F12 checks.
- `python -B docs/tools/verify_workflow.py documents`: OK document layout.
- `python -B docs/tools/test_judge_010_r001.py`: R001 아이템 57개 회귀 통과. R002의 별도 UI 채널/F12를 허용하되 57개 기존 locale 대조는 유지.
- `python -B docs/tools/test_judge_010_r002.py`: 원본 플러그인 GUID·버전, F12 설정 1개, 47개 UI 규칙과 원문/표시 호출, 훅 등록·해제·언어 분기·GLYPH fallback을 정적 대조해 통과.

## 수정 범위 및 기능 보존
- 신규 `src/HawksTheJudgeUiHooks.cs`: GUID/버전/어셈블리 범위 제한, 표시 함수 4개에 독립 Harmony Transpiler, 일치하지 않는 UI 호출 갯수는 실패/훅 해제. IMGUI 글꼴 임시 폴백 후 원상복구.
- 기존 `src/Plugin.cs` 훅 Enable, OnDestroy Disable, 언어 갱신 연결 추가.
- 기존 `translations/Hawks The Judge Shotgun.json`의 `locale` 57개 불변; `small_ui` 47개 추가.
- 신규 `config-ui/team.aminus.thejudge.client.json`: 표시되는 기본 F12 설정 1개 및 카테고리.
- `build/build_supported_mods.py` config-ui GUID 매핑, 생성 지원 목록 및 버전 관리 근거 수정.
- `docs/tools/test_judge_010_r001.py`를 기존 locale 보호 검사 유지하는 범위에서 새 UI 채널을 수용하도록 변경; 신규 R002 원본 회귀 검사 추가.
- `docs/tools/test_bodycamera_100_r004.py`: 이전 누적본에서 BTDH 호출부를 확인해온 역대조 테스트를 유지하되, Judge R002의 정확한 신규 블록 네 곳만 선제적으로 제거하고 원래 해시를 다시 검사. 원본 BodyCamera 번역 데이터와 실제 훅은 변경 없음.

## 검증 한계
- 이 환경에 .NET SDK / C# 컴파일러와 SPT 클라이언트 런타임이 없어 C# 실제 빌드·Harmony IL 적용·F9 및 F12 GUI 표시·한글 글꼴·수치 저장·F9 창 닫기·언어 전환 동작은 **실행 검증하지 않았습니다**. 정적 검사 통과를 실제 정상 번역 증거로 바꾸지 않습니다.
- R001부터 보류한 일반 원본 후보 906건, 특히 프리셋 Name 최종 소비자와 바이너리 UI 관련 미확인 사항은 후속 조사 항목으로 유지합니다.
- 다음 R003에서는 전체 소스 문자열 후보와 실제 번역 소비 경로를 역감사하고 이후 Lots of Ammo 작업 계획에 따라 진행합니다.
