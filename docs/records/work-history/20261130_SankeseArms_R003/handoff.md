# Sankese Arms 1.0.0 — R003 InsScopes 원본 분석·번역·검증·인계

## A. 기준과 버전 증거

- 입력 누적 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R002-Source.zip` (파일 1,626개, 기준 전체 파일 바이트 일치 검사 후 시작).
- 원본: 사용자 제공 `SankeseArms-main.zip`, SHA-256 `40181d0d09262e73138286c2d5b59bf34842b2e8a9ca715cef1aa089b8053a12`.
- 사용자 확인 공식 패키지 게시 버전: `1.0.0`, `https://sp-mod.com/mod/3499/sankese-arms`. 내부 `src/InsScopes.Server/Mod.cs`의 `ModMetadata.Version = 0.1.0`, GUID `com.sankese.insscopes`; `target_spt=4.1.6`. 패키지 버전과 개별 모드 내부 버전은 별개이며 공식 1.0.0 바이너리와 첨부 저장소 파일의 동일성은 미검증.
- 확인 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`(신규 모드 절차, 2-3, 2-4, 2-5, 3, 7절), `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`, `docs/DISTRIBUTION_LAYOUT.txt`.
- 이번 회차는 R003: InsScopes 로케일 44종×Name/ShortName/Description = 132행. R004 Mauser C96 퀘스트 4개와 R005 F12 설정 5개 및 종합 검증은 미착수로 유지.

## B. 공급원 조사와 출력 경로 별도 역추적

### B-0. 모드 등록과 데이터/애드온 연결 편집 명세

| 경로 ID | 원본 코드·서비스/동작 | 출력/원문 공급 | 애드온 등록/콜백과 편집 지점 | 보존할 동작 및 검증 상태 |
| --- | --- | --- | --- | --- |
| I-1 | `src/InsScopes.Server/Mod.cs`의 `InsScopesLoader.OnLoadAsync`: `wtt.CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly())` | `release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`: 바깥 24자리 ID × `locales.en.name/shortName/description`. WTT 방식의 글로벌 `<ID> Name/ShortName/Description` | `src/AddonBridge.cs:Enable/AfterMerge` → `src/ClientLocaleModOverlay.cs:ClientLocaleModOverlay/Apply` → `src/LocaleDisplayRules.cs:Resolve/NameKey/NameSource/Select`; `translations/Sankese Arms - InsScopes.json` `channels.locale` 132행 추가. C# 실행 코드 변경 없음. | 클론 ID(`itemTplToClone`)가 아닌 사전 바깥의 신규 ID 사용; 가격·장착 슬롯·아이템 성능·상점 판매·클라이언트 번들·다른 프로필 보존. C# 코드 정적 조사·데이터 대조만 완료, 실제 WTT 런타임 미검증 |
| I-2 | `InsScopesLoader.OnLoadAsync`의 `PistolSlots.All` 분기, `InsScopesLateSlots.OnLoadAsync`의 전체 모드 로드 후 조준경 허용 필터 추가 | 새로운 사용자 표시 메시지 없음. 계산한 슬롯 수는 `logger.Success` 진단 로그 | 번역 제외; 새 로케일 키/훅 신설하지 않음 | 무기·권총용 슬롯 필터와 장착 가능 범위 변경 없음. 서버 실제 작동 미검증 |

**경로 확인 한계:** WTT CommonLib의 서비스 동작은 이 프로젝트의 `docs/번역작업안내서.md` 2-4절에 있는 WTT 3.0.6 소스 조사 규칙과 이번 `CreateCustomItems` 호출을 연결한 정적 추론입니다. 실제 대상 서버의 WTT 3.0.8 등록 결과/언어 선택/최종 영어 로케일은 이번 환경에서 관측하지 않았습니다. 인게임 스크린샷 없이 사용자 표시를 직접 검증했다고 판정하지 않습니다.

### B-1. 공급원·키·동일 영어의 후처리

- 원본 JSON 44개 외곽 ID를 독립 추출해 세 언어 필드가 모두 존재함을 확인: `<ID> Name` 44, `<ID> ShortName` 44, `<ID> Description` 44.
- `src/InsScopes.Server/OurScopes.cs`가 분류하는 Magnified 31, Reflex 11, Pistol 2 = 44개 ID와 JSON의 ID 집합이 완전 동일합니다. `OurScopes`의 원본 HAMR/Kobra 기준 ID는 신규 아이템이 아니므로 오인하여 로케일 키를 추가하지 않았습니다.
- 영어 사전은 각 아이템의 `locales.en` 한 언어뿐입니다. 해당 서버 코드에는 동일한 아이템 로케일을 다시 덮어쓰는 영어 후처리가 발견되지 않았으나, 서버/다른 모드가 결합된 최종 raw locale은 미확인입니다.
- 신규 프로필의 원문 키/`source` 132/132 원본 일치. `source==translation` 원문 유지 ShortName 28건, 한국어로 작성된 104건. 기존 번역 프로필 전체와 동일 키 중복 0건.
- 원본 이름 속 `(Sandstorm)`과 별도 `(black)`을 각각 보존하는 한국어 명칭을 작성. 1.5x, 2.5x, 3x, 4x, 7x, 3-6x, 확대경 `2x`의 배율을 이름에 보존. 인서전시: 샌드스톰 출처·전용 마운트·조준선은 원문에 있는 설명만 번역하고 원문에 없는 실제 조작 기능을 추가하지 않았습니다.
- 파일·원문·한국어 번역 44개 아이템 전건은 `source-and-profile-audit.json`의 item ID별 원본/번역 비교에 기재. 모델 코드·구경·원래 약어는 입력에서 확인한 표기만 유지하고 일반명사·검은색 변형은 한국어로 번역했습니다.

### B-2. WTT 서비스·표시 예상값

- WTT `CreateCustomItems`: `<ID> Name`, `<ID> ShortName`, `<ID> Description`이 별도 이름/약칭/설명 입력입니다. 복제 원본 `itemTplToClone`, `parentId`, `Prefab.path`, `fleaPriceRoubles`, `traders`, `addtoModSlots`는 로케일 `key`가 아닙니다.
- 기존 `ClientLocaleModOverlay`의 `locale`는 한글 `kr`/`kr-en`의 글로벌 병합값을 읽어 이름/설명에 `LocaleDisplayRules.Select`를 적용합니다. 첫 이름 행 `match_mode=item_decorated`와 상속 처리를 활용하되, 원문 불일치 또는 다른 한국어 병합값을 덮어쓰지 않는 조건을 유지합니다.
- 정책상 `kr`: 번역 이름/약칭; 아이템 설명은 `[영문 아이템 이름]\n한국어 설명\n(Sankese Arms - Insurgency Sandstorm Scopes)`. `kr-en`: 번역 이름에 `\n(영문 이름)` 자동 추가, 설명은 한국어와 동일한 원문 이름 머리말+출처. 영어 `en`: 원문을 유지. 원본과 규칙으로 예상한 값이며 실제 게임 결과는 아님.
- `locale_source_fallback`·`locale_additions`·`seed_missing`을 추정 사용하지 않았고, 본문에 자동 병기나 `[영어명]`·모드 출처를 직접 저장하지 않았습니다.

### B-3. 독립 조사 차집합 및 남은 경로

- **공급원 출발:** 아이템 44종·132개 `locales.en` 스칼라 → WTT 아이템 서비스 생성 키 → 이번 번역 프로필. 조준경 README와 4개의 InsScopes 서버 C# 원본/메타데이터도 별도 조사. `bundles.json`은 3D 시각 자산 지정이며 번역용 문자열 사전으로 사용하지 않음.
- **출력 출발:** `InsScopesLoader.OnLoadAsync`가 아이템을 게임 DB에 등록하고 메카닉 판매를 구성, `InsScopesLateSlots.OnLoadAsync`는 다른 모드의 무기 슬롯에 장착 허용 필터를 확장 → 아이템 검사/상점 화면은 글로벌 아이템 키를 소비하는 기존 애드온 로케일 경로. 별도 F12·대사·퀘스트 생성 및 새 사용자 표시 텍스트 대입 함수는 InsScopes에서 확인되지 않음. 서버 로깅 두 개는 게임 출력 제외.
- 차집합: 확인된 아이템 공급원 132개는 모두 신규 `locale` 규칙에 대응. 원본 전체 72파일·자동 후보 5,621개의 조사 상태는 다른 패키지의 퀘스트/F12와 동적/비자동 후보를 포함하므로 여전히 **보류**. 원본 배포 DLL의 IL 차이, 실제 서버/클라이언트 사용자 표시 값과 후속 덮어쓰기는 **미확인**.

### B-4. 의미·기능 보존과 분류

- 이름/설명은 `item_name`/`item_description`, ShortName은 `default`. 모드 출처는 `mod_name` 및 기존 로더에 의해 표시되며 데이터 본문에는 없음.
- ShortName의 `TA31`, `SUSAT`, `MRO`, `LPVO`, `MARS`, `OKP-7` 등의 식별 코드는 원문 유지한 경우 `source_kept` 성격으로 별도 집계하고, 일반명사 `Holo`, `Ring`, `Kobra`와 배율 단위는 한국어 변환. 같은 `Pistol RDS`가 두 아이템에 존재하지만 실제 키가 달라 의도적으로 유지.
- 검은색 4개 변형은 서로 다른 ID를 유지. 확대경 결합형은 일반 도트/홀로 조준기와 다른 아이템 ID를 유지. `Insurgent`와 `Security`는 출처 게임의 서로 다른 진영을 구분해 번역.
- 이름/설명 표시 여부와 관계없이 게임 상점 매입 가격·조준기 확대 기능·장착 슬롯 갱신·번들 자산은 전혀 수정하지 않음. 실제 기능 보존은 인게임 비교가 없어 미검증.

## C. 수정 내역·문서 및 버전 관리

- 신규 `translations/Sankese Arms - InsScopes.json`: 44종·132행, `mod_id=com.sankese.insscopes`, `mod_version=1.0.0`(공개 패키지), `target_spt=4.1.6`.
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`: GUID와 출처 종류를 포함한 신규 기록 1개. 기존 CSV의 CRLF·BOM과 행은 유지.
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`: R003 공식 버전/내부 버전 및 검증 한계 기록.
- `note/번역지원모드목록.md`: 기존 `build/build_supported_mods.py`로 재생성.
- `docs/records/work-history/20261130_SankeseArms_R003/`: baseline, inventory, handoff, 원본·번역 대응 감사 기록.
- 미변경: 기존 일반·F12·서버·C# 실행 소스, 프로젝트 빌드 스크립트, 다른 모드 프로필, `note/README.md`, `note/update.md`(공개 배포 차이 확정 전이므로 미수정).

## D. 회차별 테스트, 불완전성 및 후속 작업

- 인계의 `schema 2` 원본 72개 파일 및 후보 5,621개는 이전 R001/R002 조사 범위를 보존합니다. R003의 44개 아이템 데이터와 서버 서비스·표시 경로는 추가 검토했지만 파일별 전체 전수 인계가 끝난 것은 아닙니다. `--require-complete`는 **통과 판정 대상이 아닙니다**.
- `build/validate_translations.py`: 전체 174개 프로필 검사 통과.
- `build/verify_release.py source`: 소스/C# 구문 사전 검사 통과.
- `build/audit_locale_integrity.py`: 정적 중복·장탄수 검사 통과.
- `docs/tools/verify_workflow.py documents`: 문서 구조 검사 통과. 문서의 모든 규칙 이해/인게임 적용 증거 아님.
- 원본 JSON↔신규 프로필 ID·영문 132/132 정적 대조, 신규 키 타 프로필 충돌 0. C# 실제 빌드 불가(`dotnet` CLI 없음), WTT 실제 런타임 로케일 병합 및 게임 렌더링·언어 왕복 확인 미실시.
- 후속 R004: Mauser C96의 메카닉 퀘스트 4개(화자, 조건 ID 및 메시지 전 경로). 후속 R005: Malorian 3516 F12 설정 4개, Stance Weapon Exclude F12 설정 1개 및 누적 의미·경로/실행 검증.

## E. 전달 판정 및 회귀 조건

- 이번 결과물은 전체 애드온 **수정 소스 ZIP**이며 게임 설치용 빌드/배포 ZIP이 아닙니다.
- 수정 전 R002의 파일 전체를 단일 ZIP 기준으로 비교하여 기존 파일 삭제·변조와 변경된 관리 파일만 확인해야 합니다. R003 누적 ZIP에 대해 이전 R002 파일 1,626개 보존, 신규 8개 추가, 기존 관리 파일 3개만 변경(지원 모드 목록·버전 대장·근거 CSV), 삭제 0개를 전수 해시 대조했습니다. 1,634개 파일의 ZIP CRC와 압축 내부의 파일 내용을 원본 작업 디렉터리 전체 파일 해시와 대조해 통과했습니다. 빌드 DLL·실제 게임 작동 검증은 별개로 미실시 상태입니다.
- 전체 Sankese Arms 아이템 기본 필드 누적: R001 39 + R002 213 + R003 132 = **384행/128종**. 이는 파일에 작성된 아이템 번역 데이터 기준이며, 퀘스트·F12·일부 원본 출력의 전수 확인과 실제 게임 표시까지 완료된 뜻이 아닙니다.

## F. 최종 ZIP 패키지 검증 결과

- R003 소스 ZIP: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R003-Source.zip`, 파일 1,634개, R002 대비 신규 8개·기존 관리 파일 변경 3개·삭제 0개.
- 신규 8개는 InsScopes 번역 프로필 1개, 원본 참조 C# 1개, R003 기록 파일 6개입니다.
- R002 기존 1,626개 모두 포함, 그중 1,623개 파일 내용 완전 일치, 명시적 관리 파일 3개만 변경. ZIP CRC 및 전체 압축 내용 SHA-256 일치 검사 통과.
- 실제 C# 컴파일 및 SPT 4.1.6 인게임 검증은 수행하지 않았습니다.
