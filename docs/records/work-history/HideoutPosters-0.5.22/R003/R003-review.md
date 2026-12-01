# Hideout Posters 0.5.22 — R003 자유 배치·편집 UI 한글화 소스 조사 및 부분 인계

## B-0. 작업 기준·변경 범위

- 기준: 사용자 첨부 `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R002-Source.zip`; R001 포스터 이름·설명 15개, R002 F12 설정 38개 보존.
- 원본: 사용자 첨부 `HideoutPosters-0.5.22.zip`의 `HideoutPostersClient.cs`, `Mod.cs`; 참조할 클라이언트 원본의 바이트 보존 사본은 `docs/reference-data/HideoutPosters-0.5.22/R003/HideoutPostersClient.cs`에 두었다. 런타임 모드 파일은 수정하지 않음.
- 버전/타입: 원본 `PostersPlugin.Ver = "0.5.22"`, 플러그인 GUID `praedlab.hideoutposters`, UI owner `PraEDLab.HideoutPosters.FreePlace`. 다른 버전·서명은 훅을 설치하지 않는 보호 정책.
- `translations/Hideout Posters.json`: 기존 `locale` 15개 행 유지, `small_ui` **216개** 추가. 111개 정확 일치, 86개 부분 문자열, 19개 변수 템플릿. 신규 `src/HideoutPostersUiHooks.cs`, 기존 `src/Plugin.cs`의 독립 Harmony 등록·언어 갱신·해제 연결. 공개 지원 목록은 `build/build_supported_mods.py`로 재생성해 `로케일, UI, F12 설정`으로 표시.
- 계획된 회차 준수: Range Day `rd_ko.txt`, 게임 보상 우편, 포스터 아이템을 동적으로 생성하는 `Mod.cs` 원본은 이번 회차 비수정. 해당 영역은 R004, 전체 회귀는 R005 예정. 사용자 지정 이미지/파일명 자체를 임의 번역하지 않음.

## B-1. 기능·표시 원본의 실행 경로 조사

- `FreePlace.Txt(n, parent, text, size, color, alignment, bold)`는 TextMeshPro 레이블 생성용. 원본 `BuildPickerUI`, `TextButton`, `Word`, `BuildKeyRow`, `BuildHelp`에서 선택창 제목·도움말·키 설명·상태 제목을 공급한다. `Txt("Name")`은 사용자 입력 파일명, `Txt("Text")`는 포스터 배치 중 HUD, `Txt("Measure")`는 배치 계산용으로 구별한다.
- `FreePlace.Select(file)`는 선택 이미지의 미리보기 정보·현재 상태를 갱신한다. `RefreshGrid()`는 폴더/정렬/검색 결과 수 및 항목 목록을 갱신한다. `DoReload()`는 사용자 이미지 목록을 다시 읽는다. 이 값은 매번 다시 작성되므로 `Txt` 생성만 번역하면 일부가 영어로 돌아갈 수 있다.
- `FreePlace.UpdateHud()`는 게임 플레이 중 배치/크기/회전/고정 방식/모서리/조명/동적 알림을 갱신한다. `Look.FixNames`, `Look.CurlNames`, `Glow.Names`, `Glow.ColNames`는 내부 선택 코드이므로 변경하지 않고, 최종 UI에서 조합된 표시 문구만 번역한다.
- `FreePlace.DrawPicker()`와 `OnGUI()`는 자체 TMP UI가 없을 때 IMGUI 기반 대체 화면을 렌더링한다. DrawPicker의 `GUI.Label` 호출은 **창 제목, 조작 안내, 사용자 파일명** 순으로 정확히 3개다. 세 번째는 `Path.GetFileNameWithoutExtension(files[i])`이며 번역하면 사용자 파일명이 잘못 변경될 수 있다. 따라서 첫 두 `GUI.Label` 호출에만 후처리한다. OnGUI의 `GUI.Label` 2개는 그림자·본문 HUD로, 사용자 이름을 포함한 표시 문자열을 원문 템플릿 매칭으로 제한한다.
- `Word`·`Cap`의 화면 배치 치수 계산 (`Wd`, `GetPreferredValues`) 및 키 누름 감지, `GUI.BeginScrollView`, 이미지 선택 콜백, 배치/삭제·개명·저장, 텍스처 생성, 포스터 내부 상태는 **일절 수정하지 않는다**. 번역으로 폭/줄바꿈이 변할 수 있으므로 실제 화면 오버플로우 검증은 미실시로 남긴다.

## B-3. 공급원·로더·최종 표시 경로 및 역대조

1. 원본 공급자: `HideoutPostersClient.cs::FreePlace.Txt`, `Select`, `RefreshGrid`, `DoReload`, `UpdateHud`, `DrawPicker`, `OnGUI`. 소스 내 고정 문자열과 4개 시각값 배열의 조합을 찾았고, 언어 JSON에 없는 UI 표현을 추출했다.
2. 번역 데이터: `translations/Hideout Posters.json/channels/small_ui`의 정확한 영문 기준 규칙 216개. 원본에 원문 자체가 없는 가변 문자열은 `template` placeholder로 파일명·수치·키 이름을 유지하며, `segment`는 위 FreePlace의 확인된 표시 라벨에만 사용한다. 항목별 현재 원문/번역과 단순 문자열 발견 여부는 `R003-ui-source-index.json` 참고. 단순 원문 검색 실패만으로 미번역을 확정하거나 모든 항목의 실제 표시를 증명하지 않는다.
3. 런타임 연결: `src/Plugin.cs`의 `HideoutPostersUiHooks.Enable` → 독립 Harmony → `FreePlace.Txt` Postfix와 생성 이후 재대입 메서드의 Postfix → `EditableProfiles.Translate(Profile="praedlab.hideoutposters", Channel="small_ui", source)` → 최종 `TMP_Text.text`/확인된 `GUI.Label` 표시만 대체. Harmony는 `PostersPlugin.Ver` 0.5.22, `FreePlace.Txt` 및 6개 다른 메서드의 시그니처가 모두 맞을 때 패치 시도한다. AssemblyLoad 후 등록도 별도 처리한다.
4. 언어 변경: `src/Plugin.cs`는 언어 변경 시 `HideoutPostersUiHooks.RefreshLanguage()` 호출, 종료 시 `Disable()` 후 독립 Harmony의 `UnpatchSelf()` 실행. 레이블별 원본·적용 텍스트·글꼴을 약한 참조로 보존해 UI 재사용 시 소스 변경을 감지한다. 실제 한→영 언어 왕복 결과는 게임에서 **미확인**이다.
5. 한글 폰트: 현재 TMP 폰트가 한국어 글리프를 지원하지 않으면 로드된 TMP 폰트를 제한된 빈도로 찾고, 없으면 깨진 문자 대신 원문을 남기는 보수적 경로를 둔다. IMGUI도 한글을 지원하는 동적 OS 폰트를 얻지 못하면 원문 유지. 사용자 게임 환경의 폰트 가용성은 확인할 수 없어 실제 한국어 표시를 완료 판정하지 않는다.
6. 표시/기능 보존: 입력값/파일명·서버 이미지 생성 ID/검색 필터/원본 단축키/배치 조작·저장/미리보기 원본 텍스처/이벤트 콜백 미수정. `AfterTxt`는 `Name`, `Text`, `Measure` 생성을 제외하며 `DrawPicker`의 원본 이미지 파일명 `GUI.Label` 호출을 명시적으로 제외한다. 범용 게임 UI/다른 모드의 GUI 훅은 설치하지 않는다.

## B-4. 사용자 언어 기대값·번역 의미 검수

- 선택창: `HIDEOUT POSTERS`→`은신처 포스터`, `Search...`→`검색...`, `★ FAVORITES`→`★ 즐겨찾기`, `FOLDER: ALL`→`폴더: 전체`, `SORT: RECENT`→`정렬: 최근`.
- 조작 안내: `hang`→`걸기`, `cancel`→`취소`, `rotate by 15°`→`15°씩 회전`, `repair it (remove bullet holes)`→`포스터 복구(탄흔 제거)`.
- 알림: `poster hung: {name} ({count} free poster(s))`→`포스터 설치 완료: {name} (자유 배치 포스터 {count}개)`로 동적 이미지명과 개수를 보존. `rename failed: {error}`는 OS 오류 내용을 추가 추정·자동 번역하지 않고 `{error}`를 유지.
- 외형 값: `fixings: WASHI TAPE`→`고정 방식: 마스킹 테이프`, `corner: BOTTOM LEFT`→`말린 모서리: 왼쪽 아래`, `light: RAINBOW NEON`→`조명: 무지개 네온`, `light color: WARM WHITE`→`조명 색상: 따뜻한 흰색`. 원본 Enum/배열과 인덱스를 변경하지 않음.
- IMGUI 대체 화면에서 포스터 파일명은 영문이거나 사용자 임의 파일명이어도 원형 유지. 한국어 모드 외 언어에서는 원본 영어 화면을 유지하는 설계이며 게임/언어 갱신은 미확인.

## B-5. 검사 결과·범위 한계 및 다음 회차

- `docs/tools/test_20261129_hideoutposters_r003.py`: 원본 7개 메서드·10개 UI 필드, 216개 규칙, 15개 포스터 로케일 보존, 독립 훅/언어/글꼴/3번째 파일명 제외를 정적으로 대조. **고의 오염 13종**을 검출. 기존 R001·R002 회귀 검사도 통과.
- `build/validate_translations.py`: 162개 프로필, `build/verify_release.py source`: 소스/F12 정적 검사 통과. `docs/tools/verify_workflow.py documents`: docs 경로 구조 검사 통과. 이는 C# 컴파일, Harmony 설치, 게임 화면 렌더링의 증거가 아니다.
- **미실행:** .NET SDK 및 SPT 4.1.6 게임 환경 부재로 컴파일, Unity 실행, 실제 F12/자체 UI 표시 및 UI 크기 조정, 언어 왕복, 게임 조작·동작 보존 테스트를 수행하지 못함. 빌드 불가 사유를 명시하고 정적 검사로 대체 완료하지 않음.
- **R004:** Range Day `rd_ko.txt`, 자체 UI·리소스와 보상 우편. **R005:** 원본 전체 문자열/등록·표시·기능 회귀 전수 검증 및 미검토 후보 처리. 원본 inventory에서 미검토 후보는 이전 회차와 동일하게 보류하며 `--require-complete`를 성공으로 보고하지 않는다.
