# v1.0.7 업데이트 노트 — 2026-12-01 작업 기록 누락 보완

## 작업 기준·판정 범위

- 입력: 사용자 최신 `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-Beowulf-R001-Source.zip`의 `note/update.md`, `docs/records/work-history/` 및 실제 프로필 파일.
- 지침: `docs/AGENTS.md`, `docs/모드번역_작업절차.md` 0·0-A·7절, `docs/응답전_필수확인.md`, `docs/배포_업데이트노트_작성지침.md`, `docs/번역작업안내서.md` 0-1절.
- 이전 누락 보완 기준: `20261126_UpdateNote_RecordReconciliation/Review.md`와 `20261127_UpdateNote_RecordReconciliation/Review.md` 이후 현재 초안에 언급되지 않은 지원 내용을 중심으로 검토.
- **실제 마지막 공개 배포 ZIP과 최종 배포 ZIP은 제공되지 않았음.** 따라서 이번 편집은 현행 v1.0.7 공개 초안과 누적 소스의 자료 간 일치 보완이며, 공개 버전 간 완전한 차이를 검증했다는 뜻이 아님.

## 실제 공개 노트에 추가한 사용자 체감 내용

| 분류 | 모드 | 현행 근거/판정 |
|---|---|---|
| 신규 | SOCOM x MSGA GEN-12 Expansion 1.1.1 | `SocomMSGAGen12-1.1.1/R001~R003`, `translations/SOCOM x MSGA GEN-12 Expansion.json`: locale 84행, 28종 |
| 신규 | Hideout Posters 0.5.22 | `HideoutPosters-0.5.22/R001~R005`, `translations/Hideout Posters.json`(locale 15, small_ui 238, server_messages 28), `config-ui/praedlab.hideoutposters.json`; 원본 표시 경로별 UI·보상·TV 훅 기록 |
| 신규 | Vini's M1873 Trapdoor 1.0.0 | `20261130_93R_M1873_Steyr_R001/review.md`, `translations/Vini's M1873 Trapdoor.json`: 4종×3 필드+프리셋 1행. 프리셋 런타임 적용 미확정이므로 공개 문구에 제외 |
| 신규 | Steyr TMP & SPP 1.0.0 | 동일 R001 기록, `translations/Steyr TMP & SPP.json`: 12종×3 필드 |
| 신규 | ManeraIta KSG-12 1.0.0 | `20261130_ManeraIta_KSG12_DSR1_R001/handoff.md`, `translations/ManeraIta KSG-12.json`: 아이템 6행+원본 로케일 등록 프리셋 2행 |
| 신규 | ManeraIta DSR-1 1.0.0 | 동일 R001 기록, `translations/ManeraIta DSR-1.json`: 4종×3 필드 |
| 신규 | Sankese Arms 1.0.0 | `20261130_SankeseArms_R001~R006`: `translations/Sankese Arms.json`에 128종 384행+Mauser 퀘스트 4건 20행, F12 GUID별 2파일; 내부 8개 일반 프로필 통합은 같은 버전의 개발 과정이므로 별도 공개 항목에서 제외 |
| 신규 | Hawks's .50 Beowulf 0.1.0 | `20261130_HawksBeowulf_R001/review.md`, `translations/Hawks Beowulf.json`: 6종×3 필드, 프리셋 Default 미확인이라 노트 제외 |
| 개선 | 93R Migration 1.1.3 | `Beretta93R-1.1.3/R001~R002`: 기존 1.1.2 번역에 장착판 2종/6행 보강; `20261130_93R_M1873_Steyr_R001~R002`에서 Auto 9 프리셋 1행·미설치 키 생성 제한; 동일 모드를 중복 소개하지 않음 |
| 개선 | ISB Aishi 2.0.7 | `ISB-Aishi-2.0.7/R001~R005`: Chaos 의류 6벌/18행, 프리셋 6행 및 원문 정정, small_ui 동적 상태·테이프 옵션·재생목록 오류·분석 오류 표시, 실제 프로필 `translations/ISB Aishi.json` |

## 수정 파일·보존 정책

- 수정: `note/update.md` 1개만. 추가: 이 `Review.md` 1개.
- 기존 고정 제목·섹션 세 개·설치 안내·기존 공개 불릿 보존. 신규 8개·기존 개선 2개 불릿만 추가.
- `translations/`, `config-ui/`, `src/`, `server-src/`, `build/`, `note/README.md`, `note/번역지원모드목록.md` 및 기존 records는 미변경.
- 기록의 검사 성공은 JSON/소스 정적 검사를 뜻하며 이번 문서 작업에서 C# 빌드·SPT 실행·게임 표시를 검증하지 않았음.

## 배포 전 미확인·설치 주의

- 마지막 *실제 공개* 버전과 이번 최종 설치용 배포본의 독립 비교 미실시. 최신 소스에 들어 있는 현재 초안을 보완한 것이며 완성 배포 공지로 확정한 것이 아님.
- `20261130_SankeseArms_R006/handoff.md`에 따르면 기존 설치 폴더에 남아 있는 Sankese Arms 구형 일반 프로필 8개는 덮어쓰기만으로 제거되지 않음. 새 설치와 기존 설치 모의검증이 없으므로 `note/update.md`의 기존 설치 문구가 모든 환경에서 충분한지 미확인. 새로운 공개 설치 예외 문구는 지침상 사용자 확인 전 임의 추가하지 않음.
- 실제 릴리스의 ZIP 설치·빌드·인게임 경로 검증은 미실시. 원본 후보 전수 완료도 이 문서 작업으로 달성되지 않음.

## 이번 편집의 최종 검사 결과

- `python -B docs/tools/verify_workflow.py documents` → `OK: GPT document layout`.
- `python -B build/validate_translations.py` → `OK: 168 profiles`. 문서 편집으로 번역 데이터가 변경되지 않았음을 별도 파일 해시 대조로 확인.
- `python -B build/verify_release.py source` → `OK: runtime source/F12 checks` (C# 실제 컴파일 아님).
- 공개 업데이트 노트 형식 검사: 고정 제목 1개, `###` 섹션 정확히 3개, 기존 설치 안내 완전 동일, 기존 불릿 27개 전건 보존, 신규 지원 8개와 기존 개선 2개, 총 37개 불릿, 중복 모드 항목 없음.
- 입력 ZIP의 기존 1,663개 파일과 출력 ZIP의 대응 항목 내용 SHA-256 비교: `note/update.md` 이외 변경 0개, 작업 기록 1개 추가. ZIP CRC 전수 검사 통과.
- 입력 노트 SHA-256: `d717efd34b0017d34ea4791dec7f0a995bed06b53bd737dabe515ed9181c7645`. 출력 노트 SHA-256: `17d8138c762fdbd4c74be7d12def586e14c8c34ea2cd6b395ba5fdb5dc7f2e16`.
- 실제 C# 컴파일, 게임·서버 실행, 새 설치 및 기존 설치 모의검증, 직전 **공개 배포본** 비교는 미실시. 업데이트 노트의 게재 승인/배포 준비 완료와는 구분.
