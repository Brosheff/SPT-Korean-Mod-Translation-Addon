# Improved Tab UI 1.0.0 — R003 구현 전 원본·출력·로더 대조

## A. 기준·제외·문서
- 이전 누적 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Improved-Tab-UI-1.0.0-R002-Source.zip` (SHA-256 `9006c8fb00e3ed90611f3bab9d985e65c4ed3fa2b981f29eeca2086bd5be0c15`). 현재 회차 기준은 ZIP을 신규 디렉터리에 추출한 파일이다.
- 원본: `Improved-Tab-UI-1.0.0.zip`, SHA-256 `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`. `Client/Plugin.cs`에서 GUID `com.hj.improvedtabui`, 버전 `1.0.0` 확인.
- 지침: 현행 `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`(2-5절 포함), `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, 공개 업데이트 지침 및 `tools/VERIFY_WORKFLOW.md` 열람.
- R003 범위: 자체 UI의 `kr-en` 언어 누락 및 고정 `TAB NAVIGATOR` 제목. 원본 모드 직접 수정, 내부 탭 이름, 탭 조작·설정값·아이콘·프리팹은 제외. R001·R002 F12 결과 보존.

## B-0. 원본 등록→출력→적용 코드 편집 명세
| ID | 원본 함수/입력·렌더 | 애드온 등록/변환/데이터 | 기능·시점 보존 및 확인 |
|---|---|---|---|
| ITU-R003-CULTURE | `Client/UI/UiText.cs::Get(int)`는 `LocalizationManager.Instance.Culture`를 `Languages` (17개 언어×15항목)와 일치 조회, 미지원 `kr-en`은 `en` 반환. `QuickAccess.EnsureBar()`는 `UiText.OnLanguageChanged`를 `OnLanguageChanged`에 연결; `NavigatorWindow.ApplyLanguage`, `WheelEditor.ApplyLanguage`, `OptionToggle.ApplyLanguage`, `RadialMenu`/툴팁 등에서 같은 조회 실행. | 정확한 원본 GUID/어셈블리/UiText.Get(int)만 Postfix 패치, `kr-en`이고 반환값이 원본 `Languages["en"][key]`와 같을 때 **원본 `Languages["kr"][key]`를 재사용**. 새 15개 번역 복제 없음. 기존 `src/LocaleMode.Refresh()`로 부모 언어 읽음. | `kr` 원본 Get 결과·기타 언어 결과·잘못된 키·변형된 사전·원본 이벤트 유지. 입력/탭 이벤트/구독/언어 변경 경로 그대로. 15개 한국어는 원본에 이미 있어 R003 새 번역문으로 재작성하지 않음. |
| ITU-R003-TITLE | `Client/UI/NavigatorWindow.cs::Create` → `BuildHeader(RectTransform)`가 `Body/Header/Title` 객체에 `TextMeshProUGUI.text="TAB NAVIGATOR"` 대입; `OnLanguageChanged`→`ApplyLanguage()`는 **제목을 갱신하지 않음**, `Open()`도 `ApplyLanguage()` 호출. | 정확한 `NavigatorWindow.BuildHeader(RectTransform)` 및 `ApplyLanguage()` 반환 후 Postfix, `__instance.transform.Find("Body/Header/Title").GetComponent<TextMeshProUGUI>()`에서 오직 원문 또는 이 전용 번역문인 경우만 `EditableProfiles.Translate("com.hj.improvedtabui", "small_ui", "TAB NAVIGATOR", culture)`로 설정. 신규 `translations/ImprovedTabUI.json` 한 행. | 기존 제목 라벨 외 구조·클릭/드래그/닫기 동작·셋팅·탭 선택/라벨 유지. 한국어/한영은 `탭 탐색 창`, 영어/기타는 원문. 다른 값이면 패치하지 않음. 언어 변경 후 `ApplyLanguage`에서 갱신, 생성 후 최초 `BuildHeader`에서 갱신. |

- 설치/해제: 독립 Harmony 소유자 `ImprovedTabUiHooks.Enable()`를 `src/Plugin.cs::Start`에 등록하고 `OnDestroy`에서 Disable 및 UnpatchSelf. 지연 로드는 선택적 AssemblyLoad 처리; GUID/상수 버전/정확한 3개 서명 확인. 원본 모드가 없으면 설치 0건. F12 공통 훅은 변경하지 않음.
- 훅이 언어 매칭에 실패하거나 원본 함수가 다른 값을 반환하면 원문·UI 동작 보존. 번역 선택/반영만 별도 try/catch; 원본 메서드 실행을 중단하지 않음.

## B-3. 공급원 조사와 출력 조사 (독립 대조)
- 공급원 관점: `UiText.cs`의 `Languages`의 `en/kr` 각각 15문구, `Get`의 exact Culture 선택과 영어 fallback; `NavigatorWindow.cs`의 직접 제목 문자열; `NavigatorRow`/`WheelEditor`/`RadialMenu`의 Get 호출. `X`, `+`, `-`, `?`는 조작·기호이고, Tab.DisplayName/ModName은 원본 게임·외부 모드 제공 입력이다.
- 출력 관점: `QuickAccess`의 로케일 이벤트→`LanguageChanged`→`NavigatorWindow.OnLanguageChanged`→`ApplyLanguage`의 `_resetLabel`, `_barLabel`, `_wheelLabel`, `_slotsLabel`, `_editor` 및 툴팁 함수 호출; 원형 메뉴와 NavigatorRow도 동일 `UiText.Get` 결과 사용. 별개 `NavigatorWindow.Create`→`BuildHeader`가 라벨을 만들고 `ApplyLanguage`가 제목은 처리하지 않음.
- 차집합: 한국어 15개는 `kr` native Get에서 정상 선택 가능한 정적 코드 경로. `kr-en`만 미지원이어서 번역이 필요하며 이미 있는 한국어 사전 재사용. 제목 1개는 UiText.Get 경로 밖. 실제 TFT/게임 화면과 프리팹에서 최종 렌더되는지 확인은 미실시.

## B-4. 출력 규칙·사전 기대값
- 한국어(`kr`) 및 한영병기(`kr-en`) **일반 UI**는 한국어 본문만; 아이템용 영어 이름/출처 병기 적용 금지. 기타 언어는 원본 UiText 다국어 표기 또는 `TAB NAVIGATOR`를 그대로 둠.
- `UiText.Get(3)`의 `kr-en`: `BAR` → native `바`; `UiText.Get(0)`의 `kr-en`: `RESET TO DEFAULT` → native `기본값으로 초기화`. `kr`은 기존 원본값 그대로. `fr`과 `en`은 원본 값을 유지한다.
- `NavigatorWindow`의 생성/언어갱신/재열기: `TAB NAVIGATOR` → `탭 탐색 창`(kr,kr-en), 영어와 다른 언어는 `TAB NAVIGATOR`. 라벨 외 모든 UI 기능 불변.
- 음성/상인 대사·아이템/서버 로케일 채널은 없음. 가드 미일치/원본 교체/다른 GUID/다른 어셈블리에서는 번역을 적용하지 않음.
- 검증 계획: R001·R002/신규 R003 원본 기반 정적 검증, 전체 번역/배포입력/docs 구조 검증, 가능한 C# 실빌드·인게임 검증을 별개로 기록. 실제 Unity·EFT 런타임 없이 조작·언어 이벤트와 TMP 렌더링은 미검증.
