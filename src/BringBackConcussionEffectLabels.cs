using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using BepInEx.Bootstrap;

namespace SPT.ModKoreanAddon
{
    // Bring Back Concussion 1.4.0 with EFTEffectManager 1.2.0:
    // change only the three registered health effect tooltip names/descriptions.
    // No effect state, buff, icon, persistence or game UI method is patched.
    internal static class BringBackConcussionEffectLabels
    {
        private const string ProfileId = "com.harmonyzt.BringBackConcussion";
        private const string FrameworkId = "com.eft.effectmanager";
        private const string Channel = "small_ui";
        private const string OwnerTypeName = "BringBackConcussion.Plugin";
        private const string EffectsTypeName = "BringBackConcussion.Emf.EmfEffects";
        private const string RegistrationTypeName = "EFTEffectManager.EffectRegistration";
        private const string ManagerTypeName = "EFTEffectManager.EffectsManager";

        // Private static field / exact registered effect class / source name / source description.
        private static readonly string[,] Effects =
        {
            { "_hearingLoss", "BringBackConcussion.Emf.BbcHearingLoss", "Hearing loss",
              "The world sounds very muffled and echo-y. You feel irritated. This may take a bit." },
            { "_earDamage", "BringBackConcussion.Emf.BbcEarDamage", "Ear damage",
              "Everything sounds unpleasantly noisy. Should've brought headphones..?" },
            { "_panic", "BringBackConcussion.Emf.BbcPanic", "Panic",
              "Recent explosion almost killing you left your hands shaking." }
        };

        private sealed class LabelUpdate
        {
            internal object Options;
            internal PropertyInfo NameProperty;
            internal PropertyInfo DescriptionProperty;
            internal string OldName;
            internal string OldDescription;
            internal string TargetName;
            internal string TargetDescription;
        }

        private static EditableProfiles profiles;
        private static bool ready;
        private static int attempts;
        private const int MaxRetries = 120;

        internal static bool Enable(EditableProfiles data)
        {
            profiles = data != null && data.HasRules(ProfileId, Channel) ? data : null;
            ready = false;
            attempts = 0;
            return profiles != null && TrySync(LocaleMode.CurrentCulture());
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
            // Restore original text only while our exact owner/registrations and values remain intact.
            if (profiles != null) TrySync("en");
            profiles = null;
            ready = false;
            attempts = 0;
        }

        private static bool TrySync(string culture)
        {
            try
            {
                if (profiles == null ||
                    !Chainloader.PluginInfos.TryGetValue(ProfileId, out var plugin) ||
                    !Chainloader.PluginInfos.TryGetValue(FrameworkId, out var framework) ||
                    plugin.Metadata.Version == null || framework.Metadata.Version == null ||
                    !string.Equals(plugin.Metadata.Version.ToString(3), "1.4.0", StringComparison.Ordinal) ||
                    !string.Equals(framework.Metadata.Version.ToString(3), "1.2.0", StringComparison.Ordinal))
                    return false;

                var ownerType = plugin.Instance?.GetType();
                var frameworkAssembly = framework.Instance?.GetType().Assembly;
                if (ownerType == null || ownerType.FullName != OwnerTypeName ||
                    !string.Equals(ownerType.Assembly.GetName().Name, "BringBackConcussion", StringComparison.Ordinal) ||
                    frameworkAssembly == null)
                    return false;

                var effectsType = ownerType.Assembly.GetType(EffectsTypeName, false);
                var registrationType = frameworkAssembly.GetType(RegistrationTypeName, false);
                var managerType = frameworkAssembly.GetType(ManagerTypeName, false);
                if (effectsType == null || registrationType == null || managerType == null) return false;

                // These are the exact collections used by the EMF 1.2.0 tooltip consumers.
                var registrations = managerType.GetField("Registrations", BindingFlags.Public | BindingFlags.Static)
                    ?.GetValue(null) as IDictionary;
                var tooltips = managerType.GetField("TooltipOptions", BindingFlags.NonPublic | BindingFlags.Static)
                    ?.GetValue(null) as IDictionary;
                if (registrations == null || tooltips == null) return false;

                var typeProperty = registrationType.GetProperty("EffectType", BindingFlags.Public | BindingFlags.Instance);
                var optionsProperty = registrationType.GetProperty("Options", BindingFlags.Public | BindingFlags.Instance);
                if (typeProperty == null || optionsProperty == null) return false;

                var updates = new List<LabelUpdate>();
                var found = 0;
                for (int i = 0; i < Effects.GetLength(0); i++)
                {
                    var effectType = ownerType.Assembly.GetType(Effects[i, 1], false);
                    var field = effectsType.GetField(Effects[i, 0], BindingFlags.Static | BindingFlags.NonPublic);
                    if (effectType == null || field == null || field.FieldType != typeof(object)) return false;
                    var registration = field.GetValue(null);
                    if (registration == null) continue; // Optional EMF registration may still be pending.
                    if (registration.GetType() != registrationType ||
                        !ReferenceEquals(typeProperty.GetValue(registration, null), effectType) ||
                        !registrations.Contains(effectType) || !ReferenceEquals(registrations[effectType], registration))
                        return false;

                    var options = optionsProperty.GetValue(registration, null);
                    if (options == null || !tooltips.Contains(effectType.Name) ||
                        !ReferenceEquals(tooltips[effectType.Name], options)) return false;

                    var optionsType = options.GetType();
                    var nameProperty = optionsType.GetProperty("DisplayName", BindingFlags.Public | BindingFlags.Instance);
                    var descriptionProperty = optionsType.GetProperty("Description", BindingFlags.Public | BindingFlags.Instance);
                    var providerProperty = optionsType.GetProperty("DescriptionProvider", BindingFlags.Public | BindingFlags.Instance);
                    if (nameProperty == null || descriptionProperty == null || providerProperty == null ||
                        nameProperty.PropertyType != typeof(string) || descriptionProperty.PropertyType != typeof(string) ||
                        !nameProperty.CanWrite || !descriptionProperty.CanWrite ||
                        providerProperty.GetValue(options, null) != null) return false;

                    string originalName = Effects[i, 2];
                    string originalDescription = Effects[i, 3];
                    string koreanName = profiles.Translate(ProfileId, Channel, originalName, "kr");
                    string koreanDescription = profiles.Translate(ProfileId, Channel, originalDescription, "kr");
                    if (string.IsNullOrEmpty(koreanName) || string.IsNullOrEmpty(koreanDescription) ||
                        string.Equals(koreanName, originalName, StringComparison.Ordinal) ||
                        string.Equals(koreanDescription, originalDescription, StringComparison.Ordinal) ||
                        !string.Equals(koreanName, profiles.Translate(ProfileId, Channel, originalName, "kr-en"), StringComparison.Ordinal) ||
                        !string.Equals(koreanDescription, profiles.Translate(ProfileId, Channel, originalDescription, "kr-en"), StringComparison.Ordinal))
                        return false;

                    var oldName = nameProperty.GetValue(options, null) as string;
                    var oldDescription = descriptionProperty.GetValue(options, null) as string;
                    // A third party may own one effect's display text. Preserve that pair
                    // without blocking a safe language refresh/restoration for the other effects.
                    // Registration/type/Options ownership failures above still abort the whole sync.
                    if ((!string.Equals(oldName, originalName, StringComparison.Ordinal) &&
                         !string.Equals(oldName, koreanName, StringComparison.Ordinal)) ||
                        (!string.Equals(oldDescription, originalDescription, StringComparison.Ordinal) &&
                         !string.Equals(oldDescription, koreanDescription, StringComparison.Ordinal)))
                        continue;

                    updates.Add(new LabelUpdate
                    {
                        Options = options, NameProperty = nameProperty, DescriptionProperty = descriptionProperty,
                        OldName = oldName, OldDescription = oldDescription,
                        TargetName = profiles.Translate(ProfileId, Channel, originalName, culture),
                        TargetDescription = profiles.Translate(ProfileId, Channel, originalDescription, culture)
                    });
                    found++;
                }

                // Validate every available registration before writing any of them.
                try
                {
                    foreach (var update in updates)
                    {
                        if (!string.Equals(update.OldName, update.TargetName, StringComparison.Ordinal))
                            update.NameProperty.SetValue(update.Options, update.TargetName, null);
                        if (!string.Equals(update.OldDescription, update.TargetDescription, StringComparison.Ordinal))
                            update.DescriptionProperty.SetValue(update.Options, update.TargetDescription, null);
                    }
                }
                catch
                {
                    foreach (var update in updates)
                    {
                        try
                        {
                            update.NameProperty.SetValue(update.Options, update.OldName, null);
                            update.DescriptionProperty.SetValue(update.Options, update.OldDescription, null);
                        }
                        catch { /* best-effort rollback; never alter game state */ }
                    }
                    return false;
                }

                // Partial registrations are translated when safe; keep retrying for the other ones.
                ready = found == Effects.GetLength(0);
                return ready;
            }
            catch
            {
                // Unknown plugin/framework layout or registration failure: leave behavior unchanged.
                return false;
            }
        }
    }
}
