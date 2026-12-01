# Hawks RoN Shields 0.5.0 — R002 아이템 상세창 자체 UI 한글화

## A. 기준과 범위
- 사용자 제공 원본 `Hawks-RoN-Shields-0.5.0.zip`, SHA-256 `74961c9d55a37b1d308ce0ef98f1e15bacb733e972b00452f3cae6e292869428`; 원본 C# 참조 `docs/reference-data/Hawks-RoN-Shields-0.5.0/Client-ShieldItemPreview-0.5.0.cs`.
- 이전 누적본 `SPT-Korean-Mod-Translation-Addon-v1.0.7-Hawks-RoN-Shields-0.5.0-R001-Source.zip`, R001 기록 `docs/records/work-history/Hawks-RoN-Shields-0.5.0/R001/handoff.json`; 최초 보호 기준 `R002/baseline.json`.
- 현행 문서: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `배포_업데이트노트_작성지침.md`, `DISTRIBUTION_LAYOUT.txt`, `tools/VERIFY_WORKFLOW.md`를 열어 확인함.
- 이번 작업: 아이템 상세창 자체 표기 5종과 해당 UI 전용 번역 연결만 수정. **원본 C#·에셋·게임 동작 변경 없음.** R003 조작 알림·실패 콜백 8종 및 R004 프리셋 UI 소비자 검증은 보류.

## B-0. 구현한 표시 경로와 원본 기능 보존
| ID | 원본 등록·공급·표시 | 애드온의 실제 연결 | 기능 보존 및 미검증 |
|---|---|---|---|
| R002-A1 | `Shields.Awake` → `ShieldItemPreview.Install(h)` → `ItemSpecificationPanel.RecreateAttributeBars`에 `ShieldAttributes` transpiler → `PageAttributes` → `MakeArmorRows()`의 `DisplayNameFunc` → `Local(en,zh,ja)` 반환 | `src/Plugin.cs` Start에서 `HawksRonShieldsUiHooks.Enable` → GUID `com.hawks.ronshields.client` 버전 0.5.0 타입·메서드 확인 → private static `Local`의 Harmony Postfix `AfterLocal` → `EditableProfiles.Translate("com.hawks.ronshields","small_ui",__0)` → 표제 3행 | 원래 `Local`을 실행한 이후 결과만 변환. ID·기능·내구도·숫자·UI 생성은 변경하지 않음. UI 생성과 Postfix 호출은 런타임 미확인 |
| R002-A2 | `MakeArmorRows`가 `ItemAttribute.StringValue`를 통해 `Local("Shield body / Viewport",...)`로 본체/관측창 목록 표시 | 동일 Postfix, `ronshields.preview.body-viewport` 정확 매칭 | `condition.Body/Window`, `Base=2`, 분기·수치·속성 반환형 불변. 재표시·캐시를 실제 게임에서 확인하지 못함 |
| R002-B1 | 원본 `ItemSpecificationPanel.method_1`의 `HideGunCondition` Postfix → `IsShield` 확인 → 패널 표시 조정 → `SetItemTypeText(Local("Gear > Shields",...),false)` | 동일 Postfix, `ronshields.preview.gear-shields` 정확 매칭 | `SetItemTypeText`의 bool false와 원본 조건·패널 숨김 로직 변경 없음. 열린 패널에서 언어를 변경할 때 원본 메서드 재호출 여부 미확인 |

### 공통 호출·입력 검토
- 원본 `ShieldItemPreview.Local(string en,string zh,string ja)`가 `ch/zh`에서 중국어, `jp/ja`에서 일본어, 나머지에서 영어 `en`을 반환함. 한국어 분기가 없음.
- **변경 지점:** 정확한 원본 클라이언트 어셈블리 `Hawks.RonShields.Client`, `Shields` BepInPlugin GUID/Version, `ShieldItemPreview.Local`의 static string 3인수 서명을 모두 확인한 경우만 Postfix 설치. 늦게 로딩된 어셈블리도 별도 `AssemblyLoad` 구독으로 확인. 해제 시 이벤트 해제, Harmony 소유자 unpatch.
- **변경 조건:** 부모 한국어 모드(`kr`, `kr-en`)이고 원본 `Local` 반환값이 첫 번째 영어 인수와 완전히 일치할 때만 5개 `small_ui` exact 규칙을 적용. 다른 언어, 알 수 없는 영문, 원본 zh/ja 반환, 모드 부재/버전 차이는 무변경. 예외 발생 시 원문 보존; 원본 메서드 Prefix/Transpiler 없음.
- 동일 `small_ui` 소비 프로필의 공통 `EditableProfiles.Translate`·`TextRules`는 수정하지 않음. 따라서 기존 다른 모드의 룰에 직접 변경이 없음. 기존 R001의 `locale` 채널 12행과 `HawksRonShieldsLocales.cs`를 보존함.
- 결과를 화면에 다시 써 주는 사용자 UI 메서드는 원본의 일부이며 애드온이 패널 리바인딩을 강제하지 않음. **언어 변경 후 패널이 열린 채로 즉시 바뀌는지는 미확인**. 원본 lambda의 재호출 가능성과 실제 화면 갱신을 동일하게 취급하지 않음.

## B-3. 공급원 대조와 역방향 출력 조사
| 출력 경로 | 공급원에서 확인한 원문 | 출력 진입점에서 도달한 값 | 결과 |
|---|---|---|---|
| 아이템 속성 제목 | `Armor points`, `Armor areas`, `Armor class` | 원본 `RecreateAttributeBars`/`MakeArmorRows`의 `DisplayNameFunc` | 3행 `small_ui` 작성/정적 훅 연결 |
| 속성 값 | `Shield body / Viewport` | `MakeArmorRows`의 `StringValue` | 1행 작성/정적 훅 연결 |
| 아이템 분류 | `Gear > Shields` | `ItemSpecificationPanel.method_1` → `HideGunCondition` → `SetItemTypeText` | 1행 작성/정적 훅 연결 |

원본 `ShieldItemPreview.cs`의 `Local(...)` 호출 5건을 문자열 공급원으로 조사했고, 별도로 `Install` 패치 등록 → 렌더링 데이터 생성/대입을 역추적하여 5건이 일치하는지 대조했습니다. 다른 UI 소스는 R003·R004 조사 범위에서 남습니다. 자동 추출 `inventory.json`의 362개는 여전히 게임 표시 개수가 아니며 R001 진행 보류 후보를 삭제하거나 전체 검토 완료라고 하지 않았습니다.

## B-4. 번역 의미와 언어별 최종 기대값
| 원문 | kr / kr-en 기대 | 영어 기대 | 다른 언어 기대 |
|---|---|---|---|
| Armor points | 방어력 | Armor points | 원본 `Local`의 해당 언어 값 |
| Armor areas | 방호 부위 | Armor areas | 원본 해당 언어 값 |
| Armor class | 방호 등급 | Armor class | 원본 해당 언어 값 |
| Shield body / Viewport | 방패 본체 / 관측창 | Shield body / Viewport | 원본 해당 언어 값 |
| Gear > Shields | 장비 > 방패 | Gear > Shields | 원본 해당 언어 값 |

`small_ui`는 일반 UI 표시이므로 이름 머리말·영문 병기·모드 출처를 붙이지 않음. 숫자 `5.5 / 4`, 방패 ID·아이템 키·조작/사용 결과는 번역하지 않음. 실제 `kr/kr-en/en/ch/jp` 게임 표시값은 실행 미검증.

## R001 회귀 검사에서 발견한 검사기 결함과 대응
- 기존 `docs/tools/test_20261126_hawks_r001.py`는 `channels`가 정확히 `['locale']` 하나뿐이어야 하고 지원 목록에 `로케일`만 있어야 한다고 단정했습니다. R002의 정상적인 `small_ui` 확장 이후 이 조건은 더 이상 유효하지 않습니다.
- 해당 두 조건을 `locale` 채널 **존재**와 지원 목록에 `로케일` 포함으로 수정했습니다. R001에서 보호하는 원본 ID·영문 공급값·12개 행의 키·source·translation·display_type·server adapter·버전 근거 검사는 모두 유지했습니다. 조건만 완화해 잘못된 전체 정상 판정을 생성하지 않았습니다.

## 검사와 제한
- `python -B docs/tools/test_20261126_hawks_r001.py`: 통과 (R001 12키 및 서버 연결 정적 검사).
- `python -B docs/tools/test_20261126_hawks_r002.py`: 통과 (원본 `Local` 5호출, 프로필 5행, 등록·보호 분기 정적 검사).
- `python -B build/validate_translations.py`, `python -B build/verify_release.py source`, `python -B docs/tools/verify_workflow.py documents`: 통과.
- C# 실제 빌드: **미실시**, dotnet/mcs/csc/MSBuild 도구가 없음. 원본 Unity/BepInEx/SPT 런타임에서 Harmony 패치가 실제 적용되는지: **미실시**. 실제 아이템 UI 표시·언어 전환·폰트·다른 모드와 상호작용: **미실시**.
- 범위 완료 의미: **데이터·전용 훅 소스 작성, 정적 검사 및 연결 근거 확인**. 게임에서 5개가 실제 한국어 표시됐다는 주장 아님.

## 변경 파일과 문서 동기화
- 신규: `src/HawksRonShieldsUiHooks.cs`, `docs/tools/test_20261126_hawks_r002.py`, `docs/reference-data/Hawks-RoN-Shields-0.5.0/Client-ShieldItemPreview-0.5.0.cs`, `docs/records/work-history/Hawks-RoN-Shields-0.5.0/R002/` 기록.
- 수정: `src/Plugin.cs`(Start 설치/OnDestroy 해제), `translations/Ready or Not Shields.json`(`small_ui` 5행 추가), `docs/tools/test_20261126_hawks_r001.py`(증분 회귀 지원), `note/번역지원모드목록.md`(지원 범위 `로케일, UI`), `docs/records/versioning`의 버전 대장·근거 CSV(같은 0.5.0 원본 근거 유지, UI 정적 조사 상태 갱신).
- `docs` 현행 매뉴얼/Prompt: 규칙 자체 변경이 없어 미수정. `note/README.md`: 설치 조건 변경 없어 미수정. `note/update.md`: 동일 출시 전 내부 회차이며 이전 공개본 차이가 검증되지 않아 미수정.
- R003: 직접 경고 알림 1종 및 오류/실패 콜백 7종 화면 소비자 역추적. R004: 프리셋 `ItemPresets.Name` 소비자 및 나머지 후보 전체 분류, 실제 빌드·실게임 검증 보류.
