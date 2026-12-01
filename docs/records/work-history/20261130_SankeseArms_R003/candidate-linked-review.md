# R003 — InsScopes 원문 후보↔번역 행 대응 검토

- 원본 제공: `SankeseArms-main.zip`, `release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`.
- 등록: `src/InsScopes.Server/Mod.cs`의 `InsScopesLoader.OnLoadAsync`; WTT `CreateCustomItems`.
- 적용: 기존 `src/AddonBridge.cs` 및 `src/ClientLocaleModOverlay.cs`와 `src/LocaleDisplayRules.cs`; 실제 게임 표시 검증은 하지 않았습니다.
- 원문 유지 28개는 모두 ShortName의 식별 약어이며, 번역 미완료가 아닌 원문 유지 판정입니다.
- 수치·배율·마운트·조준선·검은색 변형을 각 원문과 대조했으며 원문에 없는 게임 동작을 새로 작성하지 않았습니다.
- CANDIDATE ID·원본 JSON pointer·애드온 채널 행을 1:1로 기록합니다.

### CANDIDATE `8adec395da029d4fb9953d5771d7ce736030b12d443409449ab755910441f4b3`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/9f4ee144e2c29299681a1ffc/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/0`
- key: `9f4ee144e2c29299681a1ffc Name`
- 원본: "TA31 ACOG 4x (Sandstorm)"
- 번역/원문 유지: "TA31 ACOG 4배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `03a6cabbff8034c9b14bf385d035b195fafd67b52b8e80af1465c632e187a663`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/9f4ee144e2c29299681a1ffc/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/1`
- key: `9f4ee144e2c29299681a1ffc ShortName`
- 원본: "TA31"
- 번역/원문 유지: "TA31"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `df2fad367b9ad315eade1e5283ceb94a432f829e9ea2da8ea5e7665e58a356bb`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/9f4ee144e2c29299681a1ffc/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/2`
- key: `9f4ee144e2c29299681a1ffc Description`
- 원본: "TA31 ACOG 4x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 TA31 ACOG 4배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `5910c02dddcd157e38ef40973c36683c759c4eec863c97b489c37d26bd63778d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/e977fb26460fc946b03770a2/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/3`
- key: `e977fb26460fc946b03770a2 Name`
- 원본: "Elcan C79 4x (Sandstorm)"
- 번역/원문 유지: "엘칸 C79 4배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `a8f612532309bfb4fc1e0a682dcfc4f28508e9260ea359b43e2bc7c680971bb9`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/e977fb26460fc946b03770a2/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/4`
- key: `e977fb26460fc946b03770a2 ShortName`
- 원본: "C79"
- 번역/원문 유지: "C79"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `8b1e652da1a5b42196c6d4948655744f874866e26c549700ab88bd20d7c52876`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/e977fb26460fc946b03770a2/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/5`
- key: `e977fb26460fc946b03770a2 Description`
- 원본: "Elcan C79 4x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 엘칸 C79 4배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `790fab3a4d22a38e6143e62c55f5a02e14b8f07d2a2a34687744b6a513283149`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/c8c0dff8f0174e026a14c3fe/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/6`
- key: `c8c0dff8f0174e026a14c3fe Name`
- 원본: "SU-230 4x (Sandstorm)"
- 번역/원문 유지: "SU-230 4배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `dba6e97bcc13abd8f207db89b843b8fd93ecdabc511f612b21122b56d264c210`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/c8c0dff8f0174e026a14c3fe/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/7`
- key: `c8c0dff8f0174e026a14c3fe ShortName`
- 원본: "SU-230"
- 번역/원문 유지: "SU-230"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `3dfd0e39cf9abdd8f2d9b2055895467e0ba67ab1102d6abbb041f834fd0888ba`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/c8c0dff8f0174e026a14c3fe/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/8`
- key: `c8c0dff8f0174e026a14c3fe Description`
- 원본: "SU-230 4x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 SU-230 4배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `62b79dbe8fa0937357017ecfe0188e5e02fc42063d155d42719c149804c61866`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/371561b85462cea12fa558d6/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/9`
- key: `371561b85462cea12fa558d6 Name`
- 원본: "SU-230 4x (black) (Sandstorm)"
- 번역/원문 유지: "SU-230 4배율 조준경 (검은색) (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `59b34eb51370f84565f03852b5880fcc227ee195364fd4d3304323cd948464e5`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/371561b85462cea12fa558d6/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/10`
- key: `371561b85462cea12fa558d6 ShortName`
- 원본: "SU-230"
- 번역/원문 유지: "SU-230"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `164286020e5fe08394894e2437398cc72bb9caa9628ef72e052d9c4a287083b9`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/371561b85462cea12fa558d6/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/11`
- key: `371561b85462cea12fa558d6 Description`
- 원본: "SU-230 4x (black) from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 SU-230 4배율 조준경 (검은색)입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `53235e8b8abdaab7b83e0e1a45ff01deda80678f748714e404580a5346e8cb55`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/36c0dc7ff0de7e67e3f35eb3/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/12`
- key: `36c0dc7ff0de7e67e3f35eb3 Name`
- 원본: "SUSAT 4x (Sandstorm)"
- 번역/원문 유지: "SUSAT 4배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `6c63cf417bd62f4d1d726e648bd4c361022ee2886e4ab2171b532bf64d037474`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/36c0dc7ff0de7e67e3f35eb3/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/13`
- key: `36c0dc7ff0de7e67e3f35eb3 ShortName`
- 원본: "SUSAT"
- 번역/원문 유지: "SUSAT"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `71a60b7d3b2dea25bee9266bed09459e29596a7d65a21ff38cab1dad1181ea80`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/36c0dc7ff0de7e67e3f35eb3/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/14`
- key: `36c0dc7ff0de7e67e3f35eb3 Description`
- 원본: "SUSAT 4x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 SUSAT 4배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `74c4c3a4cc4fc73491278ac51d7977d0e5484773e0053537e0dff0db12e8361c`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/5ec7619d8bd4585a1db80f4c/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/15`
- key: `5ec7619d8bd4585a1db80f4c Name`
- 원본: "PSO-1 4x (Sandstorm)"
- 번역/원문 유지: "PSO-1 4배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `f309313db11af9a251c1cc102b32262b54b7eb047ac5c6b605f338f079821167`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/5ec7619d8bd4585a1db80f4c/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/16`
- key: `5ec7619d8bd4585a1db80f4c ShortName`
- 원본: "PSO-1"
- 번역/원문 유지: "PSO-1"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `ba868d096cf6d9c862480a698f48ea7fdf339240a80748110003e0e5c0627f7f`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/5ec7619d8bd4585a1db80f4c/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/17`
- key: `5ec7619d8bd4585a1db80f4c Description`
- 원본: "PSO-1 4x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 PSO-1 4배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `9c412e2a26e6e97d71ae2761e855bd21e6041589f33f8437ab682e7af0e0b554`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/68edef25d73215cbdfc0495d/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/18`
- key: `68edef25d73215cbdfc0495d Name`
- 원본: "PU 4x (Sandstorm)"
- 번역/원문 유지: "PU 4배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `d0ebf1d9bb2a9a65aa2c24f3b2f5a27648361886152a626fab4f6fa4726f0604`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/68edef25d73215cbdfc0495d/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/19`
- key: `68edef25d73215cbdfc0495d ShortName`
- 원본: "PU"
- 번역/원문 유지: "PU"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `c2e7db10f3f5fa10a7fc29c11343f1d8994900a041d6d648ee9b1043c220952e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/68edef25d73215cbdfc0495d/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/20`
- key: `68edef25d73215cbdfc0495d Description`
- 원본: "PU 4x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 PU 4배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `e31f0f4b8cee2ac61cccb7dff914b8c6241f9e6a13c1c86534eed77672be2f6f`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/e37712127c62c26adfb370bd/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/21`
- key: `e37712127c62c26adfb370bd Name`
- 원본: "QTS-11 4x (Sandstorm)"
- 번역/원문 유지: "QTS-11 4배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `6a8b45ca9cc06bfbed59f9b5bea3204fcafc025fdcf1a01025f0339b768ade62`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/e37712127c62c26adfb370bd/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/22`
- key: `e37712127c62c26adfb370bd ShortName`
- 원본: "QTS-11"
- 번역/원문 유지: "QTS-11"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `35dbb9498028e62ebc11de299bd0dcd1f770378c9b16b1428f0ec7eff2ae06fd`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/e37712127c62c26adfb370bd/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/23`
- key: `e37712127c62c26adfb370bd Description`
- 원본: "QTS-11 4x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 QTS-11 4배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `dfe2e4a61451e8efc76405b4455437714584336f41df9d6354ee7625c2f7e9a2`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/dd1e274030b58c05af61ccc4/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/24`
- key: `dd1e274030b58c05af61ccc4 Name`
- 원본: "C-More 3x (Sandstorm)"
- 번역/원문 유지: "C-More 3배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `04d20d13ce836b47776cff081d1d83f95348e1f54fb0cc785422f833a2c52b7e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/dd1e274030b58c05af61ccc4/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/25`
- key: `dd1e274030b58c05af61ccc4 ShortName`
- 원본: "3x"
- 번역/원문 유지: "3배율"
- 판정: translated (한국어 변환)

### CANDIDATE `ca5c8141e282d22a43db64c01577b30680847632c9b9aa47c7f4dfdef2d0eaad`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/dd1e274030b58c05af61ccc4/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/26`
- key: `dd1e274030b58c05af61ccc4 Description`
- 원본: "C-More 3x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 C-More 3배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `3ab0af3768f9e28e3cdd08fd7288506a6a7b536e119da97d1a02050d737d8f0e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3b5adb59bb905a7cefc2a68b/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/27`
- key: `3b5adb59bb905a7cefc2a68b Name`
- 원본: "M110 3x (Sandstorm)"
- 번역/원문 유지: "M110 3배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `7170805c5d3fcd27b7554c180e0619c70d7291e8307bba1c7a1fb45558ed8028`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3b5adb59bb905a7cefc2a68b/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/28`
- key: `3b5adb59bb905a7cefc2a68b ShortName`
- 원본: "M110"
- 번역/원문 유지: "M110"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `5b37f1b3dec60f8e1d83956c13bccf2c0ad0cba4e6c9883f908e6e029c5eb3d4`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3b5adb59bb905a7cefc2a68b/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/29`
- key: `3b5adb59bb905a7cefc2a68b Description`
- 원본: "M110 3x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 M110 3배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `3327c8dc0d1efd6ef4f19a8f83a1be694d82e201cc568dc48190385036c64905`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/0ef5fa09f9b6db9be0ae65bb/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/30`
- key: `0ef5fa09f9b6db9be0ae65bb Name`
- 원본: "QBZ 3x (Sandstorm)"
- 번역/원문 유지: "QBZ 3배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `c799a4239b1ed9ca554e0f335219350d9222fc8624db2156feb378df4bae6616`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/0ef5fa09f9b6db9be0ae65bb/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/31`
- key: `0ef5fa09f9b6db9be0ae65bb ShortName`
- 원본: "QBZ 3x"
- 번역/원문 유지: "QBZ 3배율"
- 판정: translated (한국어 변환)

### CANDIDATE `7b3cb0eea64f09196146059ff4374f2bc6eed2e6063a5a40cfbfc43ddf37088d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/0ef5fa09f9b6db9be0ae65bb/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/32`
- key: `0ef5fa09f9b6db9be0ae65bb Description`
- 원본: "QBZ 3x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 QBZ 3배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `0eb142a5fbf319d1f29ba6eb9c207f790b7c64226b5cb2f31e9f9c07e9981083`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/24021d385f3f3df0f05f7af2/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/33`
- key: `24021d385f3f3df0f05f7af2 Name`
- 원본: "QBZ-95 3x (Sandstorm)"
- 번역/원문 유지: "QBZ-95 3배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `c1fa5a069fe828dc4207b142b285f082de391c0fd90da28a82377365b9cf4474`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/24021d385f3f3df0f05f7af2/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/34`
- key: `24021d385f3f3df0f05f7af2 ShortName`
- 원본: "QBZ-95"
- 번역/원문 유지: "QBZ-95"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `e8d10d0d1bbe14cfc700d40f1fc7d38fac6db6015ea1f8078a397cf46bc845a9`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/24021d385f3f3df0f05f7af2/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/35`
- key: `24021d385f3f3df0f05f7af2 Description`
- 원본: "QBZ-95 3x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 QBZ-95 3배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `d93b026aa8ce0397892e6815907e4ef93dc20c5b7aa174438d36c19fcb184a8d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/519d0a5d4abcf348f4721074/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/36`
- key: `519d0a5d4abcf348f4721074 Name`
- 원본: "AUG A3 3x (Sandstorm)"
- 번역/원문 유지: "AUG A3 3배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `895f92b90cd78630860d85c2d0e7c3195182ae726a6bd3688e1f28ed24cddcbd`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/519d0a5d4abcf348f4721074/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/37`
- key: `519d0a5d4abcf348f4721074 ShortName`
- 원본: "AUG A3"
- 번역/원문 유지: "AUG A3"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `4e4bf08a5699218510e0f4d7f022a0b0ca9a54a6b70631f8d3b3c268a60fa68d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/519d0a5d4abcf348f4721074/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/38`
- key: `519d0a5d4abcf348f4721074 Description`
- 원본: "AUG A3 3x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 AUG A3 3배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `01f9fee7e3dfbfcc332e4dd055ad773ccc62a8bd3484e818c20d36f6c070d383`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/c1c9cf20293082ef869de208/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/39`
- key: `c1c9cf20293082ef869de208 Name`
- 원본: "G36 dual sight 3x (Sandstorm)"
- 번역/원문 유지: "G36 이중 조준기 3배율 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `000c4f39387821c5bc89483bd220753517b4459bba493d030a825c02259ccd25`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/c1c9cf20293082ef869de208/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/40`
- key: `c1c9cf20293082ef869de208 ShortName`
- 원본: "G36 DSM"
- 번역/원문 유지: "G36 DSM"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `cdad42183894138be38bb04217765c912d29e0259e01ae864ae8c5444d292156`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/c1c9cf20293082ef869de208/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/41`
- key: `c1c9cf20293082ef869de208 Description`
- 원본: "G36 dual sight 3x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 G36 이중 조준기 3배율입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `bd51c28b0d75c5dbfaabf7a8a7592145930144960d10e5635c081a919c1de974`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/75c8f3a24f92c98486fa640f/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/42`
- key: `75c8f3a24f92c98486fa640f Name`
- 원본: "CT scope 2.5x (Sandstorm)"
- 번역/원문 유지: "CT 2.5배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `70507935b45399d80f14a1813ef965306eb9e7d992b0b12778d3e958811b3bac`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/75c8f3a24f92c98486fa640f/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/43`
- key: `75c8f3a24f92c98486fa640f ShortName`
- 원본: "CT"
- 번역/원문 유지: "CT"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `ca763694dd9aa9ad65d8b2a341be99e40b3e10de2fa2eca53594496e17f01646`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/75c8f3a24f92c98486fa640f/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/44`
- key: `75c8f3a24f92c98486fa640f Description`
- 원본: "CT scope 2.5x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 CT 2.5배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `4178e5a0b5dbb5f08c72b1c95ce5afe3a0fef29157499b62b91134f1d98b14b9`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/1831bacf27ba6af0711ba04d/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/45`
- key: `1831bacf27ba6af0711ba04d Name`
- 원본: "M1C 2.5x (Sandstorm)"
- 번역/원문 유지: "M1C 2.5배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `f44f3dad830674a76ed377521053d588341c9e40b3b281de5fbed448fe44e72d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/1831bacf27ba6af0711ba04d/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/46`
- key: `1831bacf27ba6af0711ba04d ShortName`
- 원본: "M1C"
- 번역/원문 유지: "M1C"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `7bb0d9bfbaabc48fc281235408723607a42761c27927fc628ccaf5310d1711d5`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/1831bacf27ba6af0711ba04d/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/47`
- key: `1831bacf27ba6af0711ba04d Description`
- 원본: "M1C 2.5x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 M1C 2.5배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `87176fa199a5b869ad36eabfd8f18edfc356693bb88c760e151e7a7e7cad903e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/6ec21a77cd2e603d0ac877ce/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/48`
- key: `6ec21a77cd2e603d0ac877ce Name`
- 원본: "AUG A1 1.5x (Sandstorm)"
- 번역/원문 유지: "AUG A1 1.5배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `232cb42138f8cc74d8da00b61547e25678df79177c51de47b0db54775cfebd5e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/6ec21a77cd2e603d0ac877ce/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/49`
- key: `6ec21a77cd2e603d0ac877ce ShortName`
- 원본: "AUG A1"
- 번역/원문 유지: "AUG A1"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `0e7a6d9baaf55324aa486827c014809fe01b4f2ad61a5ee3e3f515e54191476c`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/6ec21a77cd2e603d0ac877ce/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/50`
- key: `6ec21a77cd2e603d0ac877ce Description`
- 원본: "AUG A1 1.5x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 AUG A1 1.5배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `373157ff2da44c06a5428a5d83ee09a326a12ad0dfe45d9cebb754f7e8477b72`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/22d1c44d536bfaba15af4e22/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/51`
- key: `22d1c44d536bfaba15af4e22 Name`
- 원본: "G36 1.5x (Sandstorm)"
- 번역/원문 유지: "G36 1.5배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `7b996f3c519db7d70f7a3fd9fa934f5291d3c445a11fe27739ce51bc36ed81e7`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/22d1c44d536bfaba15af4e22/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/52`
- key: `22d1c44d536bfaba15af4e22 ShortName`
- 원본: "G36"
- 번역/원문 유지: "G36"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `838fb09665f9e787ab9cdafc1852682e5d0f21042451cdf1a069c9c3d0c93078`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/22d1c44d536bfaba15af4e22/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/53`
- key: `22d1c44d536bfaba15af4e22 Description`
- 원본: "G36 1.5x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 G36 1.5배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `f78eca0901a85f7ece659ef28f6a93519e2f048e6b26edfb20a868cd570454df`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a58d0fa5c3eeef11b1283bf9/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/54`
- key: `a58d0fa5c3eeef11b1283bf9 Name`
- 원본: "PKAS 1.5x (Sandstorm)"
- 번역/원문 유지: "PKAS 1.5배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `fb355eeafc90a362a5d749c5572433c20e5d5b0c0591b95bd5a9ffc48b2fe925`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a58d0fa5c3eeef11b1283bf9/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/55`
- key: `a58d0fa5c3eeef11b1283bf9 ShortName`
- 원본: "PKAS"
- 번역/원문 유지: "PKAS"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `6b88e3bb2f947fafaabdda0d4911018beb14091b0c937c5c53c7d453a5302e5a`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a58d0fa5c3eeef11b1283bf9/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/56`
- key: `a58d0fa5c3eeef11b1283bf9 Description`
- 원본: "PKAS 1.5x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 PKAS 1.5배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `132f1244eaff971c367a58a10432279613c13c0036d3c9c246bd7b6ffdd4a2b4`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/5ae2bec5d9e9992e2195f3e7/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/57`
- key: `5ae2bec5d9e9992e2195f3e7 Name`
- 원본: "Hunting 7x (Sandstorm)"
- 번역/원문 유지: "수렵용 7배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `2ba15ee7faf3f1085167d60e122d0d6009864a57c3080a3c66d112900aab3e4c`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/5ae2bec5d9e9992e2195f3e7/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/58`
- key: `5ae2bec5d9e9992e2195f3e7 ShortName`
- 원본: "7x"
- 번역/원문 유지: "7배율"
- 판정: translated (한국어 변환)

### CANDIDATE `01e613681beefd12fd04ed3118d877e6ef738a5f2d0b94aec9a89d535e058805`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/5ae2bec5d9e9992e2195f3e7/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/59`
- key: `5ae2bec5d9e9992e2195f3e7 Description`
- 원본: "Hunting 7x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 수렵용 7배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `00adf6dada5d24c93b533a101b48e7c82cfa1614c4a5f92a5b9ddd9b07975034`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/95ca14d29915c48afd1667f6/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/60`
- key: `95ca14d29915c48afd1667f6 Name`
- 원본: "M3A Ultra 7x (Sandstorm)"
- 번역/원문 유지: "M3A Ultra 7배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `9e2ea2680c96d123efbdfdcabf689e43a81fc417fa81f88ab3d5d77e7f3a98f2`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/95ca14d29915c48afd1667f6/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/61`
- key: `95ca14d29915c48afd1667f6 ShortName`
- 원본: "M3A"
- 번역/원문 유지: "M3A"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `d26b9a144b6210dae6b008e06e049561ad8ae2cff89ab81fffc76dbf0ed1f25c`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/95ca14d29915c48afd1667f6/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/62`
- key: `95ca14d29915c48afd1667f6 Description`
- 원본: "M3A Ultra 7x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 M3A Ultra 7배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `76f8bc9a05ee4eea7335923d666894b19f6193e27f013864a78339501f98344e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/056f8c1d5992590ead183943/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/63`
- key: `056f8c1d5992590ead183943 Name`
- 원본: "M99 7x (Sandstorm)"
- 번역/원문 유지: "M99 7배율 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `69884c9c0c4da33f4017f6402011a79d26072c808ab58cf29f17e5721c248b17`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/056f8c1d5992590ead183943/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/64`
- key: `056f8c1d5992590ead183943 ShortName`
- 원본: "M99"
- 번역/원문 유지: "M99"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `717483ac433cba060663c618e82caf10df390955bcead53d17fb85e505352b5a`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/056f8c1d5992590ead183943/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/65`
- key: `056f8c1d5992590ead183943 Description`
- 원본: "M99 7x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 M99 7배율 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `d82a625cbeb52483a970f7bad918f1759fd944c4c514b249a0563245c5043474`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a0a084be56a458c42bda5a21/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/66`
- key: `a0a084be56a458c42bda5a21 Name`
- 원본: "CompM4 + 2x magnifier (Sandstorm)"
- 번역/원문 유지: "CompM4 도트 조준기 + 2배율 확대경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `9e5d632fcf10638bc6d41f596b54af7fdd7a62955bc74f4066bee4aa79541b99`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a0a084be56a458c42bda5a21/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/67`
- key: `a0a084be56a458c42bda5a21 ShortName`
- 원본: "CompM4 2x"
- 번역/원문 유지: "CompM4 2배율"
- 판정: translated (한국어 변환)

### CANDIDATE `599a3ef4cc957a481e4a9aa89a7f584888b0cba42921cc94b255d74cae88aa1b`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a0a084be56a458c42bda5a21/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/68`
- key: `a0a084be56a458c42bda5a21 Description`
- 원본: "CompM4 + 2x magnifier from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 CompM4 도트 조준기 + 2배율 확대경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `ddfbece39d60901d138b28d1a428255b6a933c3e63482db628c88c62a868e87d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b2244586b17d8fa627c7f506/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/69`
- key: `b2244586b17d8fa627c7f506 Name`
- 원본: "Holographic + 2x magnifier (Sandstorm)"
- 번역/원문 유지: "홀로그래픽 조준기 + 2배율 확대경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `4135d22c7b0cfb28882e31f03f01bd7e925f79b99efa43bae9de47499bf0c4f1`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b2244586b17d8fa627c7f506/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/70`
- key: `b2244586b17d8fa627c7f506 ShortName`
- 원본: "Holo 2x"
- 번역/원문 유지: "홀로 2배율"
- 판정: translated (한국어 변환)

### CANDIDATE `9b1c15dfe5d0c47666d770f9fcfbc54427817e68f776b645ea222c1fb0fb95ef`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b2244586b17d8fa627c7f506/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/71`
- key: `b2244586b17d8fa627c7f506 Description`
- 원본: "Holographic + 2x magnifier from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 홀로그래픽 조준기 + 2배율 확대경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `8f3e8f75757c8a3de79a7e67e760f515574a6d1f84035f9e27a6858ad4186043`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/fec8bebf6ba566d95c263eb8/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/72`
- key: `fec8bebf6ba566d95c263eb8 Name`
- 원본: "Holographic + 2x magnifier (black) (Sandstorm)"
- 번역/원문 유지: "홀로그래픽 조준기 + 2배율 확대경 (검은색) (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `f97fb5eb063aed8789d840afbd926d866cfcf2db39650fad16b2c5d2cab84a3c`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/fec8bebf6ba566d95c263eb8/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/73`
- key: `fec8bebf6ba566d95c263eb8 ShortName`
- 원본: "Holo 2x"
- 번역/원문 유지: "홀로 2배율"
- 판정: translated (한국어 변환)

### CANDIDATE `899748cf74b160bfaecdc7def1d81c457e06f9eea819711f6c094fdd1d8c5dee`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/fec8bebf6ba566d95c263eb8/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/74`
- key: `fec8bebf6ba566d95c263eb8 Description`
- 원본: "Holographic + 2x magnifier (black) from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 홀로그래픽 조준기 + 2배율 확대경 (검은색)입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `3c2711e6394ef9b3727fec77fc3f91b4e227a77b2dd898da32fb794512b0e305`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b3cc0fa347553d7bf2c7c755/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/75`
- key: `b3cc0fa347553d7bf2c7c755 Name`
- 원본: "Kobra + 2x magnifier (Sandstorm)"
- 번역/원문 유지: "코브라 도트 조준기 + 2배율 확대경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `b49ea04331e89228dc684c37c6bf7bd772adc083bedfc35c11360a3f39699331`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b3cc0fa347553d7bf2c7c755/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/76`
- key: `b3cc0fa347553d7bf2c7c755 ShortName`
- 원본: "Kobra 2x"
- 번역/원문 유지: "코브라 2배율"
- 판정: translated (한국어 변환)

### CANDIDATE `f53cbfe05248d9c5c797230fd40c778c95bb347bf2e3112dc8ea5428ade14d95`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b3cc0fa347553d7bf2c7c755/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/77`
- key: `b3cc0fa347553d7bf2c7c755 Description`
- 원본: "Kobra + 2x magnifier from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 코브라 도트 조준기 + 2배율 확대경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `0dc11654266296d215ae19ef40d85f2cdded68b4f7a42ac602b74f5530f21eeb`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/6fa7781a5e3c7dac071ac29d/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/78`
- key: `6fa7781a5e3c7dac071ac29d Name`
- 원본: "MARS + 2x magnifier (Sandstorm)"
- 번역/원문 유지: "MARS 도트 조준기 + 2배율 확대경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `8d6da164bffbeff6404bdea63e9e47fd327710e8603e26a400b1554935e5d2f6`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/6fa7781a5e3c7dac071ac29d/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/79`
- key: `6fa7781a5e3c7dac071ac29d ShortName`
- 원본: "MARS 2x"
- 번역/원문 유지: "MARS 2배율"
- 판정: translated (한국어 변환)

### CANDIDATE `a192d297d1908c389adc9beeef6dff074d275b14fe43a43b95da5c8d08b605ca`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/6fa7781a5e3c7dac071ac29d/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/80`
- key: `6fa7781a5e3c7dac071ac29d Description`
- 원본: "MARS + 2x magnifier from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 MARS 도트 조준기 + 2배율 확대경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `cbcd5ff2be00a60d28e7671a09bce2654e29aa01a3b97fbf24ce580e537f4c14`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/366f3e11fa4578df924930b7/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/81`
- key: `366f3e11fa4578df924930b7 Name`
- 원본: "OKP-7 + 2x magnifier (Sandstorm)"
- 번역/원문 유지: "OKP-7 도트 조준기 + 2배율 확대경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `81733deaddaab8834bc8efe06471e7aa6bcc5071b8d334d0dbfbdac2a6294278`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/366f3e11fa4578df924930b7/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/82`
- key: `366f3e11fa4578df924930b7 ShortName`
- 원본: "OKP 2x"
- 번역/원문 유지: "OKP 2배율"
- 판정: translated (한국어 변환)

### CANDIDATE `ce13e412181d8026904f1edcdc61d58e57a9fc14cc5fcc50a380552024750f51`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/366f3e11fa4578df924930b7/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/83`
- key: `366f3e11fa4578df924930b7 Description`
- 원본: "OKP-7 + 2x magnifier from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 OKP-7 도트 조준기 + 2배율 확대경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `e20f992eeeff5a98053e130180acc3d4a25445c07a3c930bed43f1c8f3c65fd7`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/19bee3cd906e8dab4ec1d7c6/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/84`
- key: `19bee3cd906e8dab4ec1d7c6 Name`
- 원본: "Romero T8 + 2x magnifier (Sandstorm)"
- 번역/원문 유지: "로메로 T8 도트 조준기 + 2배율 확대경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `5bb3e86970ca28943a6f294bc7ec3822d392d05fab30e9107140214f163032c0`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/19bee3cd906e8dab4ec1d7c6/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/85`
- key: `19bee3cd906e8dab4ec1d7c6 ShortName`
- 원본: "T8 2x"
- 번역/원문 유지: "T8 2배율"
- 판정: translated (한국어 변환)

### CANDIDATE `f2093925d828611702cf5c6d63d9d07fcbcd315405af989fe873ec4d2b8b04fd`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/19bee3cd906e8dab4ec1d7c6/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/86`
- key: `19bee3cd906e8dab4ec1d7c6 Description`
- 원본: "Romero T8 + 2x magnifier from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 로메로 T8 도트 조준기 + 2배율 확대경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `20f20abef158e06e284b29598433533ccd4f9d41900543488cd4c3e241ed1fee`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/335dcf055c868cda2c0546a1/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/87`
- key: `335dcf055c868cda2c0546a1 Name`
- 원본: "LPVO 3-6x (Sandstorm)"
- 번역/원문 유지: "LPVO 3~6배율 가변 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `55f74f40aa913b7a0961cdeeaab205e6a73b7eba5646fb98533ffefbd3d25e75`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/335dcf055c868cda2c0546a1/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/88`
- key: `335dcf055c868cda2c0546a1 ShortName`
- 원본: "LPVO"
- 번역/원문 유지: "LPVO"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `82475676a54125cd574c655738aa8a5aa1cb43cc92767dea953ac03349ae9173`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/335dcf055c868cda2c0546a1/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/89`
- key: `335dcf055c868cda2c0546a1 Description`
- 원본: "LPVO 3-6x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 LPVO 3~6배율 가변 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `7ed59f782c9eab996a85e4c903463b7f4d8b8e8ec75fce86374ed06babb41b80`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a395af4c4b197afb5e316b8c/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/90`
- key: `a395af4c4b197afb5e316b8c Name`
- 원본: "LRT 3-6x (Sandstorm)"
- 번역/원문 유지: "LRT 3~6배율 가변 조준경 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `00f11674034ce6352e7fdb2eecb74a35bfb91eda65ea0f7bf4825a8f3c2bb076`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a395af4c4b197afb5e316b8c/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/91`
- key: `a395af4c4b197afb5e316b8c ShortName`
- 원본: "LRT"
- 번역/원문 유지: "LRT"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `aa1f6c5eac427493be25ec5ea4a503613c39c49c19f0c86ee73eebba98f83cd4`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/a395af4c4b197afb5e316b8c/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/92`
- key: `a395af4c4b197afb5e316b8c Description`
- 원본: "LRT 3-6x from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 LRT 3~6배율 가변 조준경입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `2ec4f2db6968e0f57ef234118baa785351820baa4c38f049b597a3d06844439a`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/43537f5b85d7be90a75db100/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/93`
- key: `43537f5b85d7be90a75db100 Name`
- 원본: "Kobra (Sandstorm)"
- 번역/원문 유지: "코브라 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `51e4c4536a62c530b0d3b1c7366b2ff3dd523c28a394ec6472f3ae8025fad5ce`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/43537f5b85d7be90a75db100/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/94`
- key: `43537f5b85d7be90a75db100 ShortName`
- 원본: "Kobra"
- 번역/원문 유지: "코브라"
- 판정: translated (한국어 변환)

### CANDIDATE `5d5ccc5ab2455f2679e8c80d1dd38df014fa9737e2f9aaa43c47eab3154315e6`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/43537f5b85d7be90a75db100/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/95`
- key: `43537f5b85d7be90a75db100 Description`
- 원본: "Kobra from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 코브라 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `2c7f1f18aecd58b8ff5702e2bab16b2d64332fa0e79f5270f6619f41108b3589`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3989e625e6568bec9dce1194/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/96`
- key: `3989e625e6568bec9dce1194 Name`
- 원본: "CompM4 (Sandstorm)"
- 번역/원문 유지: "CompM4 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `5be3ae1e98dbedfe518e74ed134b4a7ff523cabca2e5c9f5cfde76e9f7f96dcf`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3989e625e6568bec9dce1194/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/97`
- key: `3989e625e6568bec9dce1194 ShortName`
- 원본: "CompM4"
- 번역/원문 유지: "CompM4"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `88518301ea9e05be0e32f77783f0a9296d052e674f12314b21c4af1d6cb3ee47`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3989e625e6568bec9dce1194/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/98`
- key: `3989e625e6568bec9dce1194 Description`
- 원본: "CompM4 from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 CompM4 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `a0e3179c68d39195fa1c4529d9c6cdbd5ce19635af865a8e155b9225d2ba7032`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/76045c1d32c402fc3f7a39f4/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/99`
- key: `76045c1d32c402fc3f7a39f4 Name`
- 원본: "Holographic (Sandstorm)"
- 번역/원문 유지: "홀로그래픽 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `353bfb3e300d79e5bc93a29890442ca26fa279f5318ce776253dfaf51f573c68`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/76045c1d32c402fc3f7a39f4/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/100`
- key: `76045c1d32c402fc3f7a39f4 ShortName`
- 원본: "Holo"
- 번역/원문 유지: "홀로"
- 판정: translated (한국어 변환)

### CANDIDATE `c0549ce02476b40186fdabc07da3ecf47a88863635c10d4c47919f5cc01c33f3`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/76045c1d32c402fc3f7a39f4/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/101`
- key: `76045c1d32c402fc3f7a39f4 Description`
- 원본: "Holographic from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 홀로그래픽 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `71436b134bfe2a6514d0eafcfcd41b87c887f926b0c0016b75aa5624a9b5cf10`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/61279cfdb2a342d520ba1737/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/102`
- key: `61279cfdb2a342d520ba1737 Name`
- 원본: "Holographic (black) (Sandstorm)"
- 번역/원문 유지: "홀로그래픽 조준기 (검은색) (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `56531bae5281bea8f278a794e49808bf1357dfb6709c52bc23143ca0e7100ee1`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/61279cfdb2a342d520ba1737/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/103`
- key: `61279cfdb2a342d520ba1737 ShortName`
- 원본: "Holo"
- 번역/원문 유지: "홀로"
- 판정: translated (한국어 변환)

### CANDIDATE `1c82ba702270eb4fefd967cd0d60c8d81bd01e24a219426f51eb3d1b581fcc1a`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/61279cfdb2a342d520ba1737/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/104`
- key: `61279cfdb2a342d520ba1737 Description`
- 원본: "Holographic (black) from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 홀로그래픽 조준기 (검은색)입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `58d3339339cd420ca32848d8e2e13999fabdb32662badaa3b397d42f483de6cc`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3a5025a149f579524df66a1f/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/105`
- key: `3a5025a149f579524df66a1f Name`
- 원본: "MARS (Sandstorm)"
- 번역/원문 유지: "MARS 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `9569a5c82682a98df781f086df1a81e500bf0697931f0e3caa89b4f15eca3dfb`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3a5025a149f579524df66a1f/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/106`
- key: `3a5025a149f579524df66a1f ShortName`
- 원본: "MARS"
- 번역/원문 유지: "MARS"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `0cded12c39b52e749616bd610ffc6b318cb394d0e47477d666c42ed9a9e4fb06`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/3a5025a149f579524df66a1f/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/107`
- key: `3a5025a149f579524df66a1f Description`
- 원본: "MARS from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 MARS 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `1c1708d45f94a761da281973ea289333107b5dd0ec090203203b2623c612f963`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/f0b4903c3e41d1702ec86700/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/108`
- key: `f0b4903c3e41d1702ec86700 Name`
- 원본: "Trijicon MRO (Sandstorm)"
- 번역/원문 유지: "트리지콘 MRO 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `5509efac3d40d1ee809dc7a6bc5dd2c910f64a95ef16e0c3c254c5c0efd9dd96`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/f0b4903c3e41d1702ec86700/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/109`
- key: `f0b4903c3e41d1702ec86700 ShortName`
- 원본: "MRO"
- 번역/원문 유지: "MRO"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `2c6e616ee9c73c694ba5414fcc585895873c9e4ceb1d5d75523ce0f944b38a5c`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/f0b4903c3e41d1702ec86700/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/110`
- key: `f0b4903c3e41d1702ec86700 Description`
- 원본: "Trijicon MRO from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 트리지콘 MRO 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `50888e19a806094b2144fa0a42d194504ba7ff8839fd4886033ecafe62563aa7`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/583b5ef2d7aa77f470e18682/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/111`
- key: `583b5ef2d7aa77f470e18682 Name`
- 원본: "OKP-7 (Sandstorm)"
- 번역/원문 유지: "OKP-7 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `9f4e050d54a4a7fa256bfa464d2bb7593b61f007cb88808f1008e9641e3bd19a`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/583b5ef2d7aa77f470e18682/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/112`
- key: `583b5ef2d7aa77f470e18682 ShortName`
- 원본: "OKP-7"
- 번역/원문 유지: "OKP-7"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `369b9db702ee995454b3f8b681e8a07ff05b869c627f24be48d887b6e4b32936`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/583b5ef2d7aa77f470e18682/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/113`
- key: `583b5ef2d7aa77f470e18682 Description`
- 원본: "OKP-7 from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 OKP-7 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `73885ce6d276af77683784bc1e7b872954a637689bedc267879ae9d0b810bb8e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/48766b037fc36952b688ae31/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/114`
- key: `48766b037fc36952b688ae31 Name`
- 원본: "PKO-6 (Sandstorm)"
- 번역/원문 유지: "PKO-6 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `acd82e6c1272391dbfccf39054789d0b94527215198c46fb9c2098ba892b4b6d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/48766b037fc36952b688ae31/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/115`
- key: `48766b037fc36952b688ae31 ShortName`
- 원본: "PKO-6"
- 번역/원문 유지: "PKO-6"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `608c49f6c606939371f80674036b21b51ae4633b6ecb8f4ce916c707c4b7cdef`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/48766b037fc36952b688ae31/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/116`
- key: `48766b037fc36952b688ae31 Description`
- 원본: "PKO-6 from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 PKO-6 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `5d9b02e6548ff968c047827f3c7104cc2309e36e8dfe9f10a4fe68d7c816ec2f`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/2e4f015fb588a5aae55d59fe/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/117`
- key: `2e4f015fb588a5aae55d59fe Name`
- 원본: "Romero T8 (Sandstorm)"
- 번역/원문 유지: "로메로 T8 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `1c31fd71df8ce7a35ae7a13711521896be2fb572aed3a392e6b4c1871b6dbf9a`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/2e4f015fb588a5aae55d59fe/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/118`
- key: `2e4f015fb588a5aae55d59fe ShortName`
- 원본: "T8"
- 번역/원문 유지: "T8"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `16e8123996dc7d847d9587e8bec1e4debb4dd71bbf870df7c9084719aec711ed`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/2e4f015fb588a5aae55d59fe/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/119`
- key: `2e4f015fb588a5aae55d59fe Description`
- 원본: "Romero T8 from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 로메로 T8 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `25a6e3604e958bbc3c1fd26e72d7dfbe6a98f6a99fd58205bf60c47484c66438`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b33f7ce69dec8d52ffefa284/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/120`
- key: `b33f7ce69dec8d52ffefa284 Name`
- 원본: "Romero T8 (black) (Sandstorm)"
- 번역/원문 유지: "로메로 T8 도트 조준기 (검은색) (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `a92d670cbb47f1d8a1bd49d2b537c21008991879e7474c6da15c73cf20ea629e`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b33f7ce69dec8d52ffefa284/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/121`
- key: `b33f7ce69dec8d52ffefa284 ShortName`
- 원본: "T8"
- 번역/원문 유지: "T8"
- 판정: source_kept (표시 모델/식별 약어 유지)

### CANDIDATE `72f97ca322024c6608028c633b4cd72e1a865a573a7777c7858137dbc636ce76`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/b33f7ce69dec8d52ffefa284/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/122`
- key: `b33f7ce69dec8d52ffefa284 Description`
- 원본: "Romero T8 (black) from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 로메로 T8 도트 조준기 (검은색)입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `736859c7e4acdabe77aedfe2fb971e677b978f7106cd3ad73e8bc9fbb182f233`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/98e40957d78c4365ee0e8a35/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/123`
- key: `98e40957d78c4365ee0e8a35 Name`
- 원본: "P90 ring sight (Sandstorm)"
- 번역/원문 유지: "P90 링 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `0a258cfead90071af2dce3ca882b4696388ee62adcd6752aeb3417ef272e6cc1`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/98e40957d78c4365ee0e8a35/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/124`
- key: `98e40957d78c4365ee0e8a35 ShortName`
- 원본: "Ring"
- 번역/원문 유지: "링"
- 판정: translated (한국어 변환)

### CANDIDATE `a4c6373cf126e1db6b9440591108d074dd8d2881aedbf9a64355fe3401052cb6`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/98e40957d78c4365ee0e8a35/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/125`
- key: `98e40957d78c4365ee0e8a35 Description`
- 원본: "P90 ring sight from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 P90 링 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `3761ee78a5ab5ac4c0e9a0f7e16e799a602376306c18386a705ad59f5ee3a854`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/0d07521204987836b42d44d8/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/126`
- key: `0d07521204987836b42d44d8 Name`
- 원본: "Insurgent pistol optic (Sandstorm)"
- 번역/원문 유지: "반군용 권총 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `409256e4a579a6d7c1f90a4ee3a37499c0775b15a1e39deae750fd6a1cdfb062`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/0d07521204987836b42d44d8/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/127`
- key: `0d07521204987836b42d44d8 ShortName`
- 원본: "Pistol RDS"
- 번역/원문 유지: "권총 RDS"
- 판정: translated (한국어 변환)

### CANDIDATE `8203fa2b67238fbd77932aad5b1da7e0b1a21d9858e86f29fc702457256749f5`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/0d07521204987836b42d44d8/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/128`
- key: `0d07521204987836b42d44d8 Description`
- 원본: "Insurgent pistol optic from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 반군용 권총 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

### CANDIDATE `b524033565e8cad1648b309c0e3ba91dbacb7c1a2639d8260822d6e0bed06d6d`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/aa77195644d6293bd912c426/locales/en/name`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/129`
- key: `aa77195644d6293bd912c426 Name`
- 원본: "Security pistol optic (Sandstorm)"
- 번역/원문 유지: "보안군용 권총 도트 조준기 (샌드스톰)"
- 판정: translated (한국어 변환)

### CANDIDATE `f759d0d0e2dd89d1d7701d5e32bf400eb9a24cebb45a06ed6c026704adb54357`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/aa77195644d6293bd912c426/locales/en/shortName`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/130`
- key: `aa77195644d6293bd912c426 ShortName`
- 원본: "Pistol RDS"
- 번역/원문 유지: "권총 RDS"
- 판정: translated (한국어 변환)

### CANDIDATE `fe8cd3281a61cc01172c7eee327b121125d4a4e7b4c4b9d54f89577eedc8f85b`
- 원본 파일: `SankeseArms-main/release/SPT_Runtime/user/mods/InsScopes/db/CustomItems/InsScopes.json`; locator: `/aa77195644d6293bd912c426/locales/en/description`
- 애드온 행: `translations/Sankese Arms - InsScopes.json` `/channels/locale/131`
- key: `aa77195644d6293bd912c426 Description`
- 원본: "Security pistol optic from Insurgency: Sandstorm, with its own mount and reticle."
- 번역/원문 유지: "인서전시: 샌드스톰에 등장하는 보안군용 권총 도트 조준기입니다. 전용 마운트와 조준선을 갖추고 있습니다."
- 판정: translated (한국어 변환)

