# Nicotine 0.1.2 — R001 알림 연결 조사·편집 명세

## A. 기준 및 문서
- 요청 범위: R001 **알림 한글화 및 실제 애드온 연결만**. R002 F12, R003 서버 설명은 이번 회차에서 수정하지 않음. 원본 Nicotine 모드 불변.
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R015-Source.zip` SHA-256 `dfc285c4bbfbab465102986e4fe734e8a5ee0836e648eeda9867b9243bc90d69`.
- 대상 원본: `nicotine_spt-0.1.2.zip` SHA-256 `8918b4237b256f4d98dab9c0eccc98c26d0d4e61d7f3e0f4bbe507ff31bacfd4`; 원본 보존 위치 `docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip`.
- 버전 근거: `Nicotine.Client/NicotinePlugin.cs`의 BepInPlugin GUID `com.nicotine.client`/`Version=0.1.2`, 파일명 0.1.2. 게임 실제 사용 버전 미확인.
- 확인한 지침: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`, `docs/DISTRIBUTION_LAYOUT.txt`.

## B-0. 공급·소비·편집 명세

| 후보 | 원본 공급 및 호출 | 소비 대상, 보존 조건 | 애드온 등록·콜백·프로필 | 이번 회차 구현/기대 |
|---|---|---|---|---|
| NOT-01 | `Addiction.OnSmoked()`의 임계치 3종과 갈망 해소 1종, `Tick()` 갈망 1종 → `Addiction.Notify` | `NotificationManager.DisplayMessageNotification(string, duration, icon)`의 첫 문자열 인수만, 조건·시간·아이콘·상태 저장 불변 | `DisplayHooks.Enable`에서 EFT 정적 Display*Notification 패치 → `BeforeNotification(ref string __0)` → `FindCallingPluginProfile()` → `EditableProfiles.Translate(profile,"notifications",source,culture)` | GUID `com.nicotine.client`→모드 프로필 `Nicotine` 등록, 정확한 원문 5건 한국어 매칭 |
| NOT-02 | `NicotineConfig.Withdrawal.Effects[].Message` 기본 9종, `Addiction.Episode` → `Addiction.Notify`; 서버 `/nicotine/state`에서 설정 JSON 전달 | 서버에서 사용자가 메시지를 변경하면 기본 원문 매칭 실패 시 **원문 보존**, 임의의 유사 매칭 금지 | NOT-01과 동일 `notifications`, 원본 클라이언트 어셈블리가 직접 알림 호출하는 스택 경로 | 기본 메시지 9종 정확 매칭; 분기/가중치·버프·랜덤 선택 불변 |
| NOT-03 | `NicotineConfig.Overdo.Message` 기본 1종 → `OnSmoked` → `Notify` | 다른 설정 메시지와 효과 조건을 변경하지 않음 | NOT-01과 동일 | 기본 과다 흡연 알림 1종 번역 |
| NOT-04 | `Addiction.OnSmoked()`의 `"{left} left in the pack · addiction {_state.Addiction:0}%"` 보간식 | 출력 문자열의 두 정수 자릿수와 값 보존; 정수 이외 입력은 원문 유지 | `notifications`의 `regex_segment`, `TextRules.CompiledRule`은 정규식에서 숫자 캡처한 원문을 한국어에 삽입 | `\A(?<left>\d+) left in the pack · addiction (?<addiction>\d+)%\z`→`담배 {left}개비 남음 · 중독도 {addiction}%`; 숫자 그대로 보존 |
| NOT-05 | `LighterRule.BeforeApply()` → `DisplayMessageNotification("You need a lighter or matches to smoke.", Default, Alert)` | 사용 불가·콜백 `Result<IMedsController>(null, "No lighter")` 및 `return false` 보존 | NOT-01과 동일 | 라이터 부족 알림 1종 번역 |

### B-1·B-3. 공급원과 출력 경로 독립 대조
- 공급원 목록: `NicotineConfig.WithdrawalConfig` 기본 `Effects[0..8].Message` 9종 및 `OverdoConfig.Message` 1종; `Addiction.OnSmoked/Tick` 내 고정 5종, 동적 1종; `LighterRule.BeforeApply` 경고 1종 = 17종. `"No lighter"`는 시스템 경고가 아닌 `Result` 실패 원인 문자열로 직접 UI 전송 근거 없음(보류).
- 출력 진입점: `Addiction.Notify`는 알림 옵션이 켜진 경우 EFT `NotificationManager.DisplayMessageNotification` 호출; `LighterRule.BeforeApply`도 같은 알림 API 호출, 다만 경고는 옵션과 별도. 게임 코드 내부에서 최종 렌더링하는 부분은 원본 EFT 어셈블리가 없어 미확인.
- 애드온 소비: `src/Plugin.cs`의 `Start()`에서 `DisplayHooks.Enable`을 호출하는지, `src/DisplayHooks.cs`에서 EFT 정적 알림 API 첫 인수 변경 및 BepInEx GUID가 호출 스택에서 해석되는지 정적 대조. 런타임 스택/실게임 호출 미확인.
- 번역 범위: 고정 16종 `exact`, 숫자 2개 보존 동적 1종 `regex_segment`. 사용자가 변경한 서버 설정 문구는 원문 유지(정확한 원문과 상이).
- 비대상: `Addiction` 내부 진단 로그 및 `Minutes()`의 상태 로그, 버프 ID, `CoughPhrase` enum, `No lighter` 실패 코드. 후자가 다른 UI에서 표시되는지 확인되지 않아 *조사 보류*로 유지하며 번역 완료 분모에 추가하지 않음.

### B-4. 표시 규칙·기대 결과
- kr/kr-en: 원문 없이 한국어 본문만, en: 원문 유지. 규칙: `TRANSLATION_FORMAT.md` 일반 UI/notifications 및 `LocaleMode.IsKoreanCulture`.
- 동적 예시: `12 left in the pack · addiction 37%` → `담배 12개비 남음 · 중독도 37%`; `13.5 left ...`는 원문 유지. 숫자는 보존.
- 기능: 원래 알림 호출 자체를 억제하거나 조건·알림 시간·아이콘·메시지 빈값 처리·중독 상태·라이터 검사·콜백을 변경하지 않음. 다른 플러그인 동일 문구에는 적용하지 않음.
- 재시작/언어 전환: `DisplayHooks.BeforeNotification`에서 매번 `LocaleMode.Refresh`, `EditableProfiles.Translate` 호출. 한글 설정이 아니면 원문 유지. `ProfileByAssembly`는 늦게 로드된 플러그인에 대해 재해석함. 실제 설치와 호출 스택 확인 미실시.

### D. 다음 회차
- R002: `NicotinePlugin.Config.Bind` 기반 F12 4개 + 분류.
- R003: `NicotineDatabase.Details/RegisterDescriptions`의 서버 동적 아이템 설명.
- R004: 역검사·회귀·빌드/게임 검증 및 최종 문서.

### 이번 회차 실제 변경 파일·경로 증거
- `src/DisplayHooks.cs`: GUID `com.nicotine.client`를 프로필 ID `Nicotine`에 매핑. `DisplayHooks.Enable`은 게임 `DisplayMessageNotification`의 첫 `string` 인수를 후킹하며, `BeforeNotification`에서 스택의 해당 플러그인 어셈블리를 찾아 `notifications` 채널을 조회합니다.
- `translations/Nicotine.json`: `mod_version: 0.1.2` 및 `notifications` 17행(고정 16, 동적 1).
- `docs/reference-data/Nicotine-0.1.2/Addiction.cs` 및 `LighterRule.cs`: 실제 원본 파일의 수정하지 않은 참고 사본. 인계 검증용 출력 경로 코드.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md` 및 `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 원본 버전과 R001 검증 수준 명시.
- `note/번역지원모드목록.md`: 기존 생성기 재실행으로 Nicotine 알림 범위 등록. `note/update.md`는 개발 중이므로 수정하지 않음.
- `docs/tools/test_20261126_nicotine_r001.py`: 원문과 번역행의 정적 연결 및 음성 입력 비교.
