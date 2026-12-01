# Hawks RoN Shields 0.5.0 R003 — B-0 구현 전 설계와 출력 역추적

## 현행 기준
- 이전 R002 누적본의 아이템 로케일 12행·UI 5행 및 기존 서버/클라이언트 훅은 보존합니다.
- 원본 `docs/reference-data/Hawks-RoN-Shields-0.5.0/Hawks-RoN-Shields-0.5.0.zip`의 `Client/Shields.cs`와 `Client/Hawks.RonShields.Client.csproj`, `[BepInPlugin("com.hawks.ronshields.client","Ready or Not Shields","0.5.0")]`을 직접 확인했습니다.
- `docs/AGENTS.md`, `모드번역_작업절차.md`의 2-A/4/5절, `번역작업안내서.md` 2-5-K, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `응답전_필수확인.md`를 적용합니다.

## B-0. 서로 다른 동작별 개입 위치

| 경로 | 실제 원본 공급·소비 | 개입 위치·계획 | 원본 기능 보존·미확인 |
|---|---|---|---|
| R003-N1 직접 경고 | `Shields.Awake`가 `ItemUiContext.UnloadAmmo(ItemContext)`에 `BlockShieldMagazineUnloadMenu` prefix 설치 → `ShieldCarry.UsingMagazine` → `NotificationManager.DisplayWarningNotification(ShieldAmmoUnloadMessage)` → 완료한 Task, 원래 언로드 취소 | `src/DisplayHooks.cs` 공용 `BeforeNotification(ref string __0)`의 호출자 식별 경로에 실제 클라이언트 GUID `com.hawks.ronshields.client → com.hawks.ronshields`를 등록하고 기존 프로필의 `notifications`에 완성된 문자열 exact 행 1개 추가. **원본 상수 변경 없음.** | `UsingMagazine` 조건, `Task.CompletedTask`, `return false`, 실패의 원래 작동, 다른 모드와 영어·중국어·일본어를 보존. 클라이언트 원본의 호출 스택이 UI 호출 시 유지되는지는 게임 미확인 |
| R003-F1 같은 원문이 사용되는 실패 결과 | `Shields.Awake`의 `InventoryController.UnloadMagazine` prefix → `BlockShieldMagazineUnload` → `Task.FromResult<IResult>(new FailedResult(ShieldAmmoUnloadMessage,0))` | **번역하지 않음**. 동일 상수를 번역하면 내부 실패 결과에도 영향을 줌. 최종 UI 소비 코드·호출 스택이 없음. | 결과 코드 `0`, `IResult` 상태, 취소·실패 처리를 보존. 실제 표시 여부 미확인 |
| R003-C1~C7 | `ScheduleShieldReload`, `Reload`, `Move`, `LeaveEmptyShield`, `EmptyHands`, `Select`, `DrawWithoutSidearm`, `SelectAiWeapon`, `ShieldCarry.CancelQueuedMagazine` → `Callback.Fail` 또는 `Result<T>(null,message)` | 직접 알림 호출 미확인. 원본에 존재하지 않는 `error_screens` 연결/전역 리터럴 치환을 만들지 않고 7개 고유 문구의 호출·결과를 `R003-error-routes.csv`에 기록 | 콜백에 쓰이는 원문 값·실패 판정·AI 제어를 변경하지 않음. UI를 실제 그리는 게임 EFT 메서드는 제공된 모드 소스에 없어서 표시 유무 미확인 |

## B-3. 원문에서 출력으로 / 출력에서 원문으로
- 공급원 조사: `Shields.cs`의 8개 고유 영어 실패 문자열, `ShieldAmmoUnloadMessage` 사용처 2개(경고 API, FailedResult), 실패 결과 생성식 및 AI 조건을 대조했습니다. 콜백 내 같은 문구의 재사용은 고유 수에 중복 산입하지 않습니다.
- 출력 역추적: 원본 `Awake`에서 등록한 `ItemUiContext.UnloadAmmo`·`InventoryController.UnloadMagazine` 패치 경로를 시작으로 `BlockShieldMagazineUnloadMenu`/`BlockShieldMagazineUnload`까지 따랐습니다. 전자는 직접 알림, 후자는 별도 Task 실패 결과입니다. `ReloadMag`/`TryProceed`/`Proceed` 등 원본 패치에서 `Result<T>` callback까지 추적하되 EFT 게임 측 최종 표시 UI는 미제공입니다.
- 차집합: 직접 알림 1개에는 기존 `DisplayHooks`의 번역 인수 경로가 있습니다. 나머지 고유 문구 7개와 동일 경고의 결과 개체는 **최종 UI 미확인**으로 남깁니다.

## B-4. 언어별 독립 기대 출력과 부정 사례
- 소스: `Stow the shield or remove the magazine before unloading its ammunition.`
- `kr`와 `kr-en` **알림**의 기대 출력: `탄창에서 탄약을 꺼내려면 먼저 방패를 수납하거나 탄창을 분리하세요.` (알림 채널은 자동 영문 이름·모드 출처 삽입 안 함)
- 영어/한국어 이외 언어, 다른 플러그인의 같은 영어 알림, 원문 불일치, 등록되지 않은 버전/플러그인: 원래 문구 유지 기대.
- `FailedResult` 및 모든 원본 `Result<T>` / `Callback.Fail`: 예외 없이 원래 문자열·코드·상태 유지 기대. 이 값이 나중에 실제 UI로 출력되는지의 게임 검증은 별도.
- 시험 범위: 원본 0.5.0 메서드·GUID, 직접 알림과 실패 결과 구분, 프로필 정확 매칭, 기존 로더의 호출자별 분리, R001/R002 행 불변, 정적 배포/문서 검사를 확인합니다. C# 빌드·Harmony 실제 설치·게임 UI 동작은 현재 환경에서 수행할 수 없습니다.
