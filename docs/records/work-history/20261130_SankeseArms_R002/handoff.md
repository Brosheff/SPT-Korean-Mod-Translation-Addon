# Sankese Arms 1.0.0 — R002 원본 조사, 아이템 번역 및 인계

## A. 이번 작업 기준과 변경 범위

- 시작 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R001-Source.zip`; R001의 169개 번역 프로필과 3개 신규 프로필을 누적 보존.
- 원본: 사용자 제공 `SankeseArms-main.zip`, SHA-256 `40181d0d09262e73138286c2d5b59bf34842b2e8a9ca715cef1aa089b8053a12`.
- 공개 사이트 `https://sp-mod.com/mod/3499/sankese-arms`의 배포 버전 1.0.0은 사용자 확인 근거임. 첨부 저장소 `CHANGELOG.md`의 2.0.0 및 개별 서버 메타데이터 0.1.0/1.0.0과 구분. 공식 배포 바이너리와 첨부 Git 스냅샷이 동일하다고 가정하지 않음.
- 작업 분할: R002는 `CWGroza` 49종/147필드, `USAS12` 9종/27필드, `SG09R` 8종/24필드, `PaleRider` 5종/15필드의 아이템 기본 이름·약칭·설명 **71종, 213행**. R003 조준경, R004 퀘스트, R005 F12/종합 검사는 범위 밖.
- 확인 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`(특히 신규 모드·2-3/2-4/2-5/3/7절), `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md` 및 배포 파일 목록 규격.

## B. 원본 기능·문자열 공급원 ↔ 소비 경로 조사

### B-0. 모드별 원본 등록 및 애드온 편집 명세

| 하위 모드 | 원본 서버 메타데이터·등록 | 실제 원문 및 표시 후보 | 애드온 적용 위치 및 보존 사항 |
|---|---|---|---|
| CWGroza | `src/CWGroza.Server/Mod.cs`: `ModGuid=com.sankese.cwgroza`, 내부 `Version=1.0.0`, `CWGrozaLoader.OnLoadAsync` → `CreateCustomItems(Assembly.GetExecutingAssembly())` | `release/SPT_Runtime/user/mods/CWGroza/db/CustomItems/CWGroza.json`에 49개 `locales.en` 아이템. Groza 7.62x39/9x39, Grizzly Blossom 등 외형, 탄창·개머리판·전방손잡이·레일·총구 장치 | `translations/Sankese Arms - CW Groza.json`의 `locale` 147행. 원본 판매 목록 추가/무기 기본 장착 부품/로그 불변 |
| USAS12 | `src/USAS12.Server/Mod.cs`: `com.sankese.usas12`, 내부 `0.1.0`, `Usas12Loader.OnLoadAsync` → WTT 아이템 등록 | `release/SPT_Runtime/user/mods/USAS12/db/CustomItems/USAS12.json` 9종. 선택사격식 군용과 반자동 민수형, 10/20발 탄창, 총열·개머리판·조준기 | `translations/Sankese Arms - USAS-12.json`의 `locale` 27행. Peacekeeper 판매 목록·발사 모드와 장착 슬롯 불변 |
| SG09R | `src/SG09R.Server/Mod.cs`: `com.sankese.sg09r`, 내부 `0.1.0`, `Sg09rLoader.OnLoadAsync` → WTT 아이템 등록 | `release/SPT_Runtime/user/mods/SG09R/db/CustomItems/SG09R.json` 8종. 권총, 슬라이드·총열·탄창·가늠자·가늠쇠·보정기·레이저 | `translations/Sankese Arms - SG-09 R.json`의 `locale` 24행. 레온의 SG-09 R 판매 구성/부품 장착 및 바닐라 조작 불변 |
| PaleRider | `src/PaleRider.Server/Mod.cs`: `com.sankese.palerider`, 내부 `1.0.0`, `PaleRiderLoader.OnLoadAsync` → WTT 아이템 등록 | `release/SPT_Runtime/user/mods/PaleRider/db/CustomItems/PaleRider.json` 5종. .700 전용탄, 6연발 실린더, 손잡이·소음기·리볼버 | `translations/Sankese Arms - Pale Rider.json`의 `locale` 15행. Jaeger 판매/장전·반동·총기 로직 불변 |

**공통 애드온 코드:** `src/AddonBridge.cs`의 `Enable`/`AfterMerge`가 부모 글로벌 로케일 병합에 개입하고, `src/ClientLocaleModOverlay.cs`의 `ClientLocaleModOverlay`가 `EditableProfiles`의 `locale`을 키·영어 원문별로 선택하여 `Apply`에 반영합니다. 최종 아이템 이름과 설명은 `src/LocaleDisplayRules.cs`의 `Select`가 표시 형태를 정합니다. 이번 경로에서는 신규 C# 훅이나 원본 모드 DLL 수정이 필요하지 않습니다. 컴파일된 DLL에서 해당 경로가 실제로 실행되는지는 게임 증거 없음.

**WTT 서비스 구별:** 위 네 모드 모두 `CreateCustomItems`를 호출하며 원본 `db/CustomItems` 외곽 키가 신규 아이템의 24자리 ID입니다. `locales.en.name/shortName/description`은 각각 `<ID> Name/ShortName/Description`을 공급합니다. 복제 원본인 `itemTplToClone`이나 `newName`으로 키를 만들지 않았습니다. 각 원본은 `en` 언어 로케일만 보유하며, WTT의 언어 선택·서버 병합 후 실제 한국어/영어 값은 실행에서 확인하지 못했습니다.

### B-1. 동일 키의 공급·후처리 및 충돌

- 원본 JSON의 각 아이템 ID와 `locales.en`을 별도 추출한 결과, 대상은 71개 ID·213개 영어 원문 필드입니다. 신규 4개 프로필의 `key`, `source`를 원본과 독립 역대조한 결과 213/213이 일치합니다.
- 신규 번역 키는 전체 기존 번역 프로필과 비교했을 때 중복/충돌이 관찰되지 않았습니다. 검사 범위는 현재 `translations/*.json` 데이터이며 실제 WTT 서버 등록값 또는 다른 미설치 모드와의 런타임 충돌은 확인하지 못했습니다.
- 한영병기 및 모드 출처는 `LocaleDisplayRules.Select`의 기존 규칙에 맡깁니다. `translation`에 영어 이름 덧붙임, `[원문 이름]` 또는 `(모드명)`을 수동으로 추가하지 않았습니다.
- `CWGroza`, `USAS12`, `SG09R`, `PaleRider` 서버 코드의 상인 구매 옵션/장착 부품/보급 로직·로그 문자열은 실제 아이템 UI에 표시되는 명칭과 달리 **내부 동작·진단 로그**이므로 임의 번역하지 않았습니다.

### B-2. 번역 필드 정책과 의미 검토

- 이름/약칭/설명 3개는 **같은 아이템 ID**에 연결. 총기 모델 코드·구경·장탄수·사용 가능한 탄창·교체 가능한 부품의 조건을 보존했습니다.
- Groza는 7.62x39와 9x39, Grizzly Blossom 및 나머지 8개 외형의 서로 다른 부품 ID를 보존. 원본 프리셋 `_name` 3개는 글로벌 로케일 키 공급 경로가 확인되지 않아 추가하지 않았습니다.
- USAS-12는 군용 선택사격/민수용 반자동을 혼동하지 않으며, 10발 상자형 탄창·20발 드럼 탄창을 분리. 프리셋 이름 2개 별도 보류.
- SG-09 R은 레온 S. 케네디 관련 원본 설명과 Jaeger 판매 부품의 실제 원문을 보존했고, 보정기 장착 시 가늠쇠 이동에 관한 조건은 게임 내 제공되지 않는 별도 커스터마이징 모드가 필요하다는 원문을 유지. 프리셋 정의의 이름 2개는 별도 보류.
- Pale Rider는 .700 탄약의 `Name`/`ShortName`을 원문 그대로 유지하고 설명은 한국어로 작성. 6발 실린더·소음기·더블액션 리볼버 구분 유지. 프리셋 이름 1개는 별도 보류.
- `ShortName`에서 원래 모델 식별 코드만 쓰는 경우 유지했습니다. 국제 탄종 약어·수치와 원본 괄호 내용도 보존하며, 원문의 기계적 효과를 게임 기능처럼 과장하지 않았습니다.

### B-3. 공급원 목록과 출력 경로 역추적 대조

- **원본 공급원 출발 조사:** 서버 메타데이터 및 4개 DB 파일에서 아이템 로케일 213필드 추출 → WTT `CreateCustomItems` → 별도 프로필 4개에 대응. `weaponPresets._name` 8개는 직접적인 글로벌 로케일 조회 근거가 없어 별도 보류.
- **출력 경로 출발 조사:** 서버 등록 메서드/상인 아이템 구성/원본 무기 템플릿을 확인한 뒤 SPT 글로벌 아이템 로케일 소비 경로에 대응하는 기존 애드온 `AfterMerge`→`Apply`→`Select`를 재확인. 사용자 화면에서 최종적으로 어떤 언어 값이 읽히는지는 아직 관측되지 않음.
- 번역 데이터가 없는 추가 화면·프리셋·미실행 분기에 대한 전체 조사는 종료되지 않았습니다. R003 조준경 44종, R004 Mauser의 메카닉 퀘스트, R005 클라이언트 F12 설정 등 기존 R001 보류 항목을 유지합니다.

### B-4. 적용 규칙 및 언어별 예상 결과

- 한국어 `kr`: 이름/약칭은 한국어 본문, 설명은 `[원문 이름]`·한국어 설명·`(Sankese Arms - …)`로 구성되도록 현행 아이템 규칙을 사용. 원문 그대로인 탄약 이름은 반복 표시하지 않는 기존 정책 적용.
- 한영병기 `kr-en`: 이름에는 원래 영어 이름이 자동으로 추가되며, 설명에는 한국어와 동일한 자동 헤더·출처가 추가됨. 원문을 `translation` 안에 추가하지 않음.
- 영어 `en`: 원문 보존. 원문 일치 실패·모드 미설치 및 경쟁 로케일이 이미 한국어인 경우에는 원본 동작 보존을 기대하나, 실제 입력과 최종 화면 출력의 실행 검증은 미실시.
- 자동 표시 규칙의 정적 로더 코드를 읽었으며, 게임 화면 최종 렌더링 값·언어 전환·C# 컴파일은 미검증입니다.

## C. 실제 수정/비수정 파일

새로 작성한 런타임 프로필 4개:
- `translations/Sankese Arms - CW Groza.json` — 147행
- `translations/Sankese Arms - USAS-12.json` — 27행
- `translations/Sankese Arms - SG-09 R.json` — 24행
- `translations/Sankese Arms - Pale Rider.json` — 15행

변경한 관리 데이터:
- `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md` (공식 패키지 vs 내부 메타데이터 구분)
- `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv` (신규 4개 프로필 및 원본 해시)
- `note/번역지원모드목록.md` (현행 스크립트로 재생성)
- `docs/records/work-history/20261130_SankeseArms_R002/`의 감사·인계 자료

기존 `translations`, `config-ui`, `src`, `server-src`, `build` 보호 파일은 수정/삭제하지 않았습니다. `note/update.md`는 공개 릴리스 차이 검토 전이므로 변경하지 않았습니다.

## D. 검증 결과 및 회차 인계

- `source-and-profile-audit.json`: 원본 71ID·213필드와 프로필 213키·213영어 원문 일치, 신규 키 중복 0, 기존 번역 키 충돌 0, 이전 누적본 보호 파일 변경 0/삭제 0.
- `python -B build/validate_translations.py`: 전체 173 프로필 통과.
- `python -B build/verify_release.py source`: 정적 사전 검사 통과(실제 C# 컴파일이 아님).
- `python -B docs/tools/verify_workflow.py documents`: 문서 구조 검사 통과(내용의 품질 또는 전체 게임 기능 검사가 아님).
- `docs/records` schema 2 인계: 이전 R001 후보 5,621개의 상태를 유지하면서 이번 회차의 아이템 출력 경로를 별도 기록. 원본 전체 후보가 아직 분류되지 않아 전수 완료(`--require-complete`) 판정 불가.
- .NET CLI/게임 환경 없이 C# 실제 빌드, WTT 실제 서버 병합, SPT 인게임 이름/설명, 클라이언트 언어 갱신은 검증하지 못했습니다. 공식 배포본 1.0.0과 저장소 스냅샷의 바이트 일치도 미검증입니다.

**다음 회차:** R003은 `InsScopes`의 44종/132개 아이템 로케일 및 관련 프리셋/별도 화면 등록 경로를 분석·구현합니다. 그 후 R004 Mauser 퀘스트 4개와 R005 F12 5설정·전체 회귀로 이어집니다. 이전 회차의 보류 항목을 자동으로 해결된 것으로 바꾸지 않습니다.

## E. 누적 소스 ZIP 제작 결과

- 누적 ZIP `SPT-Korean-Mod-Translation-Addon-v1.0.7-SankeseArms-R002-Source.zip`: 1,626개 파일, ZIP CRC 및 전체 파일 내용 해시 비교 통과.
- 기존 R001 ZIP에 포함된 1,618개 파일은 모두 존재하며, 내용이 달라진 기존 파일은 지원 모드 목록과 버전 관리 MD/CSV 3개(계획된 관리 데이터)뿐임.
- 신규 파일 8개: 번역 프로필 4개와 R002 작업 기록 4개. 다른 기존 소스·번역·빌드 코드 변경 없음.
- 위 내용은 소스 ZIP 패키징 결과이며, C# 컴파일 또는 실제 게임 로딩·표시 검증을 의미하지 않음.
