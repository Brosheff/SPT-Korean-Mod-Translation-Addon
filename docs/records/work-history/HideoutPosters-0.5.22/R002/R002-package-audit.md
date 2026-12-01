# R002 누적 ZIP 실측 비교 및 보존 기록

- R001 원본 누적 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R001-Source.zip`
- R002 생성 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R002-Source.zip`
- 1차 실제 ZIP 비교: R001의 기존 파일 1,547개 전부 보존; 기존 파일 4개 변경, 1,543개 바이트 단위 동일. 신규 파일 10개(1차 기준). ZIP `testzip()` 손상 없음.
- 변경 4개: `build/build_supported_mods.py`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`, `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `note/번역지원모드목록.md`.
- 기존 `src/`의 C# 런타임, 기존 `translations/`의 다른 모드 프로필, R001의 `translations/Hideout Posters.json`은 바이트 단위 동일.
- 1차 ZIP 검사 후 이 보존 기록과 인계 package 상태를 추가하므로, 최종 ZIP은 인계 파일/감사 기록이 포함된 상태로 다시 생성하고 동일한 파일별 대조 및 무결성 검사를 수행한다.
- C# 컴파일·게임 실행/F12 렌더링 검증은 수행하지 않았으며 ZIP 무결성과 별개다.
