# Winter Outbreak 1.0.1 — W002 작업 기록

## 원본 및 범위
- 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-WinterOutbreak-W001-Source.zip`의 전체 누적 내용.
- 원본: `WinterOutbreak-1.0.1.zip` SHA-256 `f4f8ad137d6238f83a7898e8710cb362dfde2759a59a4f37de5b397da5158b35`, 플러그인 `com.harmonyzt.winteroutbreak`, `1.0.1`.
- 원본 77개 C# 중 표시 호출 검토 대상: `WinterOutbreakPlugin.cs`, `Bonfires.cs`, `BonfireExposure.cs`, `FrozenFood.cs`. 알림 API 직접 호출은 총 6곳(동적 분기 포함).

## 변경
- `translations/Winter Outbreak.json` 신규: 알림 10개 변형(날씨 3, 모닥불 설치 수량 1, 재료 3, 불쏘시개 1, 동결 1, 노출도 테스트 1).
- `src/DisplayHooks.cs`: `ProfileByPluginGuid["com.harmonyzt.winteroutbreak"]`만 추가, 기존 공통 알림 적용 로직 재사용. 다른 프로필·조건은 무변경.
- 버전 대장/근거 CSV에 별도 일반 번역 프로필 1.0.1 추가; F12 1.0.1 유지. 지원 모드 목록에 `알림·오류, F12 설정` 병기.
- 원본 모드와 기존 F12 번역 44개·7분류·2선택값은 무변경.

## 미구현 경계
- `FrozenFoodHandsPatch.Prefix`의 오류 `Result<IMedsController>(null,FrozenMessage)` 경로는 `NotificationManager`와 별개의 콜백이므로 이번 알림 훅에서 바뀌지 않습니다. EFT UI 결과 소비자 및 정확한 후처리 개입 가능성을 확인하지 못한 상태에서 원본 모드/전역 예외/`Player.Proceed` 제어 로직을 수정하지 않았습니다.
- `StormExposure.cs` 상태 효과 이름 5개와 Fika UI는 W003, 최종 원본 역대조는 W004 범위입니다.
- 실제 게임의 동작이나 C# 컴파일은 실시하지 않았습니다.

## 문서 F 절
- 현행 docs 지침/번역 용어 규칙 개정 불필요. W002 기록은 `docs/records/work-history/WinterOutbreak-1.0.1/W002`에 저장.
- 신규 번역 버전 근거를 CSV·대장과 함께 갱신하고 지원 목록을 재생성함.
- `note/update.md`는 최종 공개 버전 대비 변경점 확정 전 개발 중간 회차이므로 미수정.
- `note/README.md` 설치 구조와 의존성 변경 없으므로 미수정.
