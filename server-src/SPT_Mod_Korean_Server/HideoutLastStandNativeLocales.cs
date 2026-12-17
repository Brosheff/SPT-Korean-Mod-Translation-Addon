using System.Reflection;
using System.Text.Json;
using HarmonyLib;

namespace SPT_Mod_Korean_Server;

// Hideout Last Stand 1.0.0 / reviewed 1.0.2 resolve server text through SiegeLang.Find.
// Only the verified server versions and exact lookup signature are patched. The source locale file,
// server mail logic and per-session culture selection remain untouched.
internal static class HideoutLastStandNativeLocales
{
    private const string AssemblyName = "HideoutSiege.Server";
    private const string TypeName = "HideoutSiege.Server.SiegeLang";
    private static readonly Dictionary<string, string> Korean = new(StringComparer.Ordinal);
    private static MethodInfo? find;
    private static Harmony? harmony;

    internal static int Enable(string addonRoot)
    {
        try
        {
            var file = Path.Combine(addonRoot, "native-locales", "hideoutlaststand", "server", "kr.json");
            if (!File.Exists(file)) return 0;
            var translations = JsonSerializer.Deserialize<Dictionary<string, string>>(File.ReadAllText(file));
            if (translations is null || translations.Count == 0) return 0;
            var assembly = AppDomain.CurrentDomain.GetAssemblies()
                .FirstOrDefault(a => a.GetName().Name == AssemblyName &&
                    a.GetName().Version is { Major: 1, Minor: 0, Build: 0 or 2 });
            if (assembly is null) return 0;
            var type = assembly.GetType(TypeName, false);
            var method = type?.GetMethod("Find", BindingFlags.Public | BindingFlags.Static,
                binder: null, types: [typeof(string), typeof(string)], modifiers: null);
            if (method is null || method.ReturnType != typeof(string)) return 0;
            foreach (var (key, value) in translations)
            {
                if (string.IsNullOrWhiteSpace(key) || string.IsNullOrWhiteSpace(value))
                    return 0;
            }
            Korean.Clear();
            foreach (var (key, value) in translations) Korean[key] = value;
            find = method;
            harmony = new Harmony("local.spt41.modkorean.hideoutlaststand-native");
            harmony.Patch(method, postfix: new HarmonyMethod(typeof(HideoutLastStandNativeLocales)
                .GetMethod(nameof(AfterFind), BindingFlags.Static | BindingFlags.NonPublic)));
            return 1;
        }
        catch (Exception error)
        {
            harmony?.UnpatchSelf();
            find = null;
            SPT.EditableTranslations.MinimalLog.WarnOnce("hls-native-server", () =>
                "Hideout Last Stand native server locale adapter skipped: " + error.Message);
            return 0;
        }
    }

    // Used only by the siege-scoped locale transformer. Its own Korean result
    // may need the item-name/description display decoration. Unknown independent
    // Korean strings are never authorized by this helper.
    internal static bool IsOwnTranslation(string key, string? value) =>
        find is not null && value is not null &&
        Korean.TryGetValue(key, out var translated) &&
        string.Equals(value, translated, StringComparison.Ordinal);

    private static void AfterFind(string language, string key, ref string? __result)
    {
        if (language is not ("kr" or "kr-en") ||
            __result is null || !Korean.TryGetValue(key, out var translated) || find is null)
            return;
        try
        {
            // Preserve an independently installed Korean translation. Only replace
            // the actual English fallback for this same key.
            var english = find.Invoke(null, ["en", key]) as string;
            if (english is not null && string.Equals(__result, english, StringComparison.Ordinal))
                __result = translated;
        }
        catch (Exception error)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("hls-native-server-lookup", () =>
                "Hideout Last Stand server locale lookup kept unchanged: " + error.Message);
        }
    }
}
