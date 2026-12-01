# v1.0.7 공개 업데이트 노트 — 작업 기록과 누락 항목 대조

## 기준 및 범위

- 입력: 사용자가 마지막으로 제공한 `SPT-Korean-Mod-Translation-Addon-v1.0.7-BetterTacticalDevicesHandling-1.0.0-R003-Source.zip`의 `note/update.md` 및 현행 `docs/records/work-history/` 전체 작업 그룹.
- 현행 작업 기준: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/배포_업데이트노트_작성지침.md`.
- 판단: 사용자가 명시적으로 **현재 v1.0.7 업데이트 노트에 작업 기록 중 빠진 변경점 추가**를 요청함. 별도의 과거 실제 공개 ZIP은 이번 대화에 제공되지 않았으므로 마지막 공개 버전과의 전면 비교를 **실시했다고 주장하지 않음**. 현재 수록된 불릿은 그대로 보존하고, 최신 누적본의 실제 코드·번역 프로필에 확인되는 변경만 기존 섹션에 추가함.
- 이 작업은 사용자 공개용 `note/update.md`의 누락 정리이다. 원본 모드·기존 번역·C# 훅·설치 안내·버전 문자열·지원 목록은 변경하지 않음.

## 기록 그룹별 판정

| 작업 기록 | 판단 | 근거 및 공개 범위 |
|---|---|---|
| `BetterTacticalDevicesHandling-1.0.0/R001~R003` | 신규 1행 추가 | F12 3개, `small_ui` 22행, 휠·검사 창 전용 훅. R003 감사·출력 경로 기록. |
| `BodyCamera-1.0.0/R001~R004` | 신규 1행 추가 | `small_ui` 413행, F8 메뉴 Text/TextW/Style 번역. 카메라 영상 오버레이는 사용자 지시에 따른 제외 범위. |
| `Hawks-RoN-Shields-0.5.0/R001~R004` | 신규 1행 추가 | `Ready or Not Shields.json` 로케일 12행·자체 UI 5행·알림 1행, 서버 로케일 보충/클라이언트 훅. 확인 안 된 프리셋/실패 콜백은 소개하지 않음. |
| `Nicotine-0.1.2/R001~R004` | 신규 1행 추가 | `notifications` 17행, F12 4개, 담배 팩 동적 설명 후처리 코드. `No lighter` 실패 콜백의 최종 표시 미검증. |
| `Scope-Handjob-1.0.3/R001~R002` | 신규 1행 추가 | F12 설정 16개·분류 4개. 자체 UI 추가 지원은 증거 없어 소개하지 않음. |
| `QuestBackport-0.4.0/R001~R014`, `QuestBackport-0.4.2/R015` | 신규 1행 추가(범위 제한) | 현행 `QuestBackport.json` 0.4.2의 로케일 1,057행과 메시지 1행. 5개 완료 조건/설명 충돌, 선택적 Black Division 3건, 실제 병합/실게임 확인 미완료. 전체 퀘스트 한글화로 과장하지 않고 '일부'로 기재. |
| `Stance-Overhaul-0.1.1/R001~R006` | 기존 번역 개선 1행 추가 | 기존 0.0.2 F12 지원을 0.1.1의 250개 설정·17개 분류로 갱신, 선택 휠 `small_ui` 11행 신규 연결. |
| `Improved-Tab-UI-1.0.0/R001~R006` | 기존 불릿 유지 | 신규 지원에 이미 F12·탭 탐색·자체 UI 설명이 있음. R005~R006은 정적 조사 및 보류 확인으로 공개 기능 증분 없음. |
| `WinterOutbreak-1.0.1/W001~W004` | 기존 불릿 유지 | F12·알림·상태 효과가 이미 기존 신규 지원에 기재됨. W004는 감사·기록 정리. |
| `20261125_RuntimeContracts_GamblerTrader_BuildFix` | 미추가 | 같은 버전 내 빌드/계약 검증 보완. 공개 신규 번역 기능 아님. |
| `20261126_BepInPluginVersion_BuildFix/R001` | 미추가 | 같은 v1.0.7 개발 단계의 CS1503 컴파일 오류 수정. 신규 번역/기능 추가 아님. |

## 수정·검증 범위

- 수정: `note/update.md` 1개. 추가: 이 조사 기록 1개.
- 새 불릿: 신규 번역 지원 6행, 기존 번역 개선 1행. 기존 불릿·설치 방법·필수 모드 URL 보존.
- 필수 섹션 `설치 및 업데이트`, `신규 번역 지원`, `기존 번역 개선` 이외의 섹션 추가 금지 준수.
- 검증: 현재 ZIP의 대상 번역 JSON, F12 JSON, 전용 훅 존재 및 버전 대장·지원 목록과 교차 대조. 업데이트 노트 문장만 수정했으므로 C# 컴파일·SPT 게임 실행 및 실제 배포 ZIP 설치 시험은 미실시. **이번 문서 갱신을 번역의 인게임 적용·출시 완료 근거로 주장하지 않음.**

## 실제 재실행한 검증(2026-11-26)

- `python -B docs/tools/verify_workflow.py documents` → `OK: GPT document layout`
- `python -B build/validate_translations.py` → `OK: 156 profiles` (small_ui 6573 등 JSON 스키마 검사)
- `python -B build/verify_release.py source` → `OK: runtime source/F12 checks` (소스 사전 검사이며 C# 빌드 아님)
- 이번 문서 검증 스크립트 → 업데이트 노트 고정 섹션 3개와 제목, 설치 안내 보존, 기존 공개 불릿 전건 보존, 신규 6개/기존 개선 1개와 실제 프로필·훅 파일 존재 대조 통과.
- ZIP 파일별 역비교 → 기존 입력 소스의 1,162개 항목 중 `note/update.md` 한 개만 변경, 기존 1,161개 콘텐츠 일치. 작업 기록 1개 신규. ZIP 무결성 통과.
- C# 컴파일, 실제 배포 모의 설치, SPT 인게임 실행은 수행하지 않았습니다. 최종 버전의 실배포 여부는 이 문서 편집에서 확인하지 않았습니다.
