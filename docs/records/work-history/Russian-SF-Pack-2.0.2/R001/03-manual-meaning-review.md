# Russian Special Forces Pack 2.0.2 — R001 항목별 의미 검수

기준: 첨부 원본 `Russian-SF-Pack-2.0.2.zip`의 `RussianSFPack/Resources/db/CustomItems/` 5개 JSON과 기존 `translations/Russian Special Forces Pack.json`의 실제 행을 직접 비교했습니다.
범위: AK-15·AK-200·AK-205·A-762·ADS, 20종 × 이름/약칭/설명 = 60행. 모든 원문은 locale.en에서 공급됩니다.
결과: 60/60 source exact; Name 20 및 Description 20의 의미 대조, 약칭 20 대조. 15개 ShortName은 원문 유지, 나머지 45개는 한국어와 대응. 확정 오역 0건; 본문 변경 0건.
판정 한계: 원본 WTT CommonLib DLL에서 실제 등록된 최종 서버 로케일/병합 순서와 인게임은 미확인. 기술적 정책 앵커를 보조적으로 검사했으며, 그 검사가 의미 검수 전체를 대신하지 않습니다.

## AK15_SERIES.json
### 6abb08d60eccb8eb7ef88678 — Kalashnikov AK-15 2021 Model 7.62x39 assault rifle
- 원본 Name / ShortName / Description: `Kalashnikov AK-15 2021 Model 7.62x39 assault rifle` / `AK-15` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `칼라시니코프 AK-15 2021년형 7.62x39 돌격소총` / `AK-15`
- 검수: 2021년형·7.62x39·차량화 부대·라트니크 목적이 보존됨. 모델명 유지.

### 6abc1ad7b6dfdacdd9a7bf8b — Kalashnikov AK-15 M-1 dust cover
- 원본 Name / ShortName / Description: `Kalashnikov AK-15 M-1 dust cover` / `AK-15 M-1` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `칼라시니코프 AK-15 M-1 먼지덮개` / `AK-15 M-1`
- 검수: AK-15 M-1 dust cover의 부품명은 먼지덮개로 옮김. 다만 AK-200 dust cover의 노리쇠덮개와 용어가 다름. 둘 다 의미 전달 가능하여 이 회차에서는 유지.

### 6abc1b24b6dfdacdd9a7bf8d — Kalashnikov AK-15 M-1 rear sight
- 원본 Name / ShortName / Description: `Kalashnikov AK-15 M-1 rear sight` / `AK-15 M-1` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `칼라시니코프 AK-15 M-1 가늠자` / `AK-15 M-1`
- 검수: rear sight를 가늠자로 옮긴 것이 정확함. 소총·세부 모델 M-1이 유지됨.

## AK200.json
### 6a9888aa03930f8d769fde27 — Kalashnikov AK-200 5.45x39 assault rifle
- 원본 Name / ShortName / Description: `Kalashnikov AK-200 5.45x39 assault rifle` / `AK-200` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `칼라시니코프 AK-200 5.45x39 돌격소총` / `AK-200`
- 검수: 5.45x39, AK-74M 기반, 현대전 요구, AK-20x 계열 시작이 전달됨.

### 6a98a87303930f8d769fde29 — AK-200 rear sight
- 원본 Name / ShortName / Description: `AK-200 rear sight` / `AK-200 RS` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `AK-200 가늠자` / `AK-200 가늠자`
- 검수: rear sight → 가늠자, 제조사 Izhmash → 이즈마쉬가 확인됨.

### 6a98a91603930f8d769fde2b — AK-200 gas tube
- 원본 Name / ShortName / Description: `AK-200 gas tube` / `AK-200 gas` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `AK-200 가스관` / `AK-200 가스관`
- 검수: gas tube → 가스관, AK-200 전용 부품임을 유지함.

### 6a98a9d503930f8d769fde2d — AK-200 polymer handguard
- 원본 Name / ShortName / Description: `AK-200 polymer handguard` / `AK-200` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `AK-200 폴리머 총열덮개` / `AK-200`
- 검수: polymer handguard → 폴리머 총열덮개; 원본 약칭 AK-200이 유지됨.

### 6a98aa1a03930f8d769fde2f — AK-200 railed dust cover
- 원본 Name / ShortName / Description: `AK-200 railed dust cover` / `AK-200` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `AK-200 레일 장착형 노리쇠덮개` / `AK-200`
- 검수: railed dust cover → 레일 장착형 노리쇠덮개, integrated Picatinny/이즈마쉬 설명이 반영됨.

### 6a98aafb03930f8d769fde31 — AK-200 5.45x39 muzzle brake
- 원본 Name / ShortName / Description: `AK-200 5.45x39 muzzle brake` / `AK-200` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `AK-200 5.45x39 총구제퇴기` / `AK-200`
- 검수: 5.45x39 muzzle brake → 총구제퇴기. 반동 및 muzzle rise 감소를 반영함.

## AK205.json
### 6a9954b397425139faf657d3 — Kalashnikov AK-205 5.45x39 assault rifle
- 원본 Name / ShortName / Description: `Kalashnikov AK-205 5.45x39 assault rifle` / `AK-205` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `칼라시니코프 AK-205 5.45x39 돌격소총` / `AK-205`
- 검수: 5.45x39, AK-74M 기반, AK-20x 계열을 반영함. 원문의 AK205 표기는 번역에서 AK-205.

## A762.json
### 6a9d77d61b88e55ada72f237 — KMZ A-762 Kord 7.62x39 assault rifle
- 원본 Name / ShortName / Description: `KMZ A-762 Kord 7.62x39 assault rifle` / `A-762 Kord` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `KMZ A-762 코르드 7.62x39 돌격소총` / `A-762 코르드`
- 검수: 6P67/6P68, AEK-971/AEK-973 대응, 2014년 12월 23일, Ratnik, 스페츠나츠에 대한 핵심 정보 유지.

### 6a9da3be1b88e55ada72f239 — A-762 Folding Stock
- 원본 Name / ShortName / Description: `A-762 Folding Stock` / `A-762` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `A-762 접이식 개머리판` / `A-762`
- 검수: Folding Stock → 접이식 개머리판. 설명의 standard stock도 자연스러움.

### 6a9da44e1b88e55ada72f23b — A-762 Flash Hider
- 원본 Name / ShortName / Description: `A-762 Flash Hider` / `A-762 FH` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `A-762 소염기` / `A-762 소염기`
- 검수: Flash Hider → 소염기, 7.62x39 표준 장치.

### 6a9da6591b88e55ada72f23d — A-762 polymer handguard
- 원본 Name / ShortName / Description: `A-762 polymer handguard` / `A-762` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `A-762 폴리머 총열덮개` / `A-762`
- 검수: polymer handguard → 폴리머 총열덮개.

### 6ab7f19d7d8b4cb653c33d19 — A-762 polymer railed handguard
- 원본 Name / ShortName / Description: `A-762 polymer railed handguard` / `A-762 R` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `A-762 레일 장착형 폴리머 총열덮개` / `A-762 R`
- 검수: A-545 시제품 유래, 최신 Kord 적용, 레일 장착형을 보존함.

### 6ab7f2e57d8b4cb653c33d1a — A-762 M-LOK handguard
- 원본 Name / ShortName / Description: `A-762 M-LOK handguard` / `A-762 R` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `A-762 엠락 총열덮개` / `A-762 R`
- 검수: M-LOK → 엠락(확정 예외), 스포츠형 설계/군용형 적용이 보존됨. 원본 약칭 A-762 R은 앞 레일 총열덮개와 같지만 원본 데이터의 값이며 번역 실수가 아님.

### 6ab823df7d8b4cb653c33d1c — A762 Rotor 43 7.62x39 sound suppressor
- 원본 Name / ShortName / Description: `A762 Rotor 43 7.62x39 sound suppressor` / `R43 7.62x39` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `A762 로터 43 7.62x39 소음기` / `R43 7.62x39`
- 검수: Rotor 43을 로터 43으로, muzzle brake 역할과 suppressor 기능을 모두 반영함. 표기의 A762와 A-762은 원문에 함께 존재함.

## ADS.json
### 6a968b0a910dd21fbe9e374b — KBP ADS 5.45x39 Amphibious Assault rifle
- 원본 Name / ShortName / Description: `KBP ADS 5.45x39 Amphibious Assault rifle` / `ADS Amphibious rifle` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `KBP ADS 5.45x39 수륙양용 돌격소총` / `ADS 수륙양용 소총`
- 검수: ADS의 수륙양용, 전투 잠수부, 불펍, 5.45x39 M74 탄약, 소음기/광학 조준경 장착 가능성이 보존됨.

### 6a96a059910dd21fbe9e374c — ADS Underbarrel Grenade Launcher
- 원본 Name / ShortName / Description: `ADS Underbarrel Grenade Launcher` / `ADS UBGL` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `ADS 총열하부 유탄발사기` / `ADS UBGL`
- 검수: underbarrel grenade launcher와 40mm 유탄 기능을 보존함.

### 6a973c937313325840144bd1 — ADS Amphibious rifle 5.45x39 Muzzle Brake
- 원본 Name / ShortName / Description: `ADS Amphibious rifle 5.45x39 Muzzle Brake` / `ADS` / (아래 CSV에 원문 전체 보존)
- 번역 Name / ShortName: `ADS 수륙양용 소총 5.45x39 총구제퇴기` / `ADS`
- 검수: 5.45x39 전용 muzzle brake, 반동·muzzle rise 감소 설명이 보존됨.

## 보류 및 정책 선택

- AK-15의 `dust cover`는 `먼지덮개`, AK-200의 `railed dust cover`는 `레일 장착형 노리쇠덮개`로 표기 차이가 있습니다. 현행 용어표에 이 둘 중 하나를 강제하는 조항이 없고 두 번역 모두 부위를 식별하므로 임의로 변경하지 않았습니다.
- A-762 M-LOK와 레일 총열덮개는 원본 ShortName이 둘 다 `A-762 R`입니다. 해당 소스의 식별·표시 문제일 수 있으나, 사용자 입력·게임 표시·부품 구분 문제는 확인되지 않았고 번역문만 바꿔 해결하지 않았습니다.
- 이번 회차 밖인 AM-17·AMB-17·VSSK·ORSIS·SVCh 등은 검수 완료로 판단하지 않았습니다. 이전에 발견된 VKS source_variants 및 중복 아이템 ID 문제도 후속 회차에서 별도 검증해야 합니다.
- `RusssianSFPack.cs`의 OnLoad는 `CreateCustomItems`→`CreateCustomAssortSchemes`→`ModifyQuests` 순으로 실행되며, 서버 원본의 JSON은 `en`만 갖습니다. 로케일은 서버 WTT 등록 후 클라이언트 `AddonBridge.AfterMerge`→`ClientLocaleModOverlay.Apply`를 거치는 것으로 정적으로 확인했습니다.

## 전체 60행 원문·현재 번역·판정

`02-item-field-review.csv`에 아이템 ID·원본 경로·모든 영어 문장·한국어 문장·원문 일치·상태를 행별로 기록했습니다.
