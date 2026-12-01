# Hawks's The Judge Shotgun 0.1.0 — R001 검증·인계 요약

## 실제 구현
- 대상: `Package/db/CustomItems/thejudge.json`의 아이템 19종 × 3필드 = 57개 로케일 행. 신규 `translations/Hawks The Judge Shotgun.json`에 등록.
- 원본 모드·서버·클라이언트 동작 코드, 애드온 `src/`, 기존 다른 번역 프로필은 변경하지 않음.
- 버전 근거: 제공 원본 `Server/ModMetadata.cs`와 `README.md`의 0.1.0, GUID `team.aminus.thejudge`. 버전 대장·근거 CSV와 지원 목록 갱신.
- 출력 경로: `Judge.OnLoadAsync` → WTT CommonLib `CreateCustomItems` → SPT 로케일 → 애드온 공용 `locale`/표시 규칙. 실제 서버에서 생성된 최종 로케일은 미확인.

## R001에서 조사했지만 구현하지 않은 범위
- `Server/Judge.cs`에 저장되는 프리셋 이름 `The Judge Shotgun`과 `Mordida Venenosa`: `GlobalTable.ItemPresets[].Name` 공급 확인. 아이템 `locale` 생성 키와 다른 저장값. 실제 인게임 표시 소비자를 확인하지 못해 임의 키·훅 추가하지 않음.
- `Client/JudgeIronSights.cs`의 F9 전용 창과 F12 설정: 합의된 R002 범위.
- 다른 두 모드(Lots of Ammo, WTT Legends)는 이번 회차에서 미변경.

## 검사와 한계
- `python -B docs/tools/test_judge_010_r001.py`: 원본 19 ID·57개 source/translation 대응, 버전 근거, 지원 목록, 출력 계약 정적 검사.
- `python -B build/validate_translations.py`: 총 158개 번역 프로필, `locale=29958`.
- `python -B build/verify_release.py source`: 런타임 소스·F12 사전 검사 통과.
- `python -B docs/tools/verify_workflow.py documents`: docs 위치 규칙 검사 통과.
- `python -B docs/tools/verify_workflow.py handoff --original <제공 원본 ZIP> --inventory <R001/inventory.json> --manifest <R001/handoff.json>`: 진행 단계 일반 인계 정합성 통과. 후보 963건 중 `translated=57`, `blocked=906`; 28개 파일의 독립 전수 검토 및 후속 테스트 미완료.
- `--require-complete` 엄격 완료 게이트는 미통과. R001 진행 중간 단계에 해당하며 이를 완료로 간주하지 않음.
- .NET SDK/Mono/C# 컴파일러 미비로 실제 C# 컴파일 미실시. SPT 서버 실행·인게임 표시·UI 기능 보존·배포 설치 테스트 미실시.

## 다음 회차
R002: Judge 전용 F9 자세 설정 창·F12 설정의 실제 UI 출력·갱신·글꼴·기능 보존 구현/검증. 원본 프리셋 이름은 실제 소비 경로가 확보되기 전까진 번역 구현 보류.
