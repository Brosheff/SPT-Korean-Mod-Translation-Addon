# Hideout Posters R003 — 이전 누적 소스 보존·패키징 검사

- 실제 입력 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R002-Source.zip`.
- 입력 ZIP에 포함된 기존 파일 **1,558개 전체**를 추출한 작업본과 각각 SHA-256으로 대조해 누락 **0건**을 확인했습니다.
- 기존 파일의 바이트 변화는 **6개**입니다: `src/Plugin.cs`, `translations/Hideout Posters.json`, `note/번역지원모드목록.md`, 기존 R001 검사기, docs 버전 근거 2개. 나머지 **1,552개는 내용이 동일**했습니다.
- 추가된 독립 C# 훅 `src/HideoutPostersUiHooks.cs` 및 참조 소스·검수 기록은 프로젝트 현행 위치 규칙을 준수합니다. 외부 HideoutPosters 원본 모드 코드·이미지는 변경하지 않았습니다.
- 실제 C# 빌드·게임 런타임 검증은 이 ZIP 보존 검사로 대체되지 않으며 미실행입니다. 패키징 후 ZIP 항목 집합/CRC는 별도로 검사합니다.
