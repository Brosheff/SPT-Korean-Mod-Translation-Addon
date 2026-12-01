# WTT CommonLib 3.0.6 — Cursed Things 프리셋 등록과 로케일 값 검증

2026-11-09 확인. 공식 WTT CommonLib 저장소의 `v3.0.6` 태그에서 원본 코드를 직접 읽었으며, 이 파일은 원본 소스 파일을 복사한 것이 아니라 호출 경로와 증거 위치를 기록한 분석 자료입니다.

- `WTT-ServerCommonLib/Services/WTTCustomWeaponPresetService.cs` : `CreateCustomWeaponPresets`가 JSON을 `Preset`으로 역직렬화한 뒤 `globalTable.ItemPresets[preset.Id] = preset`으로 등록합니다. `_name`을 글로벌 로케일 문자열로 옮기는 작업은 하지 않습니다. 원본 Git blob SHA `f0201111445064ca87dd0b21be2127c57dd99ee7`. https://github.com/WelcomeToThursday/WTT-CommonLib/blob/v3.0.6/WTT-ServerCommonLib/Services/WTTCustomWeaponPresetService.cs
- `WTT-ServerCommonLib/Services/WTTCustomLocaleService.cs` : `CreateCustomLocales`는 `LoadLocalesFromDirectory`로 읽은 각 `key, value`를 `LocaleTable.Global`의 `localeData[key] = value`에 넣습니다. kr별 파일이 없으면 영어 fallback을 사용하므로, `Server/db/CustomLocales/en.json`의 세 ID는 **빈 문자열 그대로** 전달됩니다. 원본 Git blob SHA `01a6c92c9abcd64ad18f51b24918116904b2c001`. https://github.com/WelcomeToThursday/WTT-CommonLib/blob/v3.0.6/WTT-ServerCommonLib/Services/WTTCustomLocaleService.cs
- WTT 공개 사용 안내에서도 고유한 무기 프리셋 표시 이름을 지정하려면 프리셋용 로케일을 별도로 등록해야 한다고 설명합니다. https://github.com/WelcomeToThursday/WTT-CommonLib

원본 `Server/db/weaponPresets/GlobalPresets/`의 `_name`은 프리셋 데이터의 필드이며, WTT가 직접 노출하는 로케일 소스가 **아닙니다**. 따라서 `_name` 영문 3건을 임의로 `translations`의 원문 로케일로 가장하지 않습니다. `CustomLocales/en.json`의 세 값은 비어 있어 번역 가능한 영어 원문으로 볼 수 없습니다. 이 6건은 원본의 이 두 로케일 생성 경로에서 **직접 번역 대상 아님**으로 판정합니다. 프리셋의 게임 내 최종 표시 방식은 SPT 4.1.6 실행 환경이 없으므로 미확인으로 명시하며, 빈 원문을 대체하려고 원본 모드나 저장값을 수정하지 않습니다.
