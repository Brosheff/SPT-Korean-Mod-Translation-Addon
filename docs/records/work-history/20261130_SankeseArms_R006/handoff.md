# Sankese Arms R006 — 일반 번역 프로필 단일화

## A. 작업 기준·버전
- 사용자 요청: 배포 모드 하나인 Sankese Arms의 일반 번역 프로필 8개를 한 개로 통합하고 F12 GUID 프로필은 분리 유지.
- 누적 기준: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R005-Source.zip`.
- 원본: `SankeseArms-main.zip`의 8개 WTT 서버 하위 모드와 Mauser 퀘스트; 원본 출처는 R001~R005 연구 기록에 보존.
- 공식 웹 표시 패키지 버전 1.0.0(사용자 확인); 원본 Git ZIP의 CHANGELOG 2.0.0 항목과 공식 배포본 동일성 미확인. 내부 모듈 버전 상이, F12 플러그인 Malorian 1.0.0 / Stance 1.1.0 유지.
- 읽고 재확인: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md` 2-5절, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`.

## B-0. 원본 공급·출력·소비 경로 및 구조 통합 편집 명세
- WTT `CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly())`는 서버 모듈별 `db/CustomItems` 파일의 ID/`Name`, `ShortName`, `Description`을 로케일로 등록합니다. Mauser `CustomQuestService.CreateCustomQuests`는 메카닉의 4개 퀘스트 영어 로케일과 목표 조건을 등록합니다(R001~R004 원본 조사 참조).
- SPT 클라이언트의 원본 로케일 병합 후 `src/AddonBridge.cs:AfterMerge`가 `src/ClientLocaleModOverlay.cs:Apply`를 호출합니다. `src/EditableProfiles.cs`는 `translations/*.json`을 파일별 문서로 로드하고 `ClientLocaleModOverlay`는 모든 문서의 `channels.locale`를 합칩니다. 이 경로에는 원본 모듈 GUID에 따른 locale 프로필 하드 필터가 없습니다.
- `src/LocaleDisplayRules.cs:Resolve/NameSource/Select`로 항목별 타입, 이름 원문 연결, 한국어/한영병기와 출처를 지정합니다. 일반 번역의 `mod_id`는 패키지 단위 `SankeseArms`로 통일하지만 원본 서버 `ModGuid`와 F12 GUID는 수정하지 않습니다.
- 변경 전에는 8개 문서의 `mod_name`이 각각 하위 모드 이름이었으나 이제 `Sankese Arms`입니다. 게임 아이템/퀘스트 설명의 **자동 출처 표기만 의도적으로 변경**되며, `source`, `translation`, 각 행의 `display_type`, `name_key`, `match_mode` 및 후보 순서는 보존합니다.
- 클라이언트 언어 갱신/생명주기/서버 등록/게임 입력·동작에 별도 훅 없음. 기존 `AddonBridge`와 설정 로더를 그대로 사용합니다.
- F12는 `src/ConfigManagerProfiles.cs:Resolve/ResolveValue` 및 `src/ConfigurationManagerHooks.cs`가 정확한 GUID를 조회하므로 `config-ui/com.sankese.malorian3516.json`, `config-ui/com.yama.stanceweaponexclude.json`을 각각 유지했습니다. `build/build_supported_mods.py`의 CONFIG 매핑은 공개 **목록만** 한 모드로 그룹화하며 런타임 GUID나 F12 저장 키를 바꾸지 않습니다.

## B-3. 공급원과 출력 조사 / 변경 범위
- 기존 일반 로케일 8개 파일: 404행 = 아이템 128개 × 이름·약칭·설명 384행 + Mauser 퀘스트 4개 × 5행 20행.
- 공급원: `SankeseArms-main.zip/release/SPT_Runtime/user/mods/*/db/CustomItems/*.json`, Mauser 퀘스트 로케일/조건. R001~R004의 원본 항목 404행 검사는 역사적 정적 증거로 보존; R006은 문자열을 재번역하지 않음.
- 출력: 클라이언트 아이템 텍스트와 퀘스트 글로벌 로케일 후처리의 `ClientLocaleModOverlay` 공통 경로. 실제 부모/서버 병합 원문과 런타임 로드 성공은 확인하지 못함.
- 검증 범위: 병합 전 404키/404행을 새 로케일에 정확히 유지(유효 `match_mode` 상속 포함), 기존 F12 두 파일의 바이트 동일성, 기존 R005 다른 소스 파일 동일성, 버전 기록·공개 지원 목록 동기화.
- 신규 조사 없이 모든 5,621 후보를 검토한 것으로 표시하지 않음. 이전 R005 인계의 차단된 후보 5,453건과 72개 원본 파일 검토 상태를 보존함.

## B-4. 적용 규칙·기대 출력
- 아이템 Name `kr`: 번역 이름, `kr-en`: `번역 이름\n(원문 이름)`; 원문 유지 항목은 반복 병기하지 않음.
- 아이템 Description `kr`, `kr-en`: `[원문 이름]\n한국어 설명\n(Sankese Arms)`; 해당 문구를 `translation`에 직접 합성하지 않음.
- 퀘스트 제목·목표: 기존 `display_type=quest_title/quest_objective` 유지(원문 병기 규칙), 메카닉 시작/완료 대사는 `default`(영문 자동 병기 없음); 퀘스트 설명의 출처도 `(Sankese Arms)`로 변경.
- `en`을 비롯한 한국어 아닌 언어, 원문 불일치, 다른 모드 아이템, 기존 부모의 한국어 값은 기존 선택·보존 조건 그대로.
- 정적 시험은 행 데이터와 매칭 모드·규칙 공급 구조를 대조했으며, C# 반환값·실제 게임 UI·언어 갱신은 미실행입니다.

## D. 회차 결과 및 삭제한 구형 파일
- R006: 일반 번역 `translations/Sankese Arms.json` 생성. 이전 일반 프로필 8개 삭제. 하위 파일↔새 위치의 전수 매핑은 `migration-map.json`에 보존.
- 실제 번역 본문과 소스는 새로 작성하거나 수정하지 않음; F12 두 파일 그대로.
- 기존 SPT 설치 폴더에 R005의 구형 프로필 8개가 남아 있다면 R006 파일을 **덮어쓰는 것만으로 자동 삭제되지 않음**. 한 번에 한 프로필을 로드한다는 안내는 기존 폴더의 잔존 파일에 대해서는 성립하지 않음. 전체 `translations` 폴더 삭제 권장 안 함. 설치용 배포 ZIP을 제작하거나 설치 테스트를 마친 것은 아님.

## E. 검증 및 미확인
- `docs/tools/test_20261130_sankese_merge_r006.py`를 R005 ZIP 원본과 비교 실행: 8→1, 404행 완전 일치, 키 충돌 0, 상속 매칭 모드 일치, F12 바이트 보존, 다른 누적 소스 보존, CSV/대장 및 목록 일치 — 통과.
- `python -B build/validate_translations.py`: 167 프로필 통과.
- `python -B build/verify_release.py source`: 소스 사전 검사 통과.
- `python -B docs/tools/verify_workflow.py documents`: docs 구조 검사 통과.
- .NET/PowerShell CLI 미설치: 실제 C# 컴파일·RuntimeContracts 실행·SPT 게임 출력 검증 미실시.
- R005 원본 공급 후보 전체 재검사와 schema2 `--require-complete` 완료는 미실시·보류.
- 참고: 구조 통합 때문에 변경된 게임 내 설명 출처 `(Sankese Arms)`는 규칙상 정적 기대값이며 실제 표시 검증을 뜻하지 않습니다.

## F. 버전·문서 갱신
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: 옛 일반 프로필 행 8개를 현행 통합 프로필 1개로 대체, 원본 ZIP 해시·공식 페이지 근거·내부 모듈 버전 차이 기록.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: 현행 통합 파일 항목 및 R006 과정 기록, R001~R005 이력은 보존.
- `note/번역지원모드목록.md`: `Sankese Arms` 단일 지원 모드 항목으로 재생성.
- `note/update.md`: 공개 릴리스 대비 새 기능이 아니라 같은 버전 내부 정리이므로 변경하지 않음.
- 현행 `docs/`의 작업 지침은 변경할 필요 없다고 판단. 새로운 검사는 `docs/tools/`에 기록.

## G. 회귀 변경 집합(보호 파일 기준)
- `build/build_supported_mods.py`: 변경
- `translations/Sankese Arms - CW Groza.json`: 삭제
- `translations/Sankese Arms - Fowler Vanta 9.json`: 삭제
- `translations/Sankese Arms - InsScopes.json`: 삭제
- `translations/Sankese Arms - Malorian 3516.json`: 삭제
- `translations/Sankese Arms - Mauser C96.json`: 삭제
- `translations/Sankese Arms - Pale Rider.json`: 삭제
- `translations/Sankese Arms - SG-09 R.json`: 삭제
- `translations/Sankese Arms - USAS-12.json`: 삭제
- `translations/Sankese Arms.json`: 신규

- 현재 R006는 기존 R005 인계와 원본 inventory를 보존해 다음 조사로 이월하며, 이것만으로 원본 5,621개 후보 전수 완료를 주장하지 않습니다.
