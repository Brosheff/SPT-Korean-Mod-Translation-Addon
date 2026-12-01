# Sankese Arms 1.0.0 — R001 소스 조사·적용·인계

## A. 작업 기준과 버전
- 애드온 입력: `SPT-Korean-Mod-Translation-Addon-v1.0.7-ManeraIta-KSG12-DSR1-R001-Source.zip`. 기존 번역/소스 전체를 유지하고 세 JSON 프로필을 추가함.
- 사용자 원본: `SankeseArms-main.zip`; SHA-256 `40181d0d09262e73138286c2d5b59bf34842b2e8a9ca715cef1aa089b8053a12`.
- 공식 배포 버전: 사용자가 확인한 `https://sp-mod.com/mod/3499/sankese-arms`의 `1.0.0`(2026-11-30). 본 번역은 사용자가 첨부한 저장소 소스를 분석하여 작성. 공식 배포물과 이 저장소의 동일성은 아직 검증하지 못함.
- `README.md` 1.0, `CHANGELOG.md`의 2.0.0 표기와 개별 메타데이터 (`MauserC96` 1.0.0, `Malorian3516` 0.1.0, `FowlerVanta` 0.1.0)가 다름. 프로필 `mod_version=1.0.0`은 공식 패키지 버전이며 내부 모듈 메타데이터를 의미하지 않음.
- 작업 전/중 확인한 문서: `docs/AGENTS.md`, `docs/모드번역_작업절차.md`, `docs/응답전_필수확인.md`, `docs/번역작업안내서.md`, `docs/TRANSLATION_FORMAT.md`, `docs/prompts/translate_prompt.txt`, `docs/번역대상_인계기록_양식.md`, `docs/tools/VERIFY_WORKFLOW.md`, `docs/배포_업데이트노트_작성지침.md`.

## B. 소스 전체 구성·범위 (예정과 현재 구현 구별)
- 서버 프로젝트 8개: `CWGroza`(49 items), `InsScopes`(44), `USAS12`(9), `SG09R`(8), `PaleRider`(5), `Malorian3516`(7), `FowlerVanta`(4), `MauserC96`(2). 총 128개 원본 아이템 및 이름/약칭/설명 필드 384개.
- 클라이언트 프로젝트 2개: `Malorian3516/Plugin.cs`의 F12 4개 바인딩(Grip Opacity, Glass mask, Tint brightness, Gloss), `StanceWeaponExclude/Plugin.cs`의 F12 1개 바인딩(Excluded weapons / Weapon template ids). 이번 회차에서는 미구현.
- 퀘스트: Mauser `src/MauserC96.Server/Mod.cs`에서 `CreateCustomQuests`로 등록; `release/.../MauserC96/db/CustomQuests/mechanic`의 메카닉 퀘스트 4개. 문구/화자와 퀘스트 목표 로케일 20개는 후속 회차에서 맥락 검토 후 작업.
- 모드의 상인 아이템·프리셋·탄약·기능 등록은 각 서버 `IOnLoad.OnLoadAsync` 및 WTT CommonLib 경유. 이번 회차의 서버/클라이언트 소스는 수정하지 않음.

### B-0. 출력 경로와 편집 명세
| 모드 및 후보 | 원본 등록/데이터 | 애드온 번역·호출 경로 | 변경과 보존 조건 |
|---|---|---|---|
| Mauser C96 아이템 | `src/MauserC96.Server/Mod.cs` `C96Loader.OnLoadAsync` → `wtt.CustomItemServiceExtended.CreateCustomItems(Assembly.GetExecutingAssembly())` → `release/.../MauserC96/db/CustomItems/C96.json`, item ID·`locales.en` | `AddonBridge.AfterMerge` → `ClientLocaleModOverlay.Apply` → `LocaleDisplayRules.Select`; item `<ID> Name/ShortName/Description`에 `translations/Sankese Arms - Mauser C96.json` `locale` 6행 | 기존 아이템명 한영병기 및 설명 출처 후처리 사용. 상인·퀘스트 조건·장전 기능 무수정 |
| Malorian3516 아이템 | `src/Malorian3516.Server/Mod.cs` `MalorianLoader.OnLoadAsync` → WTT `CreateCustomItems` → `release/.../Malorian3516/db/CustomItems/*.json` 7ID | 동일 오버레이 → `translations/Sankese Arms - Malorian 3516.json` `locale` 21행 | 총열·레이저·특수 탄약 ID 유지. 스코프 슬롯, 상인, Arena 장비와 클라이언트 셰이더 기능 무수정 |
| FowlerVanta 아이템 | `src/FowlerVanta.Server/Mod.cs` `VantaLoader.OnLoadAsync` → WTT `CreateCustomItems` → `release/.../FowlerVanta/db/CustomItems/*.json` 4ID | 동일 오버레이 → `translations/Sankese Arms - Fowler Vanta 9.json` `locale` 12행 | 기존 판매·장착·총기 기능 무수정 |
| Mauser 퀘스트 및 F12 | `CreateCustomQuests`/`Config.Bind` | 퀘스트 `locale`/설정 `config-ui`의 별도 경로 필요 | R001 미구현, 번역 완료 판정 금지 |

- 공통 로더의 기존 `item_decorated` 규칙을 재사용. 첫 행에서 지정한 `match_mode`를 후속 행에 상속. 영어 `source`를 원본대로 보존; `translation`에 원문 표시용 영문 괄호/모드 출처를 별도 넣지 않음.
- 내부값(템플릿 ID, 판매 조건·가격, 장착 슬롯, 재장전 동작)은 번역 항목으로 취급하지 않음. 로케일 변경·동적 로드·언어 전환 및 게임 UI 전체 적용은 정적 코드 경로에 근거한 예상이며 실행 확인은 하지 못함.

### B-1 / B-2. 공급원·언어·경쟁 경로
- 세 원본의 `db/CustomItems/*.json`에 있는 각 ID의 `locales.en.name/shortName/description`을 전부 역대조하고 39개 로케일 키와 영어 `source`가 정확히 일치함을 확인함.
- WTT 서비스 내부에서 한국어 로케일이 생성되는 실시간 값이나 충돌 모드가 해당 키를 변경하는지는 게임 실행 없이 확정 불가. 기존 애드온의 `locale` 오버레이 계약과 WTT 등록 구조를 연결한 정적 경로만 확인.
- 새 번역 39키는 다른 166개 프로필을 포함한 기존 프로필의 키와 교차 충돌이 발견되지 않음. 다만 실제 서버 병합 후 복수 공급자의 우선순위는 미검증.

### B-3. 공급원과 소비 화면의 독립 조사 및 잔여 경계
- 공급원: 3개 서버 등록부에서 아이템 등록 함수와 DB JSON을 추적. 사용자에게 보이는 아이템 이름·약칭·설명 13종 × 3개 필드를 번역함.
- 소비자: SPT 아이템 상세 정보, 상인 판매 목록과 아이템 툴팁이 원본 아이템 템플릿 로케일 키를 소비하는 구조로 정적 추론. 실제 게임 소비 화면별 언어 결과는 미수집.
- 독립 조사 결과: 신규 아이템 39행 정적 연결 확인, 화면 검증 미확인. 나머지 5개 서버 모드 115종(기본 로케일 345필드), Mauser 퀘스트 4개/영어 문구 20개, F12 설정 5개, 프리셋·별도 로케일·영어 로그 등은 후속 분류/검증 대상. 로그는 플레이어에게 직접 표시되는지 확인 전 무조건 번역하지 않음.
- 자동 추출 원본 후보 총수는 `inventory.json`의 대량 집계이며 모두 실제 게임 표시 문자열은 아님. `handoff.json`에서 아직 분류되지 않은 항목은 `blocked`, 미조사 파일은 `pending`으로 보존하여 전체 전수 완료를 주장하지 않음.

### B-4. 출력 규칙과 예상 화면
- 한국어 이름: 기본 한국어. 한영병기 모드에서는 `LocaleDisplayRules`의 기존 영어 원문 결합 사용. 설명: 애드온의 영어 이름 머리말 및 모드 출처 생성 방식 재사용. 영어/비대상 언어에서는 원래 텍스트를 유지하도록 기존 로더 계약 적용(실행 미확인).
- Mauser C96은 고정식 탄창과 10발 장전 클립의 기계적 차이를 보존. Malorian의 `.577 Malorian` 탄종 이름/약칭은 원문 유지하고 설명만 번역. Fowler Vanta는 2011 플랫폼과 경기용 총열, 글록 호환 총구 나사산 등을 구분.
- 원본 게임 기능·UI 조작·화면 구성 관련 C# 코드는 수정 없음. 실제 원본 동작 보존 여부는 별도 실행 검증 필요.

## C. 수정 파일, 검증, 다음 회차
- 새 파일: `translations/Sankese Arms - Mauser C96.json`(6), `...Malorian 3516.json`(21), `...Fowler Vanta 9.json`(12).
- 갱신: `docs/records/versioning/번역_원본모드_버전관리대장_20261023.md`, `docs/records/versioning/번역_원본모드_버전_근거목록_20261023.csv`, `note/번역지원모드목록.md`; 작업 기록은 이 디렉터리.
- 독립 역대조 증거: `source-and-profile-audit.json` (총 39행 키/원문 일치, 기존 키 충돌 0, 원본 애드온 파일 누락 0). `baseline.json`은 **변경 전 원본 누적 ZIP의 보호 파일 해시**를 직접 기록함.
- 정적 검사: 전체 프로필 169개 검사, `build/verify_release.py source`, 문서 구조 검사 및 인계 진행 허용 모드 검사. 스키마 2 인계 `--require-complete`는 전체 후보 분류가 미완료이므로 통과하지 못함.
- 컴파일·실제 WTT 병합·SPT 인게임 표시·F12·퀘스트 실행은 미검증. 공식 배포 파일과 제공된 저장소의 동일성도 미검증.
- R002: CWGroza/USAS12/SG09R/PaleRider의 독립 서버 아이템; R003: InsScopes 44종 조준경 및 프리셋·특수 로케일; R004: Mauser 메카닉 퀘스트 4개(화자/목표 의미 검수); R005: F12 5설정 및 원본 표시 전수/회귀 검증. 회차 수는 실제 작업량에 따라 조정.
- 공개 `note/update.md`는 아직 완성 릴리스가 아니어서 갱신하지 않음. 서버/클라이언트 빌드 입력은 변경 없음.
