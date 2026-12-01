# Hawks's The Judge R002 → 후속 인계

- R001의 19종 57개 locale 번역은 보존. R002는 F9/F12 공용 IMGUI의 표시 글자 47개, 기본 F12 설정 1개와 전용 Harmony 훅을 추가했습니다.
- 원본 버전/플러그인 GUID: 서버 team.aminus.thejudge 0.1.0; 클라이언트 team.aminus.thejudge.client 0.1.0. 서로 바꾸어 사용하면 훅은 적용되지 않습니다.
- 다음 우선순위: 963건 원본 추출 후보의 R001 미분류 906건의 실제 사용 여부/분류, 프리셋 2종의 화면 소비 여부, F9/F12 런타임·글꼴과 19개 아이템의 인게임 출력 확인.
- `--require-complete`는 미분류·미실행을 보류로 처리해 의도적으로 미통과해야 합니다. 테스트하지 않은 게임 기능에 합격 표시하지 마십시오.
- 이번 R002의 차이 검증 근거는 `01-output-paths-and-guard.md`, `02-47-ui-translation-audit.md`, `03-validation-and-regression.md`입니다.
