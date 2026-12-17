using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using HarmonyLib;
using Newtonsoft.Json;

namespace SPT.ModKoreanAddon
{
    // Hideout Last Stand 1.0.0 and the source-verified 1.0.2 share a native localization pipeline.
    // Supply the addon's Korean strings precisely when Loc.ReadFile is called.
    // Do not modify the original mod's files, the UI state, or legacy 0.1.x hooks.
    internal static class HideoutLastStandNativeLocaleHooks
    {
        private const string PluginType = "HideoutSiege.Plugin";
        private const string LocaleType = "HideoutSiege.Loc";
        private const string TargetId = "jrs.hideoutsiege";
        // Only inspected releases are eligible; never patch unknown/intermediate versions.
        private static bool SupportedVersion(string version) =>
            string.Equals(version, "1.0.0", StringComparison.Ordinal) ||
            string.Equals(version, "1.0.2", StringComparison.Ordinal);
        private static readonly object Gate = new object();
        private static Harmony owner;
        private static string localeFile;
        private static Type localeType;
        private static bool enabled;
        private static bool patched;
        private static DateTime localeStamp;
        private static float nextNativeCheck;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, string addonRoot)
        {
            if (harmony == null || string.IsNullOrEmpty(addonRoot)) return 0;
            var file = Path.Combine(addonRoot, "native-locales", "hideoutlaststand", "client", "kr.json");
            if (!File.Exists(file)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                enabled = true;
                owner = harmony;
                localeFile = file;
                localeStamp = File.GetLastWriteTimeUtc(file);
                nextNativeCheck = 0f;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }
            var count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>())
                count += TryPatch(assembly);
            return count;
        }

        internal static void Disable()
        {
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                patched = false;
                owner = null;
                localeFile = null;
                localeType = null;
                localeStamp = DateTime.MinValue;
                nextNativeCheck = 0f;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("hls-native-late", () =>
                    "Hideout Last Stand native locale hook skipped: " + error.Message);
            }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null) return 0;
            var plugin = assembly.GetType(PluginType, false);
            if (plugin == null) return 0;
            var id = plugin.GetField("Id", BindingFlags.Public | BindingFlags.Static);
            var version = plugin.GetField("Version", BindingFlags.Public | BindingFlags.Static);
            if (id == null || version == null || !id.IsLiteral || !version.IsLiteral ||
                !string.Equals(id.GetRawConstantValue() as string, TargetId, StringComparison.Ordinal) ||
                !SupportedVersion(version.GetRawConstantValue() as string))
                return 0;
            var type = assembly.GetType(LocaleType, false);
            var read = type?.GetMethod("ReadFile", BindingFlags.Static | BindingFlags.NonPublic,
                null, new[] { typeof(string) }, null);
            var tick = type?.GetMethod("Tick", BindingFlags.Static | BindingFlags.NonPublic,
                null, new[] { typeof(float) }, null);
            if (read == null || read.ReturnType != typeof(Dictionary<string, string>) ||
                tick == null || tick.ReturnType != typeof(void)) return 0;
            lock (Gate)
            {
                if (!enabled || patched || owner == null) return 0;
                owner.Patch(read, postfix: new HarmonyMethod(
                    typeof(HideoutLastStandNativeLocaleHooks).GetMethod(
                        nameof(AfterReadFile), BindingFlags.NonPublic | BindingFlags.Static)));
                owner.Patch(tick, postfix: new HarmonyMethod(
                    typeof(HideoutLastStandNativeLocaleHooks).GetMethod(
                        nameof(AfterTick), BindingFlags.NonPublic | BindingFlags.Static)));
                patched = true;
                localeType = type;
            }
            // The original plugin may already have called Loc.Load in its Awake.
            // Refresh the current Korean dictionary through the original Use path,
            // which also notifies the original UI's Changed listeners.
            RefreshLanguage();
            return 1;
        }

        // Verified Plugin.Describe uses these stable ConfigDefinition identities.
        // ConfigDescription descriptions are fixed when bound, unlike the display
        // attributes updated by Loc.Changed. Read the mod's *current* Loc.T value
        // when ConfigurationManager rebuilds, without changing the ConfigEntry.
        private static readonly Dictionary<string, string> NativeConfigIds =
            new Dictionary<string, string>(StringComparer.Ordinal)
        {
            ["Siege\nOpening cinematic"] = "openingCinematic",
            ["Siege\nAnnouncements"] = "announcements",
            ["Siege\nVolume"] = "volume",
            ["Siege\nSeconds to prepare"] = "secondsToPrepare",
            ["Siege\nSeconds between waves"] = "secondsBetweenWaves",
            ["Siege\nAttackers at once"] = "attackersAtOnce",
            ["Siege\nBigger waves per extra player (%)"] = "biggerWavesPerExtraPlayer",
            ["Siege\nSeconds to loot after winning"] = "secondsToLootAfterWinning",
            ["Siege\nDifficulty"] = "difficulty",
            ["Siege\nInvasion frequency"] = "invasionFrequency",
            ["Siege\nCustom frequency: fewest hours between"] = "customMinHours",
            ["Siege\nCustom frequency: most hours between"] = "customMaxHours",
            ["Siege\nPreparation time varies"] = "preparationTimeVaries",
            ["Siege\nSiege events"] = "siegeEvents",
            ["Siege\nObjectives"] = "objectives",
            ["Siege\nSmarter attackers"] = "smarterAttackers",
            ["Siege\nTeammates hold posts"] = "teammatesHold",
            ["Siege\nReinforcements"] = "reinforcements",
            ["Siege\nCharges to blow a shutter"] = "chargesToBlowAShutter",
            ["Siege\nBreaching charges a wave"] = "breachingChargesAWave",
            ["Siege\nSeconds for a shutter to roll"] = "secondsForAShutterToRoll",
            ["Performance\nPreset"] = "leanPreset",
            ["Performance\nSmall things cast no shadow"] = "leanShadows",
            ["Performance\nLights casting shadows"] = "leanLights",
            ["Performance\nSmall things drawn within (m)"] = "leanDistance",
            ["Performance\nBodies out of sight not drawn"] = "leanBodies",
            ["Performance\nDetail at a distance (LOD bias cap)"] = "leanDetail",
            ["Performance\nProps out of sight stay still"] = "leanAnimators",
            ["Performance\nReflections drawn once"] = "leanReflections",
            ["HUD\nWave countdown"] = "waveCountdown",
            ["HUD\nKill counter"] = "killCounter",
            ["HUD\nBreach markers"] = "breachMarkers",
            ["HUD\nCamera blips"] = "cameraBlips",
            ["HUD\nCamera blip beep"] = "cameraBlipBeep",
            ["HUD\nStolen gun marker"] = "stolenGunMarker",
            ["Siege\nShutters drop on an alarm"] = "shuttersDropOnAlarm",
            ["Siege\nLeave key"] = "leaveKey",
            ["Siege\nAllow key"] = "allowKey",
            ["Siege\nDecline key"] = "declineKey",
            ["Tablet\nOpen tablet shortcut"] = "tabletKey",
            ["Tablet\nCamera mode key"] = "cameraModeKey",
            ["Tablet\nCamera preview key"] = "cameraPreviewKey",
            ["Siege\nShared Hideout button"] = "sharedHideoutButton",
            ["Testing\nInvade my hideout now"] = "invadeMyHideoutNow",
        };

        internal static ConfigUiTranslation ResolveNativeConfigDisplay(ConfigUiSource source)
        {
            if (source == null || !string.Equals(source.plugin_guid, TargetId, StringComparison.OrdinalIgnoreCase))
                return null;
            var fixedSetting = NativeConfigIds.TryGetValue((source.section ?? "") + "\n" + (source.key ?? ""), out var id);
            var lastWave = string.Equals(source.section, "Last wave", StringComparison.Ordinal);
            if (!fixedSetting && !lastWave) return null;
            Type type;
            lock (Gate) { if (!enabled || !patched) return null; type = localeType; }
            try
            {
                var t = type?.GetMethod("T", BindingFlags.Static | BindingFlags.NonPublic,
                    null, new[] { typeof(string), typeof(object[]) }, null);
                if (t == null || t.ReturnType != typeof(string)) return null;
                string Say(string key, params object[] args) =>
                    t.Invoke(null, new object[] { key, args }) as string;
                if (lastWave)
                    return ResolveLastWaveDisplay(source.key, type, Say);
                return new ConfigUiTranslation
                {
                    display_name = Say("cfg." + id),
                    description = Say("cfg." + id + ".desc"),
                    category = Say("cfg.section." + source.section.ToLowerInvariant().Replace(' ', '_')),
                };
            }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("hls-native-f12-display", () =>
                    "Hideout Last Stand F12 labels unavailable: " + error.Message);
                return null;
            }
        }

        // LastWaveShares.Bind creates one slider per boss separately from the 41
        // fixed Plugin.Describe settings. Re-read only their display attributes:
        // never alter ConfigDefinition ("Last wave" / "Name (%)"), Entry.Value,
        // SettingChanged handlers, or the balancing probabilities.
        private static ConfigUiTranslation ResolveLastWaveDisplay(
            string sourceKey, Type loc, Func<string, object[], string> say)
        {
            var assembly = loc.Assembly;
            var title = assembly.GetType("HideoutSiege.LastWaveShares", false)?.GetMethod(
                "Title", BindingFlags.Static | BindingFlags.NonPublic,
                null, new[] { typeof(string) }, null);
            if (title == null) return null;
            string leader = null;
            int fromTier = 0;
            if (string.Equals(sourceKey, "Black Division (%)", StringComparison.Ordinal))
                leader = "BLACK DIVISION";
            else
            {
                var rating = assembly.GetType("HideoutSiege.DefenceRating", false);
                var bosses = rating?.GetField("Bosses", BindingFlags.Static | BindingFlags.NonPublic)
                    ?.GetValue(null) as IEnumerable;
                if (bosses == null) return null;
                foreach (var boss in bosses)
                {
                    var bossType = boss.GetType();
                    var name = bossType.GetField("Name", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                        ?.GetValue(boss) as string;
                    if (string.IsNullOrEmpty(name)) continue;
                    var originalLabel = CultureInfo.InvariantCulture.TextInfo.ToTitleCase(name.ToLowerInvariant()) + " (%)";
                    if (!string.Equals(sourceKey, originalLabel, StringComparison.Ordinal)) continue;
                    leader = name;
                    fromTier = (int)(bossType.GetField("FromTier", BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                        ?.GetValue(boss) ?? 0);
                    break;
                }
            }
            if (leader == null) return null;
            var shownLeader = title.Invoke(null, new object[] { leader }) as string;
            if (string.IsNullOrEmpty(shownLeader)) return null;
            var who = string.Equals(leader, "BLACK DIVISION", StringComparison.Ordinal)
                ? say("cfg.share.blackDivision.desc", Array.Empty<object>())
                : say("cfg.share.boss.desc", new object[] {
                    shownLeader, fromTier <= 1
                        ? say("cfg.share.any", Array.Empty<object>())
                        : say("cfg.share.from", new object[] { (fromTier - 1) * 25 }) });
            return new ConfigUiTranslation
            {
                display_name = say("cfg.share", new object[] { shownLeader }),
                description = who + " " + say("cfg.share.desc", Array.Empty<object>()),
                category = say("cfg.section.last_wave", Array.Empty<object>()),
            };
        }

        // Native F12 descriptions and names come from cfg.* locale keys, but
        // ConfigurationManager renders enum choices from enum.ToString(), outside Loc.T.
        // Translate only known enum settings at the already-scoped
        // ConfigurationManager value display site. Never change ConfigEntry.Value.
        internal static string TranslateChoice(ConfigUiSource source, object rawValue, string renderedSource)
        {
            if (source == null || rawValue == null || string.IsNullOrEmpty(renderedSource) ||
                !string.Equals(source.plugin_guid, TargetId, StringComparison.OrdinalIgnoreCase) ||
                !LocaleMode.IsKoreanMode()) return null;
            lock (Gate) { if (!enabled || !patched) return null; }
            var value = rawValue.ToString();
            if (!string.Equals(value, renderedSource, StringComparison.Ordinal)) return null;
            if (string.Equals(source.section, "Siege", StringComparison.Ordinal) &&
                string.Equals(source.key, "Difficulty", StringComparison.Ordinal))
            {
                switch (value)
                {
                    case "Easy": return "쉬움";
                    case "Normal": return "보통";
                    case "Hard": return "어려움";
                    case "Hardcore": return "극한";
                }
            }
            // Hideout Last Stand 1.0.2's frequency choice is a stored enum.
            // Never translate the ConfigEntry value or the host/server payload.
            if (string.Equals(source.section, "Siege", StringComparison.Ordinal) &&
                string.Equals(source.key, "Invasion frequency", StringComparison.Ordinal))
            {
                switch (value)
                {
                    case "Server": return "서버 설정";
                    case "Casual": return "느긋함";
                    case "Normal": return "보통";
                    case "Hardcore": return "극한";
                    case "Custom": return "사용자 지정";
                }
            }
            if (string.Equals(source.section, "Performance", StringComparison.Ordinal) &&
                string.Equals(source.key, "Preset", StringComparison.Ordinal))
            {
                switch (value)
                {
                    case "Balanced": return "균형";
                    case "Fast": return "빠름";
                    case "Off": return "끔";
                    case "Custom": return "사용자 지정";
                }
            }
            return null;
        }

        internal static void RefreshLanguage()
        {
            Type type;
            lock (Gate) { if (!enabled || !patched) return; type = localeType; }
            try
            {
                var language = type.GetProperty("Language", BindingFlags.NonPublic | BindingFlags.Static)
                    ?.GetValue(null, null) as string;
                if (!IsKorean(language)) return;
                var use = type.GetMethod("Use", BindingFlags.Static | BindingFlags.NonPublic,
                    null, new[] { typeof(string), typeof(bool) }, null);
                use?.Invoke(null, new object[] { language, true });
            }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("hls-native-refresh", () =>
                    "Hideout Last Stand native language refresh skipped: " + error.Message);
            }
        }

        // The original Tick watches only files beside the original plugin.
        // Watch our separate add-on file at the same one-second cadence, so a
        // translator can update the Korean native locale without a game restart.
        private static void AfterTick(float now)
        {
            string file;
            lock (Gate)
            {
                if (!enabled || !patched || now < nextNativeCheck) return;
                nextNativeCheck = now + 1f;
                file = localeFile;
            }
            try
            {
                var stamp = File.Exists(file) ? File.GetLastWriteTimeUtc(file) : DateTime.MinValue;
                bool changed;
                lock (Gate)
                {
                    changed = stamp != localeStamp;
                    localeStamp = stamp;
                }
                if (changed) RefreshLanguage();
            }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("hls-native-tick", () =>
                    "Hideout Last Stand native locale update skipped: " + error.Message);
            }
        }

        private static bool IsKorean(string language) =>
            string.Equals(language, "kr", StringComparison.OrdinalIgnoreCase) ||
            string.Equals(language, "kr-en", StringComparison.OrdinalIgnoreCase);

        private static void AfterReadFile(string language, ref Dictionary<string, string> __result)
        {
            if (!IsKorean(language)) return;
            string file;
            lock (Gate) { if (!enabled) return; file = localeFile; }
            try
            {
                var incoming = JsonConvert.DeserializeObject<Dictionary<string, string>>(
                    File.ReadAllText(file)) ?? new Dictionary<string, string>();
                var combined = __result == null
                    ? new Dictionary<string, string>()
                    : new Dictionary<string, string>(__result);
                var upstreamEnglish = localeType?.GetField("english", BindingFlags.NonPublic | BindingFlags.Static)
                    ?.GetValue(null) as Dictionary<string, string>;
                foreach (var entry in incoming)
                {
                    if (string.IsNullOrEmpty(entry.Value)) continue;
                    if (combined.TryGetValue(entry.Key, out var existing) &&
                        !string.IsNullOrEmpty(existing) &&
                        (upstreamEnglish == null ||
                         !upstreamEnglish.TryGetValue(entry.Key, out var originalEnglish) ||
                         !string.Equals(existing, originalEnglish, StringComparison.Ordinal)))
                        continue; // Preserve an independently supplied Korean translation.
                    combined[entry.Key] = entry.Value;
                }
                __result = combined;
            }
            catch (Exception error)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("hls-native-read", () =>
                    "Hideout Last Stand Korean locale unavailable, retaining upstream language: " + error.Message);
            }
        }
    }
}
