# Nicotine 0.1.2 R004 — 원본 23개 파일별 소스·표시 경로 점검

대상: `docs/reference-data/Nicotine-0.1.2/nicotine_spt-0.1.2.zip` (SHA256 `8918b4237b256f4d98dab9c0eccc98c26d0d4e61d7f3e0f4bbe507ff31bacfd4`). 아래 파일은 원본 ZIP의 경로 그대로입니다. 파일 내부 존재와 후보 문자열의 식별은 원본 코드 정적 조사이며 SPT 실행 증명이 아닙니다.

| 원본 파일 | 코드·설정 역할과 문자열 출력 조사 | 한글화와 보존 판정 |
|---|---|---|
| `nicotine_spt-0.1.2/.gitignore` | 소스 배포 대상 선택; `unity/Build/nicotine.bundle`만 예외로 명시 | 무시 규칙, 비번역. 현재 사용자가 제공한 ZIP에는 실행용 번들이 없음 |
| `nicotine_spt-0.1.2/Directory.Build.props` | 프로젝트 버전 `0.1.2`, SPT 경로와 빌드 옵션 | 빌드 속성, 비번역 |
| `nicotine_spt-0.1.2/Nicotine.sln` | 클라이언트·서버 두 프로젝트 연결 | 프로젝트 설정, 비번역 |
| `nicotine_spt-0.1.2/README.md` | 설치·흡연·중독·금단·Fika 동작 설명, 구현의 기대 행동 | 사용자 게임 출력이 아닌 문서. 별도 번역 요청 없음 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/Addiction.cs` | `Notify()`를 통한 중독 단계·흡연 후 정보·금단/갈망·과다 흡연 알림. 시작·로드·시간 문자열 대부분 로거 전용 | 표시 알림은 R001 `notifications`, 동적 정보 1건 regex; 로그/내부 시간 표기는 비번역 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/Backend.cs` | `/nicotine/state`/`save` HTTP 통신 및 상태 로드·저장; 실패는 `LogWarning` | 라우팅 키와 진단 메시지 비번역 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/CigaretteVisuals.cs` | 모델·본·셰이더·애니메이션·리소스 이름과 진단 로그. 사용자가 화면에서 읽는 일반 문자열은 확인되지 않음 | 로그와 렌더/자산 식별자 비번역. 자산 누락 시 영상 동작 자체는 테스트 불가 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/LighterRule.cs` | `Proceed` Harmony prefix. 라이터 미소지 시 `DisplayMessageNotification`과 별도로 `Callback<IMedsController>`에 `Result(..., "No lighter")` 전달 | 사용자 알림은 R001 번역. 콜백 오류 텍스트가 화면에 추가 노출되는지 EFT 소비자 미제공으로 미확인; 게임 결과값을 변경하지 않음 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/Models.cs` | 니코틴 서버 데이터 모델·효과 타입·기본 사용자 설정 동기화 | 직렬화 키와 버프 ID 비번역. 과다 흡연 기본 알림은 R001 원문과 대조 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/Nicotine.Client.csproj` | BepInEx·EFT·Unity 의존성 및 DLL/번들 배치 | 빌드 입력, 비번역. 원본 DLL 및 게임 리소스 미동봉 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/NicotinePlugin.cs` | `BepInPlugin(com.nicotine.client, 0.1.2)`, F12 `Config.Bind("General",...)` 4종, 패치 설치 | R002 F12 이름·설명 4종·분류 1종. 저장 키/Bool 값 미변경 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/ObservedSmoke.cs` | 다른 플레이어 흡연 애니메이션 동기화, `Hands.USE` 애니메이션 상태 | 비번역 ID, Fika 시각 동작의 런타임 확인 미실시 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/PackEffects.cs` | 담배 팩 아이템 속성 UseTime·능력치 표시값 계산; `"USE TIME".Localized()` 및 `"sec".Localized()` 사용 | 별도 문자열을 하드코딩해 번역하지 않음. 바닐라 로케일의 한국어 최종 값은 미확인 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/Relief.cs` | 기존 디버프 제거·가속·중독/금단 회복; 효과 enum 문자열 | 게임 플레이 식별자, 비번역 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/SmokeEvents.cs` | 라이터/흡연 사운드·카메라·시각 효과와 로그 | 로그·상태/측정 표기는 비번역 |
| `nicotine_spt-0.1.2/src/Nicotine.Client/SmokePatch.cs` | `DoMedEffect` 흡연 팩 소모량 Harmony 처리 | 상태/아이템 ID 경로, UI 문구 생성 없음 |
| `nicotine_spt-0.1.2/src/Nicotine.Server/Nicotine.Server.csproj` | SPT 서버 Net10 의존성 및 모드 경로에 DLL 설치 | 빌드 설정, 비번역 |
| `nicotine_spt-0.1.2/src/Nicotine.Server/NicotineConfig.cs` | 금단 9종·과다 흡연 1종 기본 문구 공급, 아이템·중독·버프 설정 | R001 기본 알림 원문과 대응; 설정 수정 시 사용자 정의 메시지는 자동 번역 불확실 |
| `nicotine_spt-0.1.2/src/Nicotine.Server/NicotineContext.cs` | `config.json` 로드·기본값 작성 및 서버 설정 오류 로그 | 서버 설정/진단 로그 비번역 |
| `nicotine_spt-0.1.2/src/Nicotine.Server/NicotineDatabase.cs` | `Preload+80100`, `RegisterDescriptions()`가 모든 언어 `{id} Description`에 영어 `Details()` 붙임. 팩 효과 및 버프 값 설정 | R003 전용 서버 번역 후처리 소스 작성; 실행·변형 후 최종 표시 미검증. 소스 내부 부호/수치/키 비변경 |
| `nicotine_spt-0.1.2/src/Nicotine.Server/NicotineMetadata.cs` | 서버 GUID `com.nicotine.server`, 모드 버전 `0.1.2` 메타데이터 | 식별자 비번역; R003 버전 확인 조건 증거 |
| `nicotine_spt-0.1.2/src/Nicotine.Server/NicotineRouter.cs` | `/nicotine/state`, `/nicotine/save` HTTP 라우팅. 상태·설정 JSON 직렬화 | HTTP 키 및 상태 값 비번역 |
| `nicotine_spt-0.1.2/src/Nicotine.Server/NicotineStore.cs` | 중독 상태 파일의 읽기/쓰기 및 `addiction/smoked` 키 | 저장 데이터 무변경, 비번역 |

## B-0/B-3 출력 경로의 독립 역추적

1. 흡연/금단 알림: `Addiction.OnSmoked/Tick/Episode` → `Addiction.Notify` → `NotificationManager.DisplayMessageNotification` → 애드온 `src/DisplayHooks.cs::BeforeNotification` → Nicotine GUID 맵 → `translations/Nicotine.json`. 기본 문구 16종 + 동적 흡연 정보 1종이 등록돼 있음. 인게임 후크 장착과 최종 표시/언어 전환은 미검증.
2. 라이터 알림: `LighterRule.Prefix` → `NotificationManager.DisplayMessageNotification` → 위 공통 후크. 동시에 `Callback<IMedsController>` → `Result`의 `"No lighter"` 오류 문자열은 원본에서 표시 UI 소비자까지 찾지 못함. 이를 일반 알림과 혼동하지 않고 보류.
3. F12: `NicotinePlugin.Awake` → `Config.Bind(General, 네 가지 키, bool, 원문 설명)` → BepInEx 설정 GUI → 애드온 `ConfigManagerProfiles.Resolve` → `config-ui/com.nicotine.client.json`. 원본 boolean/section/key 유지.
4. 담배 아이템 설명: `NicotineDatabase.OnLoadAsync` → `RegisterDescriptions` → 모든 `LocaleTable.Global.Values` 변환기에 `Details(config)` 후행 삽입 → 애드온 `NicotineLocales.OnLoadAsync`가 `Preload+80101`로 한국어 두 언어의 추가 문단만 변환. 후처리 순서 및 원문 판정은 코드상의 예상이며 실제 LocaleTable/클라이언트 표시값은 미관찰.
5. 담배 사용 시간·효과 속성: `PackEffects.Postfix` → `PerCigarette` → `attribute.StringValue/FullStringValue`에서 바닐라 `"USE TIME".Localized()`, `"sec".Localized()`를 조회. 애드온의 별도 문구 소스가 아니므로 기본 게임 로케일값을 임의 덮어쓰지 않음.
6. 파일/애니메이션/오디오/로그/서버 상태: 소스에서 게임 UI 텍스트로 이어지는 호출이 확인되지 않음. 진단 로그 출력과 게임 속 상태 표시를 구별함. DLL/게임 런타임 부재로 반사 호출/외부 모드 갱신은 추가 확인 불가.

## B-4 규칙·기능 보존 조건의 정적 확인

- 알림: 원본에 정의된 `Notify` 인수와 숫자 캡처 규칙만 번역. `en` 무변경, 게임 NotificationManager의 인수 중 알림 시간·아이콘·실제 동작 변경 없음. 실제 노출/폰트/언어 변경 시험은 미실시.
- F12: 분류/표시명/설명만 번역; 원본 key·값은 보존. 정적 프로필·원문 일치만 검증.
- 아이템 설명: 검증된 Nicotine 영문 suffix만 치환하도록 C# 작성. 팩 수량/버프/수치 및 기존 설명 보존 분기를 정적으로 확인. `item_description` `[원문 이름]` 및 `(모드명)`의 최종 규격은 실게임 원문 스냅샷 부재로 전체 통과 불가.
- 사용자 정의 서버 설정: `WithdrawalEffect.Message`, `Overdo.Message`를 사용자가 수정하면 기본 알림 프로필과 다를 수 있음. 미확인 문구를 전역·유사도 치환하지 않음.
- 원본 실패 콜백: 실제 표시 경계가 확인되지 않으므로 `No lighter` 내부 문자열을 변경하지 않음. 미확인 유지.
- 기능: `DoMedEffect`, `Player.Proceed`, `OnSmoked`, `Relief.Apply`, Fika visuals 등 원본 동작 자체는 애드온에서 수정하지 않음. 원본 동작 보존 여부를 실행으로 검증한 것은 아님.

**판정:** 23개 파일은 정적 역할/후보 범위 조사 대상이며, 339개 리터럴 후보의 분류는 `candidate-audit.csv`를 확인. 각 파일에서 새로운 플레이어 출력이 없다는 최종 실게임 증거는 아니며, 알려진 보류 콜백·동적 설명 런타임 경계가 남음.
