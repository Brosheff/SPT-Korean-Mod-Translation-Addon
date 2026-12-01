# Russian Special Forces Pack 2.0.2 — R001 원본·출력 경로 검토

## A. 이번 회차 기준
- 최신 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-Three-Mods-R007-UpdateNote-Source.zip`
- 원본: `Russian-SF-Pack-2.0.2.zip` (전달된 소스; 내부 프로젝트 버전은 1.0.1 선언, 릴리스 2.0.2와 구분)
- GUID: `com.wtt.russiansfpack`; 기존 프로필 ID: `mod_628a0eba3644`; `mod_version`: 2.0.2.
- 세부 대상: `AK15_SERIES.json`(3종), `AK200.json`(6종), `AK205.json`(1종), `A762.json`(7종), `ADS.json`(3종) = 20종.
- 원본 ZIP의 나머지 파일과 독자적 UI/퀘스트 변경은 이 회차 완료 범위가 아닙니다.

## 문서 열람
- `docs/AGENTS.md` (sha256 `7130ac13fb124f92619f3c8b3bb47c660c4bd93e05f3e6512a0dc63388e8f0db`)
- `docs/모드번역_작업절차.md` (sha256 `da2df02dafd7120e029676a953afbed9dd0922bd2dc26e38e778ea8c0ef504b0`)
- `docs/응답전_필수확인.md` (sha256 `4af8d123d0522ee57a3781df033b72e15b3588e342c5ad3fd87a89ebc94090e5`)
- `docs/번역작업안내서.md` (sha256 `25107f97f8a1328c9b3107d168a3c37e76fe0fd0e7b21c6ffab3d1c95e74bde7`)
- `docs/TRANSLATION_FORMAT.md` (sha256 `949613222b9b5649b765c9afd16af4167afb79c2d6e3ecc68fb98bdd9d37f080`)
- `docs/prompts/translate_prompt.txt` (sha256 `54a0a9f0f9a988804844deb12c2b364cb8941e353f5c03bc4ad3d9d0b2157e77`)
- `docs/번역대상_인계기록_양식.md` (sha256 `9897b58cefd4b4e112be0fd242892e4cd7c4d71fb6bb057e7ea59354a6460ce3`)
- `docs/tools/VERIFY_WORKFLOW.md` (sha256 `a6c09ff71dd43fc4e6a62079778dbcca14edadf390e95f6989f5d2d99d54ac96`)

## B-0. 공통 등록/소비 경로의 정적 명세
| B 후보 | 원본 공급/표시 | 애드온 등록부와 콜백 | 연결 및 변경 |
|---|---|---|---|
| RUS-R001-LOCALE | `RussianSFPack.OnLoad` -> `wttCommon.CustomItemServiceExtended.CreateCustomItems(assembly)` -> `Resources/db/CustomItems/*.json`의 `<ID>/locales/en/{name,shortName,description}` -> `<ID> Name/ShortName/Description` | `AddonBridge.Enable`의 `MergeGlobal` 패치 -> `AddonBridge.AfterMerge` -> `ClientLocaleModOverlay.Apply`, `LocaleDisplayRules.Select` | 기존 `translations/Russian Special Forces Pack.json`, `channels.locale`, ID별 60행이 원문 정확 일치; 변경 없음. 한국어는 한글명/설명 출처 표시, 영어는 원문. 실제 서버/인게임 미검증. |

- 등록 순서: 원본 `CreateCustomItems` 다음에 `CreateCustomAssortSchemes`, `EcoQuestHelper.ModifyQuests`가 호출됩니다. 프라퍼 판매 목록/퀘스트 허용무기 조건은 이 R001의 아이템 로케일 60행 이외 기능입니다.
- 키별 공급: 원본 5개 JSON에서 모두 `locales.en` 단독으로 존재. 같은 ID·키가 원본 다른 CustomItems 파일에서도 등장하는지 확인한 이번 범위에서는 중복이 없었습니다. 다만 전체 원본의 `SVCh`/`ORSIS` 충돌 사례는 별도 보류입니다.
- 예상 표시: `kr`은 `번역 이름`, `kr-en`은 `번역 이름\n(원문 이름)`이고, `Description`은 두 언어 모두 `[원문 이름]\n번역 설명\n(Russian Special Forces Pack)`. 모델 약칭은 원문 유지 15건. 로더의 한국어 선택과 실제 화면 입력은 별도 검증 필요.
- 수정 필요: 이번 범위에는 확정된 잘못된 `source` 또는 번역 의미 오류가 없어 기존 번역 코드·데이터 수정 불필요.

## B-1 / B-2. WTT 공급원과 최종 적용 경계
- 원본 `RussianSFPack.cs`는 WTT 서비스의 인스턴스를 DI로 받고 현재 어셈블리를 넘깁니다. WTT 원본 함수 본문은 현재 제공된 대상 원본 ZIP 안에 없으므로 서버 실제 경로가 문서상의 CommonLib 계약과 같은지는 런타임 미확인입니다.
- 아이템 데이터는 이 모드 ZIP의 JSON이고, `itemTplToClone`은 부모 템플릿 ID입니다. locale ID는 파일 최상위 아이템 ID를 사용합니다. 원본에 한국어 언어 레코드가 없어 WTT의 첫 레코드(영어) fallback이 예상됩니다.
- 다른 모드의 서버 로케일 후처리/충돌, 부모 한국어 병합 및 실제 `raw` 입력은 제공되지 않았습니다. 최종 영어는 정적 예상치이며 인게임 관찰치가 아닙니다.

## B-3. 공급원 조사와 출력 조사 분리
- 공급원 시작점: 지정 5개 JSON의 최상위 아이템 ID, `locales.en`, 60개의 문자열.
- 출력 시작점: 원본 서버 `OnLoad`의 WTT 아이템 등록, 상인 판매 등록, 퀘스트 조건 수정; 사용자에게 보이는 아이템 명칭은 SPT 글로벌 로케일 소비자로 연결됨. 별도 직접 대사·UI 대입 없음(확인한 C# 파일 기준).
- 이번 회차의 공급 60건과 로케일 출력 후보 60건의 차집합은 0건. 게임 실행 결과로 증명하지 못한 경로는 보류.

## B-4. 현행 번역 규칙
- Name은 모델명·탄종 보존, 부품명 번역. ShortName은 일반명사 또는 약어 정책에 따라 번역/유지. Description은 존댓말, 원문 정보 및 기술 수치 보존.
- 영어 원문명 및 모드 출처의 자동 표시 문구를 번역 JSON 본문에 수동 삽입하지 않음.
- 원문 불일치 시 번역하지 않는 기존 가드와 다른 한국어 번역 보호 규칙을 유지.

## 남은 범위
R002 이후 AM-17/AMB-17, VSSK/ORSIS 등과 SVCh/ORSIS 동일 ID 충돌, 서버 라이브 로케일, C# 실제 빌드, 인게임 한글 표시 미검증.
