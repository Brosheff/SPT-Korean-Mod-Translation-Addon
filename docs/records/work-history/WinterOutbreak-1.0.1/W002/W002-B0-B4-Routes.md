# Winter Outbreak 1.0.1 — W002 표시 경로별 B-0/B-1/B-3/B-4 검토

## B-0. 편집 명세와 원본 기능 보존

| 경로 | 원본과 실제 소비자 | 애드온 연결 | 수정/보존 | 상태 |
|---|---|---|---|---|
| W002-N-01 | `WinterOutbreakPlugin.UpdateRaidWeatherCore` → `NotificationManager.DisplayMessageNotification` | `DisplayHooks.ProfileByPluginGuid`(GUID 추가) → `BeforeNotification` → `EditableProfiles.Translate(mod_id,"notifications")` | 3개 날씨 이름만 표시 번역; `_announced`, `_preset`, 긴 알림 표시시간 보존 | 정적 연결, 실제 호출 스택 미확인 |
| W002-N-02 | `Bonfires.CanStartBonfire` → `DisplayWarningNotification`(설치 제한) | 동일 공통 알림 훅; `template`에서 `{count}`를 캡처 | `_bonfireLimit`, 비교·반환값 보존 | 정적 연결 |
| W002-N-03 | `Bonfires.CanStartBonfire` → `DisplayWarningNotification`(재료 부족) | 원본 `hasStarter/hasTinder`의 세 완성 문장에 `exact` 규칙 | 소모품 탐색·재료 목록·설치 여부 불변 | 정적 연결 |
| W002-N-04 | `Bonfires.PlaceBonfire` → `DisplayWarningNotification`(불쏘시개 소비 실패) | 동일 공통 알림 훅 | 소비 실패·취소·반환 흐름 보존 | 정적 연결 |
| W002-N-05 | `FrozenFood.FrozenFoodHandsPatch.Prefix` → `DisplayWarningNotification(FrozenMessage)` | 동일 공통 알림 훅 | `IsFoodFrozen`, `Player.Proceed` 반환, 알림 존재 조건 변경 없음 | 알림 정적 연결 |
| W002-N-06 | `BonfireExposure.RunExposureTest` → `DisplayMessageNotification` | `template`의 `{with}/{hidden}/{again}` | 3단계 시각 측정·원본 수치·소수점 구분 보존 | 정적 연결 |
| W002-ERR-01 | `FrozenFood.FrozenFoodHandsPatch.Prefix` → `__2?.Invoke(new Result<IMedsController>(null,FrozenMessage))` | **미연결**: `DisplayHooks`는 일반 `NotificationManager` 표시 인수만 변환하며 Result 콜백의 Error 인수는 받지 않음 | 원본 `Player.Proceed`·콜백 처리·오류 성공/실패 상태 보호; EFT 실제 UI 소비자 미제공 | 별도 구현 조사 보류; 완료에서 제외 |

## B-1. 공급원·후처리와 언어별 입력

- `WinterOutbreakPlugin.cs`: `StormPreset.Name`은 고정 `Blizzard`, `Snowstorm`; `_preset == null`이면 `Normal`입니다. 따라서 알림 문자열 3개를 정확 일치로 구분합니다.
- `Bonfires.cs`: `${_bonfireLimit.Value}`는 `int`; 재료 부족은 조건 `!hasStarter && !hasTinder` → 둘 다, `!hasStarter` → 성냥/라이터, 그 외 → 불쏘시개입니다. 사용자가 설정을 바꾸더라도 숫자는 템플릿으로 보존됩니다.
- `FrozenFood.cs`: `const string FrozenMessage`를 알림과 콜백이 공유합니다. 두 출력 소비자가 다른 점을 숨기지 않습니다.
- `BonfireExposure.cs`: `_bonfires` 렌더러를 표시/숨김/다시 표시 후 `:0.000`으로 결과를 조립합니다. 실제 지역화 구분자(점/쉼표)는 캡처해 유지합니다.
- 공통 알림 훅은 `Plugin.Start`에서 `DisplayHooks.Enable`을 호출합니다. 호출자의 `StackTrace`에서 BepInEx `Chainloader.PluginInfos`의 GUID로 프로필을 찾습니다. 지연 로드 플러그인도 탐색하나, 해당 모드가 이 스택에 남는지는 게임에서 검증해야 합니다.

## B-3. 출력 진입점에서 독립 역대조

1. 사용자에게 보이는 알림 함수 `NotificationManager.DisplayMessageNotification/DisplayWarningNotification`을 전체 C# 파일에서 검색하고, 실제 6개 호출을 원본의 등록·조건·생성식으로 역추적했습니다.
2. 별도의 오류 전송 `Result<IMedsController>` 콜백은 화면 소비자가 미제공이라 미연결로 분류했습니다. 아이템 아이콘의 Unity `GameObject` 이름 및 내부 로그는 사용자 표시 문자열로 취급하지 않습니다.
3. 알림 6개 출력→프로필 규칙 10개 중 첫 알림 3, 재료 부족 알림 3, 나머지 각 1개로 대응합니다. 프로필 10개→원본 6개로 역추적할 수 있습니다. 원문 후보 842건 전체의 다른 출력은 W003/W004에서 계속 검토합니다.

## B-4. 적용 규칙과 예상 최종 표시

- `kr`·`kr-en`: 모두 일반 UI의 한국어 본문만 표시(자동 영문 병기 없음). `en`·비해당 플러그인: 원문 유지. 실제 게임 환경 확인은 하지 않았습니다.
- `Bonfires` 숫자는 0/1/6/30, 노출도 측정은 점·쉼표·음수 예제로 검증했습니다. 현행 `TextRules`에서는 template placeholder를 캡처해 보존합니다.
- 알림 소비자의 인수만 교체하고 원본 모드의 설치 판정·모닥불 소모·날씨 선택·시간/수치·Fika 패킷·결과 콜백을 변경하지 않습니다.
- 부재/다른 모드의 동일 원문/새 원문은 원본 유지로 설계했습니다. 실제 Harmony 순서와 BepInEx 호출 스택 및 오류 콜백 UI는 미검증입니다.
