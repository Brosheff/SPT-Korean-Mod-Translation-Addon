# Lots of Ammo 2.0.0 R005 — 공유탄 16종 / 48개 원문 역대조

## A. 원본 경로·설치 분기
- 원본: 사용자 제공 `Lots-of-Ammo-2.0.0.zip` / `Server/Mod.cs` GUID `com.vinihns.lotsofammo`, version 2.0.0.
- `Server/LotsOfAmmoLoader.cs:OnLoadAsync`의 `loadedMods.Any(mod => mod.ModMetadata.ModGuid == MsgaGuid)`가 참이면 MSGA 쪽 등록을 유지하고 SharedItems/msga·SharedLocales/msga를 건너뜁니다. 거짓이면 WTT `CreateCustomItems(assembly, Path.Combine("db", "SharedItems", "msga"))` 및 `CreateCustomLocales(assembly, Path.Combine("db", "SharedLocales", "msga"))` 호출.
- 공급원: `Server/db/SharedItems/msga/ammo_12x70.json` 6종, `ammo_410.json` 6종, `ammo_700nitro.json` 4종에서 `locales.en` 3필드씩 48개. WTT 아이템 ID에서 `<ID> Name/ShortName/Description` 로케일 키가 생성되는 정적 경로.
- 소비 경로: SPT 아이템 글로벌 로케일 → `src/AddonBridge.cs`의 `AfterMerge` → `src/ClientLocaleModOverlay.cs`의 `Apply` (프로필 ID가 아닌 실제 key/source로 후보 조회) → `src/LocaleDisplayRules.cs`의 `Select` → 아이템 정보창.
- `src/EditableProfiles.cs`는 번역 JSON을 플러그인 설치 유무와 무관하게 파일명 정렬 순서로 읽습니다. 기존 `translations/Make Shotguns Great Again!.json`은 프로필 ID `source3.make_shotguns_great_again`, 모드 버전 1.20.0이며 원문 48개에 대응하는 로케일 행을 보유합니다.
- `translations/Lots of Ammo.json`에는 공유탄 48개 행이 없으며 **중복 추가하지 않습니다.** 원문이 동일한 경우 현재 로더에서 MSGA 프로필로 번역 선택이 가능한 구조입니다. 해당 화면에서 실제 `raw`/`result`가 일치하는지와 WTT 서버의 언어별 값은 인게임 미확인입니다.
- `Server/db/SharedLocales/msga/en.json`에는 `Caliber410g: ".410"`가 있습니다. 기존 MSGA 프로필의 `Caliber410g` 원문은 `.410/76`이라 이 키는 source 일치하지 않습니다. 그러나 `Caliber410g`의 `.410`은 이미 해당 구경 문자열로, 한국어 미번역 설명은 아니며 함부로 원문을 바꾸거나 대체 번역을 만들지 않습니다.

## B. 적용 규칙·언어별 기대
- 탄약 Name/ShortName 32개는 docs Prompt 규칙대로 원문 유지; Description 16개는 기존 MSGA 한국어 문장을 유지합니다. `LocaleDisplayRules.Select()`에서 `kr`/`kr-en`에 `[원본 이름]` 설명 머리말과 모드 출처를 붙입니다. 영어 모드는 원문.
- **출처 표기 유의:** MSGA가 미설치이고 LOA가 같은 키·원문을 등록하더라도 사용된 프로필의 `mod_name`이 `Make Shotguns Great Again!`이므로 설명 끝에 해당 모드명이 붙을 수 있습니다. 사용자 모드의 등록처에 따른 별도 provenance 정보가 `Apply`의 입력에 없으므로 임의로 LOA 프로필 48개를 추가하거나 우선순위를 변경하지 않습니다. 실게임에서 실제 노출을 확인하기 전에는 해결로 판정하지 않습니다.
- MSGA 실제 최신 서버 로케일 파일은 이번 회차에 사용자 제공되지 않았으므로 **MSGA 원본과의 대조가 아닌 현재 애드온 MSGA 프로필과 LOA 원본의 정적 대조**입니다.

## C. 후보별 ID·원문·기존 번역 대조

### CANDIDATE `6707c60dffbc94f5f214c5c0aa117544ae6e142aef8322b6d58db34363ba3f7f`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/6911031c1e9fa1008ce6e1aa/locales/en/name` / ID `6911031c1e9fa1008ce6e1aa`
- 키: `6911031c1e9fa1008ce6e1aa Name` / MSGA 로케일 인덱스 `51` / 분류: `Name`
- Source: "12/70 Winchester Super-X 00 buckshot"
- Existing translation: "12/70 Winchester Super-X 00 buckshot"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `d5c16dcab9d9d372a6ac01aeb2eabd48503cb98329a821266693a061758bf4df`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/6911031c1e9fa1008ce6e1aa/locales/en/shortName` / ID `6911031c1e9fa1008ce6e1aa`
- 키: `6911031c1e9fa1008ce6e1aa ShortName` / MSGA 로케일 인덱스 `52` / 분류: `ShortName`
- Source: "12/70 00"
- Existing translation: "12/70 00"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `410da449b33947c424076f7f706e4f2eac60efb626105a5c660ff3c60480a06b`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/6911031c1e9fa1008ce6e1aa/locales/en/description` / ID `6911031c1e9fa1008ce6e1aa`
- 키: `6911031c1e9fa1008ce6e1aa Description` / MSGA 로케일 인덱스 `53` / 분류: `Description`
- Source: "A 12-gauge 00 buckshot shell by Winchester. The 00 buckshot is a 6-pellet shell, with each pellet being 8.4mm in diameter. The shell is designed for hunting and self-defense."
- Existing translation: "윈체스터에서 제작한 12게이지 00 벅샷입니다. 지름 8.4mm의 산탄 6개가 들어 있으며, 사냥과 자기방어용으로 설계되었습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `f6fe894928b7cf207f23af60a04a575745a615694b4927a90eafe9a8a7b2002e`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111bf76c4be2b06bd0745c/locales/en/name` / ID `69111bf76c4be2b06bd0745c`
- 키: `69111bf76c4be2b06bd0745c Name` / MSGA 로케일 인덱스 `30` / 분류: `Name`
- Source: "12/70 Magnum Express Kinghunter"
- Existing translation: "12/70 Magnum Express Kinghunter"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `9e5bcd73fb20d00ceefa36b1a927682dc3a0a6276a03343647763e568ea5cf9e`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111bf76c4be2b06bd0745c/locales/en/shortName` / ID `69111bf76c4be2b06bd0745c`
- 키: `69111bf76c4be2b06bd0745c ShortName` / MSGA 로케일 인덱스 `31` / 분류: `ShortName`
- Source: "12/70 Magnum"
- Existing translation: "12/70 Magnum"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `9e3643e4e65bfcdb11892e5c7e3805d678d95dbb65524ca51b356e5517fb34e4`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111bf76c4be2b06bd0745c/locales/en/description` / ID `69111bf76c4be2b06bd0745c`
- 키: `69111bf76c4be2b06bd0745c Description` / MSGA 로케일 인덱스 `32` / 분류: `Description`
- Source: "A 12-gauge Magnum Express Kinghunter shell made in USA. The shell contains 9 pellets. The shell is designed for hunting and self-defense."
- Existing translation: "미국에서 제작된 12게이지 Magnum Express Kinghunter 산탄입니다. 탄피 안에는 산탄 9개가 들어 있으며, 사냥과 자기방어용으로 설계되었습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `f627ccbe8f25e55c5e000f4b616833aad653d9b2fafd7085e9ccdf27bfa68913`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111d386d6226b577e619b1/locales/en/name` / ID `69111d386d6226b577e619b1`
- 키: `69111d386d6226b577e619b1 Name` / MSGA 로케일 인덱스 `33` / 분류: `Name`
- Source: "12/70 armor-piercing Slug “SVAROG”"
- Existing translation: "12/70 armor-piercing Slug “SVAROG”"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `78ce32f1658bdcdcc77d05ed9187e9e67e00afa49a9e1f37ee6a6da97ed6713b`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111d386d6226b577e619b1/locales/en/shortName` / ID `69111d386d6226b577e619b1`
- 키: `69111d386d6226b577e619b1 ShortName` / MSGA 로케일 인덱스 `34` / 분류: `ShortName`
- Source: "12/70 SVAROG"
- Existing translation: "12/70 SVAROG"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `1873fb6ac8ddf0f15f08ff5f65de9f33fc43418ef7f45cb31e85a977c76d56c1`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111d386d6226b577e619b1/locales/en/description` / ID `69111d386d6226b577e619b1`
- 키: `69111d386d6226b577e619b1 Description` / MSGA 로케일 인덱스 `35` / 분류: `Description`
- Source: "A 12-gauge armor-piercing Slug shell developed by SVAROG. The shell is designed to penetrate armor, stopping vehicles and penetrating targets behind cover."
- Existing translation: "SVAROG에서 개발한 12게이지 철갑 슬러그탄입니다. 장갑을 관통해 차량을 저지하거나 엄폐물 뒤의 표적을 관통하도록 설계되었습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `894b983b564c932d0267f9ebd2587b466744351c2131f6c8cb0870ff5d29a234`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111e8fab39296e6f0f310a/locales/en/name` / ID `69111e8fab39296e6f0f310a`
- 키: `69111e8fab39296e6f0f310a Name` / MSGA 로케일 인덱스 `3` / 분류: `Name`
- Source: "12/70 Flechette Kinghunter"
- Existing translation: "12/70 Flechette Kinghunter"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `f554fb8b0b1c49f58fb8e00e80ee44d5e7f7dd22f855d199b6cb03dd0a37ecf9`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111e8fab39296e6f0f310a/locales/en/shortName` / ID `69111e8fab39296e6f0f310a`
- 키: `69111e8fab39296e6f0f310a ShortName` / MSGA 로케일 인덱스 `4` / 분류: `ShortName`
- Source: "12/70 Flechette"
- Existing translation: "12/70 Flechette"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `a4a340fade3aded79caea194379e8bdc62e406fa3d0c3c0a810a0894ff41ecf6`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/69111e8fab39296e6f0f310a/locales/en/description` / ID `69111e8fab39296e6f0f310a`
- 키: `69111e8fab39296e6f0f310a Description` / MSGA 로케일 인덱스 `5` / 분류: `Description`
- Source: "A 12-gauge Flechette Kinghunter shell made in USA. The shell contains 10 flechettes made of tungsten alloy. You definitely don't want to be on the receiving end of the weapon loaded with it."
- Existing translation: "미국에서 제작된 12게이지 플레셰트 킹헌터 탄약입니다. 탄피 안에는 텅스텐 합금으로 만든 플레셰트 10개가 들어 있습니다. 이 탄약을 장전한 무기의 표적이 되고 싶지는 않을 겁니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `23fcff91c4020814c60159389c91297add5ac0ab7bde216b7980be509e7b8c0d`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/6911202ab8757755a4d62f3c/locales/en/name` / ID `6911202ab8757755a4d62f3c`
- 키: `6911202ab8757755a4d62f3c Name` / MSGA 로케일 인덱스 `36` / 분류: `Name`
- Source: "12/70 7mm Buckshot Brass Case"
- Existing translation: "12/70 7mm Buckshot Brass Case"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `d04c5baf22521ed1283c19c443432f8ee12fd590134f8aaf4d9a01e0fdf5aafe`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/6911202ab8757755a4d62f3c/locales/en/shortName` / ID `6911202ab8757755a4d62f3c`
- 키: `6911202ab8757755a4d62f3c ShortName` / MSGA 로케일 인덱스 `37` / 분류: `ShortName`
- Source: "12/70 Brass"
- Existing translation: "12/70 Brass"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `41a1f83dd541ecb064909b4362e4be2716911b131eaf7ce7323f8b96f2a2f0e2`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/6911202ab8757755a4d62f3c/locales/en/description` / ID `6911202ab8757755a4d62f3c`
- 키: `6911202ab8757755a4d62f3c Description` / MSGA 로케일 인덱스 `38` / 분류: `Description`
- Source: "A 12/70 buckshot with a brass case and a brass head. The brass case is reloadable and offers better corrosion resistance than steel cases. The brass head ensures reliable extraction and feeding in shotguns."
- Existing translation: "황동 탄피와 황동 베이스를 사용하는 12/70 산탄입니다. 황동 탄피는 재장전할 수 있으며 강철 탄피보다 부식에 강합니다. 황동 베이스는 산탄총에서 안정적인 배출과 급탄을 돕습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `e7d9b867bc25da40c49693751e3929cc22824b59af549a3b1ef84a532451f73a`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/699358094978fa2d65f4dcf3/locales/en/name` / ID `699358094978fa2d65f4dcf3`
- 키: `699358094978fa2d65f4dcf3 Name` / MSGA 로케일 인덱스 `27` / 분류: `Name`
- Source: "12/70 'FRAG-12'"
- Existing translation: "12/70 'FRAG-12'"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `d238cbdd8bc9187accff5c9d0ba5a16a10c27af62eae36acb2f7ae8b93fce023`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/699358094978fa2d65f4dcf3/locales/en/shortName` / ID `699358094978fa2d65f4dcf3`
- 키: `699358094978fa2d65f4dcf3 ShortName` / MSGA 로케일 인덱스 `28` / 분류: `ShortName`
- Source: "FRAG-12"
- Existing translation: "FRAG-12"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `3d2daac13291873fab9931e5ab759c44120810f32d869e7b0dfd2795edfbeaa4`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_12x70.json` `/699358094978fa2d65f4dcf3/locales/en/description` / ID `699358094978fa2d65f4dcf3`
- 키: `699358094978fa2d65f4dcf3 Description` / MSGA 로케일 인덱스 `29` / 분류: `Description`
- Source: "An experimental military-grade 12-gauge shell containing a High-Explosive (HE) warhead. Designed for urban warfare to breach barricades and disable light vehicles. Upon impact, the warhead detonates, dealing massive explosive trauma and shredding armor plates. Due to its fin-stabilized flight, it is highly accurate at range. Warning: Firing at point-blank range may result in lethal splash damage to the operator."
- Existing translation: "고폭탄(HE) 탄두가 들어 있는 실험적인 군용 12게이지 산탄입니다. 시가전에서 장애물을 돌파하고 경차량을 무력화하기 위해 설계되었습니다. 탄두가 충돌하면 폭발해 막대한 폭발성 외상을 유발하고 방탄판을 파괴합니다. 날개 안정식 비행 구조 덕분에 원거리에서도 높은 정확도를 보입니다. 주의: 지나치게 가까운 거리에서 발사하면 폭발 피해로 사수 본인이 치명상을 입을 수 있습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `b223ef4eae1c1f8726302cc5cce870114adf73ad246130cf7958f126d8cc4f9e`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/3ed19bd544854f098ce5c2bb/locales/en/name` / ID `3ed19bd544854f098ce5c2bb`
- 키: `3ed19bd544854f098ce5c2bb Name` / MSGA 로케일 인덱스 `137` / 분류: `Name`
- Source: ".410/76 lead birdshot"
- Existing translation: ".410/76 lead birdshot"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `52d562683e14d62676cfb719db235c0e06c9f57b18f2b1fdf2a26f52f8e8cbef`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/3ed19bd544854f098ce5c2bb/locales/en/shortName` / ID `3ed19bd544854f098ce5c2bb`
- 키: `3ed19bd544854f098ce5c2bb ShortName` / MSGA 로케일 인덱스 `138` / 분류: `ShortName`
- Source: ".410 birdshot"
- Existing translation: ".410 birdshot"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `8e15081aa77c13992b7caf29d83d289e14bb76d7472bc2d8b78c66a5295e0626`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/3ed19bd544854f098ce5c2bb/locales/en/description` / ID `3ed19bd544854f098ce5c2bb`
- 키: `3ed19bd544854f098ce5c2bb Description` / MSGA 로케일 인덱스 `139` / 분류: `Description`
- Source: "A .410/76 shotshell loaded with fine lead shot for small game and unarmored targets at short range."
- Existing translation: "소형 사냥감이나 짧은 거리의 비장갑 표적을 겨냥해 미세한 납 산탄을 장전한 .410/76 산탄입니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `074734858dfa02765a311c61efbe52c1108621b4bb4e1995fc5f2caa614629f4`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/36d2e4ec1ac64ab19d477d5b/locales/en/name` / ID `36d2e4ec1ac64ab19d477d5b`
- 키: `36d2e4ec1ac64ab19d477d5b Name` / MSGA 로케일 인덱스 `140` / 분류: `Name`
- Source: ".410/76 000 buckshot"
- Existing translation: ".410/76 000 buckshot"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `471587f974879f9978105f226734dafb098a97c1248f9907ad2adfd2dbace43c`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/36d2e4ec1ac64ab19d477d5b/locales/en/shortName` / ID `36d2e4ec1ac64ab19d477d5b`
- 키: `36d2e4ec1ac64ab19d477d5b ShortName` / MSGA 로케일 인덱스 `141` / 분류: `ShortName`
- Source: ".410 000"
- Existing translation: ".410 000"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `cb6c44c39a0b50b28f14162655a64a8c8c1725ec94e023edf9a44447a05e95b3`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/36d2e4ec1ac64ab19d477d5b/locales/en/description` / ID `36d2e4ec1ac64ab19d477d5b`
- 키: `36d2e4ec1ac64ab19d477d5b Description` / MSGA 로케일 인덱스 `142` / 분류: `Description`
- Source: "A .410/76 shotshell loaded with five large lead pellets. It delivers a stronger impact per pellet than birdshot, with limited armor penetration."
- Existing translation: "커다란 납 산탄 5개를 장전한 .410/76 산탄입니다. 조류용 산탄보다 개별 탄자의 충격력이 강하지만 방어구 관통력은 제한적입니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `afb08985a2ed0a31a7778f00e845508ed443f5e3c19ab5989c2efdcbb9d3c93d`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/6aea74e19d394c03816fd104/locales/en/name` / ID `6aea74e19d394c03816fd104`
- 키: `6aea74e19d394c03816fd104 Name` / MSGA 로케일 인덱스 `143` / 분류: `Name`
- Source: ".410/76 lead slug"
- Existing translation: ".410/76 lead slug"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `a9869548468c35f44c58e33df75d7ab1508908d47995224aa99e6e0b251e9234`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/6aea74e19d394c03816fd104/locales/en/shortName` / ID `6aea74e19d394c03816fd104`
- 키: `6aea74e19d394c03816fd104 ShortName` / MSGA 로케일 인덱스 `144` / 분류: `ShortName`
- Source: ".410 slug"
- Existing translation: ".410 slug"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `e878e087d434fd2131cc0bedccecde016b17ac3d97d414ea0412c791b7fe2c0a`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/6aea74e19d394c03816fd104/locales/en/description` / ID `6aea74e19d394c03816fd104`
- 키: `6aea74e19d394c03816fd104 Description` / MSGA 로케일 인덱스 `145` / 분류: `Description`
- Source: "A .410/76 shotshell carrying a single lead slug. It provides a more focused impact than shot loads, with modest armor penetration."
- Existing translation: "단일 납 슬러그 탄두를 사용하는 .410/76 산탄입니다. 산탄형 탄약보다 충격이 한곳에 집중되지만 방어구 관통력은 높지 않습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `b19ca869519f3adf86e25b44ac978b34a21eda01fc711786c455a9e68d9ce174`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/ccec315b9227caf97592e926/locales/en/name` / ID `ccec315b9227caf97592e926`
- 키: `ccec315b9227caf97592e926 Name` / MSGA 로케일 인덱스 `278` / 분류: `Name`
- Source: ".410/65 lead birdshot"
- Existing translation: ".410/65 lead birdshot"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `4c398504d987772932a59ee5159d3dd8db413162c1f5d52c0b28b171c44060dd`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/ccec315b9227caf97592e926/locales/en/shortName` / ID `ccec315b9227caf97592e926`
- 키: `ccec315b9227caf97592e926 ShortName` / MSGA 로케일 인덱스 `279` / 분류: `ShortName`
- Source: ".410/65 birdshot"
- Existing translation: ".410/65 birdshot"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `15cd632f6e35c71a3d852d3cecd22dc12d71ef2e5e87d23107c391f358a03599`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/ccec315b9227caf97592e926/locales/en/description` / ID `ccec315b9227caf97592e926`
- 키: `ccec315b9227caf97592e926 Description` / MSGA 로케일 인덱스 `280` / 분류: `Description`
- Source: "A .410/65 (2.5 inch) shotshell loaded with 15 fine lead pellets for small game and unarmored targets at short range."
- Existing translation: "가까운 거리에서 작은 사냥감이나 비장갑 표적을 공격하기 위해 가는 납 탄자 15개를 넣은 .410/65(2.5인치) 산탄입니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `47dcf8603d80c9612ef1a3feef5e1d77fcf1f84983a71b009082bff54ce4fd97`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/225fd87e0b4eadfdee2697b2/locales/en/name` / ID `225fd87e0b4eadfdee2697b2`
- 키: `225fd87e0b4eadfdee2697b2 Name` / MSGA 로케일 인덱스 `281` / 분류: `Name`
- Source: ".410/65 000 buckshot"
- Existing translation: ".410/65 000 buckshot"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `23dfd397359058a342c270a61bc36b00e0aa411c99d3089b72fffa03dd7c7a32`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/225fd87e0b4eadfdee2697b2/locales/en/shortName` / ID `225fd87e0b4eadfdee2697b2`
- 키: `225fd87e0b4eadfdee2697b2 ShortName` / MSGA 로케일 인덱스 `282` / 분류: `ShortName`
- Source: ".410/65 000"
- Existing translation: ".410/65 000"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `fcbc8a635cb2437c91dacbe3c2e10be8ba652f9b03763e7ae2fde4d7681fcedd`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/225fd87e0b4eadfdee2697b2/locales/en/description` / ID `225fd87e0b4eadfdee2697b2`
- 키: `225fd87e0b4eadfdee2697b2 Description` / MSGA 로케일 인덱스 `283` / 분류: `Description`
- Source: "A .410/65 (2.5 inch) shotshell loaded with three large lead pellets. Each pellet hits hard, with limited armor penetration."
- Existing translation: "큰 납 산탄 세 개가 들어 있는 .410/65(2.5인치) 산탄총 탄약입니다. 산탄 한 개당 충격력은 크지만 방탄 관통력은 제한적입니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `d0a08dd9904ea742d85633ea9bd87e1557f8537e35903a45279495bc23156f8f`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/85a2114be976cd2e1cf0ebe7/locales/en/name` / ID `85a2114be976cd2e1cf0ebe7`
- 키: `85a2114be976cd2e1cf0ebe7 Name` / MSGA 로케일 인덱스 `284` / 분류: `Name`
- Source: ".410/65 lead slug"
- Existing translation: ".410/65 lead slug"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `18b9b81004ae0e25d7e7bd274b3287ba7b0a403dd37126a45eea35a2c527e591`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/85a2114be976cd2e1cf0ebe7/locales/en/shortName` / ID `85a2114be976cd2e1cf0ebe7`
- 키: `85a2114be976cd2e1cf0ebe7 ShortName` / MSGA 로케일 인덱스 `285` / 분류: `ShortName`
- Source: ".410/65 slug"
- Existing translation: ".410/65 slug"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `4d73b99c60fb33ac14bafab78eff31967511fa07cbbcf1029caeeeac4f5ee0a3`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_410.json` `/85a2114be976cd2e1cf0ebe7/locales/en/description` / ID `85a2114be976cd2e1cf0ebe7`
- 키: `85a2114be976cd2e1cf0ebe7 Description` / MSGA 로케일 인덱스 `286` / 분류: `Description`
- Source: "A .410/65 (2.5 inch) shotshell carrying a single lead slug. It provides a more focused impact than shot loads, with modest armor penetration."
- Existing translation: "납 슬러그 탄두 한 개가 들어 있는 .410/65(2.5인치) 산탄총 탄약입니다. 일반 산탄보다 충격을 한곳에 집중시키지만 방탄 관통력은 높지 않습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `f2f9bb34e8331a1f2c98bf8e654f30d17ab7782c6a3ba46828b92a1abbddd8cc`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/6910e1cbbd20f63a9791742e/locales/en/name` / ID `6910e1cbbd20f63a9791742e`
- 키: `6910e1cbbd20f63a9791742e Name` / MSGA 로케일 인덱스 `66` / 분류: `Name`
- Source: ".700 Nitro Express FMJ"
- Existing translation: ".700 Nitro Express FMJ"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `9cfd1d0fe1e6ff773411b918283051fc6270ea628368cf9fc288d372dabf4a3b`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/6910e1cbbd20f63a9791742e/locales/en/shortName` / ID `6910e1cbbd20f63a9791742e`
- 키: `6910e1cbbd20f63a9791742e ShortName` / MSGA 로케일 인덱스 `67` / 분류: `ShortName`
- Source: ".700 FMJ"
- Existing translation: ".700 FMJ"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `c8f0d0893778d1d6341a045373927205250afb0e150307e67156bce075173a23`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/6910e1cbbd20f63a9791742e/locales/en/description` / ID `6910e1cbbd20f63a9791742e`
- 키: `6910e1cbbd20f63a9791742e Description` / MSGA 로케일 인덱스 `68` / 분류: `Description`
- Source: "The .700 Nitro Express (17.8×89mmR) is a big game rifle cartridge made by Holland & Holland, London, England. It was developed in 1988 by Jim Bell and William Feldstein and built by H&H. The recoil is substantial, and the rifle is only available from H&H as a bespoke item. The .700 Nitro Express is a straight rimmed cartridge designed for use in single-shot and double rifles."
- Existing translation: ".700 Nitro Express(17.8×89mmR)는 영국 런던의 홀랜드 & 홀랜드(Holland & Holland)가 제작하는 대형 사냥용 소총탄입니다. 1988년 짐 벨(Jim Bell)과 윌리엄 펠드스타인(William Feldstein)이 개발했고 H&H가 제작했습니다. 반동이 상당하며, 해당 소총은 H&H에서 주문 제작품으로만 구할 수 있습니다. .700 Nitro Express는 단발 및 쌍열 소총에 사용하도록 설계된 직선형 림드 탄약입니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `b6731280c15d4c6b1387b1ec726355e2baca320ef66774996bbde61e4f952ae4`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/25c870f3b572c2f2db00bfb8/locales/en/name` / ID `25c870f3b572c2f2db00bfb8`
- 키: `25c870f3b572c2f2db00bfb8 Name` / MSGA 로케일 인덱스 `69` / 분류: `Name`
- Source: ".700 Nitro Express SP \"Mammoth\""
- Existing translation: ".700 Nitro Express SP \"Mammoth\""
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `fcbb498e9f4368db28a268ba624d13c1f18bdeeeacd18fd76b899f08cca5071e`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/25c870f3b572c2f2db00bfb8/locales/en/shortName` / ID `25c870f3b572c2f2db00bfb8`
- 키: `25c870f3b572c2f2db00bfb8 ShortName` / MSGA 로케일 인덱스 `70` / 분류: `ShortName`
- Source: ".700 SP"
- Existing translation: ".700 SP"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `7e135c92499a168a42caa798c9ea377e28fdea2c956895e6b9d2203d17228b64`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/25c870f3b572c2f2db00bfb8/locales/en/description` / ID `25c870f3b572c2f2db00bfb8`
- 키: `25c870f3b572c2f2db00bfb8 Description` / MSGA 로케일 인덱스 `71` / 분류: `Description`
- Source: "A custom .700 Nitro Express soft-point cartridge nicknamed \"Mammoth\". Its shortened projectile has an exposed lead nose, prioritizing severe damage to unarmored targets over penetration of protective plates."
- Existing translation: "“맘모스”라는 별명이 붙은 커스텀 .700 Nitro Express 소프트 포인트 탄약입니다. 짧아진 탄두의 납 끝이 노출되어 있어 방탄판 관통력보다 비장갑 표적에 대한 강력한 피해를 우선합니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `454375c89d8b603eec7cffb11fb2b507acb37a145905fbf82e034ba6610107aa`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/2469576cb545e234792b3d35/locales/en/name` / ID `2469576cb545e234792b3d35`
- 키: `2469576cb545e234792b3d35 Name` / MSGA 로케일 인덱스 `72` / 분류: `Name`
- Source: ".700 Nitro Express AP \"Goliath\""
- Existing translation: ".700 Nitro Express AP \"Goliath\""
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `754987f08c7a6eae6b0bd632667f57b4f0d016d034dcc649c5615c17db74b921`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/2469576cb545e234792b3d35/locales/en/shortName` / ID `2469576cb545e234792b3d35`
- 키: `2469576cb545e234792b3d35 ShortName` / MSGA 로케일 인덱스 `73` / 분류: `ShortName`
- Source: ".700 AP"
- Existing translation: ".700 AP"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `022f70b0f99d0292ae3df87bd9b3c2220be038f268cb040f7ffd4fc13fd0bb39`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/2469576cb545e234792b3d35/locales/en/description` / ID `2469576cb545e234792b3d35`
- 키: `2469576cb545e234792b3d35 Description` / MSGA 로케일 인덱스 `74` / 분류: `Description`
- Source: "An experimental armor-piercing .700 Nitro Express cartridge nicknamed \"Goliath\". A narrow, pointed hardened penetrator is held in a four-segment polymer sabot inside a brass case. This costly custom load trades some of the cartridge's devastating soft-target damage for substantially improved armor penetration."
- Existing translation: "“골리앗”이라는 별명이 붙은 실험형 .700 Nitro Express 철갑탄입니다. 가늘고 뾰족한 경화 관통체가 황동 탄피 안의 4분할 폴리머 사봇에 고정되어 있습니다. 값비싼 커스텀 탄약으로, 연질 표적에 대한 막대한 피해 일부를 희생하는 대신 장갑 관통력을 크게 높였습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

### CANDIDATE `861d89658be04a773fe2b55a610f4e9e20903c1cb0a1283b45c2d93ac8ecd645`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/dcbc76154efbfbc64506f30e/locales/en/name` / ID `dcbc76154efbfbc64506f30e`
- 키: `dcbc76154efbfbc64506f30e Name` / MSGA 로케일 인덱스 `75` / 분류: `Name`
- Source: ".700 Nitro Express buckshot \"Cerberus\""
- Existing translation: ".700 Nitro Express buckshot \"Cerberus\""
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `85fbbc62f0a114e45b4a8118a0fa2897e10c5b66153b309297ce52cf2d38bf81`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/dcbc76154efbfbc64506f30e/locales/en/shortName` / ID `dcbc76154efbfbc64506f30e`
- 키: `dcbc76154efbfbc64506f30e ShortName` / MSGA 로케일 인덱스 `76` / 분류: `ShortName`
- Source: ".700 CB"
- Existing translation: ".700 CB"
- 판정: 탄약 명칭·단축명 원문 유지; LOA 중복 행 생성하지 않음

### CANDIDATE `f570abdeae917ab9e5ad8da6de977192f07f059e78b5428ec82276099dbef0c0`
- 원본: `Lots-of-Ammo-2.0.0/Server/db/SharedItems/msga/ammo_700nitro.json` `/dcbc76154efbfbc64506f30e/locales/en/description` / ID `dcbc76154efbfbc64506f30e`
- 키: `dcbc76154efbfbc64506f30e Description` / MSGA 로케일 인덱스 `77` / 분류: `Description`
- Source: "A custom multi-projectile .700 Nitro Express cartridge nicknamed \"Cerberus\". Eight heavy pellets replace the single rifle projectile, producing a devastating close-range spread at the cost of precision and armor penetration. A short red polymer closure and a red case band identify the load."
- Existing translation: "“케르베로스”라는 별명이 붙은 커스텀 다중 발사체 .700 Nitro Express 탄약입니다. 단일 소총 탄두 대신 무거운 산탄 8개를 사용해 근거리에서 강력하게 산탄이 퍼지지만, 정밀도와 장갑 관통력은 떨어집니다. 짧은 적색 폴리머 마개와 탄피의 적색 띠로 구분할 수 있습니다."
- 판정: 기존 MSGA 한국어 설명 재사용; LOA 중복 행 생성하지 않음

