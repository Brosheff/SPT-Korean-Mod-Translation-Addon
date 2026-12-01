using System.Reflection;
using System.Text.Json;
using SPTarkov.Common.Models.Logging;
using SPTarkov.DI.Annotations;
using SPTarkov.Server.Core.DI;
using SPTarkov.Server.Core.Models.Spt.Tables;

namespace SPT_Mod_Korean_Server;

// Only individually audited native Korean objective errors in Shinni's 0.4.2.
// Never change the original mod files, quest conditions, rewards or non-Korean locales.
// A different translator's or version's current locale value is protected.
[Injectable(TypePriority = OnLoadOrder.PostLoad + 105)]
public sealed class QuestBackportLocales(
    ISptLogger<QuestBackportLocales> logger,
    LocaleTable localeTable,
    TemplateTable templateTable) : IOnLoad
{
    private const string ProfileId = "com.shinniuwu.questsbackport";
    private const string ModVersion = "0.4.2";
    private const string ModFolder = "ShinnisQuestsBackport";
    private const int ExpectedQuestCount = 443;
    private const string KnownNewQuest = "69ce204c8702b378f9091e4b";

    // These are the original *shipped* Korean values, not replacement text.
    // They are verified against the installed 0.4.2 KR/EN files before use.
    private static readonly Dictionary<string, string> OriginalKorean = new(StringComparer.Ordinal)
    {
        ["5ec79fb273279f683254baaa"] = "[Dr.Lupo의 커피 원두] 건네주기",
        ["5f75d4558f70ca7a1d684dac"] = "[42번째 시그니처 블렌드 잉글리시 티] 건네주기",
        ["5f75d521edb90b73913272a3"] = "[Veritas 기타 피크] 건네주기",
        ["60d074ef401d874962160aee"] = "[LVNDMARK의 쥐약] 건네주기",
        ["64b694c8a857ea477002a408"] = "삼림(Woods)에서 볼트 액션 소총을 사용하여 헤드샷으로 PMC 사살하기",
        ["65e08aa9f5879b2586d5fd4c"] = "그라운드 제로(Ground Zero) 혹은 서 UNTAR 헬멧과 방탄복을 착용한 상태로 5.56x45 UN 화기를 사용하여 스캐브 사살하기",
        ["69c2745137b8de0e367891c6"] = "등대(Lighthouse)에서 삼림(Woods)로 가는 길을 MS200 마커로 표시하기",
        ["6a5cd2178fd7c2b201032f41"] = "리저브(Reserve)에서 7.62x51 돌격소총 혹은 DMR로 아무 표적 사살하기",
        ["6a7af67630b640e1392221b7"] = "등대(Lighthouse)에서 아무 7.62x39 구경 화기로 흉부 혹은 복부 사격으로 아무 표적 사살하기",
        ["6a7af6808295795b9de6d790"] = "등대(Lighthouse)에서 아무 7.62x51 구경 화기로 흉부 혹은 복부 사격으로 아무 표적 사살하기",
        ["5979fc2686f77426d702a0f2"] = "세관(Customs)에서 보안 부장의 과거 시절에 대한 정보 찾기",
        ["5a044a6c86f7747370402d91"] = "헬스 리조트의 폐쇄된 구역 열쇠 획득하기",
        ["5a3fbab086f77421593d9bf0"] = "배달부가 숨겨둔 물건의 위치 찾기",
        ["5a3fbabc86f774231d75afbe"] = "배달부의 시체 찾기",
        ["5a3fbdb086f7745a554f0c31"] = "공장(Factory)맵 3층 복도의 잠긴 방 확인하기",
        ["5a3fc03286f77414d64f9941"] = "기숙사 214호에 들어갈 방법 찾기",
        ["5a68760f86f7743cc55d8709"] = "헬스 리조트의 방을 조사해서 테라그룹의 연구에 대한 문서 입수하기",
        ["5ae9e1c786f77403fb3f9674"] = "목표 위치에 [쉬마그 (초록색)] 숨겨두기",
        ["5ae9e2a286f7740de4152a0a"] = "목표 위치에 [레이벤치 힙스터 선글라스] 숨겨두기",
        ["5b478cb586f7744d1a393fb5"] = "지정된 장소에 [BNTI Gzhel-K 방탄복] 숨겨두기",
        ["5b478d8986f774563c7a4809"] = "인터체인지(Interchange)에서 첫 번째 미니버스를 찾아 MS2000 마커를 설치하기",
        ["5b478daf86f7744d1c35339b"] = "인터체인지(Interchange)에서 두 번째 미니버스를 찾아 MS2000 마커를 설치하기",
        ["5b478dca86f7744d190d91c2"] = "인터체인지(Interchange)에서 세 번째 미니버스를 찾아 MS2000 마커를 설치하기",
        ["5c0bc32986f7743e4d1002d2"] = "등대(Lighthouse)의 테니스장의 쓰레기 더미에 AXMC 저격소총 숨기기",
        ["5c0bc43e86f7744794440ba5"] = "등대(Lighthouse)의 테니스장의 쓰레기 더미에 롤러 서브마리너 황금 손목시계 숨기기",
        ["5c12320586f77437e44bcb15"] = "등대(Lighthouse)의 테니스장의 쓰레기 더미에 군용 USB 숨기기",
        ["5d357e0e86f7745b3f307c56"] = "헬스 리조트에서 창밖으로 해안가가 보이는 예거의 방 찾기",
        ["5edab7d3cc183c769d778bc5"] = "헬스 리조트로 보내진 그룹 찾기",
        ["5edab8890880da21347b3826"] = "부두로 보내진 그룹 찾기",
        ["5edab8e216d985118871ba18"] = "별장으로 보내진 그룹 찾기",
        ["5edabbff0880da21347b382b"] = "세니타의 검안경 획득하기",
        ["5ee8ec5ed72d953f5d2aabd1"] = "병원(화이트 비숍)으로 향하는 벙커 출입문 찾기",
        ["5ee8ecd75eb3205dae135d17"] = "아카데미 건물(블랙 비숍)로 향하는 두 개의 벙커 출입문 중 하나 찾기",
        ["5ee8ed18d72d953f5d2aabd4"] = "№1 막사(블랙 폰)로 향하는 두 개의 벙커 출입문 중 하나 찾기",
        ["5ee8eddde932d53763761b2c"] = "№2 막사(화이트 폰)로 향하는 두 개의 벙커 출입문 중 하나 찾기",
        ["5ee8edf1500391756d7498a7"] = "항공관제소 건물(화이트 킹)로 향하는 벙커 출입문 찾기",
        ["5f071ae396d1ae55e476abc4"] = "해안선(Shoreline)에 위치한 주택에 있는 의약품 상자에 MS2000 마커 설치하기",
        ["5fd9fad9c1ce6b1a3b486d05"] = "USEC 임시 캠프 찾기",
        ["608bd2465e0ef91ab810f98a"] = "리저브(Reserve)맵의 동쪽 병영(검은색 폰)에 있는 의무실 확인하기",
        ["60916aeac49cf53e4772cc3c"] = "리저브(Reserve)맵에서 [군사 문서 #1] 입수하기",
        ["60ae0dfe2d6a8320983d19ba"] = "리저브(Reserve)맵에서 [군사 문서 #2] 입수하기",
        ["60ae0e2c79e83a2cf96f35ce"] = "리저브(Reserve)맵에서 [군사 문서 #3] 입수하기",
        ["60cfa590f81cc57f471718cc"] = "레이드에서 [BOSS 모자] 획득하기",
        ["617bd94c5a52d2390a2630c7"] = "등대(Lighthouse) 하수처리장의 헬리콥터 주변에 있는 모든 적 사살하기",
        ["617bf5860cf4a041de5b396b"] = "등대(Lighthouse)에서 유조차를 찾아 MS2000 마커 설치하기",
        ["617bf6c70cf4a041de5b3972"] = "등대(Lighthouse) 지역의 하수처리장에서 정보 찾기",
        ["61951c30aa0f643f9a0ae1b7"] = "등대(Lighthouse) 지역의 펌프장에서 정보 찾기",

        ["62863b9ae5b4f5010e0d30c8"] = "비행 경로가 기록되어 있는 군용 HDD 입수하기",
        ["6391359b9444fb141f4e6ee7"] = "타르코프 시내(Streets of Tarkov)에서 봉인된 편지 찾기",
        ["639135e0fa894f0a866afde7"] = "약물이 담긴 보관함 찾기",
        ["6397ae22e301557ae24cbfe7"] = "글루하 혹은 글루하의 경호원 사살하기 (한 레이드 내에)",
        ["63991601deadb12b2d7c6027"] = "삼림(Woods)의 USEC 캠프에 설치된 위성 안테나 인근에 [테라그룹 '블루 폴더' 문서] 숨기기",
        ["639a76e3e4aa7349085cb6e3"] = "인터체인지(Interchange)에서 ASh-12 돌격소총을 사용하여 아무 표적 사살하기",
        ["63a7cfe104d3dc28a52a20fc"] = "연구소(The Lab)의 임상 실험실 수색하기",
        ["63ac232087413d64ae0ac23c"] = "등대(Lighthouse) 지역에서 숨겨진 촬영 스튜디오 찾기",
        ["64e7bc2c5e6d3e61ca2ca097"] = "타르코프 시내(Streets of Tarkov)에서 권총으로 Stylobate 건물에 있는 모든 목표물을 사살하기",
        ["64e7bd0c6393886f74119f41"] = "타르코프 시내(Streets of Tarkov)에서 SMG를 사용하여 Rodina 영화관에 있는 모든 목표물 사살하기",
        ["65733e571b7e7ed95fcd2f0c"] = "그라운드 제로(Ground Zero)에서 차량 탈출구 이용하기",
        ["6574e0dedc0d635f633a5807"] = "해안선(Shoreline), 혹은 등대Lighthouse), 리저브(Reserve)에서 EKP-1S-03 조준경이 부착된 RPDN 기관총으로 아무 적 사살하기",
        ["66698a9eddc21e9441645819"] = "세관(Customs)의 아무 티그르 차량에 MS2000 마커 부착하기",
        ["67a0ab610345d81cb3cbb24c"] = "메니저의 일지 획득하기",
        ["67a0dc94a4d798e79853f2eb"] = "미궁 출입 키카드 획득하기",
        ["67a0dcf4ff6f74931359b9f9"] = "레이드에서 발견한 [미궁 연구 노트] 건네주기",
        ["67dc294d681db91b2fa3b279"] = "BTR 운전병에게 [Moonshine 문샤인 \"맹렬한 도끼런\" 밀주] 건네주기",
        ["67dc3861d5c0070b960c1bba"] = "아이템 획득하기: Moonshine 문샤인 \"맹렬한 도끼런\" 밀주",
        ["69c278be0634a7d5f463fc3b"] = "[타르코프스카야 보드카 병] 건네주기",
        ["6a57553be11c6adb225f69b3"] = "레이드에서 발견한 마스크 카테고리의 아이템 건네주기",
        ["6a575543bb648e3e317d5bbf"] = "레이드에서 발견한 방탄모 카테고리의 아이템 건네주기",
        ["6a5a95f70cfa2d5efcf39d77"] = "Locate the debtor on Streets of Tarkov",
        ["6a5b8db01dc53f0f3ec7f0d9"] = "Mark any ATM inside Unity Credit Bank on Klimov Street with an MS2000 Marker on Streets of Tarkov",
        ["6a60aab8ada1a08abcaa3649"] = "인터체인지(Interchange)의 BIZARRO 매장에 [Goshan cash register key] 숨기기",
        ["6a8731e6baeab185affc4b4a"] = "등대(Lighthosue)에서 Road to Military Base V-Ex를 통해 탈출하기",
        ["59674fe586f7744f4e358aa2"] = "공장(Factory) 3번 게이트 근처 2층에 있는 휴게실에 케이스 놓고 가기",
        ["5969fa4886f7741ddb481544"] = "세관(Customs)에서 의료장비가 들어있는 가방 획득하기",
        ["5ae9e55886f77445315f662a"] = "[Goshan cash register key] 획득하기",
    };

    private sealed record Rule(string English, string Korean);

    public Task OnLoadAsync(CancellationToken cancellationToken)
    {
        cancellationToken.ThrowIfCancellationRequested();
        try
        {
            var assemblyRoot = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location)
                ?? throw new InvalidOperationException("Server assembly location unavailable");
            var sptRoot = Path.GetFullPath(Path.Combine(assemblyRoot, "../../../.."));
            var sourceRoot = Path.Combine(sptRoot, "SPT_Runtime", "user", "mods", ModFolder);
            var questRoot = Path.Combine(sourceRoot, "db", "CustomQuests");
            var profilePath = Path.Combine(sptRoot, "BepInEx", "plugins", "SPT_Mod_Korean_Addon", "translations", "QuestBackport.json");
            if (!File.Exists(Path.Combine(sourceRoot, "ShinnisQuestsBackport.dll")) ||
                !Directory.Exists(questRoot) || !File.Exists(profilePath)) return Task.CompletedTask;

            // Only activate after the actual quest definitions have been registered.
            if (!templateTable.Quests.Keys.Any(id => id.ToString() == KnownNewQuest))
            {
                logger.Info("[QuestBackport Korean] Installed quest definitions are not registered; native corrections skipped.");
                return Task.CompletedTask;
            }

            var (english, nativeKorean, objectives, questCount) = ReadInstalledData(questRoot);
            if (questCount != ExpectedQuestCount || OriginalKorean.Keys.Any(key => !objectives.Contains(key)))
            {
                logger.Warning("[QuestBackport Korean] Unexpected quest data/condition IDs; native corrections skipped.");
                return Task.CompletedTask;
            }
            var rules = ReadRules(profilePath, english, nativeKorean);
            if (rules.Count != OriginalKorean.Count)
                throw new InvalidDataException("QuestBackport native correction rules incomplete");

            var registered = 0;
            foreach (var language in localeTable.Global)
            {
                if (!IsKorean(language.Key)) continue;
                var culture = language.Key;
                var logged = 0;
                language.Value.AddTransformer(localeData =>
                {
                    if (localeData == null) return localeData;
                    var corrected = 0;
                    var protectedExisting = 0;
                    foreach (var (key, rule) in rules)
                    {
                        if (!localeData.TryGetValue(key, out var current)) continue;
                        // Original shipped KR or still-English value ONLY. Existing translations
                        // from another patch, unknown keys and changed source are untouched.
                        if (!string.Equals(current, OriginalKorean[key], StringComparison.Ordinal) &&
                            !string.Equals(current, rule.English, StringComparison.Ordinal))
                        {
                            protectedExisting++;
                            continue;
                        }
                        localeData[key] = rule.Korean.TrimEnd() + "\n(" + rule.English.Trim() + ")";
                        corrected++;
                    }
                    if (Interlocked.Exchange(ref logged, 1) == 0)
                        logger.Info($"[QuestBackport Korean] {culture}: {corrected} source-verified native objective corrections, {protectedExisting} other Korean values preserved (static path, game display unverified).");
                    return localeData;
                });
                registered++;
            }
            logger.Info($"[QuestBackport Korean] {rules.Count} audited native objective fixes; {registered} Korean locale transformers registered.");
        }
        catch (Exception error)
        {
            // This mod and this adapter are optional. Never disrupt the other addon hooks.
            logger.Warning("[QuestBackport Korean] Native corrections unavailable: " + error.Message);
        }
        return Task.CompletedTask;
    }

    private static bool IsKorean(string culture) =>
        culture.Equals("kr", StringComparison.OrdinalIgnoreCase) ||
        culture.Equals("kr-en", StringComparison.OrdinalIgnoreCase);

    private static (Dictionary<string, string> English, Dictionary<string, string> Korean,
        HashSet<string> Objectives, int QuestCount) ReadInstalledData(string root)
    {
        var english = new Dictionary<string, string>(StringComparer.Ordinal);
        var korean = new Dictionary<string, string>(StringComparer.Ordinal);
        var objectives = new HashSet<string>(StringComparer.Ordinal);
        var total = 0;
        foreach (var traderRoot in Directory.EnumerateDirectories(root))
        {
            var en = Path.Combine(traderRoot, "Locales", "en.json");
            var kr = Path.Combine(traderRoot, "Locales", "kr.json");
            var questFile = Path.Combine(traderRoot, "Quests", "quests.json");
            if (!File.Exists(en) || !File.Exists(kr) || !File.Exists(questFile)) continue;
            var enRows = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(en))
                ?? throw new InvalidDataException("QuestBackport English locale invalid");
            var krRows = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(kr))
                ?? throw new InvalidDataException("QuestBackport Korean locale invalid");
            foreach (var key in OriginalKorean.Keys)
            {
                if (enRows.TryGetValue(key, out var enValue) && !english.TryAdd(key, enValue))
                    throw new InvalidDataException("Duplicate QuestBackport objective English key: " + key);
                if (krRows.TryGetValue(key, out var krValue) && !korean.TryAdd(key, krValue))
                    throw new InvalidDataException("Duplicate QuestBackport objective Korean key: " + key);
            }
            using var doc = JsonDocument.Parse(File.ReadAllText(questFile));
            foreach (var quest in doc.RootElement.EnumerateObject())
            {
                total++;
                if (!quest.Value.TryGetProperty("conditions", out var conditions) ||
                    !conditions.TryGetProperty("AvailableForFinish", out var list)) continue;
                foreach (var item in list.EnumerateArray())
                    if (item.TryGetProperty("id", out var conditionId))
                        objectives.Add(conditionId.GetString() ?? "");
            }
        }
        return (english, korean, objectives, total);
    }

    private static Dictionary<string, Rule> ReadRules(
        string path, Dictionary<string, string> english, Dictionary<string, string> korean)
    {
        using var doc = JsonDocument.Parse(File.ReadAllText(path));
        var profile = doc.RootElement;
        if (profile.GetProperty("mod_id").GetString() != ProfileId ||
            profile.GetProperty("mod_version").GetString() != ModVersion ||
            profile.GetProperty("target_spt").GetString() != "4.1.6")
            throw new InvalidDataException("Unexpected QuestBackport translation profile identity");
        var rules = new Dictionary<string, Rule>(StringComparer.Ordinal);
        foreach (var row in profile.GetProperty("channels").GetProperty("locale").EnumerateArray())
        {
            var key = row.GetProperty("key").GetString() ?? "";
            if (!OriginalKorean.ContainsKey(key)) continue;
            if (row.TryGetProperty("enabled", out var enabled) && enabled.ValueKind == JsonValueKind.False)
                throw new InvalidDataException("QuestBackport correction is disabled: " + key);
            var source = row.GetProperty("source").GetString() ?? "";
            var translated = row.GetProperty("translation").GetString() ?? "";
            var display = row.GetProperty("display_type").GetString() ?? "";
            var mode = row.GetProperty("match_mode").GetString() ?? "";
            if (display != "quest_objective" || mode != "exact" ||
                !english.TryGetValue(key, out var expectedEnglish) || expectedEnglish != source ||
                !korean.TryGetValue(key, out var installedNative) || installedNative != OriginalKorean[key] ||
                string.IsNullOrWhiteSpace(translated) ||
                !rules.TryAdd(key, new Rule(source, translated)))
                throw new InvalidDataException("QuestBackport native correction source/key mismatch: " + key);
        }
        return rules;
    }
}
