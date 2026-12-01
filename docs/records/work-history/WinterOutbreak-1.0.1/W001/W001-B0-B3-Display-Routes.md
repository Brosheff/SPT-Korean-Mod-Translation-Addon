# W001 — 번역 적용 경로 및 보존 조건

## B-0. 코드 편집 명세

| 후보 | 원본 공급/등록 | 애드온 실제 소비 경로 | 변경 위치 | 보존할 상태 | 확인 수준 |
|---|---|---|---|---|---|
| W001-F12-001~044 | `WinterOutbreakPlugin.Awake` → 기능별 `Bind*Settings` → `SettingsLayout.BindSetting<T>` → `Config.Bind(section,key,value,new ConfigDescription(text,range,layout))` | `ConfigManagerProfiles.Resolve(ConfigUiSource)` → `ConfigurationManagerHooks.AfterBuildSettingList`에서 Category·DispName·Description 갱신 | `config-ui/com.harmonyzt.winteroutbreak.json` 신규 | `ConfigDefinition`, `ConfigEntry.Value`, `AcceptableValueBase`, `Order`, `IsAdvanced`, `KeepOldValue` 이전 처리, Fika 기능 | 정적 코드 확인; 실제 BepInEx 화면·언어 전환 미확인 |
| W001-CAT-001~007 | `SettingsLayout.cs`의 `StormsSection` 등 번호 포함 분류 문자열 7개 | `ConfigManagerProfiles.Resolve`의 `source_category` 일치 처리 → 설정 목록 category 표시 | 동일 JSON `categories` | 실제 section 식별자/정렬 숫자 보존 | 정적 확인; GUI 미확인 |
| W001-VAL-001~002 | `SnowSurfaceShading.cs` `SnowShaderQuality.High`/`Low` enum → `Snow Quality` ConfigEntry | `ConfigManagerProfiles.ResolveValue`에서 화면/내부 영문과 `source` 비교 → `ConfigurationManagerHooks.AfterObjectToGuiContent`로 표시 텍스트만 선택 | 동일 JSON `values` | 열거형, 저장된 설정값 `High`/`Low`, 셰이더 분기 | 정적 확인; 실제 드롭다운 미확인 |

## B-1. 문자열 공급원 및 후처리

- 사용자의 직접 실행 설정은 `SettingsLayout.BindSetting` 호출이 실제 `Config.Bind`로 전달하는 문자열입니다. `ConfigurationManagerAttributes`는 `Order`, `IsAdvanced`만 지정하므로 별도의 표시 이름 또는 CustomDrawer 문자열을 지정하지 않습니다.
- `source_display_name`은 `key`와 같고, `source_description`은 원본 `ConfigDescription(text,...)`와 정확히 일치합니다. 설명의 이어 붙인 C# 리터럴은 하나의 실제 텍스트로 재구성했습니다.
- `KeepOldValue`는 과거 저장된 ConfigDefinition을 새 항목으로 이전합니다. 이 이전은 디스플레이 번역과 별개이므로 원본 코드와 JSON 식별자를 변경하지 않았습니다.
- 플러그인 GUID는 `WinterOutbreakPlugin.cs`의 `[BepInPlugin(PluginId,...)], PluginId="com.harmonyzt.winteroutbreak"`에서 확인했습니다. `WinterOutbreakFikaPlugin.cs`는 별도 선택적 동기화 구성이고 이 F12 프로필이 설정을 등록하지 않습니다.

## B-3. 출력 우선 역추적 및 차집합

1. `Config.Bind`가 반환한 `ConfigEntry`의 Description/Definition은 BepInEx 설정 관리자에서 읽는 기본 F12 표시 경로입니다.
2. 애드온 `ConfigurationManagerHooks.AfterBuildSettingList`가 GUID·section·key·원문 가드에 일치하는 `ConfigManagerProfiles.Resolve` 결과로 분류·이름·설명 **표시 객체**를 갱신합니다.
3. 숫자/boolean/KeyboardShortcut 입력값은 코드/설정 그대로이며 `SnowShaderQuality`의 High/Low 선택지는 `ResolveValue`에 화면 텍스트가 전달되면 번역됩니다.
4. 추출된 설정 등록 44개에서 프로필 44개가 모두 매칭되며 7개 분류/2개 enum값이 일치합니다. 출력 경로가 F12 아닌 레이드 알림/상태 효과는 W002/W003로 이월합니다.
5. 실제 게임에서 BepInEx ConfigurationManager가 해당 플러그인 설정을 노출하는지와 언어 갱신 경로는 게임 실행이 없어 미확인입니다. 이는 정적 대조의 미발견 차집합과 별개입니다.

## B-4. 표시 규칙과 기대 출력

- `kr`, `kr-en`: 이름/설명/분류/선택지 모두 번역 본문만; F12 항목에 자동 영문 병기 없음. `en`: 원문 표시. 이 동작은 `LocaleText.Select` 및 기존 Manager 코드 기준 **정적 기대 결과**이며 실행 캡처가 아닙니다.
- UI 언어를 바꿀 때 원본 표시 객체를 복원하고 재구성하는 기존 `ConfigurationManagerHooks.RefreshLanguage` 경로를 유지했습니다. `Config.Bind`의 저장값은 변경하지 않습니다.
- `Storm Chance`는 백분율, 눈보라/강한 눈보라는 서로 다른 폭풍 등급, 거리 `m`·눈 깊이 `cm`·시간 `ms`/`초`, 25 HP/분, 22:00~04:00, SAIN 영향, 다음 레이드 적용 조건이 번역문에 유지되도록 검토했습니다.
- 별도 `CustomDrawer`가 원본 `BindSetting` 경로에 없음을 확인했지만 실제 ConfigurationManager DLL에서의 최종 화면 동작은 미확인입니다.
