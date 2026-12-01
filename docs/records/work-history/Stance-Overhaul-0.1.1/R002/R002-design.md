# Stance Overhaul 0.1.1 R002 — 원본 조사 및 변경 전 편집 명세

## A. 기준과 원본 버전
- 이번 최신 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Stance-Overhaul-0.1.1-R001-Source.zip`. 기존 파일 1,037개와 해시 대조한 뒤 작업용 사본을 분리했습니다.
- 원본: `spt-stance-overhaul-0.1.1.zip`, `src/Plugin.cs`의 `MOD_VERSION = "0.1.1"`와 `MOD_GUID = "com.fontaine.spt-stance-overhaul"` 직접 확인.
- `docs/AGENTS.md`, `모드번역_작업절차.md` 0·0-A·2-A·4·5, `응답전_필수확인.md`, `번역작업안내서.md` 2단계·2-5-J, `TRANSLATION_FORMAT.md` config-ui, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`에 따라 진행.

## B-0. 원본 출력 경로와 코드 연결
| 출력 경로 | 원본 공급 및 호출 | 현재 애드온 소비 | 이번 변경과 보존 |
|---|---|---|---|
| F12-ActiveAim | `src/Plugin.cs:Awake()` → `PluginConfig.InitConfigBindings(Config)`의 `activeAim = "9. Active Aim."`; `Config.Bind` 27개, `ConfigDescription` 원문 | `src/ConfigurationManagerHooks.cs:AfterBuildSettingList()` → `InspectSetting` → `src/ConfigManagerProfiles.cs:Resolve()`에서 GUID+section+key+표시명·설명 가드 검사 | `config-ui/com.fontaine.spt-stance-overhaul.json`의 27개 행을 현재 분류·원문으로 갱신. 표시명·설명만 변경; ConfigDefinition, 기본 설정값과 동작 보존 |
| F12-HighReady | 같은 `InitConfigBindings`의 `highReady = "10. High Ready."`; `Config.Bind` 26개 | 위와 동일한 F12 로더. 한국어/한영병기는 한국어, 영어는 원문 선택 | 26개 행을 현행 분류로 옮김. 기존 한국어 보존 후 의미 결함만 수정 |
| F12-Categories | 설정 등록 시 분류 `9. Active Aim.`, `10. High Ready.` | `ConfigManagerProfiles.Resolve`가 category 별도 exact 비교 | 구버전 `7. Active Aim`/`8. High Ready` 분류 제거, 0.1.1용 2개를 등록. 같은 번호의 과거 분류로 허용하지 않음 |
| F12-Values | 53개 설정값은 float/bool/KeyboardShortcut 및 수치 범위 | `ConfigManagerProfiles.ResolveValue`는 `values`가 있을 때만 화면 표시값 변경 | 53개 모두 `values: []` 유지, 저장값·키 바꾸지 않음 |

## B-3. 공급원 조사 / 출력 조사 독립 대조
- 공급원 출발점: 원본 `PluginConfig.cs`의 두 분류 53개 `Config.Bind`, 원문 53개 중 설명 내용 있는 항목 21개, 비어 있는 설명 32개. 원본 파일/줄 번호를 R002 개별 감사 CSV에 기록.
- 출력 출발점: 원본 `Plugin.Awake`가 `PluginConfig.InitConfigBindings` 호출 → 설정 관리자 ConfigEntry → 표시용 category/display/description → 애드온 `ConfigurationManagerHooks.AfterBuildSettingList`/`ConfigManagerProfiles.Resolve`. 원본에 없는 enum 표시 선택지를 임의로 추가하지 않음.
- 개별 설정의 ConfigDescription이 정확히 매칭되는지 검증한다. UI 실행·언어 왕복·설정 효과는 실제 게임 증거가 없어 미확인으로 남긴다.
- 전술 자세 선택 휠 `StanceSelectionWheel.cs`의 자체 화면 라벨 11종은 R005 별도 출력 경로이므로 이번 F12 데이터로 완료 선언하지 않는다. R003·R004 나머지 설정 120개도 미처리다.

## B-4. 번역 규칙, 의미 충돌 및 기대 출력
- `TRANSLATION_FORMAT.md` F12 규격과 `prompts/translate_prompt.txt`의 UI 일반 텍스트 규칙 적용: `kr`, `kr-en`의 표시 이름·설명·분류는 한국어, `en`은 원문. source/section/key/원본 설정값은 변경 금지.
- `Active Aim Stamina Rate`의 원문은 **팔 스태미나가 drain(소모)** 되는 속도. 이전 '회복률'을 `소모 속도`로 정정. High Ready의 regenerate(회복) 설정과 의미를 혼동하지 않음.
- `Active Aim Keybind`는 원문 설명에 'Unbound By Default'가 추가됐지만 실제 원본 `Config.Bind` 기본값은 `KeyboardShortcut(KeyCode.Mouse3)`임. **원문 문구와 코드 기본값이 모순됨**. source 영어를 정확히 유지하고 번역은 제작자 원문을 기준으로 작성, 사용자에게 보이는 설명의 사실성은 게임 검증 필요. 모순을 조용히 해결하거나 원본 코드를 변경하지 않음.
- `Active Aim Transition From/To: Idle`, `High Ready Transition From/To: Idle` 4개는 단순 조사에서 기존 어색한 조사 `(으)로`와 원문에 없는 문장 구분을 확인했으므로 동일 의미를 자연스러운 존댓말로 정리.
- 오류·미완성 단계: F12 실제 렌더링, 플러그인 설치/언어 변경, 키 기본값의 인게임 표시, 자세 전환 및 저장 상태 기능은 인게임 미검증.

## 범위와 작업 회차
- R001 완료 처리 대상 77개와 다른 모드 프로필·공통 C#은 변경하지 않음.
- R002 정확히 53개(27+26), 2개 분류. 그 외 기존 111개 미이관 행은 보존; 0.1.1 원본에서는 아직 정확한 section 일치가 없는 120개 설정은 R003/R004 대상으로 유지.
- R005 고유 선택 휠, R006 전체 역감사·회귀 검사.
