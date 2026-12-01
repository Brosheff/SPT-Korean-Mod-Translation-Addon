# QuestBackport 0.4.0 — R005 직접 시스템 우편·선택적 모드 경로 편집 명세

## A. 범위와 원본

- 기준: 사용자 전달 `SPT-Korean-Mod-Translation-Addon-v1.0.7-QuestBackport-R004-Source.zip`, 원본 `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip`.
- 이번 R005 변경 목표: 서버가 만드는 **업데이트 발견 시 SYSTEM 우편 본문**의 한국어 번역 1건; 기존 R003 제목 32건과 R004 비활성 대사 64건 보존.
- source version = 0.4.0 (`src/Mod.cs:ModMetadata`), SPT = 4.1.6, 프로필 = `translations/QuestBackport.json`.
- 상인별 대사 원본 `data/tasks_pve.json`, 생성된 `db/CustomQuests`와 SPT 최종 로케일은 첨부에 없으므로 화자·목표 및 실제 화면 검증 보류.

## B-0. 서버 직접 우편의 원본 진입→최종 소비→최소 수정

1. 원본 `src/Mod.cs:QuestBackportMod.OnLoadAsync`는 `config.CheckForUpdates`가 true일 때만 체크를 시작하고, `NotifyInGame`까지 true일 때 `LoginNoticePatch`를 등록한다. 실제 새 버전이 검색되지 않으면 우편은 발생하지 않는다.
2. `QuestBackportMod.CheckForUpdate`는 `UpdateCheck.GetNewerVersion` 성공시 `newer/current`를 보간한 완성 문장을 만들고, `LoginNoticePatch.Message`와 `LoginNoticePatch.Mail`에 저장한다. 버전 검사 실패는 debug 로그만 남기고 본문을 만들지 않는다.
3. `src/LoginNoticePatch.cs:Postfix(MongoId sessionId)`는 `GameController.GameStart` 후 `_message`가 비어 있지 않고 `Mail`이 있고 `Told.TryAdd(sessionId,0)`가 성공하면 `MailSendService.SendSystemMessageToPlayer(sessionId, message, null)`를 호출한다. 우편 중복 방지·알림 여부는 원본 소유, 애드온이 수정하지 않는다.
4. 애드온 `server-src/SPT_Mod_Korean_Server/Mod.cs:OnLoadAsync -> EnableServerMessageHooks`는 `MailSendService.SendSystemMessageToPlayer(MongoId,string,List<Item>,long?,List<ProfileChangeEvent>)`에 Prefix `BeforeSystemMessage(__0, ref __1)`를 설치하고, `MessageTranslator.TranslateServerMessage(message, CultureRegistry.Get(sessionId))`로 메시지 본문만 변경한다.
5. 애드온 `MessageTranslator.FromProfiles`는 `translations/*.json`의 `server_messages` 행을 전체 프로필에 걸쳐 합쳐 `ServerTextRules`에 넘긴다. 따라서 프로필 ID만으로 송신 모드를 격리하지 않는다. 원본에서 확인한 **모드 고유명 + 고정 URL + 전체 문장**만 매칭하도록 `match_mode=template` 한 행을 만든다. `segment`는 사용하지 않는다. 기존 서버 공통 엔진·훅·송신부는 변경하지 않는다.
6. `ServerTextRules.CompiledRule`: source `{newer}`와 `{current}`를 1개씩 캡처하고 치환문에도 같은 placeholder 집합을 요구한다. `\A ... \z` 전체 일치 앵커를 사용한다. `kr`와 `kr-en`은 한국어 본문만, `en`과 세션 언어 미동기화 때는 원문 보존. 우편 수신 후 영구 저장된 기존 메시지는 소급 재번역하지 않는다.

## B-3. 독립 경로 대조

- **공급원 출발:** `src/UpdateCheck.cs:ForgeUrl` 고정 URL과 `GetNewerVersion` → `src/Mod.cs:CheckForUpdate`의 interpolated `newer/current` → `LoginNoticePatch.Message`.
- **출력 출발:** 게임 시작 `GameController.GameStart` → 원본 `LoginNoticePatch.Postfix` → `MailSendService.SendSystemMessageToPlayer` → 애드온 `BeforeSystemMessage` → 서버 규칙/문화 선택 → 신규 발송 메시지 저장·표시(게임 실행 미확인).
- **차집합:** 원본의 다른 사용자 메시지 경로는 없음(`QuestTierPatch`는 퀘스트 잠금 처리, `ModConfig`의 오류는 서버 로그, `ReportLoaded`는 로그); 업데이트 체크 로그 경로는 UI가 아니므로 번역 비대상. 기존 시스템 우편 원문과 새 번역의 전체 일치만 실행 코드로 시험할 수 있고 실제 게임/전달 후 재열람은 보류.

## B-4. 출력 정책·기능 보존

- 한국어 kr/kr-en: `Shinni's 1.0 QuestsBackport 0.5.0 버전이 출시되었습니다(현재 설치된 버전: 0.4.0). 다운로드: https://sp-mod.com/mod/3340/shinnis-10-questsbackport`.
- 영어 en/미동기화: 원본 `Shinni's 1.0 QuestsBackport 0.5.0 is out (you have 0.4.0). Get it at https://sp-mod.com/mod/3340/shinnis-10-questsbackport` 유지.
- 버전 번호가 다른 문자열에도 같은 결과가 나와야 하고, 다른 URL·다른 모드·전후에 추가된 문구·임의 본문은 변하지 않아야 한다. `sessionId`, 첨부(null), 메시지 1회 발송 조건, 원본 서버 로그 내용, 프로필 저장 상태를 번역 작업에서 바꾸지 않는다.

## 선택적 연동의 별도 조사 범위

- `src/Mod.cs:LoadOptional`은 `db/Optional/index.json`을 조건부 읽고, 실제로 로드된 mod GUID만 `CustomQuestService.CreateCustomQuests(assembly, relativePath)` 호출에 연결한다. 일부 퀘스트는 타 모드 정의로 대체하며, `Replace`는 퀘스트·해금 경로를 변경한다. 번역 대상이 실제로 해당 퀘스트 버전에서 표시되는지는 생성된 선택적 로케일과 조건부 로딩 후 서버 값을 확인해야 한다.
- `tools/build.py:build_optional`은 원본 OVERRIDES의 `optional[].quests`마다 `new_quest` → 퀘스트·언어 사전을 생성하고 `write_locales`를 호출한다. 개발용 소스에 생성된 `db/Optional`이 없으므로 이 경로의 설명·완료 대사·목표/화자 확정은 **보류**. 이와 무관한 사용자의 모드·퀘스트 정의를 수정하지 않는다.

**구현 범위:** `translations/QuestBackport.json`의 `channels.server_messages`에 한 행 추가만. `server-src/` 훅 수정 없음. 번역 이전의 `mod_version`, versioning 대장/CSV 상태를 유지하되 JSON↔대장↔CSV 검증을 반복한다. 화자 기반 64개 대사는 R004 문서에만 유지하며 실사용으로 승격하지 않는다.
