# R001 원본 로케일 57개 직접 대조 — 정적 증거

이 자료는 실제 제공된 `Hawks-The-Judge-Shotgun-main.zip` → `Package/db/CustomItems/thejudge.json`의 `locales.en` 원문과 신규 JSON을 필드별로 대조한 것입니다. `CANDIDATE` ID는 `inventory.json`에 포함된 JSON pointer 기준입니다. 서버 런타임 값과 게임 표시를 관찰한 근거가 아닙니다.

## 감사 요약
- 19개 새 아이템 × Name/ShortName/Description 3개 = 57개 독립 원문 대조.
- 그중 원문을 그대로 둔 `source_kept` 항목은 없음. Model ID와 발음 구별, 제조사·시각적 이름이 유지되는 경우라도 본문의 일반명사는 번역했습니다.
- 전부 `locale`/`item_name`, `default`, `item_description`으로 구분. 설명의 원문 머리말과 모드 출처는 로더가 자동 생성합니다.
- `Judge.cs`의 `required` 배열은 18개이지만 실제 `thejudge.json`에는 19개 ID가 있습니다. 빠진 ID는 `c3b85e9bbdb8f3cb76ff546e`(기존 인벤토리 호환 12게이지 총구 어댑터)입니다. `CreateCustomItems`가 JSON 전체를 읽으므로 이번 로케일 데이터에 포함했습니다. 단, WTT 실제 등록 성공은 미확인입니다.
- `Preset.Name` 2개(`The Judge Shotgun`, `Mordida Venenosa`)는 아이템 키로 등록되는 문구가 아니어서 R001 프로필에 임의 키를 만들지 않았습니다. 소비 UI 근거는 미확인으로 유지합니다.

## 후보별 57개 번역·출력 경로 대응

### CANDIDATE `e7ffb0db4e0027e436abe6863c3d7b8c9314e1acdce91690c29709d1262eef00`
- 원본: `Package/db/CustomItems/thejudge.json#/fac0d265ec36a83fa89e5ed8/locales/en/name`
- 생성 로케일 키: `fac0d265ec36a83fa89e5ed8 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "\"The Judge\" .410 revolver"
- `translation`(작성 결과): "\"더 저지\" .410 리볼버"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `3a1919acbb43e764d3dd6d02081d443a105fe32ce2b53f8c4e2bc90788c91496`
- 원본: `Package/db/CustomItems/thejudge.json#/fac0d265ec36a83fa89e5ed8/locales/en/shortName`
- 생성 로케일 키: `fac0d265ec36a83fa89e5ed8 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge"
- `translation`(작성 결과): "더 저지"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `1712e498566bfeef98a85918ce8e58ce18415099e7fddd440616312afa53c670`
- 원본: `Package/db/CustomItems/thejudge.json#/fac0d265ec36a83fa89e5ed8/locales/en/description`
- 생성 로케일 키: `fac0d265ec36a83fa89e5ed8 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A classic revolving shotgun. Its devastating damage at close range, barely controllable recoil and surprisingly effective gas seal make quite an impression. For some reason, a crew of criminals from Washington, D.C. who wear clown masks are particularly fond of it."
- `translation`(작성 결과): "전통적인 회전식 산탄총입니다. 근거리에서의 막대한 위력, 제어하기가 거의 불가능한 반동, 의외로 효과적인 가스 밀폐 구조가 강렬한 인상을 남깁니다. 어째서인지 워싱턴 D.C.에서 광대 가면을 쓰고 활동하는 범죄자 일당이 이 총을 특히 애용합니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `974d3bcded8867b1b4dd47dc004d4467280ef408f219ec1dc99e0551706e420f`
- 원본: `Package/db/CustomItems/thejudge.json#/884d08cfe5a118a9a8692a7a/locales/en/name`
- 생성 로케일 키: `884d08cfe5a118a9a8692a7a Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge five-shot cylinder"
- `translation`(작성 결과): "더 저지 5연발 실린더"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `3807da93a772429ac66f018fecc83ef6d9c948e5dfc42156696d91da7cf3ef0e`
- 원본: `Package/db/CustomItems/thejudge.json#/884d08cfe5a118a9a8692a7a/locales/en/shortName`
- 생성 로케일 키: `884d08cfe5a118a9a8692a7a ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Cyl."
- `translation`(작성 결과): "저지 실린더"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `833755de2d14472e76ecdc690acb9a3a764be9890f2a8a78189b0ad05bc38a07`
- 원본: `Package/db/CustomItems/thejudge.json#/884d08cfe5a118a9a8692a7a/locales/en/description`
- 생성 로케일 키: `884d08cfe5a118a9a8692a7a Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A five-chamber .410 cylinder in the The Judge pattern."
- `translation`(작성 결과): "더 저지 형식의 .410탄용 5개 약실을 갖춘 실린더입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `092a4e0cace5d753881b36a2a46be3ed8c1bca6b7fe22527e965c7bec2fae544`
- 원본: `Package/db/CustomItems/thejudge.json#/78f739cade5b42d0cc151522/locales/en/name`
- 생성 로케일 키: `78f739cade5b42d0cc151522 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Extended barrel"
- `translation`(작성 결과): "더 저지 연장형 총열"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `c14d00a8791dc6dc29df01e2499826a01a6cc8c7681fb93fa729982f67ef7174`
- 원본: `Package/db/CustomItems/thejudge.json#/78f739cade5b42d0cc151522/locales/en/shortName`
- 생성 로케일 키: `78f739cade5b42d0cc151522 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Extended"
- `translation`(작성 결과): "저지 연장형"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `8b22166ad72983e42bdedc3ae5f3f5e93ca2dda228e7c736b79f007fdad95104`
- 원본: `Package/db/CustomItems/thejudge.json#/78f739cade5b42d0cc151522/locales/en/description`
- 생성 로케일 키: `78f739cade5b42d0cc151522 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The extended Judge barrel accepts separate iron sights and an optic rail."
- `translation`(작성 결과): "더 저지의 연장형 총열로, 기계식 조준기와 광학 조준경용 레일을 각각 장착할 수 있습니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `26f2a8c353a7d8f1904b54266149439ded846af03fa56d32a0bc42cca44f39fc`
- 원본: `Package/db/CustomItems/thejudge.json#/760074881b4700d6d069ad39/locales/en/name`
- 생성 로케일 키: `760074881b4700d6d069ad39 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Long barrel"
- `translation`(작성 결과): "더 저지 장총열"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `f3badae487b49010c4c31b5924172cc121138ddfc1512aea3f1e277f837823c8`
- 원본: `Package/db/CustomItems/thejudge.json#/760074881b4700d6d069ad39/locales/en/shortName`
- 생성 로케일 키: `760074881b4700d6d069ad39 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Long"
- `translation`(작성 결과): "저지 장총열"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `2a5611a62251289b3164e8c25aa171ba20b387e1e333f332457e5989f707bb15`
- 원본: `Package/db/CustomItems/thejudge.json#/760074881b4700d6d069ad39/locales/en/description`
- 생성 로케일 키: `760074881b4700d6d069ad39 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The long Judge barrel accepts separate iron sights and an optic rail."
- `translation`(작성 결과): "더 저지의 긴 총열로, 기계식 조준기와 광학 조준경용 레일을 각각 장착할 수 있습니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `c2d24204c68877ceecdefa0cbe2b80b3950a128c9ba08ee9807367a31c0533fb`
- 원본: `Package/db/CustomItems/thejudge.json#/8a9bfdee11ef076e83a0abff/locales/en/name`
- 생성 로케일 키: `8a9bfdee11ef076e83a0abff Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Medium barrel"
- `translation`(작성 결과): "더 저지 중간형 총열"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `06414ef63e188ab242fcc5f76415cc751483039c0c123015ef3760d5dcfa3fe3`
- 원본: `Package/db/CustomItems/thejudge.json#/8a9bfdee11ef076e83a0abff/locales/en/shortName`
- 생성 로케일 키: `8a9bfdee11ef076e83a0abff ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Medium"
- `translation`(작성 결과): "저지 중간형"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `70d5196306543ddef8a60b9d1b372c404f0a30818ae4fbf5c96f885e9b796e5e`
- 원본: `Package/db/CustomItems/thejudge.json#/8a9bfdee11ef076e83a0abff/locales/en/description`
- 생성 로케일 키: `8a9bfdee11ef076e83a0abff Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The medium Judge barrel accepts separate iron sights and an optic rail."
- `translation`(작성 결과): "더 저지의 중간 길이 총열로, 기계식 조준기와 광학 조준경용 레일을 각각 장착할 수 있습니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `a726c05ef813d13950fe522679f13a3eeb92bfcc205784a3812d5b7907e1358b`
- 원본: `Package/db/CustomItems/thejudge.json#/5661f8dea523d82ff2760514/locales/en/name`
- 생성 로케일 키: `5661f8dea523d82ff2760514 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Standard barrel"
- `translation`(작성 결과): "더 저지 표준형 총열"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `5a1f20ee48b4d784748272009730caff55094bf6ede0cef9039af0fd682cfefa`
- 원본: `Package/db/CustomItems/thejudge.json#/5661f8dea523d82ff2760514/locales/en/shortName`
- 생성 로케일 키: `5661f8dea523d82ff2760514 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Standard"
- `translation`(작성 결과): "저지 표준형"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `33751b9d8cae0ad3aa36c80b9351c5cc16b9b79a86e6f8e6d41d88ad33de4b4d`
- 원본: `Package/db/CustomItems/thejudge.json#/5661f8dea523d82ff2760514/locales/en/description`
- 생성 로케일 키: `5661f8dea523d82ff2760514 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The standard Judge barrel accepts separate iron sights and an optic rail."
- `translation`(작성 결과): "더 저지의 표준형 총열로, 기계식 조준기와 광학 조준경용 레일을 각각 장착할 수 있습니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `abf6b7ff258217d47d25524ccb7cbea7a91d533ce744aca101ef48393a96072d`
- 원본: `Package/db/CustomItems/thejudge.json#/03855a6fd3403e686e8ec746/locales/en/name`
- 생성 로케일 키: `03855a6fd3403e686e8ec746 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Standard grip"
- `translation`(작성 결과): "더 저지 표준형 권총손잡이"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `37310b9e5a76abe93dcb5b92a8d11c318becacd335de2227f7adb54bcb33dd27`
- 원본: `Package/db/CustomItems/thejudge.json#/03855a6fd3403e686e8ec746/locales/en/shortName`
- 생성 로케일 키: `03855a6fd3403e686e8ec746 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Standard Grip"
- `translation`(작성 결과): "저지 표준형"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `259751541a4aff782c5a1c881173ae3396c533d4f36926c92995a394fe0aaf96`
- 원본: `Package/db/CustomItems/thejudge.json#/03855a6fd3403e686e8ec746/locales/en/description`
- 생성 로케일 키: `03855a6fd3403e686e8ec746 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The standard replacement grip for the Judge frame."
- `translation`(작성 결과): "더 저지 프레임에 장착하는 표준형 교체용 권총손잡이입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `55f7db670d64db480493db0d08cd1ce8816ce4397b356f4af0ee3b24ec0a25a7`
- 원본: `Package/db/CustomItems/thejudge.json#/da5359d72bc86f4ab1c955f9/locales/en/name`
- 생성 로케일 키: `da5359d72bc86f4ab1c955f9 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Tac grip"
- `translation`(작성 결과): "더 저지 전술형 권총손잡이"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `d57d01193d6138f22920a2049098bed445ebfdfe1a285b4c6633f9e496779bc0`
- 원본: `Package/db/CustomItems/thejudge.json#/da5359d72bc86f4ab1c955f9/locales/en/shortName`
- 생성 로케일 키: `da5359d72bc86f4ab1c955f9 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Tac Grip"
- `translation`(작성 결과): "저지 전술형"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `0387464a5f05a2252ce006ce9ee8ad4ea62c550384d93971e263ae3a044db3f2`
- 원본: `Package/db/CustomItems/thejudge.json#/da5359d72bc86f4ab1c955f9/locales/en/description`
- 생성 로케일 키: `da5359d72bc86f4ab1c955f9 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The tac replacement grip for the Judge frame."
- `translation`(작성 결과): "더 저지 프레임에 장착하는 전술형 교체용 권총손잡이입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `f89cd6e739502a7ba181948835949eaa22fbffc5dbeca84d2f8ab1f062762794`
- 원본: `Package/db/CustomItems/thejudge.json#/5757101b0ae09d45948c3442/locales/en/name`
- 생성 로케일 키: `5757101b0ae09d45948c3442 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Wood 01 grip"
- `translation`(작성 결과): "더 저지 목제 01형 권총손잡이"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `3c748fe82af62a19952ac4ce2045804024bc4482343b171685a9ff070a1e7eaa`
- 원본: `Package/db/CustomItems/thejudge.json#/5757101b0ae09d45948c3442/locales/en/shortName`
- 생성 로케일 키: `5757101b0ae09d45948c3442 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Wood 01 Grip"
- `translation`(작성 결과): "저지 목제 01"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `26cd98a97862124659ed0f7c2153120f347eab9f72acd551304301477dac3be8`
- 원본: `Package/db/CustomItems/thejudge.json#/5757101b0ae09d45948c3442/locales/en/description`
- 생성 로케일 키: `5757101b0ae09d45948c3442 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The wood 01 replacement grip for the Judge frame."
- `translation`(작성 결과): "더 저지 프레임에 장착하는 목제 01형 교체용 권총손잡이입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `61ae46df108b27ed41a36abb513f2272d4eba0d26a5b93a2461a273e81c1ca23`
- 원본: `Package/db/CustomItems/thejudge.json#/aea059b8c300eaa8dd34931d/locales/en/name`
- 생성 로케일 키: `aea059b8c300eaa8dd34931d Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge Wood 02 grip"
- `translation`(작성 결과): "더 저지 목제 02형 권총손잡이"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `6fb85ef5f2d425eeb0d154cc36636197fdf4207f7022ff35f9ecd7455bbc9dd6`
- 원본: `Package/db/CustomItems/thejudge.json#/aea059b8c300eaa8dd34931d/locales/en/shortName`
- 생성 로케일 키: `aea059b8c300eaa8dd34931d ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Wood 02 Grip"
- `translation`(작성 결과): "저지 목제 02"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `61ef45c0bc6a310124d20eb69534a2615c4e8d44866107a45debb69c8b4aced2`
- 원본: `Package/db/CustomItems/thejudge.json#/aea059b8c300eaa8dd34931d/locales/en/description`
- 생성 로케일 키: `aea059b8c300eaa8dd34931d Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The wood 02 replacement grip for the Judge frame."
- `translation`(작성 결과): "더 저지 프레임에 장착하는 목제 02형 교체용 권총손잡이입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `756485fd127437de0147e915068274541119a1350e8b252d7da357e4ea1826fb`
- 원본: `Package/db/CustomItems/thejudge.json#/843c5ef82279b410bd43cefa/locales/en/name`
- 생성 로케일 키: `843c5ef82279b410bd43cefa Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge front sight"
- `translation`(작성 결과): "더 저지 가늠쇠"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `c1a0eadffae0881a87f3244b389ea2532a32b80b6af58f0de49d658e7baeb530`
- 원본: `Package/db/CustomItems/thejudge.json#/843c5ef82279b410bd43cefa/locales/en/shortName`
- 생성 로케일 키: `843c5ef82279b410bd43cefa ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge FS"
- `translation`(작성 결과): "저지 가늠쇠"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `d3ac130aa3c68af4d5d72ed081f2c9deaf581aa7b6146aa40c40626997ab3c66`
- 원본: `Package/db/CustomItems/thejudge.json#/843c5ef82279b410bd43cefa/locales/en/description`
- 생성 로케일 키: `843c5ef82279b410bd43cefa Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A front sight for the modular Judge barrels."
- `translation`(작성 결과): "더 저지의 모듈식 총열에 장착하는 가늠쇠입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `182e88b063d3616699d07fb088bf14d88fb8e0f3c540d34aeb9c9a79145c8635`
- 원본: `Package/db/CustomItems/thejudge.json#/396aa8e4ea6fecee9018a5cb/locales/en/name`
- 생성 로케일 키: `396aa8e4ea6fecee9018a5cb Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge rear sight"
- `translation`(작성 결과): "더 저지 가늠자"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `40f6143636dcbf9285ef2a3940e0cd5f3e5b13e4906b4eea7ff9e7333cadc75d`
- 원본: `Package/db/CustomItems/thejudge.json#/396aa8e4ea6fecee9018a5cb/locales/en/shortName`
- 생성 로케일 키: `396aa8e4ea6fecee9018a5cb ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge RS"
- `translation`(작성 결과): "저지 가늠자"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `d49c9eccb82bb1a53f89e4206ccbedb028524555ebede5eb94671bbf6a982071`
- 원본: `Package/db/CustomItems/thejudge.json#/396aa8e4ea6fecee9018a5cb/locales/en/description`
- 생성 로케일 키: `396aa8e4ea6fecee9018a5cb Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A rear sight mounted on the Judge barrel assembly."
- `translation`(작성 결과): "더 저지의 총열 조립체에 장착하는 가늠자입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `2f3e77f640312b9dcf68eca9dee3d8465a6001e09b4e8c5aa2c0afde830fa8a4`
- 원본: `Package/db/CustomItems/thejudge.json#/d812a73fab9d2b3f1478a8b4/locales/en/name`
- 생성 로케일 키: `d812a73fab9d2b3f1478a8b4 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Judge sight mount"
- `translation`(작성 결과): "더 저지 조준경 레일"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `707bb5514bed16cd41a63dd1ba2b1086316f543bdcbcb15823d211a4a4c894aa`
- 원본: `Package/db/CustomItems/thejudge.json#/d812a73fab9d2b3f1478a8b4/locales/en/shortName`
- 생성 로케일 키: `d812a73fab9d2b3f1478a8b4 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Judge Rail"
- `translation`(작성 결과): "저지 레일"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `24d77c6b2b10fbac5ce9bb7d19bf86d5bd912d9228769a2dc60830523c9dbb55`
- 원본: `Package/db/CustomItems/thejudge.json#/d812a73fab9d2b3f1478a8b4/locales/en/description`
- 생성 로케일 키: `d812a73fab9d2b3f1478a8b4 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A rail for mounting compatible pistol optics on the Judge."
- `translation`(작성 결과): "더 저지에 호환되는 권총용 광학 조준경을 장착하기 위한 레일입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `b4131a256ba513f7d557712182ba9d7faa06b4ac822dc6fe3ab8da65bc97b900`
- 원본: `Package/db/CustomItems/thejudge.json#/ef9590b6d87a406b078ba926/locales/en/name`
- 생성 로케일 키: `ef9590b6d87a406b078ba926 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "\"Mordida Venenosa\" .410 revolver"
- `translation`(작성 결과): "\"모르디다 베네노사\" .410 리볼버"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `1526608ed120b15a2f5ab666b9217ed4c1a11706fd67331dbc7f403f7dd3c3d9`
- 원본: `Package/db/CustomItems/thejudge.json#/ef9590b6d87a406b078ba926/locales/en/shortName`
- 생성 로케일 키: `ef9590b6d87a406b078ba926 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Mordida Venenosa"
- `translation`(작성 결과): "모르디다 베네노사"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `b0255de3c3fc378596e5d1d6777ced579b9daffaeb4cac83d56fb16add60bdbe`
- 원본: `Package/db/CustomItems/thejudge.json#/ef9590b6d87a406b078ba926/locales/en/description`
- 생성 로케일 키: `ef9590b6d87a406b078ba926 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "An ornately decorated revolving shotgun. Elaborate Latin American engravings cover the frame. A rattlesnake cast in solid gold coils around the custom grip, its jaws agape and its fangs gleaming with a cold, vicious light. Emeralds are set into its eyes. It is as much a collector’s piece as a firearm, if not more so."
- `translation`(작성 결과): "화려하게 장식된 회전식 산탄총입니다. 총몸에는 정교한 라틴아메리카풍 문양이 새겨져 있습니다. 순금으로 주조한 방울뱀이 맞춤형 권총손잡이를 휘감고 있으며, 벌린 아가리의 송곳니는 차갑고 사나운 빛을 발합니다. 눈에는 에메랄드가 박혀 있습니다. 총기인 동시에 수집품이며, 어쩌면 수집품으로서의 가치가 더 클지도 모릅니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `dd453436b0fd469689a1a5b8e28b08adf8658783381a11de8ae489d9327d7373`
- 원본: `Package/db/CustomItems/thejudge.json#/d7dff6e35b6946ecae83ebca/locales/en/name`
- 생성 로케일 키: `d7dff6e35b6946ecae83ebca Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Mordida Venenosa barrel"
- `translation`(작성 결과): "모르디다 베네노사 총열"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `727a24b64aee1c921ab7039fc15fdbf202d9aa6f9772d31e047a85ee7333c379`
- 원본: `Package/db/CustomItems/thejudge.json#/d7dff6e35b6946ecae83ebca/locales/en/shortName`
- 생성 로케일 키: `d7dff6e35b6946ecae83ebca ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Mordida Barrel"
- `translation`(작성 결과): "모르디다 총열"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `f57bbc562e3b9d2820ce5ce404ad468c57a9727ec11c7a72e2459b37e2bf36ce`
- 원본: `Package/db/CustomItems/thejudge.json#/d7dff6e35b6946ecae83ebca/locales/en/description`
- 생성 로케일 키: `d7dff6e35b6946ecae83ebca Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The Mordida Venenosa barrel incorporates its own optic mounting surface."
- `translation`(작성 결과): "모르디다 베네노사 총열에는 광학 조준경용 장착면이 일체형으로 마련되어 있습니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `db42a1bb7dce53c8e6d72bae27779414290c7229241d3b14605a5603c582194a`
- 원본: `Package/db/CustomItems/thejudge.json#/f10498f0d29c39f9a261790b/locales/en/name`
- 생성 로케일 키: `f10498f0d29c39f9a261790b Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Mordida Venenosa grip"
- `translation`(작성 결과): "모르디다 베네노사 권총손잡이"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `b5fa87a17fab7c6f2117e66ec5c433d11dc7b6b573f4e9a25ed8a1d02cc18ecb`
- 원본: `Package/db/CustomItems/thejudge.json#/f10498f0d29c39f9a261790b/locales/en/shortName`
- 생성 로케일 키: `f10498f0d29c39f9a261790b ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Mordida Grip"
- `translation`(작성 결과): "모르디다 손잡이"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `4f08c73c3b0dbdef2a783d40c1eb39d34eb2d239dedc95997906dade926faab5`
- 원본: `Package/db/CustomItems/thejudge.json#/f10498f0d29c39f9a261790b/locales/en/description`
- 생성 로케일 키: `f10498f0d29c39f9a261790b Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "The sculpted serpent forms an integral part of the Mordida Venenosa grip."
- `translation`(작성 결과): "조각한 뱀 장식이 모르디다 베네노사 권총손잡이의 일체형 부분을 이룹니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `4aab9eee2b438104f13e1adde4fd6b6547713ec7b496f47c0d27ce8ab66b482d`
- 원본: `Package/db/CustomItems/thejudge.json#/c85727fdf51091253a7d427e/locales/en/name`
- 생성 로케일 키: `c85727fdf51091253a7d427e Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Mordida Venenosa cylinder"
- `translation`(작성 결과): "모르디다 베네노사 실린더"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `784294260454ccd76e7de29ba2d1d812a62c224f6f82ea7318e6b108dbfe187c`
- 원본: `Package/db/CustomItems/thejudge.json#/c85727fdf51091253a7d427e/locales/en/shortName`
- 생성 로케일 키: `c85727fdf51091253a7d427e ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Mordida Cyl."
- `translation`(작성 결과): "모르디다 실린더"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `46c0c89032e1cc329ad93343619df11e91761e1695cc28926cdc0689d1bff3f2`
- 원본: `Package/db/CustomItems/thejudge.json#/c85727fdf51091253a7d427e/locales/en/description`
- 생성 로케일 키: `c85727fdf51091253a7d427e Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A five-chamber .410 cylinder in the Mordida Venenosa pattern."
- `translation`(작성 결과): "모르디다 베네노사 형식의 .410탄용 5개 약실을 갖춘 실린더입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `05a8e824c6d9159e02d90dc243040b99b8f5fa4875de2c51afff62368d3929d9`
- 원본: `Package/db/CustomItems/thejudge.json#/c3b85e9bbdb8f3cb76ff546e/locales/en/name`
- 생성 로케일 키: `c3b85e9bbdb8f3cb76ff546e Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "12-gauge muzzle adapter"
- `translation`(작성 결과): "12게이지 총구 어댑터"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `d9f17bfd2aa733d84c2960ed2499acccb39f371ab30b7186ea985f5db30cbd1d`
- 원본: `Package/db/CustomItems/thejudge.json#/c3b85e9bbdb8f3cb76ff546e/locales/en/shortName`
- 생성 로케일 키: `c3b85e9bbdb8f3cb76ff546e ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "12G Adapter"
- `translation`(작성 결과): "12G 어댑터"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `044c7173145e293cc113497b679063770154343cec541b0bedb55e534fcaeddc`
- 원본: `Package/db/CustomItems/thejudge.json#/c3b85e9bbdb8f3cb76ff546e/locales/en/description`
- 생성 로케일 키: `c3b85e9bbdb8f3cb76ff546e Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A legacy 12-gauge muzzle adapter retained for existing inventories."
- `translation`(작성 결과): "기존 보유 아이템과의 호환성을 위해 남겨 둔 구형 12게이지 총구 어댑터입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `ce7c7cf4607f4e2413e785cc30da0fa49632c5c3e90b79074192878ce682ac6d`
- 원본: `Package/db/CustomItems/thejudge.json#/149afeb78f2eda6a0e8cc0f7/locales/en/name`
- 생성 로케일 키: `149afeb78f2eda6a0e8cc0f7 Name`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Payday Barrel"
- `translation`(작성 결과): "페이데이 총열"
- 분류: `item_name`, `item_decorated`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `5d9cad9f716b8e8d466f09993a63cb8c0c229a42797229df15780e0f5c700e84`
- 원본: `Package/db/CustomItems/thejudge.json#/149afeb78f2eda6a0e8cc0f7/locales/en/shortName`
- 생성 로케일 키: `149afeb78f2eda6a0e8cc0f7 ShortName`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "Payday Barrel"
- `translation`(작성 결과): "페이데이"
- 분류: `default`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

### CANDIDATE `2d5ed464b93f651c9cab4e406852131b4fc903e35921807ac134bd262121f62b`
- 원본: `Package/db/CustomItems/thejudge.json#/149afeb78f2eda6a0e8cc0f7/locales/en/description`
- 생성 로케일 키: `149afeb78f2eda6a0e8cc0f7 Description`. 등록: `Judge.OnLoadAsync` → `WTT.CreateCustomItems` → SPT 로케일.
- `source`(원문 보존): "A reminder to the biggest, the untouchable."
- `translation`(작성 결과): "가장 거대한 존재, 누구도 건드릴 수 없는 존재를 떠올리게 하는 물건입니다."
- 분류: `item_description`, `exact`; 한국어·한영병기/영어 표시 규칙은 `TRANSLATION_FORMAT.md`.
- 검증: 제공 원본 JSON과 정확히 일치; 애드온 로더 정적 코드 경로 확인, 실제 게임 적용 미검증.

## 비대상/보류 경계
- C# `Judge.cs`의 슬롯 ID와 `MordidaOffers.cs`의 거래 ID, 상인 가격·충성도·무기 프리셋 구성은 제어 데이터입니다. 이름 번역을 위해 수정하지 않았습니다.
- `thejudge.json`의 `ch`, `ja` 사전은 한국어 프로필의 영어 원문 가드로 사용하지 않았습니다. 실제 서버에서 한국어에 `en` fallback이 선택되는지는 WTT 서비스 코드 문서 근거에 한정됩니다.
- 나머지 자동 추출 후보와 클라이언트 F9/F12 문자열은 R001의 아이템 범위 밖이며 R002·최종 원본 감사 범위에 남습니다.
