# W003 — 문자열 생성→등록→전달→표시(B0–B4)

B0. 원본: `StormExposure.cs`의 5개 `RegisterEffect<Winter...>(English, icon, NetworkEffectType)` 호출.
B1. 등록: `RegisterEffect<T>(typeof(WinterOutbreakPlugin).Assembly, new EffectOptions { DisplayName = name, NetworkEffectType = networkType, ... })`. 다섯 필드는 WinterOutbreakPlugin 인스턴스의 `EffectRegistration`.
B2. 소비 경로: `EFTEffectManager.EffectsManager`의 `Registrations` 타입→등록 객체와 내부 `DisplayNames` 원문→표시 이름 맵을 기존 Under Fire 애드온 구현에서 확인. 실제 EFTEffectManager 별도 DLL 없으므로 Winter 런타임 레이아웃은 미검증.
B3. 한국어 로더: `translations/Winter Outbreak.json`의 `mod_id=com.harmonyzt.winteroutbreak`, `channels.small_ui` 5 exact 원문. `EditableProfiles.Translate`로 kr/kr-en과 영어를 분리.
B4. 개입: `WinterOutbreakEffectLabels.TrySync`가 GUID/버전/어셈블리·등록 타입·원문·사전/기존 값 등 5개를 모두 확인 후에만 해당 딕셔너리 값을 갱신. 모드 미설치/버전 불일치/사용자 언어 en/다른 모드 변경 시 원문 보호. Start/Update/언어변경/종료에 국한. 실제 UI 독립 동작은 실행 미확인.

Fika: `FikaAddon/WinterOutbreakFikaPlugin.cs`의 `WinterPacket.Text`는 preset 및 프로토콜 버전. 메타/내부 데이터는 비번역. 사람에게 보여지는 Fika 별도 텍스트는 원본 소스에서 확인되지 않음; 로거 문구만 발견.

FrozenFood: 원문은 `NotificationManager.DisplayWarningNotification`과 `Result<IMedsController>(null, FrozenMessage)`로 나뉨. 전자는 W002, 후자는 여전히 영문 가능성이 있어 W004 소비자 확인 대상으로 인계.
