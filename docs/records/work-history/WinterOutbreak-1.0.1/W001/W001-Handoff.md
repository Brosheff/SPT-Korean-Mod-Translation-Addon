# W001 인계 — 부분 작업 상태

- 완료 범위: `config-ui/com.harmonyzt.winteroutbreak.json` 44개 F12 설정명·설명, 7분류, `Snow Quality` High/Low 값 2개. 정적 원본 대조 및 지원 목록·버전 기록 갱신.
- 원본 기능 보존: 애드온 데이터 추가/지원 목록 매핑 이외 실행 코드 변경 없음. 원본 Winter Outbreak C#·모드 설정 저장 키·Fika 동기화는 전혀 수정하지 않음. 런타임 기능 검증은 미실시.
- 다음 회차 W002: `WinterOutbreakPlugin.UpdateRaidWeatherCore`의 날씨 알림, `Bonfires.cs` 모닥불 제한/재료 메시지, `FrozenFood.cs` 알림+아이템 사용 실패 결과, 디버그 표시 경로. 동적 숫자/재료 목록, 호출자 모드 범위 및 기존 애드온 `DisplayHooks` GUID 매핑 재조사.
- 다음 W003: `StormExposure.cs`의 `EFTEffectManager.RegisterEffect` 5개 상태 효과 이름과 표기 갱신 소비 경로/라이브러리 확인. Fika 관련 사용자 출력 경로 별도 검토.
- 다음 W004: 원본 사용자 표시 전수 역대조, 기존 프로필 회귀, 가능한 C# 빌드·SPT 실행 증거와 엄격한 인계 완료 검사.
- W001 인벤토리에는 미조사 후보가 있으므로 `--require-complete`를 통과했다고 주장하지 않음. 별도 게임 스냅샷은 없음.
