# Hideout Posters 0.5.22 — R005 원본 출력 경로 재검토 및 번역 누락 보강 (부분 검증)

## A. 기준·규칙과 범위

- 사용자 최신 누적 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R004-Source.zip`. 최초 R004 바이트를 별도 공간에 보관하고 **수정 전 baseline** 생성.
- 원본: `HideoutPosters-0.5.22.zip`의 `HideoutPostersClient.cs`, `Mod.cs`, `rd_ko.txt`. 이 문서에서의 코드 근거는 `docs/reference-data/HideoutPosters-0.5.22/R003/HideoutPostersClient.cs`, `.../R004/Mod.cs`, `.../R004/rd_ko.txt`로도 다시 읽어 확인할 수 있습니다.
- 적용 규칙: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `tools/VERIFY_WORKFLOW.md`. 작업 기록은 `docs/records/`에만 배치합니다.
- 조사 범위: 기존 R001~R004 번역 연결과 재생성되는 클라이언트 표시, Range Day 관련 별도 3D 객체·렌더텍스처, 서버의 빈 라벨 보상 우편. 원본 inventory 전체(추출 후보 2,340개)의 수동 의미 전수조사가 완료되었다는 뜻은 아닙니다.

## B-0/B-1. 원본 생성 → 표시 → 애드온 연결

1. **레이드 중 포스터 수집 표시**: `RaidPosters.Collect(Camera cam)`가 `FreePlace.Toast()`에 `[Y] tear down « name »`, `already in your collection`, `UNLOCKED: « name » (count / total)`, `torn down (already unlocked)` 등 네 문구를 동적으로 전달합니다. `FreePlace.UpdateHud()`는 상태/시간에 맞춰 `hudText`를 갱신합니다. 기존 `src/HideoutPostersUiHooks.cs`의 `UpdateHud` 훅에서 프로필 `small_ui`를 조회하므로 **추가 훅 없이** 신규 정확한 변수 `template` 4행을 이 채널에 추가했습니다. `{name}`, `{count}`, `{total}`, `{key}`는 반드시 그대로 보존하며 사용자 파일명과 단축키 값 자체는 변경하지 않습니다.
2. **R003 기존 광역 치환 충돌의 근본 수정**: 기존 `small_ui` ID `hideout.posters.ui.141`는 `" unlocked"`를 부분 치환하여 위 네 번째 수집문구의 `already unlocked`까지 `already개 해금`으로 손상시키는 결함이 있었습니다. 기존 216행의 정확히 140번 인덱스 한 행만 `.NET` 이름 캡처 `regex_segment:  / (?<total>[0-9]+) unlocked →  / {total}개 해금`으로 교체했습니다. 이 규칙은 기존 `collection: N / M unlocked`의 수량 표시에만 작동하며, `already unlocked`는 그대로 유지해 R005의 전체 템플릿이 정상 적용됩니다. 이전 216행의 원본 사본 `R005-previous-r003-rules.json`과 R003 SHA256, 다른 215행 동일 여부를 회귀 검사기에 연결했습니다.
3. **별도 3D 미스터리 카드**: `MysteryCards.Update()`는 `texts[i].text = TN[tier[i]] + "\n<size=60%>TA CARTE</size>"` 또는 `...raté` 형태로 별도 월드 공간 `TextMeshPro[]`에 결과를 기록합니다. 원본의 카드 GameObject는 기존 FreePlace/Range Day UI의 자식이 아니므로 이전 두 UI 훅으로 번역되지 않습니다. `src/HideoutPostersAuxDisplayHooks.cs`에서 소유 타입 `PraEDLab.HideoutPosters.MysteryCards`, 원본 버전 `PostersPlugin.Ver=0.5.22` 및 정확한 `Update():void`를 점검하고, `shown[i]`가 참인 텍스트의 최종 표시값만 Postfix에서 번역합니다. R004 원본 `rd_ko.txt`의 등급명(황당·일반·고급·희귀·에픽·전설)을 그대로 사용한 완성 문구 12개를 `exact`로 추가했습니다. 한국어 모드 및 `RDTranslate.Code=="ko"` 조건을 확인합니다. 점수·카드 선택·랜덤·인벤토리·저장 데이터는 바꾸지 않습니다.
4. **사격장 TV의 탄약 표**: `AmmoCard.Render(RenderTexture)`는 `tx.text="<b>"+LastName+...+"PEN "+LastPen+...+"DMG "+dmg;`를 구성한 후 `bcam.Render()`로 텍스처를 출력합니다. 기존 UI 후처리가 이 렌더텍스처의 TMP 레이블에 도달하지 않으므로, 버전/타입/인자/반환형 점검 후 해당 메서드의 `TMP_Text.set_text(string)` 하나에만 `SetAmmoText(TMP_Text,string)`를 연결하는 Harmony transpiler를 추가했습니다. IL 치환 대상 setter 수가 1이 아니면 설치를 거부합니다. `PEN`·`DMG`는 동적 색상 코드와 주변 파이프 구분자를 포함한 매우 좁은 `regex_segment` 2행으로 변경하고, 무기 이름·거리·관통값·피해량 및 원본 로그는 그대로 보존합니다. 한국어 TMP 글리프가 확보되지 않으면 원문을 유지하도록 설계했습니다. 실제 Unity TMP 자산/IL 실행은 미검증입니다.
5. **서버 우편의 빈 라벨**: `Mod.cs::RangeDayRewards.Give()`는 실패 등급에서 `req.label ?? ""`을 사용해 `Range Day · : {TauntsEn[i]}`를 생성할 수 있습니다. 기존 R004의 9개 `template`은 `{label}`이 하나 이상의 문자를 요구하므로 빈 라벨일 때 일치하지 않습니다. `server_messages`에 빈 라벨을 위한 동일 위로 문구 9개의 `exact` 매칭을 추가했습니다. 기존 19개 규칙 및 `SendSystemMessageToPlayer(session,msg,items)`/보상 지급 구조는 변경하지 않고, 기존 세션 언어를 통한 `MessageTranslator`를 그대로 사용합니다.

## B-3/B-4. 비교·기대값·범위 제한

- `small_ui`: R004 기준 220행 → 238행(레이드 4, 3D 카드 12, TV 2); `server_messages`: 19행 → 28행(빈 라벨 9); `locale` 15행은 변경하지 않았으며 F12 38개와 다른 모드의 프로필도 보호합니다.
- 기존 R003 규칙 216개 중 원문/번역 모두 변경된 것은 위의 **단 한 행**, 나머지 215행은 R004 원본 사본과 동일합니다. 기존 'collection: 8 / 16 unlocked'는 '수집: 8 / 16개 해금', 레이드 'torn down (already unlocked)'는 '철거 완료(이미 수집함)'으로 각각 독립적으로 검수합니다.
- UI 템플릿의 변수는 검색어/이미지명/내부 코드가 아닙니다. 형식만 번역하고 `{name}`·`{key}` 등 값을 보존합니다. 카드 등급/소유 상태 및 TV 수치를 절대로 변경하지 않습니다.
- 한국어/한영 모드에서 소유 UI 문자열과 표시 번역을 사용하며 영어 모드에서는 원문 복구를 시도합니다. 다만 원본 Range Day F12 `Code`가 ko가 아니면 자체 카드 표시는 원문 유지합니다.
- 실제 게임에서 텍스트를 생성하는 추가 경로는 계속 존재할 수 있습니다. 특히 임의 포스터 파일명, Range Day 자체 번역표의 배포 DLL 내장 여부, 폰트 지원, Harmony transpiler 설치와 게임 기능 회귀는 실행 증거를 확보하지 못했습니다.

## C. 검증 절차와 한계

- 원본 `RaidPosters.Collect`·`FreePlace.UpdateHud`, `MysteryCards.Update`, `AmmoCard.Render`, `RangeDayRewards.Give` 구현을 호출자부터 최종 출력까지 읽고 별도 출처로 구분했습니다.
- R001~R005 전용 정적 검사 및 R005 음성/동적 변수 시뮬레이션과 의도적 오류 13종 검출, 전체 번역 로더 정적 검사, 소스 구조·문서·schema 2 부분 인계 검사를 실행합니다. 테스트 결과는 `R005-checks-output.txt`에 기록합니다.
- 원본 메서드의 실제 Harmony 실행, C# 실제 컴파일, SPT 4.1.6에서의 인게임 UI·TV 렌더텍스처·우편·언어 변경은 수행하지 못했습니다. **R005는 정적 보강 및 부분 인계**이며 전체 한글화 완료/게임 동작 완료로 선언하지 않습니다.

## D. 실제 수정 파일 명세

- `src/Plugin.cs`: HideoutPostersAuxDisplayHooks 전용 Harmony 생성·활성화·언어 갱신·해제 연결.
- `src/HideoutPostersAuxDisplayHooks.cs`: MysteryCards.Update·AmmoCard.Render의 버전 제한·후처리와 글꼴 fallback.
- `translations/Hideout Posters.json`: small_ui 220→238 및 server_messages 19→28, 이전 R003 광역 규칙 1개 축소.
- `docs/tools/test_20261129_hideoutposters_r003.py`, `docs/tools/test_20261129_hideoutposters_r004.py`: 종전 216개 보호 기준에 1건 수정 예외를 문서화하면서 나머지 215개 동등성 검사 유지.
- `docs/tools/test_20261129_hideoutposters_r005.py`: 실제 출력 예시·원본 시그니처·입력/변수 보존과 오류 주입 시험.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`, `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: 현재 R005 검수 결과 및 빌드/게임 미확인 상태 기록.
