# KSG-12 · DSR-1 R001 원본/로더/번역 인계

## A. 기준 원본·버전
- 애드온: `SPT-Korean-Mod-Translation-Addon-v1.0.7-93R-M1873-Steyr-R002-Source.zip` (기존 파일 보존)
- KSG-12: 원본 `ManeraIta-KSG12-1.0.zip` SHA-256 `84e86ab34c2f256f693d5f7d4f93a58392e6191f4de11251e63d1f79d7d12e5f`; 서버 GUID `com.choccy.ksg12`, 내부 버전 1.0.0
- DSR-1: 원본 `ManeraIta-DSR1-1.0.0.zip` SHA-256 `fe263b5bbefd4b47ee91202f730430e54c7ba0a781b692e9275dd26605c94e31`; 서버 GUID `com.maneraita.dsr1`, 내부 버전 1.0.0
- 근거 코드: 사용자 제공 `spt-mods-main.zip`의 `KSG12/server/ManeraItaKSG12.cs` 및 `DSR1/server/Mod.cs` (별도 배포 DLL 실제 실행 검증은 아님).

## B-0. 원본 등록→공통 로더 편집 명세
| 원본 기능/등록 | 공급 값 | 애드온 소비자 | 변경 | 갱신/해제/기능 보존 |
|---|---|---|---|---|
| KSG OnLoadAsync → WTT CreateCustomItems(db/CustomItems) | KSG12.json locales.en 2ID×3필드 → `<ID> Name/ShortName/Description` | AddonBridge.AfterMerge → ClientLocaleModOverlay.Apply → LocaleDisplayRules.Select | translations/ManeraIta KSG-12.json locale 6행 | 로더 공통 로직 무변경; 모드 없거나 원문 불일치 시 원문 보존, 동적 로케일/언어 전환은 인게임 미검증 |
| KSG OnLoadAsync → WTT CreateCustomLocales(db/CustomLocales) | en/kr 모두 동일 영어 ID=66cf290ff22275c4f39ccecc,66cf2968f9beb45c3d12d323 | 동일 client locale exact 선택 | KSG JSON locale default 2행 | 모드 없으면 전용 키 미존재, seed_missing 사용하지 않음; 다른 번역 보호 |
| DSR OnLoadAsync → WTT CreateCustomItems(db/CustomItems) | DSR1.json locales.en 4ID×3필드; it 있음, kr 없어서 영어 fallback 예상 | 동일 client locale item 표시 | translations/ManeraIta DSR-1.json locale 12행 | 서버 탄종 필터, 총기 모션/바이포드 및 로직 무변경; 클라이언트 DLL 원본 유지 |

## B-1/B-2. 원문 공급과 최종 매칭 조건
- KSG는 각 아이템 locales.en으로 영어를 공급하며 등록된 `kr` 언어용 별도 item locales는 없습니다. WTT의 대상 언어가 없을 때 첫 언어 선택 분기가 en을 선택할 것으로 정적 예상했으나 실제 서버 병합 뒤 raw 문자열은 확보하지 못했습니다.
- KSG 프리셋 `CQB`, `Lucky Shooter`는 db/CustomLocales의 en/kr 양쪽에서 정확히 같은 영어입니다. 직접 생성되는 영어가 이미 있는 키에만 locale exact 규칙을 사용하고 seed_missing은 사용하지 않았습니다.
- DSR은 item locales.en과 it를 포함하고 kr은 없으므로 en fallback을 정적 예상했습니다. 클라이언트의 다른 모드·부모 오버레이에 의한 후처리 여부는 서버/화면 자료 없음으로 미확인입니다.
- 원본에서 실제로 생성한 키와 비교할 `source`는 원문 그대로 유지합니다. 아이템명은 item_decorated로 한영병기 시만 원문 표시, 설명은 두 한국어에서 원문 이름 머리말+모드 출처, 프리셋은 default 한국어만 적용합니다. 영어는 원문 보존.
- WTT 서비스·AddOn의 정적 호출 경로를 확인했으나 WTT 실행과 게임 실제 키값 검증은 진행하지 못했습니다.

## B-3. 공급원 vs 출력 기능의 독립 대조
- 공급원: KSG item locales.en 2×3 + CustomLocales(en/kr) 2 = 8개; DSR item locales.en 4×3 = 12개.
- 출력 기능: 상인 아이템·무기 창·프리셋 이름의 글로벌 로케일 키 소비 및 KSG 숙련도 라벨 후보를 소스와 대조했습니다. 변경된 item 행은 상인 판매/아이템 세부 UI에서 같은 템플릿 키를 소비할 것으로 예상합니다. 서버/클라이언트의 실제 최종 표시값은 미확인.
- `KSG-12 Stock`(_name), `Kel-Tec KSG-12`(masterySections Name), `DSR-1`(기본 프리셋 _name)은 CustomLocales에서 실제 등록한 키를 확인하지 못하여 임의 추가하지 않았습니다.
- KSG 퀘스트 처치 조건 수정, PMC/Big Pipe 장비, DSR 예비탄창·양각대·재장전/탄종 필터는 사용자 표시 새 문구가 아닌 기능/식별값으로 분리했습니다. 비대상 로그·경로·리소스명은 번역하지 않았습니다.
## B-4. 적용 규칙·예상 출력
- 두 한국어: `item_name`은 번역 이름(kr-en의 경우 뒤에 원문 자동 병기), `item_description`은 `[영어 이름] + 번역 설명 + (mod_name)`의 자동 규칙. 단축명은 default 한국어 또는 원문 유지. 프리셋 2키는 한국어만 표기. 영어 및 비대상 문화는 원문.
- 고유명사 DSR-1/KSG-12/LM 표기와 구경, 14발/4발, 피카티니, 볼트액션·노리쇠·탄창 등 확정 용어 보존. 번역 본문에 영문 원문·출처·머리말을 수동 생성하지 않았습니다.
- 원본 기능 유지: 서버/클라이언트 C# 수정 없음. 소스만으로 UI 배치·언어 전환·시작/종료/기능 정상 여부를 증명하지 않습니다.

## D/E/F. 회차 작업 및 미확인
- 이번 회차는 R002 위에 번역 프로필 2개와 버전 근거·지원 목록·인계 기록만 추가한 누적 소스입니다.
- 원본 배포 ZIP·애드온 ZIP은 수정하지 않았습니다. 신규 코드·훅 수정 없음.
- 실행 검증: C# 컴파일, WTT 서버 로드, SPT 인게임 표시, 모드 미설치 전후, 기존 설치에 덮어쓰기, 프리셋/숙련도 화면 검증은 모두 미실시. 정적 검사 결과는 별도 보고합니다.
- 현행 docs 지침 개정 불필요. 공개 update.md는 최종 릴리스가 아니므로 갱신하지 않습니다.
