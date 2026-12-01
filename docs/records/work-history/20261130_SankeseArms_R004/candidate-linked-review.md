# Sankese Arms R004 — Mauser C96 퀘스트 원본·목표·한국어 대응 검토

- 원본: `SankeseArms-main.zip` → `release/SPT_Runtime/user/mods/MauserC96/db/CustomQuests/mechanic/Locales/en.json` 및 `Quests/C96.json`.
- `src/MauserC96.Server/Mod.cs`: `CreateCustomQuests(Assembly.GetExecutingAssembly())`; 상인 ID `5a7c2eca46aef81a7ca2145d` = 메카닉.
- 44개 로케일 키 중 실제 영어가 있는 20개: 4퀘스트 × 제목/설명/시작 대사/성공 대사/목표. 원본 빈 문자열 24개에는 임의 번역을 생성하지 않음.
- 원본 조건 ID: `310→312` 세관 스캐브 5, `320→332` 인터체인지 스캐브 5, `330→352` 삼림 스캐브 5, `340→372` 모든 지역 PMC 3. 모두 `Mauser C96` 무기 ID `6c96a0de0c0de00000000a01` 필요.
- 각 대사는 메카닉 본인의 직접 발화. 제목과 목표는 narration. 수치/지도/화자 및 문단 분리를 원본과 대조했으며 번역 본문에 원문 또는 모드 크레딧을 수동 중복하지 않음.
- 실제 WTT 서비스의 `kr` 언어 등록 및 부모 `MergeGlobal` 최종 서버 raw 값은 런타임 증거가 없어 미확인. 완료 판정은 원문·로더 정적 조사 범위에 한정.

### CANDIDATE `01b953f346ed5dfc6f66bda1d6445cac4bea1a2b11d5c6ffaa9ebeafc98b0dac`
- 퀘스트: `6c96a0de0c0de00000000310` / 로케일 키: `6c96a0de0c0de00000000310 name` / 원본 locator `/6c96a0de0c0de00000000310 name`
- 원본 메시지 필드: `name`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/6`
- source: "Field Day"
- translation: "현장 시험"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `00e80e4e3d2517af889df1458000b737522b30ffd164e70ce5882d9b3799448d`
- 퀘스트: `6c96a0de0c0de00000000310` / 로케일 키: `6c96a0de0c0de00000000310 description` / 원본 locator `/6c96a0de0c0de00000000310 description`
- 원본 메시지 필드: `description`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/7`
- source: "Something came in that I don't usually handle. A broomhandle Mauser, older than this whole city, rechambered for Tokarev rounds. Somebody's grandfather carried it, and somebody else kept it oiled in a cellar through everything. I've stripped it, cleaned it and replaced two springs. On the bench it works. On the bench everything works.\n\nI don't hand out my guns. You know that. But you bring things back in one piece, so: take it to Customs and use it on Scavs. Five is enough. Tell me how it feeds, how it points, whether the sights are honest. And bring it back clean."
- translation: "평소에 내가 다루지 않는 물건이 하나 들어왔네. 이 도시보다도 오래된 빗자루 손잡이 마우저지. 토카레프 탄을 쓰도록 약실이 개조되어 있어. 누군가의 할아버지가 들고 다녔고, 또 다른 누군가는 숱한 난리 속에서도 지하실에 넣어 기름칠하며 보관했겠지. 분해해서 닦고 스프링 두 개를 교체했어. 작업대에서는 잘 돌아가더군. 물론 작업대에서야 뭐든 잘 돌아가지.\n\n난 내 총을 아무한테나 내주지 않아. 자네도 알잖나. 하지만 자네는 물건을 망가뜨리지 않고 가져오니까, 이걸 세관으로 가져가서 스캐브를 상대로 써 보게. 다섯 명이면 충분해. 급탄은 잘 되는지, 겨눌 때는 어떤지, 조준기는 믿을 만한지 알려줘. 그리고 깨끗이 닦아서 돌려주게."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `067263d03d39f84ca3943aa6dc3044ffbd24a3421462ffb487bf3822dcf84ac0`
- 퀘스트: `6c96a0de0c0de00000000310` / 로케일 키: `6c96a0de0c0de00000000310 startedMessageText` / 원본 locator `/6c96a0de0c0de00000000310 startedMessageText`
- 원본 메시지 필드: `startedMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/8`
- source: "Clips load from the top with the bolt open. Thumb the rounds down, pull the clip, let the bolt go. You'll get it."
- translation: "노리쇠를 열어 둔 상태에서 위쪽으로 장전 클립을 끼우게. 엄지로 탄약을 아래로 밀어 넣고 클립을 뺀 다음 노리쇠를 전진시키면 돼. 자네라면 할 수 있겠지."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `7d3c3752c8eba7729adc794f665a4edf7e5e13390b71355ff0e51aad76d39355`
- 퀘스트: `6c96a0de0c0de00000000310` / 로케일 키: `6c96a0de0c0de00000000310 successMessageText` / 원본 locator `/6c96a0de0c0de00000000310 successMessageText`
- 원본 메시지 필드: `successMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/9`
- source: "Five, and it didn't jam once? Good. The old men who designed it knew their trade. Keep it for now. I'm not done with it."
- translation: "다섯 명을 상대했는데 한 번도 걸리지 않았다고? 좋아. 이걸 설계한 옛 기술자들은 솜씨가 좋았군. 당분간은 자네가 갖고 있게. 아직 확인할 게 남았으니까."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `dd82712c733cc87bb6fcd32496ffa0825b96c46d27d33eee1e6981c2983dc7a1`
- 퀘스트: `6c96a0de0c0de00000000310` / 로케일 키: `6c96a0de0c0de00000000312` / 원본 locator `/6c96a0de0c0de00000000312`
- 원본 메시지 필드: `conditions`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/10`
- source: "Eliminate Scavs on Customs with the Mauser C96"
- translation: "세관에서 마우저 C96으로 스캐브 5명 처치하기"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `6c4b028bf9f819cb31df3ac772d5ffeb2c94fc7e3d1dd4a3bbdeda6c5bfbc34e`
- 퀘스트: `6c96a0de0c0de00000000320` / 로케일 키: `6c96a0de0c0de00000000320 name` / 원본 locator `/6c96a0de0c0de00000000320 name`
- 원본 메시지 필드: `name`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/11`
- source: "Broomhandle"
- translation: "빗자루 손잡이"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `ec724f37aee2552b3f4f66dd3e48ed74ec04153a7d93ff813b1ecb24ba8195c8`
- 퀘스트: `6c96a0de0c0de00000000320` / 로케일 키: `6c96a0de0c0de00000000320 description` / 원본 locator `/6c96a0de0c0de00000000320 description`
- 원본 메시지 필드: `description`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/12`
- source: "Customs is open ground. I want to know how the Mauser handles inside, where things happen close and fast. Interchange. The mall is full of Scavs who think a shopping cart is cover. Five of them, with the C96 only.\n\nWatch the reloads. If a clip binds in the guides, I want to know which clip and how many rounds were in it."
- translation: "세관은 탁 트인 곳이지. 난 가까운 거리에서 순식간에 일이 벌어지는 실내에서 이 마우저가 어떻게 작동하는지 알고 싶네. 인터체인지로 가게. 쇼핑 카트가 엄폐물이 된다고 믿는 스캐브들이 쇼핑몰에 가득하니까. C96만 써서 다섯 명을 처리해.\n\n재장전할 때 잘 살펴보게. 장전 클립이 가이드에 걸린다면 어느 클립이었는지, 그때 탄약이 몇 발 들어 있었는지 알려줘."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `f3ab9944e707bfbd42f41bddbb7a16852613628cea6db4f57dffff3b9a0fb168`
- 퀘스트: `6c96a0de0c0de00000000320` / 로케일 키: `6c96a0de0c0de00000000320 startedMessageText` / 원본 locator `/6c96a0de0c0de00000000320 startedMessageText`
- 원본 메시지 필드: `startedMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/13`
- source: "Inside the mall. Short distances. Don't let it get out of your hand."
- translation: "쇼핑몰 안이야. 교전 거리가 짧지. 총을 놓치지 말게."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `493dafe37a3506564349b057775c31839b1105ada07a5a80174aa2da67b70bff`
- 퀘스트: `6c96a0de0c0de00000000320` / 로케일 키: `6c96a0de0c0de00000000320 successMessageText` / 원본 locator `/6c96a0de0c0de00000000320 successMessageText`
- 원본 메시지 필드: `successMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/14`
- source: "No binding? Then those clips are better than the ones I bought for the TT last winter. Here, these Pst rounds are hotter. It'll take them."
- translation: "클립이 걸리지 않았다고? 그렇다면 그 클립들은 지난겨울에 내가 TT용으로 산 것들보다 낫군. 자, 이 Pst 탄은 장약이 더 강해. 이 총이라면 감당할 거야."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `371a57fc501207159b3d2c604f5caa528958ec380a8dd93381daf6d4c12e624b`
- 퀘스트: `6c96a0de0c0de00000000320` / 로케일 키: `6c96a0de0c0de00000000332` / 원본 locator `/6c96a0de0c0de00000000332`
- 원본 메시지 필드: `conditions`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/15`
- source: "Eliminate Scavs on Interchange with the Mauser C96"
- translation: "인터체인지에서 마우저 C96으로 스캐브 5명 처치하기"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `c4e526d99962e3dbd652a40640db196ad54a40349b03e75e769889a9770d4de3`
- 퀘스트: `6c96a0de0c0de00000000330` / 로케일 키: `6c96a0de0c0de00000000330 name` / 원본 locator `/6c96a0de0c0de00000000330 name`
- 원본 메시지 필드: `name`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/16`
- source: "Old Iron"
- translation: "낡은 쇳덩이"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `ee0c7e022c2e7816d6e418168c0d1ed4b4f618f90eb7c1beceab943c316d625c`
- 퀘스트: `6c96a0de0c0de00000000330` / 로케일 키: `6c96a0de0c0de00000000330 description` / 원본 locator `/6c96a0de0c0de00000000330 description`
- 원본 메시지 필드: `description`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/17`
- source: "The rear sight on that pistol is marked out to a thousand metres. A thousand. Whoever stamped it was an optimist, but the barrel is longer than anything else you can put in a holster, and I want to see what it does past fifty metres.\n\nWoods. Five Scavs with the C96. Take your time, take the shot, and tell me where it lands."
- translation: "그 권총의 가늠자에는 1,000미터까지 눈금이 새겨져 있더군. 천 미터라니. 그걸 새긴 사람은 꽤 낙관적이었겠지. 그래도 총열은 권총집에 들어가는 어떤 총보다 길어. 50미터 너머에서 얼마나 잘 맞는지 보고 싶군.\n\n삼림으로 가게. C96으로 스캐브 다섯 명을 처리해. 서두르지 말고 차분히 조준해서 쏜 다음 탄착이 어땠는지 알려줘."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `0a58170450ba5d75b9406b0fd469a2bd86c6f0677e61c48ed5bfbda8525ab71d`
- 퀘스트: `6c96a0de0c0de00000000330` / 로케일 키: `6c96a0de0c0de00000000330 startedMessageText` / 원본 locator `/6c96a0de0c0de00000000330 startedMessageText`
- 원본 메시지 필드: `startedMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/18`
- source: "Don't chase the thousand-metre mark. Use the notch and hold over a little past a hundred."
- translation: "천 미터 눈금을 믿진 말게. 가늠자 홈에 맞춰 조준하고, 100미터를 조금 넘는 거리에서는 약간 높여 겨누게."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `789656eedf6b7517587bb288553126189671ac06ba76138ec64165789215ac1b`
- 퀘스트: `6c96a0de0c0de00000000330` / 로케일 키: `6c96a0de0c0de00000000330 successMessageText` / 원본 locator `/6c96a0de0c0de00000000330 successMessageText`
- 원본 메시지 필드: `successMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/19`
- source: "Good groups at that range, from a pistol made before anyone here was born. I found two more of these in the same lot. If you want one of your own, it's on my shelf now."
- translation: "여기 있는 누구보다도 오래전에 만들어진 권총으로 그 거리에서 탄착군이 잘 모였다고? 같은 물량에서 이 총을 두 정 더 찾아냈네. 자네 것도 하나 갖고 싶다면 이제 내 진열대에 올려 뒀어."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `9bde317dd422a5be3051683bbd7df7abdbe6f48163b86ee6d0c6c521326b2d36`
- 퀘스트: `6c96a0de0c0de00000000330` / 로케일 키: `6c96a0de0c0de00000000352` / 원본 locator `/6c96a0de0c0de00000000352`
- 원본 메시지 필드: `conditions`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/20`
- source: "Eliminate Scavs in Woods with the Mauser C96"
- translation: "삼림에서 마우저 C96으로 스캐브 5명 처치하기"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `e81472d4a9baaf09852d6440d6804fa1bd2e103ad8e22da03e7aaf5f97d8e104`
- 퀘스트: `6c96a0de0c0de00000000340` / 로케일 키: `6c96a0de0c0de00000000340 name` / 원본 locator `/6c96a0de0c0de00000000340 name`
- 원본 메시지 필드: `name`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/21`
- source: "Heirloom"
- translation: "가보"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `f1a4d8316fc0e86a42b87c99d550343abaf0174198d5bcbcfb3134c0748efa4e`
- 퀘스트: `6c96a0de0c0de00000000340` / 로케일 키: `6c96a0de0c0de00000000340 description` / 원본 locator `/6c96a0de0c0de00000000340 description`
- 원본 메시지 필드: `description`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/22`
- source: "Scavs don't tell me much more. They panic, they miss, they run. What I need to know is whether this old pistol holds up against somebody who trains, wears plates and shoots back.\n\nThree PMCs, any location, with the C96. After that I'll stop calling it a loan."
- translation: "스캐브들만 상대해선 더 알아낼 게 없어. 겁을 먹고, 빗맞히고, 달아나기 바쁘니까. 내가 궁금한 건 이 낡은 권총이 훈련을 받고 방탄판을 착용한 채 반격까지 하는 상대에게도 통하는지야.\n\n어느 지역이든 상관없어. C96으로 PMC 세 명을 처리해. 그다음에는 더 이상 빌려준 총이라고 하지 않겠네."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `a92e6d6723a07df293130636d8d993117a7c33813ac7aa435363311a14a129a7`
- 퀘스트: `6c96a0de0c0de00000000340` / 로케일 키: `6c96a0de0c0de00000000340 startedMessageText` / 원본 locator `/6c96a0de0c0de00000000340 startedMessageText`
- 원본 메시지 필드: `startedMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/23`
- source: "Aim for the face. The cartridge is fast but the plates don't care."
- translation: "얼굴을 겨냥하게. 탄속은 빠르지만 방탄판에는 별 소용이 없으니까."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `40f3792d293f11f49817601f8f7ea12aa50e79861c382aa2dd592608ef99da9d`
- 퀘스트: `6c96a0de0c0de00000000340` / 로케일 키: `6c96a0de0c0de00000000340 successMessageText` / 원본 locator `/6c96a0de0c0de00000000340 successMessageText`
- 원본 메시지 필드: `successMessageText`, 화자: `issuer`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/24`
- source: "Then it's yours. Some things are worth keeping just because they still work. Look after it better than the last owner did, and that man looked after it very well."
- translation: "그럼 이제 자네 거야. 아직 제대로 작동한다는 이유만으로도 간직할 가치가 있는 물건이 있지. 이전 주인보다 더 잘 관리하게. 그 사람도 이 총을 무척 아꼈지만 말이야."
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

### CANDIDATE `cf6a084d773bb91dd18f1587fdc8e841296a3e5acb71202574d2a97e4495797f`
- 퀘스트: `6c96a0de0c0de00000000340` / 로케일 키: `6c96a0de0c0de00000000372` / 원본 locator `/6c96a0de0c0de00000000372`
- 원본 메시지 필드: `conditions`, 화자: `narration`, 상인 ID: `5a7c2eca46aef81a7ca2145d`
- 애드온 번역 행: `translations/Sankese Arms - Mauser C96.json` `/channels/locale/25`
- source: "Eliminate PMC operatives with the Mauser C96 on any location"
- translation: "지역에 관계없이 마우저 C96으로 PMC 3명 처치하기"
- 판정: 영어 실제 필드와 키 일치; 한국어 문체·숫자·원문 문단 대조(정적); 실제 게임 미검증.

