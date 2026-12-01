# Hideout Posters 0.5.22 — R004 Range Day UI·시스템 보상 우편 검수 및 부분 인계

## A. 기준 및 원본

- 기준 ZIP: 사용자가 제공한 `SPT-Korean-Mod-Translation-Addon-v1.0.7-HideoutPosters-0.5.22-R003-Source.zip` (R001 포스터 15 locale, R002 F12 38 설정, R003 FreePlace UI 216개 규칙 보존).
- 현재 원본: 사용자가 제공한 `HideoutPosters-0.5.22.zip`의 `HideoutPostersClient.cs`, `Mod.cs`, `rd_ko.txt`. 확인본 `docs/reference-data/HideoutPosters-0.5.22/R003/HideoutPostersClient.cs` 및 `docs/reference-data/HideoutPosters-0.5.22/R004/{Mod.cs,rd_ko.txt}`. ZIP의 원본 코드는 **수정하지 않음**.
- 구현 기준 `PostersPlugin.Ver="0.5.22"`, GUID `praedlab.hideoutposters`; SPT 대상 `4.1.6`. `rd_ko.txt` 총 254개의 `원문=번역` 행, 중복 2쌍을 제외한 고유 프랑스어 원문 252개. 한국어 없이 영어로 남아 있는 값은 프랑스어 도전 안내 1개·표적 발견 실패 1개이며, `ÉCHAP=ESC`는 키 이름 유지로 판단.

## B-0/B-1. 번역 전 확인한 공급→최종 표시→애드온 연결

1. **Range Day 도전 UI**: `HideoutPostersClient.cs::RDTranslate.Load()`가 내장 `rd_{Code}.txt` 스트림을 가져와 `원문=번역` 정규식 표로 구성합니다. `RDTranslate.Tr(string s)`가 표를 적용하고 `Moa` 변환 후 반환합니다. `RDTranslate.LateUpdate()`는 `GetComponentsInChildren<TMP_Text>(true)`의 `t.text`에 `Tr(cur)`를 대입합니다. 자료상 누락된 두 항목의 한국어 테이블 값은 실제로 영어이며, 한국어 데이터 존재만으로 최종 한국어 표시가 보장되지 않습니다.
   - 새 `src/HideoutPostersRangeDayHooks.cs`: 정확한 `PraEDLab.HideoutPosters.RDTranslate.Tr(string):string`에 **Postfix**를 등록해 출력 `__result`만 `EditableProfiles.Translate("praedlab.hideoutposters","small_ui",output)`로 변환합니다. `PostersPlugin.Ver` 상수와 `RDTranslate.Code=="ko"`, 애드온 한국어/한영병기 모드를 모두 확인합니다. 소스가 예상 외 버전·서명이거나 언어 설정이 다른 경우 원래 출력 유지. 기존 UI의 TMP 생성·렌더링·성적 계산·`Moa` 변환·F12 설정 값 및 `RDTranslate.table/cache`는 수정하지 않습니다.
   - 신설 `small_ui` 4개 **segment** 행: 영어로 남은 두 완성 문장과 해당 프랑스어 원문 두 문장을 각각 매칭합니다. 한국어 원어가 이미 정상 렌더링되면 매칭하지 않습니다. 수치(20초/1.5초/+10/−10/−5), 방향·표적 개수를 대조했습니다. 프랑스어 직접 매칭은 한국어 테이블 누락/경로 실패 시 국소 fallback용이며 해당 2개 외 다른 자체 언어 전체를 가로채지 않습니다.
   - 실행/갱신/해제: `src/Plugin.cs`에서 **별도 Harmony 인스턴스** `HideoutPostersRangeDayHooks.Enable` 등록, 동적 `AssemblyLoad`에서 동일 버전 검증, 종료 시 `Disable + UnpatchSelf`. UI 문자열은 `RDTranslate.LateUpdate`에서 원래 다시 쓰므로 별도의 UI 수명·원본 문자열 보관 훅을 신설하지 않습니다. 그러나 변경된 F12 자체 언어 선택 후 원본 UI가 같은 라벨을 갱신하지 않는 분기는 런타임 미확인입니다.
2. **서버 보상 우편**: `Mod.cs::RangeDayRewards.Give(RewardRequest req,MongoId session)`는 아이템 풀과 수량을 정한 뒤, 보상 등급 `TierEn[tier]` 및 클라이언트 제공 `req.label`, 또는 실패 등급(`tier==0`) 위로 문구 `TauntsEn` 9개를 조합합니다. **최종 전송**은 `MailSendService.SendSystemMessageToPlayer(session,msg,items)`입니다. 서버 애드온 `Mod.BeforeSystemMessage(MongoId,ref string)` → `MessageTranslator.TranslateServerMessage(source,CultureRegistry.Get(sessionId))` → `ServerTextRules.Translate`를 실제 코드에서 확인했습니다.
   - 기존 `translations/Hideout Posters.json/channels/server_messages`에 정확한 `Range Day` 전용 문장 **19개** 추가(일반·고급·희귀·에픽·전설 보상 5등급 × 라벨 유무 2개, 실패 등급 위로 문구 9개). 라벨 포함 형태는 전체 문장 anchored `template`의 `{label}`을 그대로 보존하고, 라벨 없는 등급은 `exact`만 사용. 다른 상인의 우편·일반 `reward` 문구와 겹치지 않는 `Range Day` 고정 접두사를 사용합니다. `trader_id`는 시스템 메시지이므로 지정하지 않습니다. 서버 공용 훅 또는 원본 모드의 보상 로직을 변경하지 않습니다.
   - 한국어 적용 언어: 애드온의 세션 `CultureRegistry`가 한국어일 때만 서버 본문을 번역하는 기존 정책을 따릅니다. **Range Day 자체 F12 언어 선택(`req.lang`)과 게임 로케일이 서로 다를 때** 시스템 우편은 게임 로케일을 따르므로 사용자가 선택한 Range Day 언어와 다를 수 있습니다. 해당 경로는 공용 서버 훅에서 `req.lang`을 제공받지 않으므로 원본 모드 패치나 전역 로더 변경 없이 동일 언어 선택을 보장할 수 없습니다. 명시적인 잔여 한계로 남깁니다.

## B-3/B-4. 원본·프로필·언어별 기대값 및 의미 대조

- 신규 `small_ui` 4개는 원본 `rd_ko.txt` 2행의 프랑스어 키 및 영문 값과 정확히 일치. 1.5초 주기, 표적 위치, +10/-10/-5 점수, 표적 3개 발견 실패라는 의미를 보존합니다. 소스에서 확인된 값만 사용하고 임의 변수·파일명 변경 규칙은 만들지 않았습니다.
- 서버 메일은 `Range Day: reward {COMMON|UNCOMMON|RARE|EPIC|LEGENDARY} ({label})`와 라벨 없는 버전, `Range Day · {label}: {TauntsEn[i]}`를 원본 구성식 그대로 사용합니다. 보상 품질 명칭은 원본 `rd_ko.txt`의 `COMMUN=일반`, `PEU COMMUN=고급`, `RARE=희귀`, `ÉPIQUE=에픽`, `LÉGENDAIRE=전설`과 일치. 위로 문구는 원문의 반어·놀림조를 유지하되 래그맨·스캐브 고유명사를 유지합니다.
- `kr`, `kr-en`: 클라이언트 `RDTranslate.Code==ko`이면 특정 잔존 텍스트만 한국어, 시스템 우편은 서버 세션이 두 한국어 문화권일 때 한국어 본문. 영어/비한국어에서는 원문; 다른 고유 UI는 기존 규칙 유지.
- **미변경:** `src/HideoutPostersUiHooks.cs`, 기존 R003 216개 행, 포스터 로케일 15개, F12 38개, 우편 아이템/등급/가격/수량·제출 JSON·클라이언트 기록/보상 콜백, 원본 `rd_ko.txt`와 모드 설치 데이터.

## C. 검증 범위와 남은 문제

- `docs/tools/test_20261129_hideoutposters_r001.py`, `..._r002.py`, `..._r003.py`, `..._r004.py` 재실행. R001과 R003 전용 검사는 후속 채널·행을 허용하되 이전 회차 전체 원문·번역 집합을 보존하도록 최소 갱신. R004 전용 테스트는 254 언어행, 두 잔존 문자열, 훅 대상·언어 가드, 서버 원본 5등급·9개 위로 문구, 19개의 소스/번역, 비대상 메일 불변 입력과 **의도적 오염 13건 검출**을 점검합니다. 이 테스트는 코드·데이터 정적 검사이며 Harmony/서버 실제 실행이 아닙니다.
- 실행할 수 있는 범위의 `build/validate_translations.py`, `build/check_csharp_delimiters.py`, `build/verify_release.py source`, `docs/tools/verify_workflow.py documents` 및 schema 2 `handoff`를 별도로 수행합니다. 원본 `rd_ko.txt`가 실제 배포 DLL의 내장 리소스에 존재하는지, 원본 프랑스어/영어의 화면 렌더링 여부, 언어 왕복 및 `.NET` 컴파일·SPT 클라이언트·서버 실행은 **미확인**입니다.
- 직접 메일은 이미 보관함에 들어간 옛 우편을 소급 번역하지 않습니다. `Range Day` 자체 F12를 별도 언어로 고정한 경우의 메일 언어 선택은 위 B-0의 차이를 유지합니다.
- 다음 R005: 포스터/Range Day 원본 전체의 미검토 문자열·등록/표시 기능 재검사, 언어 변경·후속 값 재쓰기·원본 기능 보존과 가능한 실게임 검증. inventory의 미검수 후보를 검토 완료로 일괄 승격하지 않습니다.
