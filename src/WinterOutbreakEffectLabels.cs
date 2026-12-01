using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using BepInEx.Bootstrap;

namespace SPT.ModKoreanAddon
{
    // Winter Outbreak 1.0.1 only: display labels registered in EFTEffectManager.
    // No EFT UI, effect computation, health state or Fika packet interception.
    internal static class WinterOutbreakEffectLabels
    {
        private const string ProfileId = "com.harmonyzt.winteroutbreak";
        private const string Channel = "small_ui";
        private const string PluginTypeName = "WinterOutbreak.WinterOutbreakPlugin";
        private const string RegistrationTypeName = "EFTEffectManager.EffectRegistration";

        // Field / registered effect type / exact source label from StormExposure.cs.
        private static readonly string[,] Effects =
        {
            { "_lowTemperature", "WinterOutbreak.WinterLowTemperature", "Low Temperature" },
            { "_customFrostbite", "WinterOutbreak.WinterFrostbite", "Frostbite" },
            { "_warmingUp", "WinterOutbreak.WinterWarmingUp", "Warming Up" },
            { "_snowSlowed", "WinterOutbreak.WinterSnowSlowed", "Slowed by Snow" },
            { "_gearWarmth", "WinterOutbreak.WinterGearWarmth", "Dressed for the Cold" }
        };

        private sealed class LabelUpdate
        {
            internal string Source;
            internal string Original;
            internal string Target;
        }

        private static EditableProfiles profiles;
        private static bool ready;
        private static int attempts;
        private const int MaxRetries = 120; // Called at most twice per second; no indefinite reflection scan.

        internal static bool Enable(EditableProfiles data)
        {
            profiles = data != null && data.HasRules(ProfileId, Channel) ? data : null;
            ready = false;
            attempts = 0;
            if (profiles == null) return false;
            return TrySync(LocaleMode.CurrentCulture());
        }

        internal static void RetryPending()
        {
            if (profiles == null || ready || attempts >= MaxRetries) return;
            attempts++;
            TrySync(LocaleMode.CurrentCulture());
        }

        internal static void RefreshLanguage()
        {
            if (profiles != null) TrySync(LocaleMode.CurrentCulture());
        }

        internal static void Disable()
        {
            // Restore the five original names only if registration ownership still matches.
            if (profiles != null) TrySync("en");
            profiles = null;
            ready = false;
            attempts = 0;
        }

        private static bool TrySync(string culture)
        {
            try
            {
                if (profiles == null || !Chainloader.PluginInfos.TryGetValue(ProfileId, out var plugin))
                    return false;
                if (plugin.Metadata.Version == null ||
                    !string.Equals(plugin.Metadata.Version.ToString(3), "1.0.1", StringComparison.Ordinal))
                    return false;
                var owner = plugin.Instance;
                var ownerType = owner?.GetType();
                if (ownerType == null || ownerType.FullName != PluginTypeName ||
                    !string.Equals(ownerType.Assembly.GetName().Name, "WinterOutbreak", StringComparison.Ordinal))
                    return false;

                IDictionary registrations = null;
                IDictionary names = null;
                var planned = new List<LabelUpdate>();
                for (int index = 0; index < Effects.GetLength(0); index++)
                {
                    var field = ownerType.GetField(Effects[index, 0], BindingFlags.Instance | BindingFlags.NonPublic);
                    var effectType = ownerType.Assembly.GetType(Effects[index, 1], false);
                    var registration = field?.GetValue(owner);
                    if (effectType == null || registration == null ||
                        !string.Equals(registration.GetType().FullName, RegistrationTypeName, StringComparison.Ordinal))
                        return false;
                    var registrationType = registration.GetType();
                    var actualType = registrationType.GetProperty("EffectType", BindingFlags.Public | BindingFlags.Instance)
                        ?.GetValue(registration, null) as Type;
                    if (actualType != effectType) return false;
                    var options = registrationType.GetProperty("Options", BindingFlags.Public | BindingFlags.Instance)
                        ?.GetValue(registration, null);
                    var source = Effects[index, 2];
                    var optionName = options?.GetType().GetProperty("DisplayName", BindingFlags.Public | BindingFlags.Instance)
                        ?.GetValue(options, null) as string;
                    if (!string.Equals(optionName, source, StringComparison.Ordinal)) return false;

                    if (registrations == null)
                    {
                        var manager = registrationType.Assembly.GetType("EFTEffectManager.EffectsManager", false);
                        registrations = manager?.GetField("Registrations", BindingFlags.Public | BindingFlags.Static)
                            ?.GetValue(null) as IDictionary;
                        names = manager?.GetField("DisplayNames", BindingFlags.NonPublic | BindingFlags.Static)
                            ?.GetValue(null) as IDictionary;
                        if (registrations == null || names == null) return false;
                    }
                    if (!registrations.Contains(effectType) ||
                        !ReferenceEquals(registrations[effectType], registration) || !names.Contains(source))
                        return false;

                    var korean = profiles.Translate(ProfileId, Channel, source, "kr");
                    var koreanBilingual = profiles.Translate(ProfileId, Channel, source, "kr-en");
                    if (string.IsNullOrEmpty(korean) || string.Equals(korean, source, StringComparison.Ordinal) ||
                        !string.Equals(korean, koreanBilingual, StringComparison.Ordinal)) return false;
                    var target = profiles.Translate(ProfileId, Channel, source, culture);
                    if (!string.Equals(target, source, StringComparison.Ordinal) &&
                        !string.Equals(target, korean, StringComparison.Ordinal)) return false;
                    var old = names[source] as string;
                    // Never overwrite labels altered by another plugin or a different version.
                    if (!string.Equals(old, source, StringComparison.Ordinal) &&
                        !string.Equals(old, korean, StringComparison.Ordinal)) return false;
                    planned.Add(new LabelUpdate { Source = source, Original = old, Target = target });
                }

                // All five registrations are checked before changing a shared display dictionary.
                try
                {
                    foreach (var item in planned)
                        if (!string.Equals(item.Original, item.Target, StringComparison.Ordinal))
                            names[item.Source] = item.Target;
                }
                catch
                {
                    foreach (var item in planned)
                        try { names[item.Source] = item.Original; } catch { /* preserve original exception */ }
                    return false;
                }
                ready = true;
                return true;
            }
            catch
            {
                // Unknown EFTEffectManager layout, missing plugin or race: keep original behavior.
                return false;
            }
        }
    }
}
