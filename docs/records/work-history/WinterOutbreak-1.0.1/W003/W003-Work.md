# Winter Outbreak 1.0.1 — W003 작업 기록

## 원본, docs 및 변경 범위
- 원본: `WinterOutbreak-1.0.1.zip`, SHA-256 `f4f8ad137d6238f83a7898e8710cb362dfde2759a59a4f37de5b397da5158b35`; W002 누적본을 시작 기준으로 사용. `docs/AGENTS.md` 현행 지침과 번역·검증 절차를 확인함.
- `StormExposure.cs`: `WinterOutbreakPlugin.RegisterWinterEffects`가 다섯 `EffectRegistration` 필드를 등록하고 `RegisterEffect<T>`가 `EffectOptions.DisplayName`에 원문을 전달함. `NotificationManager`의 문자열 경로와 다름.
- `src/WinterOutbreakEffectLabels.cs` 신규: `com.harmonyzt.winteroutbreak` 버전 1.0.1, 클래스·어셈블리, 5개 `EffectType` 및 원문, `EffectsManager.Registrations`의 동일 객체, `EffectsManager.DisplayNames` 기존 값 확인 후 다섯 표시명만 갱신. 예외/불일치/타 모드/미설치 시 적용하지 않음.
- `src/Plugin.cs`: 시작 시 초기화, 모드의 초기 등록 순서 차이를 고려한 유한 횟수 재시도, 언어 변경 반영, 종료 시 원문 복원 연결.
- `translations/Winter Outbreak.json`: W002 notifications 10행 내용 그대로 유지; `small_ui` 상태 효과 5행 추가. ko/kr-en에서 동일 한국어, 그 외 언어에서 원문 사용. 동상 효과의 실제 판정/감소 수치, 건강 데이터, 패킷을 변경하지 않음.
- `docs/tools/test_winter_outbreak_w002.py`: 기존 알림 10행 검사 유지하면서 `small_ui` 추가 채널 허용. W003 전용 원본·코드·프로필 연결 정적 검사 추가.
- 지원 목록/버전 근거 문서: 일반 번역 지원 범위를 UI·알림·F12로 갱신. `note/update.md`는 중간 회차로 수정하지 않음.

## 비대상/보류
- FikaAddon의 `WinterPacket.Text`는 날씨 preset과 protocol `3`을 송수신하는 네트워크 필드입니다. 사용자 UI 문자열이 아닌 프로토콜·로그이므로 번역하지 않음.
- `FrozenFood.cs`의 동결 사용 실패 `Result<IMedsController>(null, FrozenMessage)` 콜백은 W002 알림 후크를 거치지 않음. 소비자가 실증되지 않아 미연결·W004 인계, 위험한 전역 훅 추가하지 않음.
- 실제 EFTEffectManager DLL과 UI 표시 소비자 부재로 `DisplayNames` 레이아웃 및 UI 효과 확인은 미실시. 수동 C# 컴파일 불가(dotnet/csc/mcs/mono 부재), SPT 클라이언트 게임 실행 미실시.
- 원본 C# 77개·ZIP 83개 파일 전체의 실사용 여부 역검증은 W004 인계. 선행 inventory 842 후보를 임의 완료 처리하지 않음.

## 변경 경계와 회귀
- 임의 메서드 패치/Harmony 전역 UI 패치를 추가하지 않음. 원본 스톰·모닥불·Fika·상태 효과의 수치·행동 변경 없음.
- W001 F12 44설정·7분류·2선택값, W002 알림 6호출/10변형, 전체 번역 프로필 회귀 검사를 수행.
- 기존 `src/SmallUiLiteralHooks.cs`의 Under Fire 표시명 동기화 구현과 동일한 외부 딕셔너리 소비 원리를 참고했으나, Winter Outbreak 실제 C# 실행은 검증했다고 주장하지 않음.

## 문서 F 절
- 현행 규칙 수정 없음. W003 전용 기록과 검사 도구는 docs 내부에만 배치. 최종 인게임 검증을 요구하는 조건은 보류.
