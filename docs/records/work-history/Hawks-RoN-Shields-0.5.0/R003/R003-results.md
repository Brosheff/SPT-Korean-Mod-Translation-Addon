# Hawks RoN Shields 0.5.0 — R003 조작 경고와 실패 결과 경로 감사

## A. 이번 작업 기준과 원본 버전
- 기준 누적본: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-RoN-Shields-0.5.0-R002-Source.zip`; 기존 R001 아이템 Name·ShortName·Description 12키와 R002 아이템 상세창 5개 경로 보존.
- 원본: `docs/reference-data/Hawks-RoN-Shields-0.5.0/Hawks-RoN-Shields-0.5.0.zip`, 사용자 원본 SHA-256 `74961c9d55a37b1d308ce0ef98f1e15bacb733e972b00452f3cae6e292869428`. 클라이언트 GUID/version `[BepInPlugin("com.hawks.ronshields.client","Ready or Not Shields","0.5.0")]`, C# 프로젝트 `Hawks.RonShields.Client` 정적 확인.
- docs 규격: `AGENTS.md`부터 지정된 `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md` 2-5-K, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, 인계 양식과 검사 지침을 적용했습니다.

## B-0. 원본 등록 → 표시/콜백 → 애드온 연결
- **직접 알림:** 원본 `Client/Shields.cs`의 `Shields.Awake`는 EFT `ItemUiContext.UnloadAmmo`에 `BlockShieldMagazineUnloadMenu` prefix를 설치합니다. 방패와 연결된 탄창이면 `DisplayWarningNotification(ShieldAmmoUnloadMessage)`로 표시를 요청한 후 `Task.CompletedTask`를 반환하고 원래 탄약 제거를 막습니다. 이 경고에 `translations/Ready or Not Shields.json`의 `notifications` 행을 추가하고 `src/DisplayHooks.cs`의 BepInEx GUID 맵에 `com.hawks.ronshields.client → com.hawks.ronshields`를 등록했습니다. 기존 `BeforeNotification`은 호출 스택의 등록 어셈블리를 찾고 `profiles.HasRules(profile,"notifications")`을 확인한 다음 `profiles.Translate(profile,"notifications",input,culture)`를 호출합니다. 원본 `UnloadAmmo` 후킹·실패 반환 값과 경고 출력 함수는 수정하지 않았습니다.
- **공용 원문, 별도 실패 결과:** 원본 `InventoryController.UnloadMagazine`의 `BlockShieldMagazineUnload`는 동일한 `ShieldAmmoUnloadMessage`를 `Task.FromResult<IResult>(new FailedResult(...,0))`로 반환합니다. 이 경로는 직접 `NotificationManager`를 호출하지 않으므로 `notifications` 데이터가 자동 적용된다고 주장하지 않습니다. 내부 상태 코드 `0`과 원문 메시지는 보존했습니다.
- **다른 실패 문구 7종:** `ScheduleShieldReload`, `Reload`, `Move`, `LeaveEmptyShield`, `EmptyHands`, `Select`, `DrawWithoutSidearm`, `SelectAiWeapon`, `ShieldCarry.CancelQueuedMagazine`에서 `Callback.Fail` 혹은 `Result<T>(null,message)`를 사용합니다. 일부는 AI 조작에만 해당합니다. 모드 원본 소스에서는 EFT의 콜백 소비 후 실제 게임 UI 표시 위치가 제공되지 않으므로 호출 경로까지만 확인하고 UI 적용 미확인으로 유지했습니다. `R003-error-routes.csv`에 각 경로를 기록했습니다.
- 기존 UI용 `src/HawksRonShieldsUiHooks.cs`, 서버 후처리 `HawksRonShieldsLocales.cs`, 원본 모드/에셋, BepInEx 버전과 전투 조작은 변경하지 않았습니다. 새 전역 IL 리터럴 치환, `error_screens`, 사용자 파일 재패치는 추가하지 않았습니다.

## B-3. 공급원 검색과 별도 출력 역추적
- 공급원 측: 서로 다른 방패 조작 실패/경고 원문 8개, 다회 재사용 2종(`Shield switch interrupted`, `Stow shield and weapon before reloading`), 경고 상수의 출력/실패 결과 두 소비자를 확인했습니다. 중복 호출을 새 번역 행으로 늘리지 않았습니다.
- 출력 측: `Shields.Awake`의 `ItemUiContext.UnloadAmmo` 등록에서 `BlockShieldMagazineUnloadMenu`의 `NotificationManager.DisplayWarningNotification` 호출까지 대조한 1개 직접 표시 경로만 실제 소비 API가 확인됐습니다. `InventoryController.UnloadMagazine`의 Task/IResult, `Player.TryProceed`/`Proceed`, 재장전 조작의 callback은 내부로 전달되지만 EFT 측 화면 소비 지점은 소스 밖입니다.
- 차집합: 직접 경고 1개는 번역 JSON·GUID 연결을 작성했습니다. 같은 경고의 별도 실패 결과 경로 및 다른 고유 오류 7개는 게임 UI로 최종 전달되는지 확인할 자료가 없어 보류했습니다. 원본 문자열 362개 추출 후보 전체가 UI 문자열이라는 뜻은 아니며 R004 전체 감사 전 완료 처리하지 않습니다.

## B-4. 번역 원문·의미·언어별 결과
| 원문 | 한국어 알림(`kr`, `kr-en`)의 기대값 | 영어/비한국어 기대값 |
|---|---|---|
| `Stow the shield or remove the magazine before unloading its ammunition.` | `탄창에서 탄약을 꺼내려면 먼저 방패를 수납하거나 탄창을 분리하세요.` | 기존 영어 원문 그대로 |

- 탄약을 빼려는 대상은 연결된 **탄창**이며, 사전에 해결할 수 있는 조건 두 가지는 방패를 수납하거나 탄창을 분리하는 것입니다. 직접 알림이라는 문맥에 맞춰 짧은 안내형 존댓말을 채택했습니다. 번역문에 자동 아이템 머리말/모드 출처를 넣지 않았고 `match_mode: exact`만 사용합니다.
- 다른 플러그인의 동일 원문 경고·영어 모드·원문 불일치·프로필 미등록·모드 부재에서는 기존 `DisplayHooks`의 호출자/언어 가드에 의해 원문을 유지해야 합니다. **정적 조건 확인이며 실제 게임에서 재현하지 않았습니다.**
- `Callback.Fail` 및 `FailedResult`의 원문/오류 상태, AI 제어 경로는 이전과 동일합니다. 콜백이 화면에 실제 출력되는지는 미확인입니다.

## 회귀 검사와 한계
- `python -B docs/tools/test_20261126_hawks_r001.py`: R001 아이템 12행 및 서버 조건 보호 검사.
- `python -B docs/tools/test_20261126_hawks_r002.py`: R002 자체 UI 5행 및 Harmony 등록 가드. 이전 검사기의 공개 목록 판정은 R003 채널의 정상적인 증분 추가를 허용하도록 `| Ready or Not Shields | 0.5.0 | 로케일, UI`의 접두 경계로 변경; R002 기존 5개 전수 검증은 유지.
- `python -B docs/tools/test_20261126_hawks_r003.py`: 원본 직접 알림 호출과 같은 문자열의 별도 실패 결과·다른 7개 고유 실패 문자열·프로필/GUID/공통 로더·부정 조건과 R001/R002 행을 검증.
- Nicotine R001~R004 회귀, 전체 JSON 검사, `verify_release.py source`, docs 구조 검사 및 R003 schema 2 진행 인계 검사를 각각 별도로 실행하고 그 실제 결과만 `static-checks.txt`에 남깁니다.
- **C# 실제 컴파일: 미실시** (`dotnet`, `mcs`, `csc`, `msbuild` 도구 없음). BepInEx GUID 매핑과 Harmony 알림 훅의 실제 호출·정상 적용/기능 보존: **미검증** (SPT 4.1.6 게임 환경·실시간 UI 미제공). 정적 검사 통과를 게임 적용 성공으로 간주하지 않습니다.

## 변경 파일·공개 자료와 미완료
- 수정: `src/DisplayHooks.cs`, `translations/Ready or Not Shields.json`, `docs/tools/test_20261126_hawks_r002.py`, `note/번역지원모드목록.md`, 버전 대장 및 근거 CSV.
- 추가: `docs/tools/test_20261126_hawks_r003.py`, `docs/reference-data/Hawks-RoN-Shields-0.5.0/Client-Shields-0.5.0.cs`, `docs/records/work-history/Hawks-RoN-Shields-0.5.0/R003/` 아래 원본 경로 감사·인계·검사 자료.
- 버전 0.5.0은 동일한 사용자 원본 근거로 유지. 일반 지원 목록은 `build/build_supported_mods.py`로 `로케일, UI, 알림·오류` 범위 반영.
- 별도 `note/update.md`는 공개 릴리스 차이를 확인한 요청이 아니라 회차별 누적 소스 수정이므로 미수정. 번역과 무관한 원본·서버 게임 로직 미변경.
- **R004 보류:** 원본 문자열 362개 후보별 UI/비대상 감사, 프리셋 이름 두 개의 실제 소비자, 실패 콜백 7종 및 공용 원문 실패 결과의 화면 노출 여부, C# 빌드/실제 게임 검증.

## 검사 후 확인된 실제 결과
- R001·R002·R003 Hawks 전용 정적 검사: 각 통과.
- Nicotine R001~R004 회귀 정적 검사: 각 통과.
- `python -B build/validate_translations.py`: **152개 프로필 통과**, `notifications` 총 308행.
- `python -B build/verify_release.py source`: 통과.
- `python -B docs/tools/verify_workflow.py documents`: 통과.
- `python -B docs/tools/verify_workflow.py handoff`: **R003 진행 인계 유효**, 완료 판정 아님.
- `--require-complete`: **실패(예정된 미완료 게이트)**. 원본 추출 후보 362건 중 정적 번역 기록에 연결된 것은 11건이며 나머지 351건은 R004 전체 파일·출력 감사를 위해 보류했습니다. 이를 자동으로 UI 미번역 351건으로 해석하지 않습니다.
- 원본 콜백의 실제 EFT 소비 지점은 별도 게임 DLL·실행 경로를 확인하지 못했으며, `0.5.0` 이외 버전의 런타임 보호 여부도 공용 알림 GUID 등록만으로 판단할 수 없습니다. **이번 연결은 GUID 기준이므로 동일 GUID의 다른 버전이 설치되어도 클라이언트 알림 경로에 등록될 수 있습니다.** 프로필 `mod_version`은 런타임 가드가 아닙니다. 정확한 0.5.0 원문의 exact 행만 번역되도록 유지했습니다.
- 테스트 도구는 직접 알림 API와 실패 콜백 구분을 원본 코드로 검사하지만, 실제 게임 호출 스택·화면 출력·불일치 반환을 실행하지 않았습니다.
