# R003 VSSK·ORSIS·12.7×55 — 수동 의미 검수

이 문서는 원본 3개 JSON의 19종·57개 필드를 `Name`, `ShortName`, `Description`별로 직접 검토한 내용입니다. 단순 원문 일치 여부와 자연스러운 번역의 정확성을 구분했습니다.

표의 3개 충돌 필드는 **현재 ORSIS 원문에 일치하는 애드온 번역 행이 아닙니다**. 해당 ID가 중복되므로 인게임 결과 없이 번역을 임의로 바꾸거나 추가하지 않습니다.

## 01. `6aac31fac35219b1cf4d2a84` — `VSSK.json`

- **Name** 원문: `VKS Vykhlop 12.7x55 bolt-action sniper rifle`
- **Name** 기존 번역: `VKS 비흘롭 12.7x55 볼트액션 저격소총`
- **ShortName** 원문/번역: `VSSK` → `VSSK`
- **Description** 원문: VKS (ВКС) or VSSK (ВССК) is a Russian bullpup, straight pull, magazine-fed sniper rifle chambered for the 12.7×55mm STs-130 subsonic round. The weapon is also known by the name VSSK and the additional name Vykhlop (Выхлоп), "Exhaust", which comes from the development program. It was developed in around 2002 for the special force units of FSB. The 12.7×55mm VKS silenced sniper rifle is intended for special operations that require silent firing and penetration much superior to that provided by 9×39mm VSS silenced sniper rifle. Typical targets for the VKS are combatants in heavy body armor or behind cover. The weapon uses an integral suppressor.
- **Description** 기존 번역: VKS(ВКС) 또는 VSSK(ВССК)는 12.7×55mm STs-130 아음속 탄약을 사용하는 러시아제 불펍식 저격소총으로, 직선 당김식 노리쇠와 탄창 급탄 방식을 사용합니다. VSSK라는 명칭 외에 개발 사업에서 유래한 비흘롭(Выхлоп, ‘배기’)이라는 이름으로도 알려져 있습니다. 2002년경 러시아 연방보안국(FSB) 특수부대를 위해 개발되었습니다. VKS 소음 저격소총은 9×39mm VSS 소음 저격소총보다 훨씬 높은 관통력과 조용한 사격이 필요한 특수작전을 위해 설계되었습니다. 주요 표적은 중장갑 방탄복을 착용하거나 엄폐물 뒤에 있는 적 전투원입니다. 일체형 소음기를 사용합니다.
- **수동 의미 검토:** VKS/VSSK는 동일 총기의 명칭이며 12.7×55 STs-130, 불펍·직선 당김식 노리쇠·일체형 소음기·FSB·9×39 VSS 대비 관통력의 의미가 유지됩니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 02. `6ab04d66b07a9b85e5577d0a` — `VSSK.json`

- **Name** 원문: `VKS Vykhlop 12.7x55 450mm barrel`
- **Name** 기존 번역: `VKS 비흘롭 12.7x55 450mm 총열`
- **ShortName** 원문/번역: `Vykhlop 450` → `비흘롭 450`
- **Description** 원문: Barrel for the VKS Vykhlop rifle, 450mm length.
- **Description** 기존 번역: VKS 비흘롭 소총용 450mm 총열입니다.
- **수동 의미 검토:** 450mm 총열이며 VKS 비흘롭 전용 부품이라는 의미와 치수가 보존됩니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 03. `6ab052b6b07a9b85e5577d10` — `VSSK.json`

- **Name** 원문: `VKS Vykhlop 12.7x55 680mm barrel`
- **Name** 기존 번역: `VKS 비흘롭 12.7x55 680mm 총열`
- **ShortName** 원문/번역: `Vykhlop 680` → `비흘롭 680`
- **Description** 원문: Barrel for the VKS Vykhlop rifle, 680mm length.
- **Description** 기존 번역: VKS 비흘롭 소총용 680mm 총열입니다.
- **수동 의미 검토:** 680mm 총열이며 450mm형과 혼동되지 않고 치수가 정확히 유지됩니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 04. `6ab051dcb07a9b85e5577d0c` — `VSSK.json`

- **Name** 원문: `VKS 12.7x55 ST-130 muzzle brake`
- **Name** 기존 번역: `VKS 12.7x55 ST-130 총구제퇴기`
- **ShortName** 원문/번역: `VSSK` → `VSSK`
- **Description** 원문: Muzzle brake for the VKS 12.7x55 ST-130 rifle. Reduces recoil and muzzle rise.
- **Description** 기존 번역: VKS 12.7x55 ST-130 소총용 총구제퇴기입니다. 반동과 총구 앙등을 줄여줍니다.
- **수동 의미 검토:** 총구제퇴기는 반동과 총구 앙등을 줄이는 부품입니다. 현재 원본 VKS 표기는 기존 source_variants에 등록되어 있으나 실제 적용은 미확인입니다.
- **정적 대응:** Name=source_variant; ShortName=exact; Description=source_variant.

## 05. `6ab05288b07a9b85e5577d0e` — `VSSK.json`

- **Name** 원문: `VKS 12.7x55 ST-130 sound suppressor`
- **Name** 기존 번역: `VKS 12.7x55 ST-130 소음기`
- **ShortName** 원문/번역: `VKS 12.7x55` → `VKS 12.7x55`
- **Description** 원문: A tactical sound suppressor manufactured by TsKIB for the VKS 12.7x55 bolt-action sniper rifle.
- **Description** 기존 번역: TsKIB에서 제작한 VKS 12.7x55 볼트액션 저격소총용 전술 소음기입니다.
- **수동 의미 검토:** TsKIB 제작 전술 소음기이며 VKS 12.7×55 볼트액션 저격소총용입니다. 오래된 Debug 사본의 VSK 표기와 구분됩니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 06. `6ab0539fb07a9b85e5577d12` — `VSSK.json`

- **Name** 원문: `VKS Vykhlop 12.7x55 5-round magazine`
- **Name** 기존 번역: `5발, VKS 비흘롭 12.7x55 탄창`
- **ShortName** 원문/번역: `VKS 5rd` → `VKS 5발`
- **Description** 원문: A 5-round 12.7x55 polymer magazine for VKS Vykhlop rifles.
- **Description** 기존 번역: VKS 비흘롭 소총에 사용하는 12.7x55 탄약용 5발들이 폴리머 탄창입니다.
- **수동 의미 검토:** 5발·12.7×55·폴리머 탄창 표기가 모두 있으며 탄창 장탄수 우선 규칙을 지킵니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 07. `6ab053d1b07a9b85e5577d14` — `VSSK.json`

- **Name** 원문: `VKS Vykhlop front sight`
- **Name** 기존 번역: `VKS 비흘롭 가늠쇠`
- **ShortName** 원문/번역: `VKS FS` → `VKS 가늠쇠`
- **Description** 원문: A front sight for VKS Vykhlop rifles.
- **Description** 기존 번역: VKS 비흘롭 소총용 가늠쇠입니다.
- **수동 의미 검토:** front sight를 가늠쇠로 번역했고 VKS 비흘롭 전용임을 유지합니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 08. `6ab05441b07a9b85e5577d16` — `VSSK.json`

- **Name** 원문: `VKS Vykhlop rear sight`
- **Name** 기존 번역: `VKS 비흘롭 가늠자`
- **ShortName** 원문/번역: `VKS RS` → `VKS 가늠자`
- **Description** 원문: Rear sight for the VKS Vykhlop rifle
- **Description** 기존 번역: VKS 비흘롭 소총용 가늠자입니다.
- **수동 의미 검토:** rear sight를 가늠자로 번역했고 VKS 비흘롭 전용임을 유지합니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 09. `6ab06ad9b07a9b85e5577d18` — `VSSK.json`

- **Name** 원문: `VKS Vykhlop Bipod`
- **Name** 기존 번역: `VKS 비흘롭 양각대`
- **ShortName** 원문/번역: `VKS` → `VKS`
- **Description** 원문: A bipod for the VSSK sniper rifle
- **Description** 기존 번역: VSSK 저격소총용 양각대입니다.
- **수동 의미 검토:** bipod를 양각대로 번역했고 원문 설명에만 VSSK 명칭이 쓰여 있으므로 VKS로 일괄 치환하지 않았습니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 10. `6ab8f27ddc833ad3514d65d0` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 .50 BMG bolt-action anti-materiel rifle`
- **Name** 기존 번역: `오르시스 12.7 .50 BMG 볼트액션 대물소총`
- **ShortName** 원문/번역: `ORSIS 12.7` → `ORSIS 12.7`
- **Description** 원문: ORSIS T-5000M is a Russian bolt-action sniper rifle. It was the first product developed by ORSIS, and is produced in their Moscow factory. The rifle was introduced in 2011 at the international exhibition of Russian weapons in Nizhny Tagil, and is entirely original, using no third-party components. The rifle ensures maximum comfort of the user while aiming and shooting, featuring a quick sighting line recovery, high reliability and ergonomics. The stainless steel barrel has a thread for installing a muzzle brake-compensator or a sound suppressor. The equipped muzzle brake-compensator effectively reduces impulse and allows the most comfortable recoil handling. Variant of T-5000 chambered in 12.7 × 99 mm known as the ORSIS 12.7, intended for anti-materiel roles. This variant was first introduced during the ARMY-2022 exhibition held in Russia in August 2022.
- **Description** 기존 번역: 오르시스 T-5000M은 러시아제 볼트액션 저격소총입니다. 오르시스가 처음으로 개발한 제품이며, 모스크바에 있는 자사 공장에서 생산됩니다. 2011년 니즈니타길에서 열린 러시아 무기 국제 전시회에서 처음 공개되었고, 타사 부품을 사용하지 않은 완전 독자 설계 제품입니다. 조준과 사격 시 사용자의 편의성을 극대화하도록 설계되었으며, 빠른 조준선 복귀, 높은 신뢰성, 인체공학적 설계가 특징입니다. 스테인리스강 총열에는 총구제퇴기 겸 보정기 또는 소음기를 장착할 수 있는 나사산이 있습니다. 장착된 총구제퇴기 겸 보정기는 반동 충격을 효과적으로 줄여 편안하게 반동을 제어할 수 있도록 합니다. 오르시스 12.7로 알려진 이 파생형은 T-5000을 12.7×99mm 탄약에 맞춘 대물소총용 모델입니다. 이 파생형은 2022년 8월 러시아에서 열린 ARMY-2022 전시회에서 처음 공개되었습니다.
- **수동 의미 검토:** ORSIS 12.7 대물소총은 .50 BMG/12.7×99mm를 사용합니다. T-5000M 관련 역사·2011/2022 전시회·스테인리스 총열과 총구장치 설명이 보존됩니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 11. `6ab96f3d6433b71a60be548f` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 .50 BMG Rifle bolt assembly`
- **Name** 기존 번역: `오르시스 12.7 .50 BMG 노리쇠 조립체`
- **ShortName** 원문/번역: `ORSIS 12.7` → `ORSIS 12.7`
- **Description** 원문: A .50 BMG bolt assembly for the ORSIS 12.7 sniper rifle.
- **Description** 기존 번역: 오르시스 12.7 저격소총에서 .50 BMG 탄약을 사용하기 위한 노리쇠 조립체입니다.
- **수동 의미 검토:** bolt assembly는 노리쇠 조립체로 번역하며 .50 BMG용임을 설명에 유지합니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 12. `6aba36847f9139f423daa414` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 upper receiver`
- **Name** 기존 번역: `오르시스 12.7 상부 총몸`
- **ShortName** 원문/번역: `ORSIS 12.7` → `ORSIS 12.7`
- **Description** 원문: An upper receiver for the ORSIS 12.7 sniper rifle manufactured by Accuracy International. Equipped with a mount for attaching additional devices.
- **Description** 기존 번역: 어큐러시 인터내셔널에서 제작한 오르시스 12.7 저격소총용 상부 총몸입니다. 추가 장비를 부착할 수 있는 마운트가 장착되어 있습니다.
- **수동 의미 검토:** upper receiver는 상부 총몸입니다. Accuracy International 제작이라는 원본 표기가 어색하더라도 삭제하거나 ORSIS 제작으로 추측 수정하지 않았습니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 13. `6aba371a7f9139f423daa415` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 .50 BMG 5-round magazine`
- **Name** 기존 번역: `5발, 오르시스 12.7 .50 BMG 탄창`
- **ShortName** 원문/번역: `ORSIS 5rd` → `ORSIS 5발`
- **Description** 원문: A 5-round .50 BMG polymer magazine for the ORSIS 12.7 sniper rifle.
- **Description** 기존 번역: 오르시스 12.7 저격소총에 사용하는 .50 BMG 탄약용 5발들이 폴리머 탄창입니다.
- **수동 의미 검토:** 5발·.50 BMG·폴리머 탄창으로서 용도와 수치를 보존합니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 14. `6aba37937f9139f423daa417` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 .50 BMG muzzle brake`
- **Name** 기존 번역: `오르시스 12.7 .50 BMG 총구제퇴기`
- **ShortName** 원문/번역: `ORSIS 12.7` → `ORSIS 12.7`
- **Description** 원문: Muzzle brake for the ORSIS 12.7 sniper rifle. Reduces recoil and muzzle rise.
- **Description** 기존 번역: 오르시스 12.7 저격소총용 총구제퇴기입니다. 반동과 총구 앙등을 줄여줍니다.
- **수동 의미 검토:** muzzle brake는 총구제퇴기이며 반동과 총구 앙등 감소를 정확히 서술합니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 15. `6aba380a7f9139f423daa419` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 pistol grip`
- **Name** 기존 번역: `오르시스 12.7 권총손잡이`
- **ShortName** 원문/번역: `ORSIS 12.7` → `ORSIS 12.7`
- **Description** 원문: An ergonomic pistol grip for the ORSIS 12.7 bolt-action sniper rifle, manufactured by ORSIS.
- **Description** 기존 번역: 오르시스에서 제작한 오르시스 12.7 볼트액션 저격소총용 인체공학적 권총손잡이입니다.
- **수동 의미 검토:** 권총손잡이의 인체공학적 설계 및 ORSIS 제조사 표기가 보존됩니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 16. `6aa1c6a6a10e3944e7f07fd8` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 .50 BMG 24 inch barrel`
- **Name** 기존 번역: `SVCh 7.62x54R 450mm 총열`
- **ShortName** 원문/번역: `ORSIS 24"` → `SVCh 450mm`
- **Description** 원문: Barrel for the ORSIS 12.7 rifle, 24 inch length.
- **Description** 기존 번역: SVCh 소총용 450mm 총열입니다.
- **수동 의미 검토:** ***서버 로케일 충돌 보류*** 동일한 ID를 SVCH.json은 SVCh 450mm 총열로, ORSIS JSON은 ORSIS 24인치 총열로 정의합니다. 프로필은 SVCh 기준입니다. 런타임 선택과 source_alternatives 증거가 없어 번역문을 변경하지 않았습니다.
- **정적 대응:** Name=conflicting_key; ShortName=conflicting_key; Description=conflicting_key.

## 17. `6aba38d87f9139f423daa41b` — `ORSIS_127x99.json`

- **Name** 원문: `ORSIS 12.7 stock`
- **Name** 기존 번역: `오르시스 12.7 개머리판`
- **ShortName** 원문/번역: `ORSIS 12.7` → `ORSIS 12.7`
- **Description** 원문: A standard-issue stock for ORSIS 12.7 sniper rifles, manufactured by ORSIS.
- **Description** 기존 번역: 오르시스에서 제작한 오르시스 12.7 저격소총용 제식 개머리판입니다.
- **수동 의미 검토:** ORSIS 12.7의 제식 개머리판이며 stock을 개머리판으로 번역합니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 18. `6ab04b7fb07a9b85e5577d03` — `Ammo/127x55_ST130.json`

- **Name** 원문: `12.7×55mm STs-130PT`
- **Name** 기존 번역: `12.7×55mm STs-130PT`
- **ShortName** 원문/번역: `PT` → `PT`
- **Description** 원문: The 12.7×55mm cartridge is used in some Russian firearms such as the VKS bullpup sniper rifle, the ShAK-12 bullpup battle rifle and the RSh-12 revolver. The cartridge can carry a projectile weighing between 108 grains and 1173 grains and is predominantly used to fire heavy subsonic loads. The high penetration VKS round can penetrate up to 16 mm (0.63 in) of steel at 200 metres (220 yd) or body armor up to GOST 5A or NIJ III at 100 metres (110 yd). The accuracy of this cartridge when loaded with precision VKS bullets is claimed to be one MOA at 100 metres (110 yd) up to the effective range limit of 690 metres (750 yd).
- **Description** 기존 번역: 12.7×55mm 탄약은 VKS 불펍 저격소총, ShAK-12 불펍 전투소총, RSh-12 리볼버 등 일부 러시아제 총기에 사용됩니다. 탄두 무게는 108~1173그레인이며, 주로 무거운 아음속 탄두를 발사하는 데 사용됩니다. 관통력이 높은 VKS 탄약은 200m 거리에서 최대 16mm(0.63인치) 두께의 강철을 관통하거나, 100m 거리에서 GOST 5A 또는 NIJ III 등급까지의 방탄복을 관통할 수 있습니다. 정밀 VKS 탄두를 장전한 이 탄약의 명중 정밀도는 유효 사거리 한계인 690m(750야드) 이내에서 100m(110야드) 기준 1 MOA라고 알려져 있습니다.
- **수동 의미 검토:** STs-130PT 탄약은 Name·ShortName 모델 코드를 보존합니다. 설명의 108~1173그레인, 200m에서 16mm, 100m GOST 5A/NIJ III, 1MOA·690m 원문 수치를 보존했습니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.

## 19. `6ab04c9ab07a9b85e5577d06` — `Ammo/127x55_ST130.json`

- **Name** 원문: `12.7×55mm STs-130VPS`
- **Name** 기존 번역: `12.7×55mm STs-130VPS`
- **ShortName** 원문/번역: `VPS` → `VPS`
- **Description** 원문: The 12.7×55mm cartridge is used in some Russian firearms such as the VKS bullpup sniper rifle, the ShAK-12 bullpup battle rifle and the RSh-12 revolver. The cartridge can carry a projectile weighing between 108 grains and 1173 grains and is predominantly used to fire heavy subsonic loads. The high penetration VKS round can penetrate up to 16 mm (0.63 in) of steel at 200 metres (220 yd) or body armor up to GOST 5A or NIJ III at 100 metres (110 yd). The accuracy of this cartridge when loaded with precision VKS bullets is claimed to be one MOA at 100 metres (110 yd) up to the effective range limit of 690 metres (750 yd).
- **Description** 기존 번역: 12.7×55mm 탄약은 VKS 불펍 저격소총, ShAK-12 불펍 전투소총, RSh-12 리볼버 등 일부 러시아제 총기에 사용됩니다. 탄두 무게는 108~1173그레인이며, 주로 무거운 아음속 탄두를 발사하는 데 사용됩니다. 관통력이 높은 VKS 탄약은 200m 거리에서 최대 16mm(0.63인치) 두께의 강철을 관통하거나, 100m 거리에서 GOST 5A 또는 NIJ III 등급까지의 방탄복을 관통할 수 있습니다. 정밀 VKS 탄두를 장전한 이 탄약의 명중 정밀도는 유효 사거리 한계인 690m(750야드) 이내에서 100m(110야드) 기준 1 MOA라고 알려져 있습니다.
- **수동 의미 검토:** STs-130VPS 탄약은 PT와 다른 모델 코드만 유지하며 원본과 동일한 긴 설명을 사용합니다. PT 설명을 임의 차별화하지 않았습니다.
- **정적 대응:** Name=exact; ShortName=exact; Description=exact.
