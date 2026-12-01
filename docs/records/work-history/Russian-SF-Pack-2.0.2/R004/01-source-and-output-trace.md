# Russian SF Pack 2.0.2 R004 — PP-2000·PLK 원문 공급·표시 경로 및 작업 명세

## 문서 및 기준
- 작업 전 최신 R003 누적 소스의 `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`를 확인했습니다. 공식 2.0.2 릴리스로 관리된 ZIP과 csproj 내부 `Version=1.0.1`, SPT `~4.0.13` 선언은 서로 다른 증거이며, SPT 4.1.6 실행 호환은 미확인입니다.
- 사용자 제공 원본: `Russian-SF-Pack-2.0.2.zip`; 누적 애드온: R003. 원본 `RussianSFPack/Resources/db/CustomItems/PP2000.json`(11종), `PLK.json`(5종). 신규 번역 프로필이 아니라 기존 `translations/Russian Special Forces Pack.json`을 검수합니다. 해당 프로필 `mod_id=mod_628a0eba3644`, `mod_version=2.0.2`.
- 원본에서 독립 추출한 후보 총 21,149개에는 `obj/`/DLL·내부 ID·JSON 속성·메타데이터가 섞여 있습니다. 이번 회차는 해당 두 JSON의 16종 × 3필드 = 48개 현행 영어 로케일 항목을 직접 검토했습니다. 같은 JSON은 Debug `-1.0.0`, `-1.0.1` 사본에서도 동일 SHA-256으로 존재합니다. 복사본 96개 위치를 새 아이템으로 계산하지 않습니다.

## B-0 / B-2 실제 공급과 번역 소비자 및 수정 위치
| 화면·원본 공급 | 최초 등록·필드 | 애드온 등록·콜백·번역 데이터 | 기능 보존·검증 |
|---|---|---|---|
| 인게임 아이템 이름 | `RussianSFPack.OnLoad()` → `wttCommon.CustomItemServiceExtended.CreateCustomItems(assembly)` → `Resources/db/CustomItems/{PP2000,PLK}.json`의 `<ID>/locales/en/name` | `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Select`; 기존 `translations/Russian Special Forces Pack.json` `locale`의 `<ID> Name`; `item_decorated` | ID·장착 슬롯·원문 `source` 불변, 한영병기에서만 이름에 원문 자동 병기; 실제 런타임 미시험 |
| 인게임 아이템 단축명 | 같은 등록 함수 → `locales.en.shortName` | 같은 `locale`, `<ID> ShortName`; 기존 프로필의 명시/상속 `match_mode` 확인 | 모델 ID·단축명 유지 또는 해당 행 번역만 표시, 저장 키 불변 |
| 인게임 아이템 설명 | 같은 등록 함수 → `locales.en.description` | 같은 `locale`, `<ID> Description`; 한국어 본문은 `LocaleDisplayRules.Select`가 실제 원문 Name 머리말과 모드 출처를 자동 추가 | 본문에 수동 원문 머리말·영문 설명·모드 출처 없음; 원문 및 출력 연결만 정적 검증 |

- 원본의 `CreateCustomAssortSchemes(assembly)`는 프라퍼 판매 목록이며, `EcoQuestHelper.ModifyQuests()`는 기존 퀘스트 처치 조건의 무기 허용을 확장하는 별개 경로입니다. PP-2000·PLK 48개 아이템 로케일의 직접 공급원이 아니며 대화·퀘스트 번역을 임의 생성하지 않습니다.
- 기존 공통 로더의 `ClientLocaleModOverlay`는 `raw.TryGetValue(target.RawKey, out incoming)`이 성공하고 병합된 한국어가 원문과 같을 때만 정확한 `source` 후보를 선택합니다. 다른 한국어 번역은 보호하며 영어·모드가 없는 경우에는 기존 동작을 유지합니다. 새 C# 훅·`seed_missing`·전역 문자열 치환 불필요.
- 원본 서버 등록 함수가 있는 것과 실제 설치 환경의 아이템 로케일 결과는 다릅니다. 실행한 WTT CommonLib DLL/서버 raw locale/게임 화면이 없으므로 최종 공급 영어·병합 우선순위 및 기능 보존의 실행 증거는 미확인입니다.

## B-1 같은 키의 공급원, 언어 선택과 버전
- 새 아이템 외부 ID 16개와 `name/shortName/description`을 <ID> Name/ShortName/Description으로 대응시켰습니다. `itemTplToClone`은 복제 바닐라 원본이고 표시 키가 아닙니다. 모든 48개 `source`가 이번 원본의 `locales.en`과 정확히 일치합니다.
- 루트 `PP2000.json`의 SHA-256 `7427723ae3a8d6e4b7e304855bcce0856c0214eaf3584542a6789958e3d462d8`, `PLK.json`은 `32903c939eb523987e6ad39dfe4c39720f9883a194eb3e70ed9cd15c09b0e9db`. `-1.0.0`·`-1.0.1` Debug 원본과 내용 일치하므로 동일 키의 다른 원문은 **이번 두 JSON 안에서는** 발견되지 않았습니다.
- WTT CommonLib 아이템 로케일 서비스는 누락 언어에 첫 언어(여기서는 영어)를 사용할 수 있습니다. 실제 사용 DLL의 구현과 등록 후 다른 모드의 덮어쓰기 순서를 실행하지 않았으므로 최종 영어는 **원본 소스로부터의 정적 예상**으로만 판정합니다.

## B-3 공급원 전수 조사와 별도 사용자 출력 조사
| 출력 경로 | 원본 진입점에서 독립 확인 | 공급원 독립 추출 | 대조·차집합 |
|---|---|---|---|
| 무기 인벤토리·상인·상세창 로케일 | WTT CreateCustomItems 등록 후 클라이언트 전역 로케일의 ID별 Name/ShortName/Description을 사용하도록 설계 | PP2000 11×3 + PLK 5×3, 총 48개 현행 영어 | 전부 기존 locale 행에 연결. 등록·병합된 실제 raw 영어는 아직 없음 |
| 판매·퀘스트 조건 | CreateCustomAssortSchemes/ModifyQuests | 내부 ID 및 서버 설정 | 이번 48개 필드와 소비 경로가 다르므로 신규 번역 행 없음 |
| 바이너리·빌드 파일 | DLL·PDB 및 Debug 사본은 자동 추출기가 내부 표시 경로를 보장하지 않음 | 파일 해시와 Debug JSON 동등성만 확인 | 실제 DLL의 경로·모드 호환성 보류 |
- 이번 두 현행 JSON의 48개 후보에 대해 공급원 48/기존 번역 48/정적 연결 48, 원본 영어와의 불일치 0. 전체 자동 후보 21,149건의 남은 부분은 별도 회차·미해석 경계를 유지합니다.

## R004 발견한 번역 표기 불일치 및 정확한 수정
- 원본 PP2000 `6a9b0c505499040aee890f57`은 Name `PP-2000 dust cover`, Description `Dust cover for the PP-2000 submachine gun.`입니다. 수정 전 한국어는 `PP-2000 먼지덮개` / `PP-2000 기관단총용 노리쇠덮개입니다.`로 같은 부품을 서로 다르게 명명했습니다.
- 현재 애드온에서 PP-2000의 이름은 `먼지덮개`이고, 다수의 다른 dust cover 번역도 `먼지덮개`를 사용합니다. **설명 한 행만** `PP-2000 기관단총용 먼지덮개입니다.`로 통일했습니다. 이 표현은 원본에 충실하고, 다른 AK-200/SVDS 등 기존 `노리쇠덮개` 번역을 근거 없이 바꾸지 않습니다. 공통 로더는 변경하지 않습니다.
- 전체 Russian SF 프로필 366행 중 해당 설명 1행만 본문이 달라졌습니다. Name/ShortName/Description의 `key`, `source` 및 다른 365개 행은 그대로입니다. 의미 검수 근거는 `03-manual-meaning-review.md`와 48필드 CSV입니다.

## B-4 언어별 기대 출력·미검증
- `kr`: 예: PP-2000 먼지덮개의 Name=`PP-2000 먼지덮개`, ShortName=`PP-2000`, Description=`[PP-2000 dust cover]\nPP-2000 기관단총용 먼지덮개입니다.\n(Russian Special Forces Pack)` (원문 공급·로더 연결이 유효한 경우).
- `kr-en`: Name=`PP-2000 먼지덮개\n(PP-2000 dust cover)`; Description은 `kr`과 동일. `en`: 원문 그대로. 단축명은 원문 유지 또는 기존 번역을 적용합니다. 이 세 결과는 현재 `LocaleDisplayRules.Select` 코드에서 유도한 **정적 기대값**이며 실제 인게임 표시 판정이 아닙니다.
- 번역 후에도 아이템 구매·장착·호환성·퀘스트 처치 판정·가격·프로필 저장이 바뀌지 않아야 합니다. JSON 본문 1개만 바꿨으므로 실행 경로 변경 없음은 정적 확인. 실제 게임 조작·서버 등록 순서·언어 전환은 미실시입니다.
- R003의 VKS/VSK 변형 2건과 SVCh/ORSIS 중복 ID 3건은 손대지 않았습니다. 후속 R005에서 서버 등록 증거 확보가 필요합니다.
