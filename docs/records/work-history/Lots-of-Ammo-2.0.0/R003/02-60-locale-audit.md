# R003 20종·60필드 독립 원문/한글 검수

## 기준
- 원본 `Server/db/CustomItems` 9개 JSON의 `locales.en.name/shortName/description`과 신규 프로필을 ID별·영어 원문별 대조.
- `source`의 정확한 문장/구두점·어절은 보존하며, 탄약 Name(18종)과 ShortName(20종)은 규칙상 원문 유지. 탄약 팩 Name 2종과 Description 20종은 한국어.
- 설명의 소재·제조사·탄두 중량·탄도/확장 효과/용도는 후보별 문장과 직접 비교; 수동 `[원문 이름]`/`(Lots of Ammo)` 미삽입.
- `locales.en` 외 `po`와 `ru`는 각각 원어 자료로 번역 아님. R004 일반탄약 16종, R005 공유탄 16종 분리.

## 파일별 원본 검토
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_300blk.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_338lapua.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_357mag.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_50ae.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_556x45.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_762x51.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.
- FILE `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_boxes_556x45.json`: `locales.en`에 해당하는 Name/ShortName/Description 원본·문맥 및 ID 확인. UI는 WTT CustomItems 등록 후 글로벌 로케일; 게임 실행 미검증.

## 항목별 의미 검토
- 9x19: FTX/HST/SP 탄두 확장·관통, 툴라 강철 탄피의 인용부호가 있는 원문 "reliable" 뉘앙스 보존.
- .300 Blackout: 전체 구리·중량 유지(TAC-TX), FBI 관통기준·JHP 대비 확장(TCX) 구분.
- .357 Magnum: 제조사 Bowman Armaments 및 고위력 실험탄 맥락 보존.
- .338 Lapua: 16.2g 탄두/황동 피갑·탄피, 장거리·도탄 위험 보존.
- 7.62x51: 175그레인 BTHP·황동 탄피·정밀 사격 용도 보존.
- 5.56x45: 폴리머 탄피의 경량·내식성과 훈련 용도 보존.
- .50 AE: 250그레인 철갑 탄두·FMJ 대비 관통/저지력·총열 마모 보존.
- .50 Beowulf 7종: 공통 12.7x42mm RB 및 AR-15/리베이티드 림/단열급탄 설명을 유지하고 FMJ·HP·Hydra-Shok·AP·Canister(8개 2층)·FTX(300그레인)·Xtreme Penetrator(350그레인) 특성 개별 검수.
- 5.56 M855 탄약 팩: 강철 420발/목재 1,200발 및 포장·보관 의미 보존, ShortName 원문 유지.

## 실제 60개 필드 일대일 목록

### CANDIDATE `2af38338cbbb6e6f94b85b6a66da56af3b23c51e7729ae5c10efbc2f2059413c`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6643eb33e6a42c5684471906/locales/en/name`
- 대상: `6643eb33e6a42c5684471906 Name`, 프로필 `/channels/locale/33`, 상태: `source_kept`
- 영문: .50 Beowulf FMJ
- 번역: .50 Beowulf FMJ
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `a256a1bacaa637f0385056f18d8b9b5648e8a54028c7cec516012c8d18aa0e3c`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6643eb33e6a42c5684471906/locales/en/shortName`
- 대상: `6643eb33e6a42c5684471906 ShortName`, 프로필 `/channels/locale/34`, 상태: `source_kept`
- 영문: FMJ
- 번역: FMJ
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `4dcfc0e1246e323071bce709872c5ebb6745e4aa24efbc40dcf111962e0644e0`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6643eb33e6a42c5684471906/locales/en/description`
- 대상: `6643eb33e6a42c5684471906 Description`, 프로필 `/channels/locale/35`, 상태: `translated`
- 영문: The .50 Beowulf (12.7x42mm RB) is a big-bore cartridge developed by Alexander Arms for the AR-15: a straight case with a rebated rim the size of the 7.62x39, feeding single-stack from standard magazines. This Alexander Arms load carries a 350-grain full metal jacket flat-point bullet: the all-round option, with a heavy hit and modest penetration.
- 번역: AR-15용으로 알렉산더 암즈가 개발한 대구경 .50 Beowulf(12.7x42mm RB) 탄약입니다. 7.62x39mm와 비슷한 크기의 리베이티드 림을 갖춘 직선형 탄피를 사용하며, 일반 탄창에서 단열로 급탄됩니다. 알렉산더 암즈의 이 탄약은 350그레인 평두형 풀 메탈 재킷(FMJ) 탄두를 사용합니다. 강한 타격력과 보통 수준의 관통력을 갖춘 범용 탄종입니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `e741b7223971f418b5b85e68d1f741c394898f0b59d4869b5e19a0b5c91f9614`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6642b6b15d80dec030dafa7a/locales/en/name`
- 대상: `6642b6b15d80dec030dafa7a Name`, 프로필 `/channels/locale/36`, 상태: `source_kept`
- 영문: .50 Beowulf HP
- 번역: .50 Beowulf HP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `45b1f08bfaf29c39fe2f39dca65c9d86fd38dba55648e1c69b57521775025cc9`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6642b6b15d80dec030dafa7a/locales/en/shortName`
- 대상: `6642b6b15d80dec030dafa7a ShortName`, 프로필 `/channels/locale/37`, 상태: `source_kept`
- 영문: HP
- 번역: HP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `8ae6bd066bcc074931891f156d17e5b77965067eece18f16a40fea7dfebcad05`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6642b6b15d80dec030dafa7a/locales/en/description`
- 대상: `6642b6b15d80dec030dafa7a Description`, 프로필 `/channels/locale/38`, 상태: `translated`
- 영문: The .50 Beowulf (12.7x42mm RB) is a big-bore cartridge developed by Alexander Arms for the AR-15: a straight case with a rebated rim the size of the 7.62x39, feeding single-stack from standard magazines. A 350-grain jacketed hollow point loaded on Starline brass: it opens up violently in unprotected targets and is stopped by almost any armor.
- 번역: AR-15용으로 알렉산더 암즈가 개발한 대구경 .50 Beowulf(12.7x42mm RB) 탄약입니다. 7.62x39mm와 비슷한 크기의 리베이티드 림을 갖춘 직선형 탄피를 사용하며, 일반 탄창에서 단열로 급탄됩니다. 스타라인 황동 탄피에 350그레인 재킷형 할로 포인트(HP) 탄두를 장전했습니다. 방탄 장비가 없는 표적에서는 크게 확장되지만, 대부분의 방탄 장비에 막힙니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `87db011269b59fac4aed0406051b69d1cccfce8c0fecd832299076d647f6adda`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6643ea180814e77a3a18db58/locales/en/name`
- 대상: `6643ea180814e77a3a18db58 Name`, 프로필 `/channels/locale/39`, 상태: `source_kept`
- 영문: .50 Beowulf Hydra-Shok JHP
- 번역: .50 Beowulf Hydra-Shok JHP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `f3e29f39554501e1727c97b78e007e98fd46a7b73655f464e383517957aab075`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6643ea180814e77a3a18db58/locales/en/shortName`
- 대상: `6643ea180814e77a3a18db58 ShortName`, 프로필 `/channels/locale/40`, 상태: `source_kept`
- 영문: Hydra-Shok
- 번역: Hydra-Shok
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `9caeed7bba4239457eb0fb8390b38df805226bc9efca3769fc72b599fe99f4c0`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/6643ea180814e77a3a18db58/locales/en/description`
- 대상: `6643ea180814e77a3a18db58 Description`, 프로필 `/channels/locale/41`, 상태: `translated`
- 영문: The .50 Beowulf (12.7x42mm RB) is a big-bore cartridge developed by Alexander Arms for the AR-15: a straight case with a rebated rim the size of the 7.62x39, feeding single-stack from standard magazines. A Federal-style Hydra-Shok jacketed hollow point in a nickel-plated case: the centre post in the cavity gives controlled expansion, with a little more penetration than the plain HP.
- 번역: AR-15용으로 알렉산더 암즈가 개발한 대구경 .50 Beowulf(12.7x42mm RB) 탄약입니다. 7.62x39mm와 비슷한 크기의 리베이티드 림을 갖춘 직선형 탄피를 사용하며, 일반 탄창에서 단열로 급탄됩니다. 니켈 도금 탄피에 페더럴 방식의 하이드라쇼크 재킷형 할로 포인트(JHP) 탄두를 장전했습니다. 탄두 앞쪽 공동의 중심 기둥은 제어된 확장을 유도하며, 일반 할로 포인트(HP) 탄두보다 관통력이 약간 높습니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `3caeb38b0cc1c90395fd49f28d395b62c49eebb60ea540fed4c8f52cc2dfcbb7`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/fc7c51363636fe14217914ed/locales/en/name`
- 대상: `fc7c51363636fe14217914ed Name`, 프로필 `/channels/locale/42`, 상태: `source_kept`
- 영문: .50 Beowulf AP
- 번역: .50 Beowulf AP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `0b7cffd07e052f013963aaa7cb409e97bb2d3162162a8fc8129a8a239783c364`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/fc7c51363636fe14217914ed/locales/en/shortName`
- 대상: `fc7c51363636fe14217914ed ShortName`, 프로필 `/channels/locale/43`, 상태: `source_kept`
- 영문: AP
- 번역: AP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `879d91ae0446807423ccb6e663de7d3298b152bb19155f85381fad600277bfba`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/fc7c51363636fe14217914ed/locales/en/description`
- 대상: `fc7c51363636fe14217914ed Description`, 프로필 `/channels/locale/44`, 상태: `translated`
- 영문: The .50 Beowulf (12.7x42mm RB) is a big-bore cartridge developed by Alexander Arms for the AR-15: a straight case with a rebated rim the size of the 7.62x39, feeding single-stack from standard magazines. An armor-piercing load built: an exposed hardened steel arrowhead ahead of a copper slug in a short jacket. It trades stopping power for penetration and is hard on the barrel.
- 번역: AR-15용으로 알렉산더 암즈가 개발한 대구경 .50 Beowulf(12.7x42mm RB) 탄약입니다. 7.62x39mm와 비슷한 크기의 리베이티드 림을 갖춘 직선형 탄피를 사용하며, 일반 탄창에서 단열로 급탄됩니다. 짧은 피갑 속 구리 탄자 앞에 경화 강철 화살촉형 관통자가 노출되도록 제작한 철갑탄입니다. 저지력을 희생하는 대신 관통력을 높였으며 총열에도 부담을 줍니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `2e8563df36f6cc5f0ad9369fa055cd8b3e5a44c7be65f3595667d338aca13ea4`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/c12322bf716a13dac69a45d7/locales/en/name`
- 대상: `c12322bf716a13dac69a45d7 Name`, 프로필 `/channels/locale/45`, 상태: `source_kept`
- 영문: .50 Beowulf Canister
- 번역: .50 Beowulf Canister
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `9fffbb08c1df4204e8599b29b79c857695392b680fa3a2143ce990a0a4a48c10`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/c12322bf716a13dac69a45d7/locales/en/shortName`
- 대상: `c12322bf716a13dac69a45d7 ShortName`, 프로필 `/channels/locale/46`, 상태: `source_kept`
- 영문: Canister
- 번역: Canister
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `f03533e0864ee0403b0d4a017387d3ab6abc011d45f97c671629d5677b99e523`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/c12322bf716a13dac69a45d7/locales/en/description`
- 대상: `c12322bf716a13dac69a45d7 Description`, 프로필 `/channels/locale/47`, 상태: `translated`
- 영문: The .50 Beowulf (12.7x42mm RB) is a big-bore cartridge developed by Alexander Arms for the AR-15: a straight case with a rebated rim the size of the 7.62x39, feeding single-stack from standard magazines. A canister load: a polymer cage holding eight lead balls in two layers, released at the muzzle. It turns the rifle into a short-range shotgun.
- 번역: AR-15용으로 알렉산더 암즈가 개발한 대구경 .50 Beowulf(12.7x42mm RB) 탄약입니다. 7.62x39mm와 비슷한 크기의 리베이티드 림을 갖춘 직선형 탄피를 사용하며, 일반 탄창에서 단열로 급탄됩니다. 납 구슬 8개를 2층으로 담은 폴리머 용기를 사용하는 캐니스터 탄약으로, 총구를 벗어나면 구슬이 방출됩니다. 소총을 근거리 산탄총처럼 사용할 수 있게 합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `cfeed57260d27697e0ac399869ba8c94b996dc1f7d050cdd599b441340e8c3e5`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/0cd973a3253f183b1c0b42bf/locales/en/name`
- 대상: `0cd973a3253f183b1c0b42bf Name`, 프로필 `/channels/locale/48`, 상태: `source_kept`
- 영문: .50 Beowulf FTX
- 번역: .50 Beowulf FTX
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `4b6b046420a324068aba18473bea649d8b62961117263eb53f463c9d56fbda57`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/0cd973a3253f183b1c0b42bf/locales/en/shortName`
- 대상: `0cd973a3253f183b1c0b42bf ShortName`, 프로필 `/channels/locale/49`, 상태: `source_kept`
- 영문: FTX
- 번역: FTX
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `dcfb01f92b5f17b20b05e86037496ee04cd09d3e58e30a04e1c655817b45ba83`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/0cd973a3253f183b1c0b42bf/locales/en/description`
- 대상: `0cd973a3253f183b1c0b42bf Description`, 프로필 `/channels/locale/50`, 상태: `translated`
- 영문: The .50 Beowulf (12.7x42mm RB) is a big-bore cartridge developed by Alexander Arms for the AR-15: a straight case with a rebated rim the size of the 7.62x39, feeding single-stack from standard magazines. The Alexander Arms factory load with the 300-grain Hornady FTX (Flex Tip eXpanding) bullet on Alexander Arms brass: a red polymer tip ahead of a jacketed lead core gives a spitzer nose for a flatter trajectory and drives the expansion even at the modest Beowulf velocities. The lightest of the single-projectile Beowulf loads.
- 번역: AR-15용으로 알렉산더 암즈가 개발한 대구경 .50 Beowulf(12.7x42mm RB) 탄약입니다. 7.62x39mm와 비슷한 크기의 리베이티드 림을 갖춘 직선형 탄피를 사용하며, 일반 탄창에서 단열로 급탄됩니다. 알렉산더 암즈의 공장 생산 탄약으로, 알렉산더 암즈 황동 탄피에 300그레인 호너디 FTX(Flex Tip eXpanding) 탄두를 사용합니다. 피갑을 씌운 납심 앞의 빨간색 폴리머 팁은 탄두에 뾰족한 형상을 부여해 탄도를 더 평탄하게 하고, 상대적으로 낮은 Beowulf 탄속에서도 확장을 촉진합니다. 단일 탄자식 Beowulf 탄약 중 가장 가볍습니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `0fb4449acd4529ea17880f8f1071dccff8553c1b8c00ef39fa80f72fdc3dc842`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/5472cda055fbde487e98e491/locales/en/name`
- 대상: `5472cda055fbde487e98e491 Name`, 프로필 `/channels/locale/51`, 상태: `source_kept`
- 영문: .50 Beowulf Xtreme Penetrator
- 번역: .50 Beowulf Xtreme Penetrator
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `27b6ed43801f09d03a9989334254ffe95d329362ca2835fcd23b1126e05f780b`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/5472cda055fbde487e98e491/locales/en/shortName`
- 대상: `5472cda055fbde487e98e491 ShortName`, 프로필 `/channels/locale/52`, 상태: `source_kept`
- 영문: XP
- 번역: XP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `5df63b4d8e140b03f41b423fc55d70dd872a9a37481209ecabb0354f171f0eaf`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_127x42_beowulf.json` · `/5472cda055fbde487e98e491/locales/en/description`
- 대상: `5472cda055fbde487e98e491 Description`, 프로필 `/channels/locale/53`, 상태: `translated`
- 영문: The .50 Beowulf (12.7x42mm RB) is a big-bore cartridge developed by Alexander Arms for the AR-15: a straight case with a rebated rim the size of the 7.62x39, feeding single-stack from standard magazines. Underwood's load with the 350-grain Lehigh Defense Xtreme Penetrator on Starline brass: a lead-free, solid copper monolithic bullet. Instead of expanding, the four flutes of its nose use the target's own fluids to throw high-pressure jets sideways, cutting a wide wound channel while the bullet keeps all of its weight and keeps driving deep.
- 번역: AR-15용으로 알렉산더 암즈가 개발한 대구경 .50 Beowulf(12.7x42mm RB) 탄약입니다. 7.62x39mm와 비슷한 크기의 리베이티드 림을 갖춘 직선형 탄피를 사용하며, 일반 탄창에서 단열로 급탄됩니다. 스타라인 황동 탄피에 납을 사용하지 않은 350그레인 리하이 디펜스 익스트림 페네트레이터 일체형 구리 탄두를 장전한 언더우드 탄약입니다. 탄두가 확장되는 대신 앞부분의 홈 4개가 표적 내부의 체액을 옆으로 고압 분출시켜 넓은 상처 통로를 형성하며, 탄두는 중량을 유지한 채 깊이 관통합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `de0f7fe4be6d186730ada327dddec06b96fc826ee2b4f86c9b7e8df54538bf30`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_300blk.json` · `/6761690ac456a89d5bb0d14b/locales/en/name`
- 대상: `6761690ac456a89d5bb0d14b Name`, 프로필 `/channels/locale/12`, 상태: `source_kept`
- 영문: .300 Blackout TAC-TX
- 번역: .300 Blackout TAC-TX
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `8470177f22d62dee5b155823f1d8510a26403007209313f378989c53a41ef485`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_300blk.json` · `/6761690ac456a89d5bb0d14b/locales/en/shortName`
- 대상: `6761690ac456a89d5bb0d14b ShortName`, 프로필 `/channels/locale/13`, 상태: `source_kept`
- 영문: .300 TAC-TX
- 번역: .300 TAC-TX
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `925b76abc17354d01b77c945ed110ca8d83b1c9671d55e1929be4732b652d41c`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_300blk.json` · `/6761690ac456a89d5bb0d14b/locales/en/description`
- 대상: `6761690ac456a89d5bb0d14b Description`, 프로필 `/channels/locale/14`, 상태: `translated`
- 영문: The .300 Blackout TAC-TX is a popular choice for hunting and defense applications. The TAC-TX has an all-copper design and a specially engineered nose cavity. This results in rapid expansion, devastating energy transfer and weight retention. Manufactured by Barnes.
- 번역: .300 블랙아웃 TAC-TX는 사냥과 방어용으로 널리 선택되는 탄약입니다. TAC-TX 탄두는 전체 구리 구조와 특별히 설계된 탄두 앞부분의 공동을 갖추고 있습니다. 이를 통해 빠르게 확장하면서 강한 에너지를 전달하고 탄두 중량을 유지합니다. 반스에서 제조합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `1ec2f88c52366738f8fe450b954676c5c47ceb080745ce9c94ee5f35ef651839`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_300blk.json` · `/6761830c70f9c039ee0e73f2/locales/en/name`
- 대상: `6761830c70f9c039ee0e73f2 Name`, 프로필 `/channels/locale/15`, 상태: `source_kept`
- 영문: .300 Blackout TCX
- 번역: .300 Blackout TCX
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `3d075319dc0a71158592ef77f9a62ea5caf408284803013234e8dfe1086f3aa7`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_300blk.json` · `/6761830c70f9c039ee0e73f2/locales/en/shortName`
- 대상: `6761830c70f9c039ee0e73f2 ShortName`, 프로필 `/channels/locale/16`, 상태: `source_kept`
- 영문: .300 TCX
- 번역: .300 TCX
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `248665b73226c2c993ea04149dcc9c50cf2d4047993c956c0e27906a37a608eb`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_300blk.json` · `/6761830c70f9c039ee0e73f2/locales/en/description`
- 대상: `6761830c70f9c039ee0e73f2 Description`, 프로필 `/channels/locale/17`, 상태: `translated`
- 영문: The .300 Blackout TCX (Total Copper X-panding) is a popular choice for hunting and defense applications. It has consistent penetration that meets or exceeds FBI standards, and expansion that reliably outperforms typical JHP (Jacketed Hollow Point) projectiles. Manufactured by Lehigh Defense.
- 번역: .300 블랙아웃 TCX(Total Copper X-panding)는 사냥과 방어용으로 널리 선택되는 탄약입니다. FBI 기준을 충족하거나 초과하는 일관된 관통 성능을 갖추며, 일반적인 재킷형 할로 포인트(JHP) 탄두보다 안정적으로 우수한 확장 성능을 발휘합니다. 리하이 디펜스에서 제조합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `8a1cbce8bf9640d31750aab74a80d6ec4f2695c80e8d1b202f13bf5fbd6e98a9`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_338lapua.json` · `/6767352b148c068905b8a911/locales/en/name`
- 대상: `6767352b148c068905b8a911 Name`, 프로필 `/channels/locale/21`, 상태: `source_kept`
- 영문: .338 Lapua Magnum SP
- 번역: .338 Lapua Magnum SP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `a68877bbf5e0de894c11a1c034facb8efe4a8e277d0d99c76d3029ee05e0d788`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_338lapua.json` · `/6767352b148c068905b8a911/locales/en/shortName`
- 대상: `6767352b148c068905b8a911 ShortName`, 프로필 `/channels/locale/22`, 상태: `source_kept`
- 영문: .338 SP
- 번역: .338 SP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `bcc8628293e7ac9cde4edc3fccb4e74f9472fab40697ded47635da64ccb3a32e`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_338lapua.json` · `/6767352b148c068905b8a911/locales/en/description`
- 대상: `6767352b148c068905b8a911 Description`, 프로필 `/channels/locale/23`, 상태: `translated`
- 영문: A .338 Lapua Magnum (8.6x70mm) cartridge with a 16.2-gram lead core bullet featuring a soft point and a brass jacket, housed in a brass case. Designed primarily for hunting and long-range precision shooting, this cartridge offers exceptional stopping power and devastating terminal performance upon impact. The soft point design ensures controlled expansion, maximizing tissue damage while maintaining deep penetration. Although highly effective against unarmored and lightly armored targets, the bullet's design also increases the likelihood of ricochets when striking hard surfaces.
- 번역: 황동 탄피에 황동 피갑으로 감싼 소프트 포인트 방식의 16.2g 납심 탄두가 들어 있는 .338 Lapua Magnum(8.6x70mm) 탄약입니다. 주로 사냥과 장거리 정밀 사격을 위해 설계되었으며, 뛰어난 저지력과 강력한 착탄 효과를 발휘합니다. 소프트 포인트 구조는 제어된 확장을 유도해 깊은 관통력을 유지하면서 조직 손상을 극대화합니다. 방탄 장비가 없거나 경장갑을 착용한 표적에 매우 효과적이지만, 단단한 표면에 맞았을 때 도탄이 발생할 가능성도 높아집니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `d6d9f9f530cb1f504f97c1d2d6157e06fd1558200a86716394546910e6941ce6`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_357mag.json` · `/67670e9615726ef8b12a8388/locales/en/name`
- 대상: `67670e9615726ef8b12a8388 Name`, 프로필 `/channels/locale/18`, 상태: `source_kept`
- 영문: .357 Magnum FMJ +P+
- 번역: .357 Magnum FMJ +P+
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `71a120ac163d3528f6f2924ed1c55b53c687c25ab6568f0a55f746cc076eb5ec`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_357mag.json` · `/67670e9615726ef8b12a8388/locales/en/shortName`
- 대상: `67670e9615726ef8b12a8388 ShortName`, 프로필 `/channels/locale/19`, 상태: `source_kept`
- 영문: FMJ +P+
- 번역: FMJ +P+
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `3a9d29149cce1007f9a2b46b78e928cbed54d63a499c3a2a152b2916a0dfb479`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_357mag.json` · `/67670e9615726ef8b12a8388/locales/en/description`
- 대상: `67670e9615726ef8b12a8388 Description`, 프로필 `/channels/locale/20`, 상태: `translated`
- 영문: An American-made high-power experimental .357 Magnum revolver cartridge manufactured by Bowman Armaments.
- 번역: 보우먼 아머먼츠에서 제조한 미국산 고위력 실험용 .357 Magnum 리볼버 탄약입니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `0365242a3a0218a36725d22d24a2c787510f7d1d4ead84c6e5598d81fa744b36`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_50ae.json` · `/fc4a9f63b7be246fa0669c46/locales/en/name`
- 대상: `fc4a9f63b7be246fa0669c46 Name`, 프로필 `/channels/locale/30`, 상태: `source_kept`
- 영문: .50 AE AP
- 번역: .50 AE AP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `9cfdb07b297217a41e395f100b936b1b3dd3031fa7e7664413c77e8aad3bcf49`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_50ae.json` · `/fc4a9f63b7be246fa0669c46/locales/en/shortName`
- 대상: `fc4a9f63b7be246fa0669c46 ShortName`, 프로필 `/channels/locale/31`, 상태: `source_kept`
- 영문: AP
- 번역: AP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `b0f01ef78c5eae74cb85d8011d75c17f2ca443a654716336ccc97686e289b2e2`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_50ae.json` · `/fc4a9f63b7be246fa0669c46/locales/en/description`
- 대상: `fc4a9f63b7be246fa0669c46 Description`, 프로필 `/channels/locale/32`, 상태: `translated`
- 영문: A .50 Action Express cartridge with a 250-grain armor-piercing bullet: a hardened steel penetrator in a copper jacket, its sharp tip exposed at the nose. It gives up some of the FMJ's stopping power for far better performance against body armor, and wears the barrel faster.
- 번역: 구리 피갑 안에 경화 강철 관통자를 넣고 날카로운 끝부분을 탄두 앞쪽에 노출시킨 250그레인 철갑탄을 사용하는 .50 액션 익스프레스 탄약입니다. 일반 풀 메탈 재킷(FMJ) 탄에 비해 저지력은 다소 떨어지지만 방탄복에 대한 성능이 훨씬 뛰어나며, 총열 마모가 더 빠릅니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `2050669978bf80772d855f0514599209ab5f9cf34c05d8e3cb03d565bb2d0104`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_556x45.json` · `/67689886d281a6080adbdb51/locales/en/name`
- 대상: `67689886d281a6080adbdb51 Name`, 프로필 `/channels/locale/27`, 상태: `source_kept`
- 영문: 5.56x45mm Polymer Case
- 번역: 5.56x45mm Polymer Case
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `df411513dfedd346d2a7b5040d751bc574b7cb3e486b0f766b48682e9f666fae`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_556x45.json` · `/67689886d281a6080adbdb51/locales/en/shortName`
- 대상: `67689886d281a6080adbdb51 ShortName`, 프로필 `/channels/locale/28`, 상태: `source_kept`
- 영문: Polymer
- 번역: Polymer
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `1ef6db1a9b66289839c18bb4a9ac285cb51a958662c2f5ac7f573730e9f2e783`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_556x45.json` · `/67689886d281a6080adbdb51/locales/en/description`
- 대상: `67689886d281a6080adbdb51 Description`, 프로필 `/channels/locale/29`, 상태: `translated`
- 영문: A 5.56x45mm cartridge with a polymer case. The polymer case is lightweight and corrosion-resistant, making it an excellent choice for training and range shooting.
- 번역: 폴리머 탄피를 사용한 5.56x45mm 탄약입니다. 폴리머 탄피는 가볍고 부식에 강해 훈련 및 사격장 사격에 적합합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `aa45467aa4a767797410caf7f98b8fb4ee0fcf8deb144c4cb5923a847c77a3fc`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_762x51.json` · `/67683cf96dd721014a55c205/locales/en/name`
- 대상: `67683cf96dd721014a55c205 Name`, 프로필 `/channels/locale/24`, 상태: `source_kept`
- 영문: 7.62x51mm M118LR Match
- 번역: 7.62x51mm M118LR Match
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `aab1b707559523963dbb0f30465475d06bdb093c4ba03e61c62eff0c10600668`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_762x51.json` · `/67683cf96dd721014a55c205/locales/en/shortName`
- 대상: `67683cf96dd721014a55c205 ShortName`, 프로필 `/channels/locale/25`, 상태: `source_kept`
- 영문: M118LR Match
- 번역: M118LR Match
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `6ce541b990388bb6b98f84a8a0efd4e8590c5e4d4c074d322252386c8b89e277`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_762x51.json` · `/67683cf96dd721014a55c205/locales/en/description`
- 대상: `67683cf96dd721014a55c205 Description`, 프로필 `/channels/locale/26`, 상태: `translated`
- 영문: A 7.62x51mm cartridge with a 175-grain Boat Tail Hollow Point (BTHP) bullet in a brass case, designed for long-range precision shooting. Known for its accuracy and consistency, it excels in military sniper operations and competitive shooting.
- 번역: 황동 탄피에 175그레인 보트테일 할로 포인트(BTHP) 탄두를 장전한 7.62x51mm 탄약으로, 장거리 정밀 사격용으로 설계되었습니다. 우수한 명중 정확도와 일관된 성능으로 군용 저격 작전과 사격 경기에서 뛰어난 성능을 발휘합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `1d8258d48f4f52a2bd90c4b65e77d50b80171a7917820ed1674a22c2ec7368b3`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/675f634ff132d4b47f2c1281/locales/en/name`
- 대상: `675f634ff132d4b47f2c1281 Name`, 프로필 `/channels/locale/0`, 상태: `source_kept`
- 영문: 9x19mm Hornady Critical Defense FTX®
- 번역: 9x19mm Hornady Critical Defense FTX®
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `e0e7ed1d862394d694e498368e9725fa013e7ede8a652f5e332835a51a644887`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/675f634ff132d4b47f2c1281/locales/en/shortName`
- 대상: `675f634ff132d4b47f2c1281 ShortName`, 프로필 `/channels/locale/1`, 상태: `source_kept`
- 영문: 9mm FTX
- 번역: 9mm FTX
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `1945517ae368fdf2327e5826d26ab71d3150462640bf7e8ec7b4aac843b348bb`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/675f634ff132d4b47f2c1281/locales/en/description`
- 대상: `675f634ff132d4b47f2c1281 Description`, 프로필 `/channels/locale/2`, 상태: `translated`
- 영문: The 9x19mm Hornady Critical Defense FTX® is a popular choice for self-defense. The patented FTX® bullet design ensures reliable expansion and penetration. Manufactured by Hornady.
- 번역: 9x19mm 호너디 크리티컬 디펜스 FTX®는 호신용으로 널리 선택되는 탄약입니다. 특허받은 FTX® 탄두 설계로 안정적인 확장과 관통 성능을 제공합니다. 호너디에서 제조합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `98111a2797c92433d4cac9b4006815a8d3c012019ea33d062e07f2e725d55b85`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/6760722b169af95328139b80/locales/en/name`
- 대상: `6760722b169af95328139b80 Name`, 프로필 `/channels/locale/3`, 상태: `source_kept`
- 영문: 9x19mm Federal HST
- 번역: 9x19mm Federal HST
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `1ec73a78f093f8c6ddd40f7af440ade17e8c7a4bb79f5009f51d9c1386040af0`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/6760722b169af95328139b80/locales/en/shortName`
- 대상: `6760722b169af95328139b80 ShortName`, 프로필 `/channels/locale/4`, 상태: `source_kept`
- 영문: 9mm HST
- 번역: 9mm HST
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `eb123801397122754254eacce260a6ba9230e1f32f5fec42dd4db4e0cc03a21a`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/6760722b169af95328139b80/locales/en/description`
- 대상: `6760722b169af95328139b80 Description`, 프로필 `/channels/locale/5`, 상태: `translated`
- 영문: The 9x19mm Federal HST is a popular choice for self-defense. The HST bullet design ensures reliable expansion and penetration, while the nickel-plated cases provide reliable feeding and corrosion resistance. Manufactured by Federal.
- 번역: 9x19mm 페더럴 HST는 호신용으로 널리 선택되는 탄약입니다. HST 탄두 설계로 안정적인 확장과 관통 성능을 제공하며, 니켈 도금 탄피는 원활한 급탄과 부식 방지에 도움이 됩니다. 페더럴에서 제조합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `a6b2332ba47d4478a21226ed362e7617d39ed8c80dd066707fd71595bfff6089`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/6760a728fa36a05e723d69e7/locales/en/name`
- 대상: `6760a728fa36a05e723d69e7 Name`, 프로필 `/channels/locale/6`, 상태: `source_kept`
- 영문: 9x19mm Soft Point (SP)
- 번역: 9x19mm Soft Point (SP)
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `f20e9a673099529d70f8c2179bc9411a1ad2872b98b9ee1905907a3177e2b763`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/6760a728fa36a05e723d69e7/locales/en/shortName`
- 대상: `6760a728fa36a05e723d69e7 ShortName`, 프로필 `/channels/locale/7`, 상태: `source_kept`
- 영문: 9x19mm SP
- 번역: 9x19mm SP
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `807f61f15bb339b32c5b8b2e5750a7d02f84b0ac7c64ccde442d027c9d743e31`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/6760a728fa36a05e723d69e7/locales/en/description`
- 대상: `6760a728fa36a05e723d69e7 Description`, 프로필 `/channels/locale/8`, 상태: `translated`
- 영문: The 9x19mm Soft Point (SP) is a popular choice for self-defense. The soft point bullet design ensures reliable expansion and penetration.
- 번역: 9x19mm 소프트 포인트(SP)는 호신용으로 널리 선택되는 탄약입니다. 납이 노출된 소프트 포인트 탄두 설계로 안정적인 확장과 관통 성능을 제공합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `8af9181d3115166579e3637b491d7128d6073485f538719b5c929bc095ceea1f`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/67606fd205e98fee67b22293/locales/en/name`
- 대상: `67606fd205e98fee67b22293 Name`, 프로필 `/channels/locale/9`, 상태: `source_kept`
- 영문: 9x19mm Tula
- 번역: 9x19mm Tula
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `d9d0488239c4782458df020c7ca3c01d5de2c2e37163245e1c8f350266e12cea`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/67606fd205e98fee67b22293/locales/en/shortName`
- 대상: `67606fd205e98fee67b22293 ShortName`, 프로필 `/channels/locale/10`, 상태: `source_kept`
- 영문: 9mm Steel
- 번역: 9mm Steel
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `5e2f3cc4086b54fcbe022b7e30692d6e266009db36549c10fc578af5a50d2b82`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_9x19.json` · `/67606fd205e98fee67b22293/locales/en/description`
- 대상: `67606fd205e98fee67b22293 Description`, 프로필 `/channels/locale/11`, 상태: `translated`
- 영문: The 9x19mm Tula steel case ammunition is a popular choice for range training. The steel cases are coated with a polymer layer to ensure "reliable" feeding and extraction. Manufactured by Tula.
- 번역: 9x19mm 툴라 강철 탄피 탄약은 사격장 훈련에 널리 사용됩니다. 강철 탄피에는 급탄과 탄피 배출의 "안정성"을 확보하기 위한 폴리머 코팅이 적용되어 있습니다. 툴라에서 제조합니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `f86944950745ad8cc9fc6fbbd0e1d21a7511694d8cd674dcfbba595ae053c2ec`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_boxes_556x45.json` · `/6760ad706c5e0d271ce34f5a/locales/en/name`
- 대상: `6760ad706c5e0d271ce34f5a Name`, 프로필 `/channels/locale/54`, 상태: `translated`
- 영문: 5.56x45mm M855 Ammo Can (420 pcs)
- 번역: 5.56x45mm M855 탄약 팩 (420발)
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `c72f73d23e95c812d65dcacfe105eabbb226f0209f3c5bd24c285735007b06eb`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_boxes_556x45.json` · `/6760ad706c5e0d271ce34f5a/locales/en/shortName`
- 대상: `6760ad706c5e0d271ce34f5a ShortName`, 프로필 `/channels/locale/55`, 상태: `source_kept`
- 영문: M855 Ammo Can
- 번역: M855 Ammo Can
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `7ad4009c6c584032f2c87b126d408a399e6ad6ae4f0afc9acf2a47428de60585`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_boxes_556x45.json` · `/6760ad706c5e0d271ce34f5a/locales/en/description`
- 대상: `6760ad706c5e0d271ce34f5a Description`, 프로필 `/channels/locale/56`, 상태: `translated`
- 영문: The 5.56x45mm M855 Ammo Can contains 420 rounds of 5.56x45mm M855 ammunition. The ammo is packed in a durable steel ammo can for long-term storage.
- 번역: 5.56x45mm M855 탄약 420발이 들어 있는 탄약 팩입니다. 장기 보관에 적합한 내구성 높은 강철 탄약통에 포장되어 있습니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `a43b74f4632d1ab3b19fd0b2ec55d39fb43a404366297f2ce477e1e7ca4b06e8`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_boxes_556x45.json` · `/6766bb770e1c2aa50294916f/locales/en/name`
- 대상: `6766bb770e1c2aa50294916f Name`, 프로필 `/channels/locale/57`, 상태: `translated`
- 영문: 5.56x45mm M855 Ammo Box (1200 pcs)
- 번역: 5.56x45mm M855 탄약 팩 (1200발)
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `94e6301a6db50b6623ab935471d8edbad4b6a831e98eb3af51fb7a74e7fa95b8`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_boxes_556x45.json` · `/6766bb770e1c2aa50294916f/locales/en/shortName`
- 대상: `6766bb770e1c2aa50294916f ShortName`, 프로필 `/channels/locale/58`, 상태: `source_kept`
- 영문: M855 Ammo Box
- 번역: M855 Ammo Box
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

### CANDIDATE `a6e4f39074886f053a01b8f745321c4bd4876689b91b199110005315ca7dba28`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_boxes_556x45.json` · `/6766bb770e1c2aa50294916f/locales/en/description`
- 대상: `6766bb770e1c2aa50294916f Description`, 프로필 `/channels/locale/59`, 상태: `translated`
- 영문: The 5.56x45mm M855 Ammo Box contains 1200 rounds of 5.56x45mm M855 ammunition. The ammo is packed in a durable wooden ammo box for long-term storage.
- 번역: 5.56x45mm M855 탄약 1,200발이 들어 있는 탄약 팩입니다. 장기 보관에 적합한 튼튼한 나무 탄약 상자에 포장되어 있습니다.
- 검토: 탄약 이름/단축명 보존 또는 탄약 팩 명명 순서 확인; Description은 원문 수치·물성·제조사·문장 의미 직접 대조. 정적 근거이며 인게임 검증 아님.

