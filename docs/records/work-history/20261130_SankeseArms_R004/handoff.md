# Sankese Arms 1.0.0 R004 — Mauser C96 퀘스트 한글화 작업·인계

## A. 실제 기준 및 버전
- 기준 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R003-Source.zip`, 파일 1,634개. 기존 소스 덮어쓰기 아닌 압축 새로 추출 후 작업.
- 원본 모드: 사용자 첨부 `SankeseArms-main.zip` (SHA-256 `40181d0d09262e73138286c2d5b59bf34842b2e8a9ca715cef1aa089b8053a12`), `src/MauserC96.Server/Mod.cs`의 GUID `com.sankese.mauserc96`, 내부 버전 `1.0.0`.
- 공식 배포 페이지 버전: 사용자 확인 `1.0.0`. 공개 배포 ZIP과 첨부 Git 저장소 내용의 일치 및 실제 설치한 모드 버전은 **미확인**.
- 현행 문서 직접 확인: `docs/AGENTS.md`, `모드번역_작업절차.md`, `응답전_필수확인.md`, `번역작업안내서.md`, `TRANSLATION_FORMAT.md`, `prompts/translate_prompt.txt`, `번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, 배포 레이아웃.

## B-0. 출력별 원본 메서드·애드온 구현 명세
| 경로 ID | 원본 등록·공급 → 표시 | 애드온 적용/변경 | 보호할 값·확인 한계 |
|---|---|---|---|
| MQ-1 제목 | `MauserC96.Server.C96Loader.OnLoadAsync` → WTT `CustomQuestService.CreateCustomQuests(Assembly.GetExecutingAssembly())` → `db/CustomQuests/mechanic/Locales/en.json`의 `<퀘스트ID> name` → 서버 글로벌 로케일 및 퀘스트 조회 | `src/AddonBridge.cs:Enable/AfterMerge` → `src/ClientLocaleModOverlay.cs:Apply` → `src/LocaleDisplayRules.cs:Select`, 기존 `translations/Sankese Arms - Mauser C96.json` `locale`에 제목 `quest_title` 4행 추가 | 퀘스트 ID·순서·등록 함수/조건은 원본 보존, 영어·한국어 병합 후 런타임 미검증 |
| MQ-2 설명/대사 | 같은 서비스, `<퀘스트ID> description/startedMessageText/successMessageText` → 퀘스트 수락/완료 화면의 메카닉 직접 발화 | 설명 `quest_description` 4행, 시작/완료 각 4행은 `default`. 두 한국어 모드에서 일반 대사는 본문만; 설명의 모드명 출처는 기존 로더 자동 표시 | 발화 주체 `traderId=5a7c2eca46aef81a7ca2145d` 메카닉. 플레이어 메시지 등 원본 빈 24개는 번역 행 없음 |
| MQ-3 조건 목표 | 원본 `Quests/C96.json` 각 `AvailableForFinish[0].id` → `Locales/en.json`의 ID만 있는 목표 로케일 → UI | 정확한 condition ID 4개에 `quest_objective` 지정해 한국어/원문 자동 병기 | 퀘스트 310: 세관 스캐브 5, 320: 인터체인지 스캐브 5, 330: 삼림 스캐브 5, 340: 지역 무관 PMC 3; 무기 `6c96a0de0c0de00000000a01` |
| MQ-4 거래/퀘스트 규칙 | `C96Loader`의 `CreateCustomItems`/`CreateCustomQuests`, 메카닉 판매·QuestAssort | 번역 대상 아님. 서버 모드/퀘스트/상인 Assort/조건/보상 수정하지 않음 | 원본 C# 로그·템플릿/위치 ID·가격 등 게임 기능 유지. 실행 비교 미실시 |

## B-1/B-2/B-3. 독립 문자열 공급원/출력 경로 재조사
- **공급원부터:** 원본 `Locales/en.json` 44개 원시 로케일을 전부 열어 비어 있지 않은 20건을 판정. 이 중 퀘스트별 제목·설명·시작·성공·목표 키는 `Quests/C96.json`의 정의 및 조건 ID와 모두 연결됩니다. 24개 빈 문자열은 숨은 번역 누락이 아니라 현재 제공된 영어 원본에서 텍스트가 없는 키이며 새로운 임의 문장을 만들지 않았습니다. 별도 사후 로케일 재작성 함수는 제공 `src/MauserC96.Server/Mod.cs`에서 발견되지 않았습니다.
- **출력 진입점부터:** `C96Loader.OnLoadAsync`에서 WTT의 `CreateCustomQuests` 등록과 기입된 로케일 키를 재추적했습니다. 이 서비스가 등록한 클라이언트 글로벌 로케일의 최종 소비자는 기존 한국어 패치 `MergeGlobal` 및 글로벌 퀘스트 UI이지만 WTT 서비스 내부 소스/실서버 스냅샷을 확보하지 못해 EN에서 KR로 값을 채우는 정확한 방식은 **정적 추론**입니다.
- **WTT 의존/언어:** WTT CommonLib 의존 ID `com.wtt.commonlib`(`>=2.0.0`), 서버 어셈블리 `MauserC96.Server`; 실제 서버의 WTT 3.0.8 입력과 계층 병합 값은 이번 자료에 없습니다. `seed_missing`을 근거 없이 지정하거나 글로벌 키를 유령 생성하지 않았습니다. 최종 한국어 raw에 키가 없으면 기존 로더의 `Apply`가 건너뛰는지 런타임 확인이 필요합니다.
- **별도 직접 메시지:** 원본 `Mod.cs`는 퀘스트 서비스만 호출하고, 별도 메시지 송신·F12·자체 UI·독립 대화 객체는 이번 Mauser C96 기능에서 확인하지 못했습니다. 원본 로그 `logger.Info/Success`는 게임 화면 로케일로 추정 번역하지 않았습니다.
- **차집합/한계:** 확인된 활성 영어 20개는 프로필에 대응. 빈 키 24개와 원본 `QuestAssort`의 내부 ID는 비대상; 제공 원본에서 확인하지 못한 타 모드의 글로벌 덮어쓰기와 최종 서버·인게임 값은 보류. 전체 Sankese 5,621 후보/파일별 검토는 이전 회차 보류를 승계하며 전수 완료가 아님.

## B-4. 표시 규칙과 의미·화자 검토
- 이름 4개: `quest_title`, `kr/kr-en`에서 `한국어 제목 (영문 제목)`이 기존 로더 기대값. 설명 4개: `quest_description`, `한국어 설명\n(Sankese Arms - Mauser C96)`; 대사 8개: `default` 단일 한국어; 목표 4개: `quest_objective`, `한국어 목표\n(영문 목표)`. 영어는 원문 유지. 결과값은 **기존 소스 분기 기반 기대값**이며 게임 관찰값이 아닙니다.
- 메카닉은 원본 `traderId=5a7c2eca46aef81a7ca2145d`; 4개 설명과 시작·완료 대사는 일관된 건조한 반말·기술자 어조/자네 호칭 사용. 목표는 발화가 아닌 행동 지시형, 플레이어 응답은 빈 값입니다.
- 퀘스트 목표에 실제 조건의 위치(세관 `bigmap`, 인터체인지 `Interchange`, 삼림 `Woods`, 모든 지역 조건 없음), 적 타입(스캐브 `Savage`/PMC `AnyPmc`), 무기 C96, 필요 횟수 5/5/5/3을 직접 반영했습니다. 첫 시작 보상 C96 제공/세 번째 완료 이후 메카닉 상점 해금/마지막 완료 후 총 소유라는 이야기 흐름과 인게임 요구 조건을 혼동하지 않았습니다.
- 영어 원본 source, 퀘스트 ID, 문단 구분 4개, 모델 C96, 기술어(장전 클립, 가늠자, 탄착군, 방탄판, Pst) 및 퀘스트 순서를 유지했습니다. 자동 제목·목표 병기/설명 출처를 번역문에 수동 삽입하지 않았습니다.

## C. 변경·문서 관리
- `translations/Sankese Arms - Mauser C96.json`: 기존 아이템 6행 유지, 퀘스트 20행 추가(합계 26). 첫 새 행 `match_mode=exact` 명시, 기존 아이템 `item_decorated` 상속과 혼동하지 않음.
- `docs/reference-data/SankeseArms-1.0.0/MauserC96/`: 원본 Quest 정의·영어 로케일·등록 코드 3개 보존 사본.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: Mauser 프로필 1개 상태·원본 근거 R004 추가. `mod_version=1.0.0` 유지, GUID·파일명·checked_on 유지.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: R004 작업 상태 추가. `note/번역지원모드목록.md`: 이미 지원 모드/버전 동일해 미변경. `note/update.md`: 공개 릴리스의 최종 차이 확정 전이므로 미변경. 안내서/Prompt: 현행 규칙 충족해 수정 없음.
- `docs/records/work-history/20261130_SankeseArms_R004/`: baseline, inventory, candidate-linked-review, source audit, handoff, 문서 증거.
- 기존 클라이언트/서버 C#, 다른 프로필, 원본 모드, 게임 로직, 선행 회차 R001~R003 기록은 변경하지 않았습니다.

## D/E. 검증 상태 및 다음 회차
- 원본 조건/영어 키 및 번역 행 **20/20 일치**, `description` 4개 원본과 한국어 문단 수 일치, 빈 24개 로케일 미생성, 화자 ID 4/4 일치, 조건 ID 4/4 일치. 기존 아이템 6행 원본·번역 보존.
- `build/validate_translations.py`: 174개 프로필 정적 검사 통과, `build/verify_release.py source`: 소스 사전 검사 통과, `build/audit_locale_integrity.py`: 정적 무결성 통과, `docs/tools/verify_workflow.py documents`: 구조 검사 통과. 인계 `--require-complete`는 전체 미검토 후보가 있어 미통과가 정상입니다.
- .NET CLI/powershell/SPT 4.1.6 런타임/실게임 raw locale이 없어 C# 실제 빌드·언어 전환·퀘스트 수락·완료·아이템 사용·최종 로케일 표시 검증은 **미실시**.
- 후속 R005: Malorian Arms 3516 일반 F12 설정 4개, Stance Weapon Exclude 1개와 누적 번역·적용 경로 검증. 원본 `src/Malorian3516/Plugin.cs`, `src/StanceWeaponExclude/Plugin.cs` 및 R004 누적 ZIP 기준.
- 실제 결과물은 **전체 애드온 수정 소스 ZIP**이며 설치용 DLL/배포 ZIP이 아닙니다. 실게임 표시 미확인은 다음 회차에도 유지됩니다.
