# Scope Handjob 1.0.3 — R002 원본 기능·출력 경로 역감사

## A. 기준, 실제 검토 단위
- 원본: 사용자 제공 `Scope-Handjob-1.0.3.zip` (`3505b5394aefd8dbd3758ea648561a3f11611e6ad8adfa438954966453301c64`). `source/ScopeHandjob.csproj`의 `<Version>1.0.3</Version>`과 `source/src/Plugin.cs`의 `Guid = "scopehandjob.spt416"`, `Version = "1.0.3"` 확인. README의 설치 예시 1.0.0은 릴리스 버전 근거가 아니다.
- 누적 기준: R001 소스 ZIP. R001에 추가된 F12 `config-ui/scopehandjob.spt416.json`과 기록을 보존한다. 신규 모드 원본 소스/DLL을 수정하지 않는다.
- 조사 수량: 원본 ZIP 내부 23개 파일(16개 C#, `poses.json`, 프로젝트/설치 안내·빌드·라이선스 6개); 추출 후보 1,103건은 `poses.json`의 874개 데이터 값과 C#의 229개 리터럴/동적 리터럴이다. 이 수는 UI 문구 수가 아니다.
- 현행 규칙: `docs/AGENTS.md` → `모드번역_작업절차.md` → `응답전_필수확인.md`, `번역작업안내서.md` 2-5-J, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, 인계 양식, `VERIFY_WORKFLOW.md`를 기준으로 삼는다.

## B-0. 실행 진입점과 보존할 조작
- `Plugin.Awake()` → `Settings.Bind(Config)`로 설정 16개를 등록한 다음 `Patches.Install(new Harmony(Guid))`를 호출한다. `Plugin.Start()`에서는 설치된 개발 빌드 플러그인을 찾아 활성 상태를 조정하며, `Update()`에서는 `StanceSupport.Tick()`을 호출한다.
- `Patches.Install`: `ScopeZoomHandler.GetZoomInput`/`method_4`, `Player.FirearmController.SetScopeMode`, `SightModVisualControllers.ForceChangeScopeState`, `Player.AdjustElbows`, `Player.IkProcess`를 패치한다. `Patches.ZoomInputPostfix`와 `SetScopeModePrefix`는 부동소수점 배율/모드 상태를 `HandDriver`와 공유한다. 이 함수들에는 UI 표시를 위한 문자열 인수·필드가 없다.
- `HandDriver`, `KnobStrokes`, `PressQueue`, `Canted`, `ScopeTargets`, `Poses`, `HandRig`, `Hinge`, `MeshReader`, `GripPlan`, `ElbowSmoothing`, `GunShake`, `StanceSupport`: 조준경 목표 파트, 손 IK, 연속 키 입력, 확대경·레버 회전, 좌측 손 자세·피드백 및 조건부 Short Stock 지원. UI에 표시하는 독립 패널/버튼/툴팁/알림 작성자를 발견하지 못했다. 호출자 별 소스 검토는 `R002-file-audit.csv`를 참조한다.
- 보존 조건: 원본 구성요소의 객체 이름, 메서드 이름, 플러그인 GUID, 파츠 ID, poses 키·Bones·Hand·ButtonFace·TwistAxis, 설정 저장 section/key/default/AcceptableValueRange, ConfigEntry.Value, 게임 조준경 배율·모드, 로깅을 전혀 변경하지 않는다.

## B-0/SH-F12: 유일하게 확인된 게임 내 표시 텍스트 경로
1. 공급: `source/src/Settings.cs:Settings.Bind(ConfigFile)`에서 `config.Bind(section, key, default, new ConfigDescription(english, ..., Order(n)))`로 고정 설정 16개와 분류 4개를 등록한다. `ConfigurationManagerAttributes`는 정렬 Order만 선언하며 CustomDrawer가 아니다.
2. 화면: 외부 BepInEx ConfigurationManager가 ConfigEntry/ConfigDescription을 F12 목록으로 출력한다. 게임 내 실제 렌더링 값과 해당 외부 플러그인의 정확한 DLL·버전은 이 첨부본에서 확인할 수 없다.
3. 애드온: `src/ConfigurationManagerHooks.cs:AfterBuildSettingList`가 지정된 F12 설정 목록의 Category, DispName, Description 표시 필드를 처리하고, `src/ConfigManagerProfiles.cs:Resolve`가 `plugin_guid + section + key`, 영어 표시명 가드, 영어 설명 가드를 확인한다. `kr`, `kr-en`에서는 프로필 한국어를 사용하고 영어 전환에서는 원래 문자열을 복구하도록 설계되어 있다.
4. 실제 데이터: `config-ui/scopehandjob.spt416.json`의 `entries` 16개(각 이름·설명)와 `categories` 4개. 전체 등록 문자열은 `docs/tools/test_scope_handjob_103_r001.py:reconstruct`가 `Settings.Bind`의 리터럴 연결을 코드상 재구성하고 해당 JSON의 source와 대조한다.
5. F12 이름/설명 중 R002 inventory에 나타난 단일 C# 리터럴은 JSON 행의 `source_display_name`/`source_description`에 연결된다. `+`로 나뉜 원문 조각은 독립 UI 문구가 아니며 **원본의 이어 붙인 전체 문장**에 대응하는 JSON 행으로 처리한다. 전체 문장의 원문·번역 유효성 검사는 16개 전부에 대해 별도로 수행한다. R002 후보표의 독립 항목 제외는 완성 문장이 미번역이라는 의미가 아니다.
6. `Settings.FindDevBuild`의 `"1. General"`, `"Enabled"`는 다른 플러그인 `scopehandjob.dev.spt416`의 활성 여부 조회용이며, 이번 모드의 F12 표시 등록이 아니다. 동일 영어가 있다는 이유로 중복 번역 행을 추가하지 않는다.
7. `Lens Cover Speed`/`Shake Strength` 설명은 `DefCoverSpeed`/`DefShake`의 부동소수점 값을 영어 리터럴과 연결해 만든다. R001의 정적 예상 원문은 각각 `Default 2.5.`/`Default 1.`이고 원본의 숫자 상수도 확인했다. 실제 `.ToString()` 출력이 문화권·게임 버전에 따라 달라지는지는 미확인이다. 소수점 원문 가드를 임의로 없애지 않는다.

## B-3. 출력에서 출발한 별도 기능·소비자 역추적
| 경로 | 원본 기능 진입/호출 흐름 | 공급원에서 출발한 후보 | 판단·범위 |
|---|---|---|---|
| SH-F12 | `Plugin.Awake → Settings.Bind → ConfigEntry/ConfigDescription → 외부 ConfigurationManager → 애드온 AfterBuildSettingList → ConfigManagerProfiles.Resolve` | `Settings.cs`의 4개 섹션·16개 키·16개 완성 설명 (리터럴 조각 포함) | R001의 전용 F12 프로필에서 정적 매칭 확인. 외부 F12 실제 UI/문화권·언어 왕복 미검증 |
| SH-POSE | `Patches/HandDriver → ScopeTargets.Tag/Poses.Find → PoseStore.Data/Get/BaseFor → Unity 손/광학기 부품 트랜스폼` | `poses.json`의 43 포즈에 딸린 874개 문자 값 | `Scope/Part/Hand`·키는 조회/파츠 매칭, `Bones`는 뼈 대조, `ButtonFace/TwistAxis`는 enum 해석, `Saved`는 메타데이터. 이 값들을 화면에 출력하는 흐름이 없고 번역하면 기능을 손상시킬 수 있으므로 비대상 |
| SH-LOG | `Plugin.Awake/Start`, 각 동작 클래스의 `HandDriver.Log`/`Plugin.Log.LogWarning/LogError` | 오작동·변경·자세 처리에 관한 영문 로그 및 보간 문자열 | `HandDriver.Log`는 `Plugin.Log.LogDebug` 호출이며 게임 알림이 아니다. 플러그인 초기화/오류도 BepInEx 로거로만 전송. 게임 팝업·F12 설명으로의 전달 없음. 비대상 |
| SH-ID | Harmony `AccessTools.Method`/리플렉션 `GetField`, Unity Transform.name/검색, 캐시 키/포즈 모델명 생성 | 메서드/필드 문자열, 파츠 `mode_`, `glass`, 색상 접미사·외부 StanceOverhaul 이름 | 동작·호환·식별용. 사용자 표시 텍스트가 아닌 ID와 탐색 힌트이므로 원문 유지/번역 비대상 |
| SH-ASSET | 프로젝트의 `EmbeddedResource Include="poses.json"`와 `GetManifestResourceStream("ScopeHandjob.poses.json")` | 데이터 키와 자산 리소스 식별자 | UI 리소스가 아니라 임베디드 손 자세 데이터. 그래픽 자산 내부 글자나 별도 전용 UI 리소스는 패키지에 없음 |

**역방향 별도 검사 결과:** `Patches.Install`에 등록된 6개 게임 호출 지점의 후속 함수와 포즈 JSON을 읽는 경로를 기준으로 공급원을 다시 추적했다. `GUI/GUILayout`, TMP/Text 라벨 설정, 퀘스트/상인/서버 로케일, 직접 우편/알림/팝업 생성 호출이 모드 소스에 없으므로 신규 적용 채널이 필요한 사용자 문자열을 추가로 입증하지 못했다. 외부 EFT UI 또는 ConfigurationManager의 실제 DLL·실행 화면은 첨부되지 않았으므로 전체 인게임 표시의 절대 부재를 증명한 것은 아니다.

## B-1. 동형 공급원과 후처리
- 단일 모드의 설정 공급은 `Settings.Bind`뿐이며, 개발용 GUID에 대한 조회는 설정 공급이 아니다. 동일 이름을 가진 다른 플러그인에서의 실제 표시 여부는 이 모드가 제어하지 않는다.
- R001 프로필은 source-description을 완성 문자열로 저장하며, `Resolve`는 표시명/source-description을 각각 정확히 검사한다. 런타임 부동소수점 포맷과 외부 ConfigurationManager의 최종 전달값은 **정적 예상값**과 구분한다.

## B-4. 언어·표시 규칙과 부정 시험
- `kr`/`kr-en`: F12 Category·DispName·Description의 한글 번역. `en`: 원본 영어(자동 원문 병기 없음). 로더의 현재 `LocaleText.Select`를 확인했으나 실행 시험은 미실시.
- 16개 section/key, 4개 분류, 16개 설명의 완성 원문을 현재 원본 `Settings.cs`로 재구성해 1:1 확인. 설명의 `2.5`, `0.5`, `1`, `0`, `3`, `HHS-1`, Reach/Return, 입력 무시 조건은 원본과 대조. 번역 의미를 훼손하는 재작성은 이번 회차에서 하지 않았다.
- 타 GUID, 변형된 section/key/source, 다른 게임 언어에서 원문 보존. 원본 모드의 ConfigEntry.Value, 키바인딩, 조건부 Short Stock과 손 IK·조준경 상태 변경은 수정하지 않음(구현 파일 변경 없음). 실제 사용자 조작 검증은 **미실시**.

## 미확인·보류 경계
1. 실제 C#/PowerShell 빌드·실행 환경과 게임 참조 DLL이 없어 애드온 컴파일, Harmony 설치, F12 렌더링 및 변경 언어 복원을 시험하지 못했다.
2. `Lens Cover Speed`(및 `Shake Strength`)의 `float.ToString()`이 사용자 게임에서 영어 설명에 어떤 소수점 표기를 전달하는지 미확인. 예상과 다르면 설명 번역이 선택되지 않을 수 있다. 대상 게임 입력을 관찰하기 전에 완전 적용으로 판정하지 않는다.
3. 이 모드가 아닌 외부 게임 UI/의존 모드가 동일 조준경 명칭을 추가로 화면에 출력할 가능성은 대상 원본만으로 확인되지 않는다. 타 모드 이름이나 임의의 자동 번역을 추가하지 않았다.

## 문서 갱신 판단
- R002는 번역/코드 신규 변경이 없는 전체 후보 조사·정적 회귀 회차이므로 `config-ui`, `src`, 버전 대장·CSV, `note/update.md`, 공개 지원 목록을 수정할 이유가 없다. 인계와 검사만 `docs/records/work-history/Scope-Handjob-1.0.3/R002`, 선택 검사 도구는 `docs/tools`에 저장한다.
