# Hideout Posters 0.5.22 R004 — R003 누적 ZIP 보존 검사

- 실제 기준 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R003-Source.zip`.
- 기존 파일 **1,569개**를 개별 SHA-256으로 검사해 **누락 0개**, 원본 유지 1,564개를 확인했습니다.
- 기존 내용 변경 5개: `src/Plugin.cs`, `translations/Hideout Posters.json`, `note/번역지원모드목록.md`, R001·R003 회귀 검사기 2개. R001/R003 검사는 이후 회차 채널/행 추가를 허용하되 이전 회차 원본 내용을 보호하도록 보완했으며, 기존 번역/원문 데이터를 변경하지 않았습니다.
- 새로운 R004 전용 훅 `src/HideoutPostersRangeDayHooks.cs`, 검증 도구, 참조 원본 사본과 `docs/records/.../R004` 인계 자료를 추가했습니다. 다른 모드 번역·실행 소스, 기존 포스터 원본 프로젝트는 변경하지 않았습니다.
- ZIP 암호화·CRC·파일별 SHA-256 보존 여부는 패키징 직후 별도로 검사합니다. 이 비교는 게임 또는 Harmony 실행 검증이 아닙니다.
