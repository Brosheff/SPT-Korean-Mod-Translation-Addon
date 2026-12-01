# v1.0.7 업데이트 노트 — R007 누적 기록 누락 반영 (2026-11-27)

## 기준

- 입력: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Three-Mods-R007-Source.zip`의 `note/update.md`.
- 최근 내부 공개 노트 조정 근거: `docs/records/work-history/20261126_UpdateNote_RecordReconciliation/Review.md`.
- 현재 사용자 요청: 기존 v1.0.7 업데이트 노트에 아직 언급되지 않은 신규 번역 지원 변경점을 반영.
- 실제 직전 **공개/배포** ZIP은 확인되지 않아 공개 버전 간 전체 차이를 비교했다고 주장하지 않는다. 이번 변경은 기존 v1.0.7 초안과 최신 R007 누적본의 자료를 대조한 누락 보완이다.
- 현행 작성 기준: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/배포_업데이트노트_작성지침.md`.

## 사용자 공개 노트에 추가한 항목

| 모드 / 기록 | 실제 소스 및 번역 증거 | 공개 문구 판정 |
|---|---|---|
| L115 AWM 1.0.0 / R001~R002 | `translations/L115 AWM.json`: 무기 1종·탄창 2종, locale 9개 | 신규 1행 |
| Hawks's The Judge Shotgun 0.1.0 / R001~R002 | `translations/Hawks The Judge Shotgun.json`: locale 57개 + small_ui 47개; `config-ui/team.aminus.thejudge.client.json`: F12 설정 1개 | 신규 1행 |
| Lots of Ammo 2.0.0 / R003~R005 | `translations/Lots of Ammo.json`: 일반 탄약 34종 + 탄약 팩 2종, locale 108개; 공유 탄약 16종의 기존 MSGA 프로필 48개 일치 | 신규 1행. 중복 추가했다고 표현하지 않음 |
| WTT Legends 1.0.1 / R006 | `translations/WTT Legends.json`: L115A3 14종 + 호와 64식 7종, locale 63개 | 신규 1행 |
| Three-Mods-R007 | 원본 문자열 후보/번역 회귀 검사 및 미완료 검증 목록 | 개발 중 내부 정적 검사 기록으로 별도 공개 변경점 없음 |

## 과장·중복 방지

- The Judge의 R001/R002를 하나의 신규 지원 항목으로 통합. 실제 사용자의 F9/F12 한글 UI는 빌드·인게임에서 **미검증**.
- Lots of Ammo의 공유 탄약 16종은 기존 MSGA 번역 재사용 경로만 정적으로 확인. MSGA 단독/LOA 단독 실행과 아이템 설명 출처명은 **미검증**.
- WTT Legends는 기존 퀘스트 12개의 처치 조건을 바꾸지만 신규 퀘스트 문구를 추가하지 않음. 따라서 퀘스트 텍스트 한글화 문구를 공개 노트에 기재하지 않음.
- L115·WTT의 별도 프리셋명은 최종 UI 번역 연결 미확인이라 지원 범위를 넓혀 쓰지 않음.
- 과거 기존 6+1 항목과 이번 4개 항목을 중복 작성하지 않음. 기존 설치 안내, 세 섹션, 기존 불릿, 기존 번역 코드는 모두 보존.
- 공개 노트 자체에는 테스트 통과/빌드 문제·원본 후보 건수·작업 회차를 기재하지 않음.

## 정확한 변경 범위와 확인 상태

- 수정된 소스 ZIP 내부 파일: `note/update.md` 단 1개. 새 작업 근거 문서: `docs/records/work-history/20261127_UpdateNote_RecordReconciliation/Review.md` 1개.
- 수정 전 업데이트 노트 SHA-256: `57b8452ff730352e4a636710b8b10476b5fbd3002d3ce909d78f78b9f048e3b0`
- 수정 후 업데이트 노트 SHA-256: `d717efd34b0017d34ea4791dec7f0a995bed06b53bd737dabe515ed9181c7645`
- 기존 R007의 번역·C#·F12 프로필, 다른 사용자 문서, 설치 안내 및 지원 목록은 바꾸지 않음.
- 검사: ZIP 항목명·파일별 해시 역비교, 업데이트 노트 제목/섹션/설치 안내/기존 불릿 보존, 번역 프로필/기록 근거 대조, 문서 형식 및 정적 소스 검사.
- 기존 R007의 실제 .NET 빌드, 배포용 ZIP 빌드 및 인게임 실행은 수행되지 않았고, 이번 문서 수정에서도 수행하지 않음.
