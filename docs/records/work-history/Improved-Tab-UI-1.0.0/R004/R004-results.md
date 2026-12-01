# Improved Tab UI 1.0.0 — R004 역감사·회귀 검증 결과

## 원본 버전·누적 기준
- 원본 버전 확인: `Improved-Tab-UI-1.0.0.zip`의 `Client/Plugin.cs`에서 `PluginVersion = "1.0.0"`, GUID `com.hj.improvedtabui`, 원본 ZIP SHA-256 `d4b9e4366fcc0eba7ef72dd139b5547569c1e0d0da3030d6e147c9154c135b4e`.
- R003 소스 ZIP SHA-256 `c116c70885201685553ec7ca3f96263fa62388afdb0ac35fd424e728f3330c91`에서 새로운 R004 작업 디렉터리를 추출. 외부 원본 소스 자체 변경하지 않음.
- 현행 `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`의 2-5절, `TRANSLATION_FORMAT.md`, 번역 프롬프트, 인계 양식, 업데이트 노트 지침, `docs/tools/VERIFY_WORKFLOW.md`에 따른 정적 조사. 문서 확인은 게임 실행 증명 아님.

## 원본 문자열 발생 위치별 감사(39개 파일/498건)
| 판정 | 위치 수 | 뜻 |
|---|---:|---|
| `translated_f12_fixed` | 40 | `Plugin.cs`의 고정 F12: 설정 18개×이름·설명 2종 및 분류 4개. 기존 R001 JSON으로 연결 |
| `translated_f12_dynamic` | 3 | `TabSettings.cs`: 탭별 동적 설명 2개와 `(mod)` 접미부. 기존 R002 코드·규칙으로 연결 |
| `translated_ui_title` | 1 | `NavigatorWindow.cs`: 직접 그리는 제목 한 건. R003 전용 UI 훅·JSON으로 연결 |
| `native_kr_reused` | 15 | `UiText.cs`: 영어 15개와 1:1 대응하는 **원본 내장 한국어**를 R003 훅이 `kr-en`에서 재사용 |
| `native_language_preserved` | 240 | `UiText.cs`의 영어 이외 16개 언어 배열의 원본 텍스트. 이미 자체 언어 자료이므로 새 한국어 번역 불필요 |
| `source_kept` | 24 | 단축키 표기, 버튼 부호, 페이지 구분자, TMP 마크업 등 의미 보존 |
| `non_target` | 164 | 로그, 파일/객체/타입 이름, 설정 ID, 언어 코드, 내부 제어문자 및 메타데이터 등 |
| `held_external_label` | 11 | `InventoryTabs.cs`에서 StableId·fallback 관련 원본 위치. 실제 라벨 미존재 시 노출 여부 미확인 |
| **합계** | **498** | **문자열 발생 위치**의 분모. 실제 화면 문자열의 개수·게임 번역 성공 건수가 아님 |

- `R004-candidate-audit.csv`는 후보 ID, 원본 경로, 오프셋, 원문, 해당 경우 예상 한국어·판정 근거·출력 경로·원본 해시를 전건 포함.
- `R004-file-audit.csv`는 원본의 **39개 파일 전체**와 해시, 정적 검사 접근, 비소스 파일의 역할을 포함. 자동 생성한 파일별 감사표는 인간이 원본의 모든 조건 분기를 런타임에서 실험한 증거가 아님.
- `R004-output-routes.md`는 기존 프로필에서 출발하지 않고 모드의 실행 진입점·최종 TMP/툴팁·F12 등록부터 추적한 별도 출력 조사와 공급원을 대응시킨 B-0, B-3, B-4 기록임.
- 원본의 `QuickAccess.OpenRadial` 로그 두 문장, `TabBar` 준비 실패 및 `UiButton` 경고는 `TabLog`를 사용하며 게임 Notification으로 표시되는 경로는 확인되지 않아 비대상 처리.

## R004 인계 증거 상태 (schema 2)
- `handoff.json`의 원본 후보 498개는 **비대상 428개, JSON 번역 행과 원본을 직접 연결해 정적 검증한 41개, 보류 29개**로 각각 기록. 41개는 고정 F12 40개 및 제목 1개이고, 정적 매핑의 존재를 뜻하며 게임에서 실제 출력되었다는 증거는 아님.
- **보류 29개 = 잠재 노출 11개 + 원본 내장 한국어 재사용 15개 + 동적 F12 변환 3개.** 마지막 18개는 R002·R003 정적 코드 경로를 확인했지만 현행 증거 스키마에서 고정 원문별 번역 JSON 행을 선택해 검증할 수 없어 `blocked`로 보존함. 보류 29개를 '게임 화면에 남은 영어 29개'로 계산하지 않음.
- 원본 39개 파일의 파일별 감사 결정 및 원본 해시를 R004 인계에 연결. 완료 강제 옵션 `--require-complete`는 미확인 상태로 인해 통과하지 않아야 함. 기본 인계 검사는 구조·근거·보류 이유의 정합성을 검증하는 용도.

## 보류 11건 (게임 입력 의존)
- `InventoryTabs.StableId`, `IsVanilla`, `CleanKey`에서 `Mod: `, `Unnamed`, `Overall`, `Gear`, `Health`, `Skills`, `Map`, `Tasks` 두 위치, `Achievements`, `Prestige` 등 11개 **발생 위치**. 여기서 다수는 저장 키·분류용 내부 문자열이고, `DisplayName(tab, id)`가 실제 현장 라벨을 찾지 못할 때 ID가 fallback으로 사용될 수 있음.
- 실제 게임·타 모드 탭 표시값, 빈/누락 라벨 사례가 제공되지 않아 **UI 텍스트 노출 여부가 확정되지 않음**. 원본 식별자·설정 저장값을 치환하지 않음.

## R001~R003 회귀 및 실행 수준
- R001: 원본 18개 section/key/이름/설명 + 4개 분류 정적 대조 **통과**.
- R002: 원본 동적 Bind/Label/Rename과 전용 GUID·section·설명·내부 ID 가드 정적 대조 **통과**.
- R003: 한국어·영어 내장 15개 배열, `kr-en` fallback, 제목 생성/갱신·전용 Harmony 제한 정적 대조 **통과**.
- 전체 번역 JSON **153 프로필 검사 통과**, `build/verify_release.py source` **통과**, `docs/tools/verify_workflow.py documents` **통과**. 상세 명령·결과는 `R004-static-checks.txt`.
- 추가 발견: R001~R003에서 버전 근거 CSV와 번역 JSON은 생성되었으나, `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`의 **F12 프로필별 표에 `com.hj.improvedtabui.json` 행이 누락**됨. R004에서 원본 1.0.0 근거 및 미검증 수준을 명시한 행 한 개를 보완함.
- R004는 기존 `src/`, `config-ui/`, `translations/`, `build/`, `server-src/`의 보호 파일을 **변경하지 않음**; 최종 결과물의 변경은 `docs/records/work-history/.../R004/` 기록과 `docs/tools/audit_improved_tab_r004.py` 감사 도구뿐. 공개 `note/update.md`는 이전 공개본 대비 신규 기능 변경이 없어 그대로 둠.
- `dotnet` SDK·실제 SPT 게임 UI 미제공: **C# 실제 컴파일·C# RuntimeContracts 실행·Harmony 패치 실행·Unity TextMeshPro 렌더링·F12 재생성·타 모드 탭 동작·언어 왕복·인게임 출력 모두 미실시**. 기존 코드를 정적으로 읽은 것을 런타임 검증으로 간주하지 않음.
- 별도 설치/배포 ZIP을 제작하지 않았으므로 설치 덮어쓰기 및 실게임 배포 포함 여부 **미검증**. 이번 ZIP은 다음 컴파일을 위한 누적 소스임.

## 인계/작업 결론
- 498개 후보의 원본 경로와 정적 판정표는 생성했지만, 11개의 fallback 화면 경계 및 실제 C#·게임 검증은 미완료. **전체 한글화·인게임 기능 보존을 100% 완료로 판정하지 않음**.
- 인계의 schema 2는 정적 원본 경로/데이터 연결과 실제 게임 결과를 구별. 사전 번역 15개와 동적 표시 3개는 일반 JSON 행으로 환산되는 단순 정적 매핑이 아니므로 검증기가 지원하지 않는 경로에 임의의 '완료' 근거를 만들지 않음.
- 이전 R001~R003 번역과 문서는 보존했으며, 외부 탭 ID/설정값/로그를 임의 번역하지 않았음.
