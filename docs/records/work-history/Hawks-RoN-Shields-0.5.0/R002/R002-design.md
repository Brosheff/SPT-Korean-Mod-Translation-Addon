# Hawks RoN Shields 0.5.0 R002 — 구현 전 표시경로 설계

## 기준과 이전 인계
- 사용자 원본 `Hawks-RoN-Shields-0.5.0.zip`: `Client/Shields.cs`의 `[BepInPlugin("com.hawks.ronshields.client","Ready or Not Shields","0.5.0")]`, `Awake`의 `ShieldItemPreview.Install(h)`.
- 현재 누적본: Hawks R001, `docs/records/work-history/Hawks-RoN-Shields-0.5.0/R001/`의 `handoff.json`과 `R001-results.md`. 12개 아이템 로케일 행과 서버 후처리기 보존.
- 현행 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`(2-5-F/O), `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`.

## B-0. 원본 표시 경로 → 최소 편집 설계

| ID | 최초 생성·공급과 실제 출력 | 애드온 연결 위치 | 보존·언어·실행 기준 |
|---|---|---|---|
| R002-A1 | `ShieldItemPreview.Install`가 `ItemSpecificationPanel.RecreateAttributeBars`에 `ShieldAttributes` transpiler 등록 → `PageAttributes` → `pages.GetValue(item,MakeArmorRows)` → `ItemAttribute.DisplayNameFunc` 반환 시 `Local("Armor points"/"Armor areas"/"Armor class", zh, ja)` → 이름 표시 | 원본 `Hawks.RonShields.ShieldItemPreview.Local(string,string,string)`의 **원래 실행 후 반환값** Postfix; 기존 `EditableProfiles.Translate("com.hawks.ronshields","small_ui", english)`에서 3행 조회. `src/Plugin.cs`의 `Start`에서 선택적 훅 등록 및 `OnDestroy` 해제 | 0.5.0 BepInPlugin 메타데이터와 타입·서명 검증, 다른 로케일 및 모드 보존, ItemAttribute ID/수치/내구도/패널 속성/델리게이트 변경 금지. 한국어 2모드에서 원문 그대로 반환한 경우에만 치환. 런타임 표시·언어 전환은 미검증 |
| R002-A2 | 동일한 `MakeArmorRows`의 `ItemAttribute.StringValue`가 `Local("Shield body / Viewport", zh, ja)` 호출 → 속성값 표시 | 동일 Postfix와 `small_ui` 1행; 다른 언어에서 원본 Local 결과 반환 | UI 수치(2), 조건 내구도 및 5.5 / 4 표시 불변. 캐시된 ItemAttribute는 익명 delegate가 재호출되면 현재 언어로 재평가하지만 게임 자체의 재바인딩 시점은 미확인 |
| R002-B1 | 원본 `ShieldItemPreview.Install`가 `ItemSpecificationPanel.method_1`에 `HideGunCondition` Postfix → `IsShield` 확인·원래 패널 상태 설정 → `SetItemTypeText(Local("Gear > Shields",zh,ja), false)` | 동일 Local Postfix와 `small_ui` 1행, 오직 표시 문자열 처리 | `IsShield` 검사 및 패널 숨김 유지, `false` 인수 불변. 같은 화면이 열린 상태에서 로케일 전환시 method_1 재호출 여부는 미확인; 재열람도 게임 실행 검증 필요 |

## B-3. 독립 공급원 / 출력 경로 대조
- 공급원 검색: `Client/ShieldItemPreview.cs`의 `Local(en,zh,ja)` 호출 5개; 전부 `MakeArmorRows` (속성 4개) 또는 `HideGunCondition` (직접 대입 1개)에서 도달하며, `Local` 내부는 `ch/zh`, `jp/ja`만 따로 지정하고 나머지는 영어 `en` 반환.
- 출력 검색: `Install`의 `RecreateAttributeBars`·`method_1` 패치를 출발점으로 실제 렌더 데이터 생성 및 대입까지 역추적. 방탄방패 ID 2개만 `IsShield` 경로. 5개 원문 공급과 5개 표시지점이 정적으로 대응.
- 보류: Harmony 실제 적용 시점, Mono 메서드 인라이닝 여부, UI 라벨의 실제 갱신 시점, SPT 게임 화면.

## B-4. 언어별 기대 출력 (정적 정책; 인게임 관찰 아님)
| 영어 원문 | kr / kr-en | en | ch/jp |
|---|---|---|---|
| Armor points | 방어력 | Armor points | 원본 `Local` 반환 유지 |
| Armor areas | 방호 부위 | Armor areas | 원본 `Local` 반환 유지 |
| Armor class | 방호 등급 | Armor class | 원본 `Local` 반환 유지 |
| Shield body / Viewport | 방패 본체 / 관측창 | Shield body / Viewport | 원본 `Local` 반환 유지 |
| Gear > Shields | 장비 > 방패 | Gear > Shields | 원본 `Local` 반환 유지 |

UI 문자열은 `default` 표시로 분류하여 원문 괄호·모드명을 덧붙이지 않습니다. 내부 식별자·원본 조건식·사용자 동작·일반 아이템 로케일은 변경하지 않습니다. 번역 실패·원문 불일치·0.5.0 이외 버전이면 원래 반환값을 유지하도록 설계합니다.
