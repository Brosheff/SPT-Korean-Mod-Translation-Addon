# Lots of Ammo 2.0.0 R004 — 일반 탄약 16종 원문·번역 개별 감사

## 조사 기준
- 원본 등록: `Server/LotsOfAmmoLoader.cs`의 `CreateCustomItems(assembly)` → `Server/db/CustomItems/*.json`의 `locales.en.name/shortName/description`.
- 번역 데이터: `translations/Lots of Ammo.json`의 `locale`. 동일 ID가 아닌 MSGA 공유 탄약은 R005로 유지.
- 형식: 탄약 `Name`, `ShortName`은 원문 유지하며 설명은 원문의 탄두 구성·관통 특성·제조사·중량을 존댓말로 번역.
- 실제 WTT 최종 병합/인게임 출력은 실행 환경 부재로 미확인. 이하 행은 소스 직접 대조 및 의미 검수 기록.

## ammo_10x25.json

### 10mm Auto FMJ (`e8f5463abdd2b4543ad8d06b`)

- 원문 이름: `10mm Auto FMJ` — 원문 유지
- 원문 단축명: `FMJ` — 원문 유지
- 원문 설명: The 10mm Auto (10x25mm) was developed in the early 1980s around Jeff Cooper's idea of a flat-shooting, hard-hitting service pistol cartridge, and at full power it is one of the strongest rounds a standard-size pistol can fire. This Sellier & Bellot load carries a 180-grain full metal jacket flat-nose bullet: the plain all-round option of the caliber.
- 번역 설명: 10mm Auto(10x25mm)는 1980년대 초 제프 쿠퍼가 구상한 탄도가 평탄하고 타격력이 강한 제식 권총 탄약을 바탕으로 개발되었습니다. 최대 장약으로 장전하면 일반 크기의 권총에서 발사할 수 있는 탄약 중에서도 손꼽히게 강력합니다. 셀리에 & 벨로트의 이 탄약에는 180그레인 평두형 풀 메탈 재킷(FMJ) 탄두가 사용되며, 해당 구경에서 두루 사용할 수 있는 기본형 탄약입니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `e8f5463abdd2b4543ad8d06b Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### 10mm Auto XTP JHP (`56379d5cf94c8205b6310193`)

- 원문 이름: `10mm Auto XTP JHP` — 원문 유지
- 원문 단축명: `XTP` — 원문 유지
- 원문 설명: The 10mm Auto (10x25mm) was developed in the early 1980s around Jeff Cooper's idea of a flat-shooting, hard-hitting service pistol cartridge, and at full power it is one of the strongest rounds a standard-size pistol can fire. Hornady's Custom load with the 180-grain XTP jacketed hollow point at full 10mm velocity: controlled expansion and a very heavy hit on unprotected targets, stopped by almost any armor.
- 번역 설명: 10mm Auto(10x25mm)는 1980년대 초 제프 쿠퍼가 구상한 탄도가 평탄하고 타격력이 강한 제식 권총 탄약을 바탕으로 개발되었습니다. 최대 장약으로 장전하면 일반 크기의 권총에서 발사할 수 있는 탄약 중에서도 손꼽히게 강력합니다. 호너디 커스텀 탄약은 180그레인 XTP 재킷형 할로 포인트(JHP) 탄두를 10mm Auto의 최대 출력 속도로 발사합니다. 통제된 확장과 비방호 표적에 대한 매우 강한 타격력을 제공하지만, 거의 모든 방탄 장비에 저지됩니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `56379d5cf94c8205b6310193 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### 10mm Auto Xtreme Penetrator (`2cd7fe765b5c4c3d0c658dc0`)

- 원문 이름: `10mm Auto Xtreme Penetrator` — 원문 유지
- 원문 단축명: `XP` — 원문 유지
- 원문 설명: The 10mm Auto (10x25mm) was developed in the early 1980s around Jeff Cooper's idea of a flat-shooting, hard-hitting service pistol cartridge, and at full power it is one of the strongest rounds a standard-size pistol can fire. Underwood's load with the 140-grain Lehigh Defense Xtreme Penetrator in a nickel-plated case: a lead-free, solid copper bullet whose cross-shaped nose does not expand. The four scoops throw fluid sideways and the bullet keeps all of its weight, driving deep through barriers and soft armor.
- 번역 설명: 10mm Auto(10x25mm)는 1980년대 초 제프 쿠퍼가 구상한 탄도가 평탄하고 타격력이 강한 제식 권총 탄약을 바탕으로 개발되었습니다. 최대 장약으로 장전하면 일반 크기의 권총에서 발사할 수 있는 탄약 중에서도 손꼽히게 강력합니다. 언더우드의 이 탄약은 니켈 도금 탄피에 140그레인 리하이 디펜스 익스트림 페네트레이터 탄두를 사용합니다. 탄두는 납을 사용하지 않은 일체형 구리 구조이며, 십자형 탄두 앞부분은 확장되지 않습니다. 앞부분의 홈 4개가 유체를 옆으로 밀어내며, 탄두는 중량을 모두 유지한 채 장애물과 연질 방탄 장비를 깊이 관통합니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `2cd7fe765b5c4c3d0c658dc0 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### 10mm Auto AP (`e3f78a76321aaa8a7523cd92`)

- 원문 이름: `10mm Auto AP` — 원문 유지
- 원문 단축명: `AP` — 원문 유지
- 원문 설명: The 10mm Auto (10x25mm) was developed in the early 1980s around Jeff Cooper's idea of a flat-shooting, hard-hitting service pistol cartridge, and at full power it is one of the strongest rounds a standard-size pistol can fire. An armor-piercing load built on Starline brass: a sharp hardened steel cone stands out of a short copper jacket. It gives up stopping power for penetration and is hard on the barrel.
- 번역 설명: 10mm Auto(10x25mm)는 1980년대 초 제프 쿠퍼가 구상한 탄도가 평탄하고 타격력이 강한 제식 권총 탄약을 바탕으로 개발되었습니다. 최대 장약으로 장전하면 일반 크기의 권총에서 발사할 수 있는 탄약 중에서도 손꼽히게 강력합니다. 스타라인 황동 탄피를 사용한 철갑탄(AP)으로, 짧은 구리 피갑 밖으로 뾰족한 경화 강철 원뿔형 관통자가 돌출되어 있습니다. 저지력을 희생하는 대신 관통력을 높였으며, 총열에 큰 부담을 줍니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `e3f78a76321aaa8a7523cd92 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

## ammo_1163x40.json

### .458 SOCOM FMJ (`8db573eed8c91a46b9bed038`)

- 원문 이름: `.458 SOCOM FMJ` — 원문 유지
- 원문 단축명: `FMJ` — 원문 유지
- 원문 설명: The .458 SOCOM (11.63x40mm) is a big-bore cartridge developed by Teppo Jutsu in 2000 for the AR-15, with US special operations in mind: a rebated-rim case that feeds single-stack from standard magazines and fires heavy .458 bullets. Underwood's load with a 350-grain full metal jacket flat-nose bullet: the all-round option, with a heavy hit and modest penetration.
- 번역 설명: .458 SOCOM(11.63x40mm)은 미국 특수작전 부대의 사용을 염두에 두고 테포 주쓰가 2000년에 AR-15용으로 개발한 대구경 탄약입니다. 림이 몸통보다 좁은 탄피를 사용하며, 일반 탄창에서 단열로 급탄하고 무거운 .458 구경 탄두를 발사합니다. 언더우드의 이 탄약은 350그레인 평두형 풀 메탈 재킷(FMJ) 탄두를 사용합니다. 타격력은 강하지만 관통력은 비교적 평범한 범용 탄약입니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `8db573eed8c91a46b9bed038 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .458 SOCOM HP (`a11c63c7684f4ab34ce64a6c`)

- 원문 이름: `.458 SOCOM HP` — 원문 유지
- 원문 단축명: `HP` — 원문 유지
- 원문 설명: The .458 SOCOM (11.63x40mm) is a big-bore cartridge developed by Teppo Jutsu in 2000 for the AR-15, with US special operations in mind: a rebated-rim case that feeds single-stack from standard magazines and fires heavy .458 bullets. Underwood's load with a 300-grain Hornady jacketed hollow point: it opens up violently in unprotected targets and is stopped by almost any armor.
- 번역 설명: .458 SOCOM(11.63x40mm)은 미국 특수작전 부대의 사용을 염두에 두고 테포 주쓰가 2000년에 AR-15용으로 개발한 대구경 탄약입니다. 림이 몸통보다 좁은 탄피를 사용하며, 일반 탄창에서 단열로 급탄하고 무거운 .458 구경 탄두를 발사합니다. 언더우드의 이 탄약에는 300그레인 호너디 재킷형 할로 포인트(JHP) 탄두가 사용됩니다. 방호 장비가 없는 표적에서는 크게 확장되지만, 거의 모든 방탄 장비에 저지됩니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `a11c63c7684f4ab34ce64a6c Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .458 SOCOM SP (`2aafbab46b6f3d4f3af86059`)

- 원문 이름: `.458 SOCOM SP` — 원문 유지
- 원문 단축명: `SP` — 원문 유지
- 원문 설명: The .458 SOCOM (11.63x40mm) is a big-bore cartridge developed by Teppo Jutsu in 2000 for the AR-15, with US special operations in mind: a rebated-rim case that feeds single-stack from standard magazines and fires heavy .458 bullets. Wilson Combat's load with the 350-grain Hornady soft point: the exposed lead tip gives controlled expansion, with more penetration than the hollow point.
- 번역 설명: .458 SOCOM(11.63x40mm)은 미국 특수작전 부대의 사용을 염두에 두고 테포 주쓰가 2000년에 AR-15용으로 개발한 대구경 탄약입니다. 림이 몸통보다 좁은 탄피를 사용하며, 일반 탄창에서 단열로 급탄하고 무거운 .458 구경 탄두를 발사합니다. 윌슨 컴뱃의 이 탄약에는 350그레인 호너디 소프트 포인트(SP) 탄두가 사용됩니다. 노출된 납 탄두 끝부분은 통제된 확장을 유도하며, 할로 포인트 탄두보다 관통력이 높습니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `2aafbab46b6f3d4f3af86059 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .458 SOCOM MFX (`8e786e929266b687d3d128fc`)

- 원문 이름: `.458 SOCOM MFX` — 원문 유지
- 원문 단축명: `MFX` — 원문 유지
- 원문 설명: The .458 SOCOM (11.63x40mm) is a big-bore cartridge developed by Teppo Jutsu in 2000 for the AR-15, with US special operations in mind: a rebated-rim case that feeds single-stack from standard magazines and fires heavy .458 bullets. Wilson Combat's load with the 250-grain Hornady MonoFlex: a lead-free copper alloy bullet with a polymer tip that holds together and keeps about 95% of its weight. The lightest .458 load, with a flatter trajectory and better accuracy.
- 번역 설명: .458 SOCOM(11.63x40mm)은 미국 특수작전 부대의 사용을 염두에 두고 테포 주쓰가 2000년에 AR-15용으로 개발한 대구경 탄약입니다. 림이 몸통보다 좁은 탄피를 사용하며, 일반 탄창에서 단열로 급탄하고 무거운 .458 구경 탄두를 발사합니다. 윌슨 컴뱃의 이 탄약에는 250그레인 호너디 모노플렉스(MonoFlex) 탄두가 사용됩니다. 납을 사용하지 않은 구리 합금 탄두에 폴리머 팁을 적용해 형태를 유지하며, 원래 중량의 약 95%를 보존합니다. .458 구경 탄종 중 가장 가벼운 탄약으로, 탄도가 더 평탄하고 명중률이 높습니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `8e786e929266b687d3d128fc Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .458 SOCOM Controlled Fracturing (`05ab1a70728b08fb84aa00fd`)

- 원문 이름: `.458 SOCOM Controlled Fracturing` — 원문 유지
- 원문 단축명: `CF` — 원문 유지
- 원문 설명: The .458 SOCOM (11.63x40mm) is a big-bore cartridge developed by Teppo Jutsu in 2000 for the AR-15, with US special operations in mind: a rebated-rim case that feeds single-stack from standard magazines and fires heavy .458 bullets. Wilson Combat's load with the 300-grain Lehigh Defense Controlled Fracturing bullet: the nose breaks into fragments at a set depth while the solid base keeps going, for a wide wound in unprotected targets.
- 번역 설명: .458 SOCOM(11.63x40mm)은 미국 특수작전 부대의 사용을 염두에 두고 테포 주쓰가 2000년에 AR-15용으로 개발한 대구경 탄약입니다. 림이 몸통보다 좁은 탄피를 사용하며, 일반 탄창에서 단열로 급탄하고 무거운 .458 구경 탄두를 발사합니다. 윌슨 컴뱃의 이 탄약에는 300그레인 리하이 디펜스 컨트롤드 프랙처링(Controlled Fracturing) 탄두가 사용됩니다. 정해진 깊이에서 탄두 앞부분이 파편으로 분리되고 단단한 후방부는 계속 관통하여, 방호 장비가 없는 표적에 넓은 상처를 남깁니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `05ab1a70728b08fb84aa00fd Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .458 SOCOM Xtreme Penetrator (`c5c8f1df6359264c06c380d4`)

- 원문 이름: `.458 SOCOM Xtreme Penetrator` — 원문 유지
- 원문 단축명: `XP` — 원문 유지
- 원문 설명: The .458 SOCOM (11.63x40mm) is a big-bore cartridge developed by Teppo Jutsu in 2000 for the AR-15, with US special operations in mind: a rebated-rim case that feeds single-stack from standard magazines and fires heavy .458 bullets. Underwood's load with the 302-grain Lehigh Defense Xtreme Penetrator: a lead-free, solid copper monolithic bullet. Instead of expanding, the flutes of its nose throw fluid jets sideways, cutting a wide wound channel while the bullet keeps all of its weight and keeps driving deep.
- 번역 설명: .458 SOCOM(11.63x40mm)은 미국 특수작전 부대의 사용을 염두에 두고 테포 주쓰가 2000년에 AR-15용으로 개발한 대구경 탄약입니다. 림이 몸통보다 좁은 탄피를 사용하며, 일반 탄창에서 단열로 급탄하고 무거운 .458 구경 탄두를 발사합니다. 언더우드의 이 탄약에는 납을 사용하지 않은 302그레인 리하이 디펜스 익스트림 페네트레이터 일체형 구리 탄두가 사용됩니다. 탄두는 확장되는 대신 앞부분의 홈을 통해 유체를 옆으로 분출하여 넓은 상처 통로를 만들며, 중량을 모두 유지한 채 깊이 관통합니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `c5c8f1df6359264c06c380d4 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

## ammo_1163x53r.json

### .45-70 Govt Core-Lokt SP (`a2706c278469074839aad6b0`)

- 원문 이름: `.45-70 Govt Core-Lokt SP` — 원문 유지
- 원문 단축명: `SP` — 원문 유지
- 원문 설명: The .45-70 Government (11.63x53mmR) is a black powder cartridge adopted by the US Army in 1873 for the Springfield "Trapdoor" rifle, still loaded today with smokeless powder for hunting heavy game. Remington's Core-Lokt load with a 405-grain soft point bullet: the classic hunting round, with controlled expansion and a heavy, slow hit.
- 번역 설명: .45-70 거버먼트(11.63x53mmR)는 1873년 미 육군이 스프링필드 "트랩도어" 소총용으로 채택한 흑색화약 탄약입니다. 오늘날에도 대형 수렵 동물을 사냥할 때 무연화약을 장전해 사용합니다. 레밍턴의 코어-록트(Core-Lokt) 탄약에는 405그레인 소프트 포인트(SP) 탄두가 사용됩니다. 확장이 통제되며 무겁고 느린 타격을 가하는 고전적인 수렵용 탄약입니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `a2706c278469074839aad6b0 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .45-70 Govt FTX (`9d192e1e08e9cdec89c586b4`)

- 원문 이름: `.45-70 Govt FTX` — 원문 유지
- 원문 단축명: `FTX` — 원문 유지
- 원문 설명: The .45-70 Government (11.63x53mmR) is a black powder cartridge adopted by the US Army in 1873 for the Springfield "Trapdoor" rifle, still loaded today with smokeless powder for hunting heavy game. Hornady's LEVERevolution load with a 325-grain FTX bullet: a polymer tip and a flatter trajectory, built for lever-action rifles with tubular magazines.
- 번역 설명: .45-70 거버먼트(11.63x53mmR)는 1873년 미 육군이 스프링필드 "트랩도어" 소총용으로 채택한 흑색화약 탄약입니다. 오늘날에도 대형 수렵 동물을 사냥할 때 무연화약을 장전해 사용합니다. 호너디의 레버레볼루션(LEVERevolution) 탄약에는 325그레인 FTX 탄두가 사용됩니다. 폴리머 팁을 채택해 탄도가 더 평탄하며, 관형 탄창을 사용하는 레버액션 소총용으로 제작되었습니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `9d192e1e08e9cdec89c586b4 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .45-70 Govt JHP (`b95bf5b62d684bc1a5666f54`)

- 원문 이름: `.45-70 Govt JHP` — 원문 유지
- 원문 단축명: `JHP` — 원문 유지
- 원문 설명: The .45-70 Government (11.63x53mmR) is a black powder cartridge adopted by the US Army in 1873 for the Springfield "Trapdoor" rifle, still loaded today with smokeless powder for hunting heavy game. Underwood's load with a 300-grain Hornady jacketed hollow point: the lightest of the line and one of the fastest, it opens up violently in unprotected targets and is stopped by almost any armor.
- 번역 설명: .45-70 거버먼트(11.63x53mmR)는 1873년 미 육군이 스프링필드 "트랩도어" 소총용으로 채택한 흑색화약 탄약입니다. 오늘날에도 대형 수렵 동물을 사냥할 때 무연화약을 장전해 사용합니다. 언더우드의 이 탄약에는 300그레인 호너디 재킷형 할로 포인트(JHP) 탄두가 사용됩니다. 이 계열에서 가장 가벼우면서도 가장 빠른 축에 속하며, 방호 장비가 없는 표적에서 격렬하게 확장되지만 거의 모든 방탄 장비에 저지됩니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `b95bf5b62d684bc1a5666f54 Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .45-70 Govt Hard Cast (`1a1ce7b91d8f4d47e299b78a`)

- 원문 이름: `.45-70 Govt Hard Cast` — 원문 유지
- 원문 단축명: `HC` — 원문 유지
- 원문 설명: The .45-70 Government (11.63x53mmR) is a black powder cartridge adopted by the US Army in 1873 for the Springfield "Trapdoor" rifle, still loaded today with smokeless powder for hunting heavy game. Buffalo Bore's load with a 430-grain hard cast lead LBT-LFN bullet: it does not expand and pushes deep through heavy bone and thick hide, with a strong recoil.
- 번역 설명: .45-70 거버먼트(11.63x53mmR)는 1873년 미 육군이 스프링필드 "트랩도어" 소총용으로 채택한 흑색화약 탄약입니다. 오늘날에도 대형 수렵 동물을 사냥할 때 무연화약을 장전해 사용합니다. 버펄로 보어의 이 탄약에는 430그레인 경질 주조 납제 LBT-LFN 탄두가 사용됩니다. 탄두는 확장되지 않고 굵은 뼈와 두꺼운 가죽을 깊이 관통하지만, 반동이 강합니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `1a1ce7b91d8f4d47e299b78a Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .45-70 Govt Xtreme Penetrator (`8d02a933231150ef18c66c1b`)

- 원문 이름: `.45-70 Govt Xtreme Penetrator` — 원문 유지
- 원문 단축명: `XP` — 원문 유지
- 원문 설명: The .45-70 Government (11.63x53mmR) is a black powder cartridge adopted by the US Army in 1873 for the Springfield "Trapdoor" rifle, still loaded today with smokeless powder for hunting heavy game. Underwood's load with the 305-grain Lehigh Defense Xtreme Penetrator: a solid copper monolithic bullet that does not expand and keeps all of its weight, for deep penetration without a steel core.
- 번역 설명: .45-70 거버먼트(11.63x53mmR)는 1873년 미 육군이 스프링필드 "트랩도어" 소총용으로 채택한 흑색화약 탄약입니다. 오늘날에도 대형 수렵 동물을 사냥할 때 무연화약을 장전해 사용합니다. 언더우드의 이 탄약에는 305그레인 리하이 디펜스 익스트림 페네트레이터 탄두가 사용됩니다. 강철 관통심 없이도 깊이 관통하도록 설계된 확장되지 않는 일체형 구리 탄두이며, 중량을 모두 유지합니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `8d02a933231150ef18c66c1b Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.

### .45-70 Govt AP (`4c22baa7918ff03793b0a92f`)

- 원문 이름: `.45-70 Govt AP` — 원문 유지
- 원문 단축명: `AP` — 원문 유지
- 원문 설명: The .45-70 Government (11.63x53mmR) is a black powder cartridge adopted by the US Army in 1873 for the Springfield "Trapdoor" rifle, still loaded today with smokeless powder for hunting heavy game. A special hot load made for the mod: a 350-grain bullet with a copper jacket and an exposed hardened steel penetrator, over a powder charge well above factory pressure. It defeats heavy armor, but the recoil is brutal and it punishes the barrel and the action.
- 번역 설명: .45-70 거버먼트(11.63x53mmR)는 1873년 미 육군이 스프링필드 "트랩도어" 소총용으로 채택한 흑색화약 탄약입니다. 오늘날에도 대형 수렵 동물을 사냥할 때 무연화약을 장전해 사용합니다. 이 모드를 위해 특별히 제작한 고압 장약 탄약으로, 공장 생산 탄약의 약실 압력을 크게 초과하는 화약을 장전했습니다. 350그레인 탄두에는 구리 피갑과 외부에 노출된 경화 강철 관통자가 사용됩니다. 두꺼운 방탄 장비도 관통하지만 반동이 매우 강하고 총열과 작동 기구에 큰 부담을 줍니다.
- 판정: `Name`, `ShortName` 원문 유지, `Description` 의미 검수·한국어 설명 작성. 키는 `4c22baa7918ff03793b0a92f Name/ShortName/Description`; 소비자는 WTT 아이템 글로벌 로케일.


## schema 2 후보 ID — 본문 원문·각 키 매핑

- CANDIDATE `e7f2d9e4316aab885f5a8b535fe3fcf85c226d5f480482a0969255e88e2b3fb6` — `e8f5463abdd2b4543ad8d06b Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/e8f5463abdd2b4543ad8d06b/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `4f5ea78309aa4430a01c692850c2a0a301ca7e7a026aa2cb78de8a2f4b6e9f35` — `e8f5463abdd2b4543ad8d06b ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/e8f5463abdd2b4543ad8d06b/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `6a579958d3a22eda9d1dc215d32d20cc02fb35d352849b9c41eecaa6db6c2685` — `e8f5463abdd2b4543ad8d06b Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/e8f5463abdd2b4543ad8d06b/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `95f1657a33f684a23e3086471471f777f5577e91049fa07add067720f65d6578` — `56379d5cf94c8205b6310193 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/56379d5cf94c8205b6310193/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `fb2e36e017488ffd8444ed635bd974db0b6d3deaac65f831b5bd855b17f28124` — `56379d5cf94c8205b6310193 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/56379d5cf94c8205b6310193/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `89d15454dfad7e1d993e95a87b221d9f300577fc78a616e63819916fb92d5bec` — `56379d5cf94c8205b6310193 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/56379d5cf94c8205b6310193/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `51316e943830d916c86cbb874c9fd2a8813beb35092b4295da022937dd830b7b` — `2cd7fe765b5c4c3d0c658dc0 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/2cd7fe765b5c4c3d0c658dc0/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `41466153eab304cddcf1001ee27d22440d3ea75084754c964af3f18195182934` — `2cd7fe765b5c4c3d0c658dc0 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/2cd7fe765b5c4c3d0c658dc0/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `b1620aef3c554cb6d4dee951f221308e50e1c00ef292ef7e851ceb772d278d96` — `2cd7fe765b5c4c3d0c658dc0 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/2cd7fe765b5c4c3d0c658dc0/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `a0d299f33cb036cc543f4ee37f671e6f771239914ca8391ea35fe7b1f564cc8b` — `e3f78a76321aaa8a7523cd92 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/e3f78a76321aaa8a7523cd92/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `46c900236f38a6a7a6f9e3e065b48ab7a09b59cb065e29c914ca660c765193d5` — `e3f78a76321aaa8a7523cd92 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/e3f78a76321aaa8a7523cd92/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `5a0d07504e9ce32206218b04d66158baec813bafe555ec570e0051022849db3d` — `e3f78a76321aaa8a7523cd92 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_10x25.json` `/e3f78a76321aaa8a7523cd92/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `bf92c70287850f2083334330b2324cb4d9660d15ec7785372e1aa382aa224d63` — `8db573eed8c91a46b9bed038 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/8db573eed8c91a46b9bed038/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `0e901dc56b072ab675cbf9c7d9560d4705a6612cec3acf67eba19c5a206b3a68` — `8db573eed8c91a46b9bed038 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/8db573eed8c91a46b9bed038/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `f800a025a5d3a6636604892718a87f731abfca1773e322d0a25e15a75a35a31c` — `8db573eed8c91a46b9bed038 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/8db573eed8c91a46b9bed038/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `4f64f2d6d902ee34bb7ee9c2d40d54780b70fb7af28219deb7e9995d96595fbc` — `a11c63c7684f4ab34ce64a6c Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/a11c63c7684f4ab34ce64a6c/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `1fa344b43dfdde0de667fc43d202b7c845f5626984aca8a4306e4f5a6dde15be` — `a11c63c7684f4ab34ce64a6c ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/a11c63c7684f4ab34ce64a6c/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `042e558ac1bad00077c8ca137e664375036d775ee98d70a2608f72037462bd50` — `a11c63c7684f4ab34ce64a6c Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/a11c63c7684f4ab34ce64a6c/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `28b77821a4f1129501abf6c7e723fac6d053e85046f14adc48807b20ac2666ce` — `2aafbab46b6f3d4f3af86059 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/2aafbab46b6f3d4f3af86059/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `7fc7360e21e1623ed4ec6cf5af932f20aeb0166e4288550641ae543540d45866` — `2aafbab46b6f3d4f3af86059 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/2aafbab46b6f3d4f3af86059/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `3dfe04c74730bc2dd30888f6fb6863e10fd3acf327d754fade0518ece1c0318a` — `2aafbab46b6f3d4f3af86059 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/2aafbab46b6f3d4f3af86059/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `25028d31b165d0ac8ce78c6419474bc1e53de971192f2b8b899882a2249a8cb8` — `8e786e929266b687d3d128fc Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/8e786e929266b687d3d128fc/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `4f5606e69fa677a5e5544503f443977f4519d587df62e28c14e24c1ab19af0f2` — `8e786e929266b687d3d128fc ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/8e786e929266b687d3d128fc/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `26fad048ef09e9eb3109a407406f3036453f99a3c92ed47f6458d9592e785009` — `8e786e929266b687d3d128fc Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/8e786e929266b687d3d128fc/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `84d0ce5ad86c55e73158d84a0c013b211b4d7762f2644cdd90fe50b6937f24b6` — `05ab1a70728b08fb84aa00fd Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/05ab1a70728b08fb84aa00fd/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `dd295b0531063fa3367dd0635d67081766c106c9e0c61932e7137acb4d64bb80` — `05ab1a70728b08fb84aa00fd ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/05ab1a70728b08fb84aa00fd/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `d5c2c9c5e32e6b46351746f047aedda127aafaf51e01d34696ccb4c7254dcc73` — `05ab1a70728b08fb84aa00fd Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/05ab1a70728b08fb84aa00fd/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `d3cf2b739a134a38dd2d34bb26117a36e8e827dcc2940296983bc10b7ecd5040` — `c5c8f1df6359264c06c380d4 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/c5c8f1df6359264c06c380d4/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `a18b378f2d53207f03e7de64df6977bec6c3747ffb0fb5abd3435bf63765e9af` — `c5c8f1df6359264c06c380d4 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/c5c8f1df6359264c06c380d4/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `e48b6a4e603c5518c5cd244cf0e849c08b7f27e001d05bfcae4ca9cf01540ed1` — `c5c8f1df6359264c06c380d4 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x40.json` `/c5c8f1df6359264c06c380d4/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `439b9bfa298317baf18240e51a3f2abfd2ebe28394adb8b97ea713cc5d1bd883` — `a2706c278469074839aad6b0 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/a2706c278469074839aad6b0/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `cb7a72cc12397c622cae914f648d782310bdd6a04f8ee50a7debd9e2c0ad2107` — `a2706c278469074839aad6b0 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/a2706c278469074839aad6b0/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `e90e0f13b1649df0e84bbd9ef4fb36fbabe67d749720c544fc8853d78d39b141` — `a2706c278469074839aad6b0 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/a2706c278469074839aad6b0/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `e4c2194b9f31e8371b7fa2094187fddcb435b388061c75f463fbd62da5ce2e2f` — `9d192e1e08e9cdec89c586b4 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/9d192e1e08e9cdec89c586b4/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `067338a5233ac3df2ecb486e7d1c659796245e5639db2085d6a78fb9d403adbb` — `9d192e1e08e9cdec89c586b4 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/9d192e1e08e9cdec89c586b4/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `e4ac0ab3ceab99d0bd4d85e7f2b73398968fdbcc6f5db0dc409e26fd083490c4` — `9d192e1e08e9cdec89c586b4 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/9d192e1e08e9cdec89c586b4/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `fea31e15c67c0157e91eef565160a19a7df9e3ca3c5013bf8d1795389c183aa9` — `b95bf5b62d684bc1a5666f54 Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/b95bf5b62d684bc1a5666f54/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `40269f53621835230ef6e74c8768b5e72e2f2ab273a0cfc3da605cc6efaad694` — `b95bf5b62d684bc1a5666f54 ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/b95bf5b62d684bc1a5666f54/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `2e8ae6c4434fa4c0b90be9577cad198fb9a5abc869c12207d47bca9497615ced` — `b95bf5b62d684bc1a5666f54 Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/b95bf5b62d684bc1a5666f54/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `2e4499c9806d5b0f02ac52bb3c84ad140f8c58da189b8ba5c05518860ac22a5b` — `1a1ce7b91d8f4d47e299b78a Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/1a1ce7b91d8f4d47e299b78a/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `ca3764fdf31eac3caca7bc01297d2abe8240566b36b1c48dc740a076d1a14ce5` — `1a1ce7b91d8f4d47e299b78a ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/1a1ce7b91d8f4d47e299b78a/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `2dffc6e46f75058edbaeb845fde16c686353dcf08cf2a80029cb01b2d6e5ab0d` — `1a1ce7b91d8f4d47e299b78a Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/1a1ce7b91d8f4d47e299b78a/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `9438823ebed2438902612a4707bca51505fa07f3466c8ec2c83779fe2af22230` — `8d02a933231150ef18c66c1b Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/8d02a933231150ef18c66c1b/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `2c1230cba3098b6e28662de8c3f16c00c515ed9ffa63f3e601ab4d8004fd2932` — `8d02a933231150ef18c66c1b ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/8d02a933231150ef18c66c1b/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `47c2f6cbf91e3159bff77ed79cb75fd246fcc4cd1e4014461b396cdf16b0d953` — `8d02a933231150ef18c66c1b Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/8d02a933231150ef18c66c1b/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `ba0cc949214e2bacd0bccf78bba7b77ac76737e86525fcd290bd61e8ba0851c3` — `4c22baa7918ff03793b0a92f Name` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/4c22baa7918ff03793b0a92f/locales/en/name`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `050e05bf0c8a984bd49512f384d49d39f0c8646ddd016d41994700b54a64953f` — `4c22baa7918ff03793b0a92f ShortName` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/4c22baa7918ff03793b0a92f/locales/en/shortName`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
- CANDIDATE `996a802a45d3486d99353c4d924012e60b36b1004b2f4d43005bb69a70ea63c6` — `4c22baa7918ff03793b0a92f Description` ← `Lots-of-Ammo-2.0.0/Server/db/CustomItems/ammo_1163x53r.json` `/4c22baa7918ff03793b0a92f/locales/en/description`. 로케일 필드 확인, 원문 일치, 의미 검수 근거는 위의 해당 아이템 항목.
