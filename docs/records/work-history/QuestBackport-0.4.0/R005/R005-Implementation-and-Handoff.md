# QuestBackport 0.4.0 R005 — 서버 직접 업데이트 우편 번역 및 누적 인계

## A. 근거 소스 및 변경 범위
- 원본: `docs/reference-data/QuestBackport-0.4.0/1.0-QuestBackport-0.4.0.zip`, SHA-256 `86f29b6befe6450aab02803ad87ff2cc75d8c7d7743dcaebff87327ea713d42e`.
- 누적 출발점은 사용자 제공 R004이며 기존 `src/`, `server-src/`, F12/모든 기존 다른 모드 프로필은 건드리지 않았다.
- 실제 추가: `translations/QuestBackport.json`의 **server_messages** 1행 (`questbackport.update.system_notice`), `match_mode=template`.
- 기존 QuestBackport locale 신규 제목 32개는 그대로, R004 신규 설명·완료 대사 초안 64개는 여전히 `NOT_APPLIED`로 유지한다.
- 버전 근거목록 CSV와 버전관리대장의 **QuestBackport 항목만** R005 실적/미검증 상태로 수정했다. `note/update.md`는 미완료 작업 중이므로 건드리지 않는다.

## B-0. 원본의 실제 공급·등록·출력과 기능 보존
`src/Mod.cs:OnLoadAsync`가 `CheckForUpdates`와 `NotifyInGame`에 따라 `CheckForUpdate`/`LoginNoticePatch`를 활성화한다. 원본은 `UpdateCheck.GetNewerVersion`이 새 릴리스 버전을 반환할 때만 영어 본문을 조립하고, `src/LoginNoticePatch.cs:Postfix`가 게임 시작 뒤 `Told.TryAdd(sessionId, 0)` 통과 시 `MailSendService.SendSystemMessageToPlayer(sessionId, message, null)`을 한 차례 호출한다. 번역 대상은 이 본문이지 알림 로직/트리거/첨부/진행 상태가 아니다.

애드온 `server-src/SPT_Mod_Korean_Server/Mod.cs:BeforeSystemMessage`는 기존 Harmony Prefix에서 `MessageTranslator.TranslateServerMessage(message, CultureRegistry.Get(sessionId))`를 호출한다. `MessageTranslator.FromProfiles`와 `ServerTextRules`가 전체 프로필의 server_messages를 하나의 집합으로 합치므로, 구분되지 않는 짧은 segment를 금지하고 **원본 모드명 + 2개 버전 placeholder + 고정 공식 배포 URL**로 이루어진 전체문장 template만 설정한다. 알림 메일이 저장된 뒤 소급 치환되지는 않으며 신규 생성 시만 번역한다. 추가 Harmony 설치·해제 코드는 없다.

## B-3. 공급원과 출력 기준의 별도 확인
- 공급원: `src/UpdateCheck.cs:ForgeUrl`와 `src/Mod.cs:CheckForUpdate`의 보간 본문 (`newer`, `current`)을 제공된 ZIP에서 직접 추출.
- 출력 경로: `LoginNoticePatch.Postfix` → `SendSystemMessageToPlayer` → 애드온 서버 Prefix → 서버 템플릿 규칙 → 게임 우편 데이터(실제 런타임 미확인).
- 구별: 원본 `ModConfig` 및 업데이트 실패 로그는 UI용 한글화 대상 아님. 시스템 우편 번역은 퀘스트 `locale`이나 F12 번역이 아니다.
- 생성된 `db/CustomQuests`, `db/Optional`, `data/tasks_pve.json`, 사용자 SPT 한국어 로케일은 소스 ZIP에 없으므로 다른 퀘스트 1,681개 후보와 대사 64개에 대한 실제 조건·화자·로더 소비를 미확정으로 둔다.

## B-4. 기대 출력과 보호 분기
- 한국어 `kr`, `kr-en`, 원본 `Shinni's 1.0 QuestsBackport 0.5.0 is out (you have 0.4.0). Get it at https://sp-mod.com/mod/3340/shinnis-10-questsbackport` → `Shinni's 1.0 QuestsBackport 0.5.0 버전이 출시되었습니다(현재 설치된 버전: 0.4.0). 다운로드: https://sp-mod.com/mod/3340/shinnis-10-questsbackport`.
- 영어 `en`, 세션 문화 미확인: 원문 유지.
- 다른 모드명, URL, 앞뒤에 다른 문구가 붙은 메일: 일치하지 않으므로 원문 유지.
- `newer/current` 버전 변경을 시험하되 원본 발송 판단, 1회 발송 보장, 우편 첨부, 영문 서버 로그와 보상·진행 데이터는 수정하지 않는다.

## 선택적 모드·다른 번역 후보의 보류 근거
원본 `src/Mod.cs:LoadOptional`은 설치 GUID와 `db/Optional/index.json`으로 로드되는 퀘스트를 선택하고, `tools/build.py:build_optional`은 `tools/overrides.json`을 바탕으로 선택적 언어 파일을 생성한다. 그러나 원본은 개발용 소스라 해당 생성물을 포함하지 않는다. 아이템/목표/대사 데이터를 추측으로 추가하지 않았다. 1,713개 영어 CSV 후보 중 제목 32개만 활성 로케일 번역이며 나머지 **1,681개는 미완료**다. 우편 템플릿 1개는 CSV의 1,713개에 포함되지 않는다.

## C. 실행/회귀 검증의 의미와 제한
- `docs/tools/test_questbackport_r005.py`는 원본 우편 문장 생성, 고정 URL, 원본 1회 발송 게이트, 애드온 서버 Prefix와 템플릿 앵커, 3개 버전쌍, 4개 문화 분기, 타 모드/타 URL/접두 접미 미일치 6건, 일부러 잘못된 번역 7종 검출을 정적으로 확인한다.
- R001~R004 회귀 검사는 이전 후보·충돌·제목·비활성 대사 목록이 보존된 범위까지 확인한다.
- 실제 Dotnet C# 빌드/게임/WTT 등록/시스템 메일 수신 및 한국어 표시/상인 화자/퀘스트 진행은 실시하지 않았고 정상이라고 판정하지 않는다. `--require-complete`를 통과시키려고 미완료 상태를 바꾸지 않는다.
- 작업 산출물은 소스 누적본으로, 게임 설치용 컴파일 배포 ZIP이 아니다.

## D. R006 인계
상인 ID가 있는 생성된 0.4.0 퀘스트 DB 또는 그 원본 `tasks_pve.json` 확보 후 64개 대사의 화자를 확인해 문체를 재검수해야 한다. 이미 번역된 한국어의 실제 값과 로딩 우선순위를 대조한 후 411개 기존 제목·1,206개 목표 중 필요한 항목을 선별한다. 동일 키 충돌 8개(4개 원문 불일치)와 선택적 모드/새 서버 우편의 실제 표시를 별도 검증한다.
