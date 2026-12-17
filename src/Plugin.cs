using System;
using System.IO;
using System.Linq;
using BepInEx;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    [BepInPlugin("spt.korean.modtranslation.addon", "SPT Mod Korean Addon", "1.0.8")]
    [BepInDependency("com.GoLani.koreanpatchfix", BepInDependency.DependencyFlags.HardDependency)]
    [BepInDependency("com.mpstark.dynamicmaps", BepInDependency.DependencyFlags.SoftDependency)]
    public sealed class Plugin : BaseUnityPlugin
    {
        private Harmony harmony;
        private Harmony displayHarmony;
        private Harmony directorateMarkerHarmony;
        private Harmony modUiHarmony;
        private Harmony noMagazineCamoHarmony;
        private Harmony akulaServicesTierHarmony;
        private Harmony telemetryHudHarmony;
        private Harmony thatsLitUiHarmony;
        private Harmony configManagerHarmony;
        private Harmony betterBepInExUiHarmony;
        private Harmony smallUiHarmony;
        private Harmony coti370DisplayHarmony;
        private Harmony smokerEnergyTooltipHarmony;
        private Harmony hideoutPostersUiHarmony;
        private Harmony hideoutPostersRangeDayHarmony;
        private Harmony hideoutPostersAuxHarmony;
        private Harmony k9UiHarmony;
        private Harmony papHideoutUiHarmony;
        private Harmony raygunUiHarmony;
        private Harmony thundergunUiHarmony;
        private Harmony tutorialBackportUiHarmony;
        private Harmony btrSkipperUiHarmony;
        private Harmony k9LangHarmony;
        private Harmony automaticWeaponsmithHarmony;
        private Harmony hideoutCraftTabsHarmony;
        private Harmony hawksRonShieldsUiHarmony;
        private Harmony improvedTabUiHarmony;
        private Harmony stanceOverhaulWheelHarmony;
        private Harmony tacticalSelectorUiHarmony;
        private Harmony bodyCameraMenuHarmony;
        private Harmony betterTacticalDevicesUiHarmony;
        private Harmony hawksTheJudgeUiHarmony;
        private Harmony swagDonutsHarmony;
        private Harmony hideoutInteriorsHarmony;
        private Harmony icebreakerDirectUiHarmony;
        private Harmony hideoutExtensionsPanelHarmony;
        private Harmony hideoutExtensionsExtraHarmony;
        private Harmony hideoutExtensionsRangeHarmony;
        private Harmony hideoutExtensionsFloorPlanHarmony;
        private Harmony hideoutLastStandHarmony;
        private Harmony hideoutLastStandNativeHarmony;
        private Harmony tarkovaColaNativeHarmony;
        private Harmony kennerZombiesMenuHarmony;
        private Harmony kennerZombiesLobbyHarmony;
        private Harmony kennerZombiesGameHarmony;
        private Harmony kennerZombiesResultsHarmony;
        private Harmony kennerZombiesSettingsHarmony;
        private Harmony kennerZombiesFinalHarmony;
        private Harmony hideoutLastStandInteractionHarmony;
        private Harmony hideoutLastStandDefeatHarmony;
        private Harmony pitFireTeamFontHarmony;
        private bool pitFireTeamFontPending;
        private Harmony pitFireTeamToastHarmony;
        private bool pitFireTeamToastPending;
        private Harmony pitFireTeamFallbackHarmony;
        private bool pitFireTeamFallbackPending;
        private Harmony pitFireTeamRepairHarmony;
        private bool pitFireTeamRepairPending;
        private Harmony dynamicMapsHarmony;
        private Harmony mercyOrderHarmony;
        private Harmony mercyScenarioHarmony;
        private Harmony mercyGuiHarmony;
        private Harmony casinoHarmony;
        private Harmony quartermasterHarmony;
        private Harmony fiveModsHarmony;
        private Harmony eightModsHarmony;
        private QuartermasterContractLocales quartermasterCatalog;
        private bool initialized;
        private EditableProfiles data;
        private string lastCulture;
        private string lastServerCulture;
        private int localePollFrames;
        private int serverCultureRetryPolls;
        private bool serverCultureWarningLogged;

        private void Awake()
        {
            try
            {
                var original = BepInEx.Bootstrap.Chainloader.PluginInfos["com.GoLani.koreanpatchfix"];
                if (original.Metadata.Version != new Version(2, 1, 1))
                    throw new InvalidOperationException("Original Korean Patch Fix 2.1.1 is required. Restore it before using this addon.");
                var game = AppDomain.CurrentDomain.BaseDirectory;
                var server = new[] { "SPT_Runtime", "SPT", "" }.Select(n => Path.Combine(game, n, "SPT.Server.exe")).FirstOrDefault(File.Exists);
                var version = server == null ? null : System.Diagnostics.FileVersionInfo.GetVersionInfo(server);
                if (version == null || version.FileMajorPart != 4 || version.FileMinorPart != 1 || version.FileBuildPart != 6)
                    throw new InvalidOperationException("This addon release requires SPT 4.1.6.");
                SPT.EditableTranslations.MinimalLog.Reset();
                SPT.EditableTranslations.MinimalLog.WarningSink = message => Logger.LogWarning(message);
                var originalAssembly = original.Instance.GetType().Assembly;
                LocaleMode.Initialize(originalAssembly);
                lastCulture = LocaleMode.CurrentCulture();
                var originalRoot = Path.Combine(Path.GetDirectoryName(originalAssembly.Location), "SPT-Korean");
                var addonRoot = Path.GetDirectoryName(typeof(Plugin).Assembly.Location);
                harmony = new Harmony("spt.korean.modtranslation.addon");
                data = new EditableProfiles(addonRoot);
                // Tarkova-Cola 4.0.2 registers its languages in Awake. Patch its
                // LoadFiles at our earliest safe point; late installs still enable Auto.
                try
                {
                    tarkovaColaNativeHarmony = new Harmony("spt.korean.modtranslation.addon.tarkovacola-native");
                    var installed = TarkovaColaNativeLocaleHooks.Enable(
                        tarkovaColaNativeHarmony, AppDomain.CurrentDomain.GetAssemblies(), addonRoot);
                    Logger.LogInfo("Tarkova-Cola 4.0.2 Korean native language hook: " + installed + " installed (optional).");
                }
                catch (Exception localeError)
                {
                    TarkovaColaNativeLocaleHooks.Disable();
                    tarkovaColaNativeHarmony?.UnpatchSelf();
                    tarkovaColaNativeHarmony = null;
                    Logger.LogWarning("Tarkova-Cola Korean locale hook skipped: " + localeError.Message);
                }
                // Under Fire registers its one-off health-effect label in Awake, before
                // this addon's Start-only small UI hooks. Install only that exact
                // source-audited literal hook now; keep all other small UI hooks in Start.
                try
                {
                    smallUiHarmony = new Harmony("spt.korean.modtranslation.addon.small-ui");
                    SmallUiLiteralHooks.EnableUnderFireEarly(smallUiHarmony,
                        AppDomain.CurrentDomain.GetAssemblies(), data);
                }
                catch (Exception earlyError)
                {
                    SmallUiLiteralHooks.Disable();
                    smallUiHarmony?.UnpatchSelf();
                    smallUiHarmony = null;
                    Logger.LogWarning("Under Fire early display hook skipped: " + earlyError.Message);
                }
                // Install Donuts UI/error display patches as early as available;
                // DependencyChecker may show its error before other plugins reach Start.
                try
                {
                    swagDonutsHarmony = new Harmony("spt.korean.modtranslation.addon.swag-donuts-ui");
                    SwagDonutsUiHooks.Enable(swagDonutsHarmony,
                        AppDomain.CurrentDomain.GetAssemblies(), data);
                }
                catch (Exception earlyError)
                {
                    SwagDonutsUiHooks.Disable();
                    swagDonutsHarmony?.UnpatchSelf();
                    swagDonutsHarmony = null;
                    Logger.LogWarning("Donuts early display hook skipped: " + earlyError.Message);
                }
                quartermasterCatalog = new QuartermasterContractLocales(addonRoot);
                AddonBridge.Enable(harmony, originalAssembly, originalRoot, addonRoot, data);
                // Install the grenade error hook in Awake, not Start: missing BigBrain
                // may terminate the client before Start executes. Installation order of
                // third-party plugins still determines whether this runs early enough.
                try
                {
                    fiveModsHarmony = new Harmony("spt.korean.modtranslation.addon.five-mods-ui");
                    FiveModsUiHooks.Enable(fiveModsHarmony, AppDomain.CurrentDomain.GetAssemblies());
                }
                catch (Exception error)
                {
                    FiveModsUiHooks.Disable();
                    fiveModsHarmony?.UnpatchSelf();
                    Logger.LogWarning("Five mods optional UI hooks disabled: " + error.Message);
                }
                // Optional scoped UI hooks for eight independently reviewed mods.
                try
                {
                    eightModsHarmony = new Harmony("spt.korean.modtranslation.addon.eight-mods-ui");
                    EightModsUiHooks.Enable(eightModsHarmony, AppDomain.CurrentDomain.GetAssemblies());
                }
                catch (Exception error)
                {
                    EightModsUiHooks.Disable();
                    eightModsHarmony?.UnpatchSelf();
                    Logger.LogWarning("Eight mods optional UI hooks disabled: " + error.Message);
                }
                initialized = true;
            }
            catch (Exception ex)
            {
                SmallUiLiteralHooks.Disable();
                smallUiHarmony?.UnpatchSelf();
                harmony?.UnpatchSelf();
                Logger.LogError("Addon disabled; original Korean plugin remains unchanged. " + ex.Message);
            }
        }

        private void Start()
        {
            // Awake can fail closed on an incompatible/missing base plugin. Unity may still invoke
            // Start afterwards, so do not install partial hook families in that state.
            if (!initialized) return;

            var addonRoot = Path.GetDirectoryName(typeof(Plugin).Assembly.Location);
            var assemblies = AppDomain.CurrentDomain.GetAssemblies();
            bool partial = false;

            // Keep independent hook families isolated. A third-party UI change must not disable
            // unrelated notification/dialog translations, and vice versa.
            try
            {
                displayHarmony = new Harmony("spt.korean.modtranslation.addon.display");
                var game = assemblies.Single(a => a.GetName().Name == "Assembly-CSharp");
                var count = DisplayHooks.Enable(displayHarmony, game, assemblies, data);
            }
            catch (Exception ex)
            {
                partial = true;
                displayHarmony?.UnpatchSelf();
                Logger.LogError("Display hooks disabled: " + ex.Message);
            }

            // Icebreaker 1.2.5: panel progress, dev-only F9 tuner, optional Fika F7 toast.
            // These independent display hooks do not alter objective/GUI/diagnostic actions.
            try
            {
                icebreakerDirectUiHarmony = new Harmony("spt.korean.modtranslation.addon.icebreaker-direct-ui");
                var count = ManimalIcebreakerDirectUiHooks.Enable(icebreakerDirectUiHarmony, assemblies, data);
                Logger.LogInfo("Icebreaker direct display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                ManimalIcebreakerDirectUiHooks.Disable();
                icebreakerDirectUiHarmony?.UnpatchSelf();
                Logger.LogWarning("Icebreaker display translation skipped: " + ex.Message);
            }

            try
            {
                modUiHarmony = new Harmony("spt.korean.modtranslation.addon.mod-ui");
                var count = ModUiLiteralHooks.Enable(modUiHarmony, assemblies, data);
            }
            catch (Exception ex)
            {
                partial = true;
                ModUiLiteralHooks.Disable();
                modUiHarmony?.UnpatchSelf();
                Logger.LogError("Third-party mod UI hooks disabled: " + ex.Message);
            }

            // Optional No Magazine Camo IMGUI window: its panel belongs to a separate
            // assembly and cannot be reached by Weapon Camo & Stickers literal hooks.
            try
            {
                noMagazineCamoHarmony = new Harmony("spt.korean.modtranslation.addon.no-magazine-camo-ui");
                NoMagazineCamoUiHooks.Enable(noMagazineCamoHarmony, assemblies, data);
            }
            catch (Exception ex)
            {
                partial = true;
                NoMagazineCamoUiHooks.Disable();
                noMagazineCamoHarmony?.UnpatchSelf();
                Logger.LogWarning("No Magazine Camo UI translation unavailable: " + ex.Message);
            }

            try
            {
                if (smallUiHarmony == null)
                    smallUiHarmony = new Harmony("spt.korean.modtranslation.addon.small-ui");
                var count = SmallUiLiteralHooks.Enable(smallUiHarmony, assemblies, data);
                var pitLocaleCount = PitFireTeamLocaleHooks.Enable(smallUiHarmony, assemblies, AppDomain.CurrentDomain.BaseDirectory, addonRoot);
            }
            catch (Exception ex)
            {
                partial = true;
                SmallUiLiteralHooks.Disable();
                smallUiHarmony?.UnpatchSelf();
                Logger.LogError("Small mod UI hooks disabled: " + ex.Message);
            }

            // COTI 3.7.0 / SPT 4.1: four verified display-state messages.
            // Separate Harmony owner from the legacy SPT40-only D-Pad hooks.
            try
            {
                coti370DisplayHarmony = new Harmony("spt.korean.modtranslation.addon.coti-370-display");
                var installed = Coti370DisplayHooks.Enable(coti370DisplayHarmony, assemblies, data);
                Logger.LogInfo("COTI 3.7.0 display translation hooks: " + installed + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                Coti370DisplayHooks.Disable();
                coti370DisplayHarmony?.UnpatchSelf();
                coti370DisplayHarmony = null;
                Logger.LogWarning("COTI 3.7.0 display translation unavailable: " + ex.Message);
            }

            // Hideout Craft Tabs 0.4.19: 14 key-guarded text returns plus display-only labels.
            // F12 metadata stays on the existing GUID + ConfigDefinition profile path.
            try
            {
                hideoutCraftTabsHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-craft-tabs-ui");
                var count = HideoutCraftTabsUiHooks.Enable(hideoutCraftTabsHarmony, assemblies, data);
                Logger.LogInfo("Hideout Craft Tabs optional UI text hooks: " + count + " installed.");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutCraftTabsUiHooks.Disable();
                hideoutCraftTabsHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Craft Tabs UI text translation skipped: " + ex.Message);
            }

            // Hideout Posters 0.5.22: display-only picker and placement UI.
            // Independent owner prevents this optional mod from disabling other hooks.
            try
            {
                hideoutPostersUiHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-posters-ui");
                var installed = HideoutPostersUiHooks.Enable(hideoutPostersUiHarmony, assemblies, data);
                Logger.LogInfo("Hideout Posters display hooks: " + installed + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutPostersUiHooks.Disable();
                hideoutPostersUiHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Posters UI translation skipped: " + ex.Message);
            }

            // Hideout Posters 0.5.22: separate world-space cards and TV ammo caption.
            try
            {
                hideoutPostersAuxHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-posters-aux");
                var count = HideoutPostersAuxDisplayHooks.Enable(hideoutPostersAuxHarmony, assemblies, data);
                Logger.LogInfo("Hideout Posters world/caption display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutPostersAuxDisplayHooks.Disable();
                hideoutPostersAuxHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Posters world/caption translation skipped: " + ex.Message);
            }

            // Hideout Posters 0.5.22: only two incorrect entries in Range Day's
            // own Korean table; no interception of scoring or item rewards.
            try
            {
                hideoutPostersRangeDayHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-posters-range-day");
                var count = HideoutPostersRangeDayHooks.Enable(hideoutPostersRangeDayHarmony, assemblies, data);
                Logger.LogInfo("Hideout Posters Range Day translation hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutPostersRangeDayHooks.Disable();
                hideoutPostersRangeDayHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Posters Range Day translation skipped: " + ex.Message);
            }

            // Winter Outbreak 1.0.1: only five EFTEffectManager display names.
            // No interception of global health UI, effect logic or Fika packets.
            try
            {
                WinterOutbreakEffectLabels.Enable(data);
            }
            catch (Exception ex)
            {
                partial = true;
                WinterOutbreakEffectLabels.Disable();
                Logger.LogWarning("Winter Outbreak effect labels skipped: " + ex.Message);
            }

            // Bring Back Concussion 1.4.0 + EMF 1.2.0: only the three registered
            // effect tooltip names/descriptions, never effect state or the global health UI.
            try
            {
                BringBackConcussionEffectLabels.Enable(data);
            }
            catch (Exception ex)
            {
                partial = true;
                BringBackConcussionEffectLabels.Disable();
                Logger.LogWarning("Bring Back Concussion effect tooltip translation skipped: " + ex.Message);
            }

            // Smoker 1.0.6: dedicated energy-drain effect hover (not notifications).
            try
            {
                smokerEnergyTooltipHarmony = new Harmony("spt.korean.modtranslation.addon.smoker-energy-tooltip");
                var count = SmokerEnergyTooltipHooks.Enable(smokerEnergyTooltipHarmony, assemblies, data);
                Logger.LogInfo("Smoker energy effect tooltip hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                SmokerEnergyTooltipHooks.Disable();
                smokerEnergyTooltipHarmony?.UnpatchSelf();
                Logger.LogWarning("Smoker energy tooltip translation skipped: " + ex.Message);
            }

            // Mercy 1.0.0: presentation-only command menu writes, before its
            // cached GUIContent measurements. Independent Harmony owner so a
            // changed Mercy version cannot disable any other UI translation.
            try
            {
                mercyOrderHarmony = new Harmony("spt.korean.modtranslation.addon.mercy-order-menu");
                var count = MercyOrderMenuHooks.Enable(mercyOrderHarmony, assemblies, data);
                Logger.LogInfo("Mercy order menu display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                MercyOrderMenuHooks.Disable();
                mercyOrderHarmony?.UnpatchSelf();
                Logger.LogWarning("Mercy order menu translation skipped: " + ex.Message);
            }

            // Mercy 1.0.0: scenario preset/parameter display only. A separate Harmony
            // owner prevents optional debug UI failures from affecting the order menu.
            try
            {
                mercyScenarioHarmony = new Harmony("spt.korean.modtranslation.addon.mercy-scenario-menu");
                var scenarioCount = MercyScenarioMenuHooks.Enable(mercyScenarioHarmony, assemblies, data);
                Logger.LogInfo("Mercy scenario menu display hooks: " + scenarioCount + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                MercyScenarioMenuHooks.Disable();
                mercyScenarioHarmony?.UnpatchSelf();
                Logger.LogWarning("Mercy scenario menu translation skipped: " + ex.Message);
            }

            // Mercy 1.0.0: narrow debug-only RuntimeGui/Mark/BigBrain text hooks.
            // Independent owner: failure cannot disable Mercy's order/scenario UI.
            try
            {
                mercyGuiHarmony = new Harmony("spt.korean.modtranslation.addon.mercy-debug-gui");
                var debugCount = MercyGuiTextHooks.Enable(mercyGuiHarmony, assemblies, data);
                Logger.LogInfo("Mercy debug display hooks: " + debugCount + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                MercyGuiTextHooks.Disable();
                mercyGuiHarmony?.UnpatchSelf();
                Logger.LogWarning("Mercy debug GUI translation skipped: " + ex.Message);
            }

            // AutomaticWeaponsmith owns a language-file-backed UI in its build editor.
            // Hook only its Lang.T result; keep this family independent of other mod UI hooks.
            try
            {
                automaticWeaponsmithHarmony = new Harmony("spt.korean.modtranslation.addon.automaticweaponsmith-ui");
                var count = AutomaticWeaponsmithUiHooks.Enable(automaticWeaponsmithHarmony, assemblies, data);
                Logger.LogInfo("AutomaticWeaponsmith UI translation hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                AutomaticWeaponsmithUiHooks.Disable();
                automaticWeaponsmithHarmony?.UnpatchSelf();
                Logger.LogWarning("AutomaticWeaponsmith optional UI translation disabled: " + ex.Message);
            }

            // Ready or Not Shields 0.5.0: its own Local(en, zh, ja) helper is
            // used for five shield-inspection labels. Patch the return only.
            try
            {
                hawksRonShieldsUiHarmony = new Harmony("spt.korean.modtranslation.addon.hawks-ron-shields-ui");
                var count = HawksRonShieldsUiHooks.Enable(hawksRonShieldsUiHarmony, assemblies, data);
                Logger.LogInfo("Ready or Not Shields item preview labels: " + count + " optional hook installed.");
            }
            catch (Exception ex)
            {
                partial = true;
                HawksRonShieldsUiHooks.Disable();
                hawksRonShieldsUiHarmony?.UnpatchSelf();
                Logger.LogWarning("Ready or Not Shields item preview translation skipped: " + ex.Message);
            }

            // Improved Tab UI 1.0.0: reuse the mod's native Korean UiText
            // for kr-en, and translate only the hard-coded navigator title.
            try
            {
                improvedTabUiHarmony = new Harmony("spt.korean.modtranslation.addon.improved-tab-ui");
                var count = ImprovedTabUiHooks.Enable(improvedTabUiHarmony, assemblies, data);
                Logger.LogInfo("Improved Tab UI language hooks: " + count + " optional hooks installed.");
            }
            catch (Exception ex)
            {
                partial = true;
                ImprovedTabUiHooks.Disable();
                improvedTabUiHarmony?.UnpatchSelf();
                Logger.LogWarning("Improved Tab UI optional language hooks skipped: " + ex.Message);
            }

            // Stance Overhaul 0.2.0: scope only the in-raid stance wheel TMP labels.
            try
            {
                stanceOverhaulWheelHarmony = new Harmony("spt.korean.modtranslation.addon.stance-overhaul-wheel");
                var count = StanceOverhaulWheelHooks.Enable(stanceOverhaulWheelHarmony, assemblies, data);
                Logger.LogInfo("Stance Overhaul wheel language hooks: " + count + " optional hooks installed.");
            }
            catch (Exception ex)
            {
                partial = true;
                StanceOverhaulWheelHooks.Disable();
                stanceOverhaulWheelHarmony?.UnpatchSelf();
                Logger.LogWarning("Stance Overhaul optional wheel translation skipped: " + ex.Message);
            }

            // TacticalSelector 1.2.1: translate only the IMGUI text renderer,
            // preserving device toggle and mode-change logic.
            try
            {
                tacticalSelectorUiHarmony = new Harmony("spt.korean.modtranslation.addon.tactical-selector-ui");
                var count = TacticalSelectorUiHooks.Enable(tacticalSelectorUiHarmony, assemblies, data);
                Logger.LogInfo("TacticalSelector 1.2.1 IMGUI text hooks: " + count + " optional hooks installed.");
            }
            catch (Exception ex)
            {
                partial = true;
                TacticalSelectorUiHooks.Disable();
                tacticalSelectorUiHarmony?.UnpatchSelf();
                Logger.LogWarning("TacticalSelector optional UI translation skipped: " + ex.Message);
            }

            // BodyCamera 1.1.0: translate only its F8 settings menu drawing
            // and matching text-width calculations; never patch video overlays.
            try
            {
                bodyCameraMenuHarmony = new Harmony("spt.korean.modtranslation.addon.bodycamera-menu");
                var count = BodyCameraMenuHooks.Enable(bodyCameraMenuHarmony, assemblies, data);
                Logger.LogInfo("BodyCamera F8 menu language hooks: " + count + " optional hooks installed.");
            }
            catch (Exception ex)
            {
                partial = true;
                BodyCameraMenuHooks.Disable();
                bodyCameraMenuHarmony?.UnpatchSelf();
                Logger.LogWarning("BodyCamera optional F8 menu translation skipped: " + ex.Message);
            }

            // Better Tactical Devices Handling 1.2.0: scope translations to
            // wheel tiles/header and inspect-panel labels after the mod writes them.
            try
            {
                betterTacticalDevicesUiHarmony = new Harmony("spt.korean.modtranslation.addon.btdh-ui");
                var count = BetterTacticalDevicesHandlingUiHooks.Enable(betterTacticalDevicesUiHarmony, assemblies, data);
                Logger.LogInfo("Better Tactical Devices Handling 1.2.0 wheel/helmet/inspect UI hooks: " + count +
                    " installed (optional, pending source/version/profile match when zero).");
            }
            catch (Exception ex)
            {
                partial = true;
                BetterTacticalDevicesHandlingUiHooks.Disable();
                betterTacticalDevicesUiHarmony?.UnpatchSelf();
                Logger.LogWarning("Better Tactical Devices Handling optional UI translation skipped: " + ex.Message);
            }

            // Hawks's The Judge 0.1.0: F9 pose editor and the same F12 custom drawer.
            try
            {
                hawksTheJudgeUiHarmony = new Harmony("spt.korean.modtranslation.addon.hawks-the-judge-ui");
                var count = HawksTheJudgeUiHooks.Enable(hawksTheJudgeUiHarmony, assemblies, data);
                Logger.LogInfo("The Judge F9/F12 optional IMGUI hooks: " + count + " installed.");
            }
            catch (Exception ex)
            {
                partial = true;
                HawksTheJudgeUiHooks.Disable();
                hawksTheJudgeUiHarmony?.UnpatchSelf();
                Logger.LogWarning("The Judge optional F9/F12 translation skipped: " + ex.Message);
            }

            // Dr K's SPZombies R001: optional, version-guarded menu and map presentation.
            try
            {
                kennerZombiesMenuHarmony = new Harmony("spt.korean.modtranslation.addon.kenner-zombies-menu");
                var count = KennerZombiesMenuHooks.Enable(kennerZombiesMenuHarmony, assemblies, data);
                Logger.LogInfo("SPZombies R001 menu hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                KennerZombiesMenuHooks.Disable();
                kennerZombiesMenuHarmony?.UnpatchSelf();
                Logger.LogWarning("SPZombies optional R001 menu translation disabled: " + ex.Message);
            }

            // Dr K's SPZombies R002: lobby and server-notice display only (separate owner).
            try
            {
                kennerZombiesLobbyHarmony = new Harmony("spt.korean.modtranslation.addon.kenner-zombies-lobby");
                var count = KennerZombiesLobbyHooks.Enable(kennerZombiesLobbyHarmony, assemblies, data);
                Logger.LogInfo("SPZombies R002 lobby hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                KennerZombiesLobbyHooks.Disable();
                kennerZombiesLobbyHarmony?.UnpatchSelf();
                Logger.LogWarning("SPZombies optional R002 lobby translation disabled: " + ex.Message);
            }

            // SPZombies R003: in-raid display-only labels, notices, and extraction UI.
            try
            {
                kennerZombiesGameHarmony = new Harmony("spt.korean.modtranslation.addon.kenner-zombies-game");
                var count = KennerZombiesGameHooks.Enable(kennerZombiesGameHarmony, assemblies, data);
                Logger.LogInfo("SPZombies R003 in-raid hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                KennerZombiesGameHooks.Disable();
                kennerZombiesGameHarmony?.UnpatchSelf();
                Logger.LogWarning("SPZombies optional R003 in-raid translation disabled: " + ex.Message);
            }

            // SPZombies R004: downed, game-over, report and statistics IMGUI display only.
            try
            {
                kennerZombiesResultsHarmony = new Harmony("spt.korean.modtranslation.addon.kenner-zombies-results");
                var count = KennerZombiesResultsHooks.Enable(kennerZombiesResultsHarmony, assemblies, data);
                Logger.LogInfo("SPZombies R004 result and statistics hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                KennerZombiesResultsHooks.Disable();
                kennerZombiesResultsHarmony?.UnpatchSelf();
                Logger.LogWarning("SPZombies optional R004 result translation disabled: " + ex.Message);
            }

            // SPZombies R005: F12 uses config-ui; the separate in-menu keybind/sound
            // pages need tightly scoped IMGUI display-only patches.
            try
            {
                kennerZombiesSettingsHarmony = new Harmony("spt.korean.modtranslation.addon.kenner-zombies-settings");
                var count = KennerZombiesSettingsHooks.Enable(kennerZombiesSettingsHarmony, assemblies, data);
                Logger.LogInfo("SPZombies R005 settings UI hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                KennerZombiesSettingsHooks.Disable();
                kennerZombiesSettingsHarmony?.UnpatchSelf();
                Logger.LogWarning("SPZombies optional R005 settings translation disabled: " + ex.Message);
            }

            // SPZombies R006: source-audited tips, loading labels, pause labels and
            // table gun names; the item locale rows use the existing overlay.
            try
            {
                kennerZombiesFinalHarmony = new Harmony("spt.korean.modtranslation.addon.kenner-zombies-final");
                var count = KennerZombiesFinalHooks.Enable(kennerZombiesFinalHarmony, assemblies, data);
                Logger.LogInfo("SPZombies R006 display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                KennerZombiesFinalHooks.Disable();
                kennerZombiesFinalHarmony?.UnpatchSelf();
                Logger.LogWarning("SPZombies optional R006 display translation disabled: " + ex.Message);
            }

            // Donuts 4.0.4: translate its own F9 drawing code, never its config values.
            try
            {
                swagDonutsHarmony = new Harmony("spt.korean.modtranslation.addon.swag-donuts-ui");
                var count = SwagDonutsUiHooks.Enable(swagDonutsHarmony, assemblies, data);
                Logger.LogInfo("SWAG + Donuts UI display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                SwagDonutsUiHooks.Disable();
                swagDonutsHarmony?.UnpatchSelf();
                Logger.LogWarning("SWAG + Donuts optional UI translation skipped: " + ex.Message);
            }

            // Pack-a-Punch 2.2.0 R001: only the F12 restart button's visible label.
            // Shared normal-gameplay dialog remains for the separate R002 audit.
            try
            {
                papHideoutUiHarmony = new Harmony("spt.korean.modtranslation.addon.pap-f12");
                var count = PaPHideoutUiHooks.Enable(papHideoutUiHarmony, assemblies, data);
                Logger.LogInfo("Pack-a-Punch F12 label hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                PaPHideoutUiHooks.Disable();
                papHideoutUiHarmony?.UnpatchSelf();
                Logger.LogWarning("Pack-a-Punch optional F12 label skipped: " + ex.Message);
            }

            // RayGunSPT 1.2.0: keep UI translation independent of other hook families.
            try
            {
                raygunUiHarmony = new Harmony("spt.korean.modtranslation.addon.raygun-ui");
                var count = RaygunUiHooks.Enable(raygunUiHarmony, assemblies, data);
                Logger.LogInfo("RayGunSPT UI display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                RaygunUiHooks.Disable();
                raygunUiHarmony?.UnpatchSelf();
                Logger.LogWarning("RayGunSPT optional UI translation skipped: " + ex.Message);
            }

            // ThunderGunSPT 1.2.0: independent source-identified UI, ammo and stats paths.
            try
            {
                thundergunUiHarmony = new Harmony("spt.korean.modtranslation.addon.thundergun-ui");
                var count = ThundergunUiHooks.Enable(thundergunUiHarmony, assemblies, data);
                Logger.LogInfo("ThunderGunSPT UI display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                ThundergunUiHooks.Disable();
                thundergunUiHarmony?.UnpatchSelf();
                Logger.LogWarning("ThunderGunSPT optional UI translation skipped: " + ex.Message);
            }

            // Tutorial Backport 1.1.0: intro TMP labels and its own hint/note/tape font surfaces.
            try
            {
                tutorialBackportUiHarmony = new Harmony("spt.korean.modtranslation.addon.tutorial-backport-ui");
                var count = TutorialBackportUiHooks.Enable(tutorialBackportUiHarmony, assemblies, data);
                Logger.LogInfo("Tutorial Backport UI display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                TutorialBackportUiHooks.Disable();
                tutorialBackportUiHarmony?.UnpatchSelf();
                Logger.LogWarning("Tutorial Backport optional display translation skipped: " + ex.Message);
            }

            // Hideout Interiors 0.1.0 R002: fixed TMP labels and category tabs only.
            try
            {
                hideoutInteriorsHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-interiors-ui");
                var count = HideoutInteriorsUiHooks.Enable(hideoutInteriorsHarmony, assemblies, data);
                Logger.LogInfo("Hideout Interiors R002 display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutInteriorsUiHooks.Disable();
                hideoutInteriorsHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Interiors optional static UI translation skipped: " + ex.Message);
            }

            // Hideout Extensions 1.1.0: an independently scoped construction-panel UI.
            // Panel constructor writes CLOSE; Refresh writes body and BUILD repeatedly.
            try
            {
                hideoutExtensionsPanelHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-extensions-panel");
                var count = HideoutExtensionsBuildPanelHooks.Enable(hideoutExtensionsPanelHarmony, assemblies, data);
                Logger.LogInfo("Hideout Extensions construction panel hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutExtensionsBuildPanelHooks.Disable();
                hideoutExtensionsPanelHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Extensions construction panel translation skipped: " + ex.Message);
            }

            // Hideout Extensions 1.1.0: first-person actions, mover overlay, and icon countdown.
            // Keep separate from the construction-panel patch; each family can fail closed.
            try
            {
                hideoutExtensionsExtraHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-extensions-extra");
                var count = HideoutExtensionsInteractionMoverHooks.Enable(hideoutExtensionsExtraHarmony, assemblies, data);
                Logger.LogInfo("Hideout Extensions interaction/mover/icon hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutExtensionsInteractionMoverHooks.Disable();
                hideoutExtensionsExtraHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Extensions interaction/mover translation skipped: " + ex.Message);
            }

            // Hideout Extensions 1.3.0: two world-space shooting-range sign labels.
            // Independent owner: a changed RangeControl must not disable construction or mover UI.
            try
            {
                hideoutExtensionsRangeHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-extensions-range-sign");
                var count = HideoutExtensionsRangeSignHooks.Enable(hideoutExtensionsRangeHarmony, assemblies, data);
                Logger.LogInfo("Hideout Extensions range sign display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutExtensionsRangeSignHooks.Disable();
                hideoutExtensionsRangeHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Extensions range sign translation skipped: " + ex.Message);
            }

            // Hideout Extensions 1.5.0: separately scoped floor-plan editor TMP labels and hints.
            try
            {
                hideoutExtensionsFloorPlanHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-extensions-floorplan");
                var count = HideoutExtensionsFloorPlanHooks.Enable(hideoutExtensionsFloorPlanHarmony, assemblies, data);
                Logger.LogInfo("Hideout Extensions floor-plan display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutExtensionsFloorPlanHooks.Disable();
                hideoutExtensionsFloorPlanHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Extensions floor-plan display translation skipped: " + ex.Message);
            }

            // Hideout Last Stand: IMGUI menu/HUD labels are a distinct display path.
            // Leave SiegeState.Banner (including the Fika payload) and menu input intact.
            try
            {
                hideoutLastStandHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-last-stand-ui");
                var count = HideoutLastStandUiHooks.Enable(hideoutLastStandHarmony, assemblies, data);
                Logger.LogInfo("Hideout Last Stand menu/HUD hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutLastStandUiHooks.Disable();
                hideoutLastStandHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Last Stand optional menu/HUD translation skipped: " + ex.Message);
            }

            // Hideout Last Stand 1.0.0: feed Korean words into the original Loc.ReadFile pipeline.
            // The 0.1.x display hooks above remain version-guarded and inactive for 1.0.0.
            try
            {
                hideoutLastStandNativeHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-last-stand-native");
                var count = HideoutLastStandNativeLocaleHooks.Enable(
                    hideoutLastStandNativeHarmony, assemblies, addonRoot);
                Logger.LogInfo("Hideout Last Stand 1.0.0 native locale hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutLastStandNativeLocaleHooks.Disable();
                hideoutLastStandNativeHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Last Stand native locale adapter skipped: " + ex.Message);
            }

            // R003: Hideout Last Stand mannequin/station/stash/door display-only actions.
            try
            {
                hideoutLastStandInteractionHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-last-stand-interactions");
                var count = HideoutLastStandInteractionHooks.Enable(hideoutLastStandInteractionHarmony, assemblies, data);
                Logger.LogInfo("Hideout Last Stand interaction display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutLastStandInteractionHooks.Disable();
                hideoutLastStandInteractionHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Last Stand interaction translation skipped: " + ex.Message);
            }

            // R004: copied EFT statistics/TMP path is separate from the IMGUI defeat fallback.
            try
            {
                hideoutLastStandDefeatHarmony = new Harmony("spt.korean.modtranslation.addon.hideout-last-stand-defeat");
                var count = HideoutLastStandDefeatHooks.Enable(hideoutLastStandDefeatHarmony, assemblies, data);
                Logger.LogInfo("Hideout Last Stand defeat TMP hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                HideoutLastStandDefeatHooks.Disable();
                hideoutLastStandDefeatHarmony?.UnpatchSelf();
                Logger.LogWarning("Hideout Last Stand optional defeat TMP translation skipped: " + ex.Message);
            }

            // A PitFireTeam side-selection screen rebuilds its Add Teammate button
            // from a different Unity template. Preserve the working Korean TMP font
            // on that exact squad UI, separately from its own localization pipeline.
            try
            {
                pitFireTeamFontHarmony = new Harmony("spt.korean.modtranslation.addon.pitfireteam-font");
                var count = PitFireTeamButtonFontHooks.Enable(pitFireTeamFontHarmony, assemblies);
                pitFireTeamFontPending = count == 0;
                Logger.LogInfo("PitFireTeam squad label font hooks: " + count +
                    (count == 0 ? " (PitFireTeam UI not found)." : " installed."));
            }
            catch (Exception ex)
            {
                partial = true;
                PitFireTeamButtonFontHooks.Disable();
                pitFireTeamFontHarmony?.UnpatchSelf();
                Logger.LogWarning("PitFireTeam optional squad font hooks skipped: " + ex.Message);
            }

            // PitFireTeam generates the missing-kit invite toast in its client UI,
            // separately from the R003 server SystemMessage route. Patch only its
            // exact ShowToast(string) argument; defer if the optional DLL loads late.
            try
            {
                pitFireTeamToastHarmony = new Harmony("spt.korean.modtranslation.addon.pitfireteam-invite-toast");
                var count = PitFireTeamToastHooks.Enable(pitFireTeamToastHarmony, assemblies, data);
                pitFireTeamToastPending = count == 0;
                Logger.LogInfo("PitFireTeam invite toast translation hook: " + count +
                    (count == 0 ? " (PitFireTeam client not found)." : " installed."));
            }
            catch (Exception ex)
            {
                partial = true;
                pitFireTeamToastPending = false;
                PitFireTeamToastHooks.Disable();
                pitFireTeamToastHarmony?.UnpatchSelf();
                Logger.LogWarning("PitFireTeam optional invite toast translation skipped: " + ex.Message);
            }

            // PitFireTeam loadout fallback screens append raw English failure
            // reasons after a localized placeholder. Only those TMP-bound
            // messages are translated; no repair or inventory operation changes.
            try
            {
                pitFireTeamFallbackHarmony = new Harmony("spt.korean.modtranslation.addon.pitfireteam-loadout-fallback");
                var count = PitFireTeamLoadoutFallbackHooks.Enable(pitFireTeamFallbackHarmony, assemblies, data);
                pitFireTeamFallbackPending = count == 0;
                Logger.LogInfo("PitFireTeam loadout fallback display hooks: " + count +
                    (count == 0 ? " (PitFireTeam client not found)." : " installed."));
            }
            catch (Exception ex)
            {
                partial = true;
                pitFireTeamFallbackPending = false;
                PitFireTeamLoadoutFallbackHooks.Disable();
                pitFireTeamFallbackHarmony?.UnpatchSelf();
                Logger.LogWarning("PitFireTeam optional loadout fallback translation skipped: " + ex.Message);
            }

            // PitFireTeam repair failure reasons are created inside its own async
            // state machines and two module-specific prefixes. This optional patch
            // changes only six known error-message literals for Korean users;
            // neither IResult status nor EFT's global repair implementation is hooked.
            try
            {
                pitFireTeamRepairHarmony = new Harmony("spt.korean.modtranslation.addon.pitfireteam-repair-errors");
                var count = PitFireTeamRepairFailureHooks.Enable(pitFireTeamRepairHarmony, assemblies, data);
                pitFireTeamRepairPending = count == 0;
                Logger.LogInfo("PitFireTeam scoped repair error strings: " + count +
                    (count == 0 ? " (PitFireTeam client not found or incompatible)." : " patched methods."));
            }
            catch (Exception ex)
            {
                partial = true;
                pitFireTeamRepairPending = false;
                PitFireTeamRepairFailureHooks.Disable();
                pitFireTeamRepairHarmony?.UnpatchSelf();
                Logger.LogWarning("PitFireTeam optional repair error translation skipped: " + ex.Message);
            }

            // Keep K9's DOG display pipeline independent from every other small-UI plugin.
            // This still runs if one of the other third-party optional hooks failed above.
            try
            {
                k9UiHarmony = new Harmony("spt.korean.modtranslation.addon.k9-display");
                var k9Hooks = K9CompanionUiHooks.Enable(k9UiHarmony, assemblies, data);
                Logger.LogInfo("K9 Companion independent UI hooks: " + k9Hooks +
                    (k9Hooks == 0 ? " (pending assembly/profile checks)." : " installed."));
            }
            catch (Exception ex)
            {
                partial = true;
                K9CompanionUiHooks.Disable();
                k9UiHarmony?.UnpatchSelf();
                Logger.LogError("K9 Companion DOG display translation disabled: " + ex.Message);
            }

            // K9 1.5.3 translates through its own Lang.T(string) lookup. This is
            // separate from the gated legacy 1.1.0 DOG display patches above.
            try
            {
                k9LangHarmony = new Harmony("spt.korean.modtranslation.addon.k9-lang-132");
                var k9LanguageHooks = K9CompanionLangHooks.Enable(k9LangHarmony, assemblies, data);
                Logger.LogInfo("K9 Companion 1.5.3 language lookup/raid UI hooks: " + k9LanguageHooks +
                    (k9LanguageHooks == 0 ? " (pending assembly/profile/version checks)." : " installed."));
            }
            catch (Exception ex)
            {
                partial = true;
                K9CompanionLangHooks.Disable();
                k9LangHarmony?.UnpatchSelf();
                Logger.LogWarning("K9 Companion 1.5.3 language lookup unavailable: " + ex.Message);
            }

            try
            {
                casinoHarmony = new Harmony("spt.korean.modtranslation.addon.casino-write-time");
                var casinoCount = CasinoUiHooks.Enable(casinoHarmony, assemblies, data);
            }
            catch (Exception ex)
            {
                partial = true;
                CasinoUiHooks.Disable();
                casinoHarmony?.UnpatchSelf();
                Logger.LogError("Casino write-time hooks disabled: " + ex.Message);
            }

            try
            {
                dynamicMapsHarmony = new Harmony("spt.korean.modtranslation.addon.dynamicmaps-ui");
                var count = DynamicMapsUiHooks.Enable(dynamicMapsHarmony, assemblies, data);
            }
            catch (Exception ex)
            {
                partial = true;
                DynamicMapsUiHooks.Disable();
                dynamicMapsHarmony?.UnpatchSelf();
                Logger.LogError("Dynamic Maps custom UI hooks disabled: " + ex.Message);
            }

            // Dynamic The Quartermaster quest descriptions, community contract UI and
            // its per-second countdown are not covered by SmallUiLiteralHooks' IL strings.
            try
            {
                quartermasterHarmony = new Harmony("spt.korean.modtranslation.addon.quartermaster-runtime");
                var count = QuartermasterRuntimeHooks.Enable(quartermasterHarmony, assemblies, quartermasterCatalog);
            }
            catch (Exception ex)
            {
                partial = true;
                QuartermasterRuntimeHooks.Disable();
                quartermasterHarmony?.UnpatchSelf();
                Logger.LogError("The Quartermaster runtime hooks disabled: " + ex.Message);
            }

            // Black Division: Directorate Marker 0.14.0. The scoped client hooks update
            // the terminal caption and custom F12 Action buttons without changing input IDs.
            try
            {
                directorateMarkerHarmony = new Harmony("spt.korean.modtranslation.addon.directorate-marker");
                var count = DirectorateMarkerUiHooks.Enable(directorateMarkerHarmony, assemblies, data);
                Logger.LogInfo("Directorate Marker display hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                DirectorateMarkerUiHooks.Disable();
                directorateMarkerHarmony?.UnpatchSelf();
                Logger.LogWarning("Directorate Marker display translation unavailable: " + ex.Message);
            }

            // BTR/Lightkeeper Skipper 1.1.0: only its Tasks-menu button text and
            // compiled confirmation lambdas; quest progress and UI controls stay original.
            try
            {
                btrSkipperUiHarmony = new Harmony("spt.korean.modtranslation.addon.btr-lightkeeper-skipper-ui");
                var count = BtrLightkeeperSkipperUiHooks.Enable(btrSkipperUiHarmony, assemblies, data);
                Logger.LogInfo("BTR/Lightkeeper Skipper UI hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                BtrLightkeeperSkipperUiHooks.Disable();
                btrSkipperUiHarmony?.UnpatchSelf();
                Logger.LogWarning("BTR/Lightkeeper Skipper display translation unavailable: " + ex.Message);
            }

            // Akula 1.3.1 Services account display: raw English tier name only.
            // Keep banking state, transaction callbacks and client data untouched.
            try
            {
                akulaServicesTierHarmony = new Harmony("spt.korean.modtranslation.addon.akula-service-tier");
                var count = AkulaServicesTierHooks.Enable(akulaServicesTierHarmony, assemblies, data);
                Logger.LogInfo("Akula Services tier display hook: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                AkulaServicesTierHooks.Disable();
                akulaServicesTierHarmony?.UnpatchSelf();
                Logger.LogWarning("Akula Services tier translation unavailable: " + ex.Message);
            }

            // ODT Telemetry 1.0.0: only the final IMGUI banner text is translated.
            // Diagnostic buffers, host RPC, recorded files and capture timing remain original.
            try
            {
                telemetryHudHarmony = new Harmony("spt.korean.modtranslation.addon.telemetry-hud");
                var count = TelemetryHudDisplayHooks.Enable(telemetryHudHarmony, assemblies, data);
                Logger.LogInfo("Telemetry display-only HUD hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                TelemetryHudDisplayHooks.Disable();
                telemetryHudHarmony?.UnpatchSelf();
                Logger.LogWarning("Telemetry HUD translation unavailable: " + ex.Message);
            }

            // That's Lit 1.416.2 Core / optional Fika Sync: display-only IMGUI labels.
            // The source AI calculations, Fika packets, cached readings and config values are untouched.
            try
            {
                thatsLitUiHarmony = new Harmony("spt.korean.modtranslation.addon.thatslit-ui");
                var count = ThatsLitUiHooks.Enable(thatsLitUiHarmony, assemblies, data);
                Logger.LogInfo("That's Lit display-only UI hooks: " + count + " installed (optional).");
            }
            catch (Exception ex)
            {
                partial = true;
                ThatsLitUiHooks.Disable();
                thatsLitUiHarmony?.UnpatchSelf();
                Logger.LogWarning("That's Lit UI translation unavailable: " + ex.Message);
            }

            // Configuration Manager is optional. We do not reference its assembly at compile time;
            // this display-only hook discovers it at runtime and leaves ConfigEntry/.cfg data untouched.
            try
            {
                configManagerHarmony = new Harmony("spt.korean.modtranslation.addon.config-manager");
                var configUi = new ConfigManagerProfiles(addonRoot);
                var count = ConfigurationManagerHooks.Enable(configManagerHarmony, assemblies, configUi);
                var customCount = F12CustomDrawerHooks.Enable(configManagerHarmony, assemblies);
                var betterMenuCount = BetterBepInExF12Hooks.Enable(configManagerHarmony, assemblies, configUi);
            }
            catch (Exception ex)
            {
                partial = true;
                BetterBepInExF12Hooks.Disable();
                F12CustomDrawerHooks.Disable();
                ConfigurationManagerHooks.Disable();
                configManagerHarmony?.UnpatchSelf();
                Logger.LogError("Configuration Manager scaffold disabled: " + ex.Message);
            }

            // BetterBepInEx's standalone IMGUI is a separate consumer from the F12 model.
            // Keep its narrowly scoped display hooks in an independent Harmony owner.
            try
            {
                betterBepInExUiHarmony = new Harmony("spt.korean.modtranslation.addon.betterbepinex-ui");
                BetterBepInExUiHooks.Enable(betterBepInExUiHarmony, assemblies, data);
            }
            catch (Exception ex)
            {
                partial = true;
                BetterBepInExUiHooks.Disable();
                betterBepInExUiHarmony?.UnpatchSelf();
                Logger.LogError("BetterBepInEx standalone UI hooks disabled: " + ex.Message);
            }

            // Direct NPC messages are server-authored literals, so the server cannot infer
            // Korean Patch Fix's custom kr/kr-en mode on its own. Send only the existing
            // CurrentCulture value; failure is isolated and leaves all client UI hooks intact.
            TrySyncServerCulture(lastCulture);
            Logger.LogInfo("SPT Mod Korean Addon 1.0.8 loaded" + (partial || SPT.EditableTranslations.MinimalLog.HasWarnings ? " (with warnings)." : "."));
        }

        private void Update()
        {
            if (!initialized) return;

            // CurrentCulture is reflection-backed. Poll roughly twice per second rather than every frame.
            if (++localePollFrames < 30) return;
            localePollFrames = 0;

            var culture = LocaleMode.Refresh();
            // Retry the independently scoped K9 display hooks after delayed assembly load.
            // This never controls or disables other translation families.
            K9CompanionUiHooks.RetryPending();
            K9CompanionLangHooks.RetryPending();
            K9CompanionLangHooks.RefreshDogGroupLabels();
            WinterOutbreakEffectLabels.RetryPending();
            BringBackConcussionEffectLabels.RetryPending();
            // PitFireTeam may load after this addon's Start. Retry only while its
            // scoped factory hooks are absent; never patch a global TMP setter.
            if (pitFireTeamFontPending && pitFireTeamFontHarmony != null)
            {
                try
                {
                    var found = PitFireTeamButtonFontHooks.Enable(
                        pitFireTeamFontHarmony, AppDomain.CurrentDomain.GetAssemblies());
                    if (found > 0)
                    {
                        pitFireTeamFontPending = false;
                        Logger.LogInfo("PitFireTeam deferred squad label font hooks: " + found + " installed.");
                    }
                }
                catch (Exception ex)
                {
                    pitFireTeamFontPending = false;
                    SPT.EditableTranslations.MinimalLog.WarnOnce("pit-squad-font-deferred", () =>
                        "PitFireTeam deferred squad font hook failed: " + ex.Message);
                }
            }

            if (pitFireTeamToastPending && pitFireTeamToastHarmony != null)
            {
                try
                {
                    var found = PitFireTeamToastHooks.Enable(
                        pitFireTeamToastHarmony, AppDomain.CurrentDomain.GetAssemblies(), data);
                    if (found > 0)
                    {
                        pitFireTeamToastPending = false;
                        Logger.LogInfo("PitFireTeam deferred invite toast hook: " + found + " installed.");
                    }
                }
                catch (Exception ex)
                {
                    pitFireTeamToastPending = false;
                    PitFireTeamToastHooks.Disable();
                    pitFireTeamToastHarmony?.UnpatchSelf();
                    SPT.EditableTranslations.MinimalLog.WarnOnce("pit-fireteam-toast-deferred", () =>
                        "PitFireTeam deferred toast hook failed: " + ex.Message);
                }
            }

            if (pitFireTeamFallbackPending && pitFireTeamFallbackHarmony != null)
            {
                try
                {
                    var found = PitFireTeamLoadoutFallbackHooks.Enable(
                        pitFireTeamFallbackHarmony, AppDomain.CurrentDomain.GetAssemblies(), data);
                    if (found > 0)
                    {
                        pitFireTeamFallbackPending = false;
                        Logger.LogInfo("PitFireTeam deferred loadout fallback hooks: " + found + " installed.");
                    }
                }
                catch (Exception ex)
                {
                    pitFireTeamFallbackPending = false;
                    PitFireTeamLoadoutFallbackHooks.Disable();
                    pitFireTeamFallbackHarmony?.UnpatchSelf();
                    SPT.EditableTranslations.MinimalLog.WarnOnce("pit-loadout-fallback-deferred", () =>
                        "PitFireTeam deferred loadout fallback hook failed: " + ex.Message);
                }
            }

            if (pitFireTeamRepairPending && pitFireTeamRepairHarmony != null)
            {
                try
                {
                    var found = PitFireTeamRepairFailureHooks.Enable(
                        pitFireTeamRepairHarmony, AppDomain.CurrentDomain.GetAssemblies(), data);
                    if (found > 0)
                    {
                        pitFireTeamRepairPending = false;
                        Logger.LogInfo("PitFireTeam deferred repair error hooks: " + found + " installed.");
                    }
                }
                catch (Exception ex)
                {
                    pitFireTeamRepairPending = false;
                    PitFireTeamRepairFailureHooks.Disable();
                    pitFireTeamRepairHarmony?.UnpatchSelf();
                    SPT.EditableTranslations.MinimalLog.WarnOnce("pit-repair-error-deferred", () =>
                        "PitFireTeam deferred repair error hook failed: " + ex.Message);
                }
            }

            var changed = !string.Equals(culture, lastCulture, StringComparison.OrdinalIgnoreCase);

            if (!changed)
            {
                // The local SPT route may not be ready at the first Unity Start callback. Retry a
                // failed initial sync at a low frequency without blocking or affecting other hooks.
                if (!string.Equals(culture, lastServerCulture, StringComparison.OrdinalIgnoreCase) &&
                    ++serverCultureRetryPolls >= 20)
                {
                    serverCultureRetryPolls = 0;
                    TrySyncServerCulture(culture);
                }
                return;
            }

            lastCulture = culture;

            // Push exactly once on a real culture change. If it fails, the low-frequency retry
            // path above keeps future direct messages in source text until a later sync succeeds.
            TrySyncServerCulture(culture);

            try { NoMagazineCamoUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("no-magazine-camo-refresh", () => "No Magazine Camo UI refresh skipped: " + ex.Message); }
            try { ModUiLiteralHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("Plugin:197", () => "Mod UI language refresh skipped: " + ex.Message); }
            try { TutorialBackportUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("tutorial-backport-refresh", () => "Tutorial Backport UI refresh skipped: " + ex.Message); }
            try { BtrLightkeeperSkipperUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("btr-skipper-refresh", () => "BTR/Lightkeeper Skipper button refresh skipped: " + ex.Message); }
            try { SmokerEnergyTooltipHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("smoker-106-tooltip-refresh", () => "Smoker tooltip language refresh skipped: " + ex.Message); }
            try { WinterOutbreakEffectLabels.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("winter-effects-refresh", () => "Winter Outbreak effect name refresh skipped: " + ex.Message); }
            try { BringBackConcussionEffectLabels.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("bbc-effects-refresh", () => "Bring Back Concussion effect tooltip refresh skipped: " + ex.Message); }
            try { HideoutPostersAuxDisplayHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-posters-r005-refresh", () => "Hideout Posters auxiliary language refresh skipped: " + ex.Message); }
            try { HideoutCraftTabsUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-craft-tabs-refresh", () => "Hideout Craft Tabs UI refresh skipped: " + ex.Message); }
            try { HideoutPostersUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-posters-r003-refresh", () => "Hideout Posters language refresh skipped: " + ex.Message); }
            try { Coti370DisplayHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("coti-370-display-refresh", () => "COTI display language refresh skipped: " + ex.Message); }
            try { SmallUiLiteralHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("Plugin:199", () => "Small UI language refresh skipped: " + ex.Message); }
            try { DynamicMapsUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("Plugin:201", () => "Dynamic Maps UI language refresh skipped: " + ex.Message); }
            try { MercyGuiTextHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("mercy-r010-refresh", () => "Mercy debug font refresh skipped: " + ex.Message); }
            try { MercyScenarioMenuHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("mercy-r008-refresh", () => "Mercy scenario menu language refresh skipped: " + ex.Message); }
            try { MercyOrderMenuHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("mercy-r007-refresh", () => "Mercy order menu language refresh skipped: " + ex.Message); }
            try { KennerZombiesMenuHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("kenner-zombies-r001-refresh", () => "SPZombies language refresh skipped: " + ex.Message); }
            try { HideoutExtensionsBuildPanelHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-extensions-panel-refresh", () => "Hideout Extensions panel language refresh skipped: " + ex.Message); }
            try { HideoutExtensionsFloorPlanHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("he-floorplan-refresh", () => "Hideout Extensions floor-plan refresh skipped: " + ex.Message); }
            try { HideoutExtensionsRangeSignHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-extensions-range-refresh", () => "Hideout Extensions range sign refresh skipped: " + ex.Message); }
            try { HideoutExtensionsInteractionMoverHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-extensions-extra-refresh", () => "Hideout Extensions mover language refresh skipped: " + ex.Message); }
            try { HideoutInteriorsUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-interiors-r002-refresh", () => "Hideout Interiors language refresh skipped: " + ex.Message); }
            try { HideoutLastStandInteractionHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-last-stand-r003-refresh", () => "Hideout Last Stand interaction refresh skipped: " + ex.Message); }
            try { HideoutLastStandDefeatHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-last-stand-r004-refresh", () => "Hideout Last Stand defeat refresh skipped: " + ex.Message); }
            try { HideoutLastStandUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-last-stand-r002-refresh", () => "Hideout Last Stand UI language refresh skipped: " + ex.Message); }
            try { HideoutLastStandNativeLocaleHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-last-stand-native-refresh", () => "Hideout Last Stand native locale refresh skipped: " + ex.Message); }
            try { HawksTheJudgeUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("judge-r002-refresh", () => "The Judge F9/F12 refresh skipped: " + ex.Message); }
            try { BetterTacticalDevicesHandlingUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("btdh-r002-refresh", () => "Better Tactical Devices Handling language refresh skipped: " + ex.Message); }
            try { ConfigurationManagerHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("Plugin:203", () => "Configuration Manager language refresh skipped: " + ex.Message); }
            try { BetterBepInExF12Hooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("betterbepinex-refresh", () => "BetterBepInEx language refresh skipped: " + ex.Message); }
            try { BetterBepInExUiHooks.RefreshLanguage(); }
            catch (Exception ex) { SPT.EditableTranslations.MinimalLog.WarnOnce("betterbepinex-ui-refresh", () => "BetterBepInEx UI refresh skipped: " + ex.Message); }

        }

        private void TrySyncServerCulture(string culture)
        {
            try
            {
                if (!ServerCultureSync.Push(culture))
                    throw new InvalidOperationException("culture route did not acknowledge the request");
                lastServerCulture = culture;
                serverCultureRetryPolls = 0;
                serverCultureWarningLogged = false;
            }
            catch (Exception ex)
            {
                // Fail closed for translation: an unsynced server keeps direct messages as source.
                // Log only once until a later retry succeeds so an absent server addon cannot spam.
                if (!serverCultureWarningLogged)
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("Plugin:225", () => "Server direct-message culture sync unavailable; source text will be preserved: " + ex.Message);
                    serverCultureWarningLogged = true;
                }
            }
        }

        private void OnDestroy()
        {
            TarkovaColaNativeLocaleHooks.Disable();
            tarkovaColaNativeHarmony?.UnpatchSelf();
            QuartermasterRuntimeHooks.Disable();
            quartermasterHarmony?.UnpatchSelf();
            FiveModsUiHooks.Disable();
            fiveModsHarmony?.UnpatchSelf();
            EightModsUiHooks.Disable();
            eightModsHarmony?.UnpatchSelf();
            AkulaServicesTierHooks.Disable();
            akulaServicesTierHarmony?.UnpatchSelf();
            TelemetryHudDisplayHooks.Disable();
            telemetryHudHarmony?.UnpatchSelf();
            ThatsLitUiHooks.Disable();
            thatsLitUiHarmony?.UnpatchSelf();
            NoMagazineCamoUiHooks.Disable();
            noMagazineCamoHarmony?.UnpatchSelf();
            ModUiLiteralHooks.Disable();
            WinterOutbreakEffectLabels.Disable();
            BringBackConcussionEffectLabels.Disable();
            SmokerEnergyTooltipHooks.Disable();
            smokerEnergyTooltipHarmony?.UnpatchSelf();
            HideoutPostersUiHooks.Disable();
            hideoutPostersUiHarmony?.UnpatchSelf();
            HideoutPostersAuxDisplayHooks.Disable();
            hideoutPostersAuxHarmony?.UnpatchSelf();
            HideoutPostersRangeDayHooks.Disable();
            hideoutPostersRangeDayHarmony?.UnpatchSelf();
            SmallUiLiteralHooks.Disable();
            Coti370DisplayHooks.Disable();
            coti370DisplayHarmony?.UnpatchSelf();
            AutomaticWeaponsmithUiHooks.Disable();
            automaticWeaponsmithHarmony?.UnpatchSelf();
            HideoutCraftTabsUiHooks.Disable();
            hideoutCraftTabsHarmony?.UnpatchSelf();
            HawksRonShieldsUiHooks.Disable();
            hawksRonShieldsUiHarmony?.UnpatchSelf();
            ImprovedTabUiHooks.Disable();
            improvedTabUiHarmony?.UnpatchSelf();
            StanceOverhaulWheelHooks.Disable();
            stanceOverhaulWheelHarmony?.UnpatchSelf();
            TacticalSelectorUiHooks.Disable();
            tacticalSelectorUiHarmony?.UnpatchSelf();
            BodyCameraMenuHooks.Disable();
            bodyCameraMenuHarmony?.UnpatchSelf();
            BetterTacticalDevicesHandlingUiHooks.Disable();
            betterTacticalDevicesUiHarmony?.UnpatchSelf();
            HawksTheJudgeUiHooks.Disable();
            hawksTheJudgeUiHarmony?.UnpatchSelf();
            TutorialBackportUiHooks.Disable();
            tutorialBackportUiHarmony?.UnpatchSelf();
            BtrLightkeeperSkipperUiHooks.Disable();
            btrSkipperUiHarmony?.UnpatchSelf();
            ThundergunUiHooks.Disable();
            thundergunUiHarmony?.UnpatchSelf();
            PaPHideoutUiHooks.Disable();
            papHideoutUiHarmony?.UnpatchSelf();
            RaygunUiHooks.Disable();
            raygunUiHarmony?.UnpatchSelf();
            SwagDonutsUiHooks.Disable();
            swagDonutsHarmony?.UnpatchSelf();
            KennerZombiesFinalHooks.Disable();
            kennerZombiesFinalHarmony?.UnpatchSelf();
            KennerZombiesSettingsHooks.Disable();
            kennerZombiesSettingsHarmony?.UnpatchSelf();
            KennerZombiesResultsHooks.Disable();
            kennerZombiesResultsHarmony?.UnpatchSelf();
            KennerZombiesGameHooks.Disable();
            kennerZombiesGameHarmony?.UnpatchSelf();
            KennerZombiesLobbyHooks.Disable();
            kennerZombiesLobbyHarmony?.UnpatchSelf();
            MercyOrderMenuHooks.Disable();
            mercyOrderHarmony?.UnpatchSelf();
            MercyScenarioMenuHooks.Disable();
            mercyScenarioHarmony?.UnpatchSelf();
            MercyGuiTextHooks.Disable();
            mercyGuiHarmony?.UnpatchSelf();
            KennerZombiesMenuHooks.Disable();
            kennerZombiesMenuHarmony?.UnpatchSelf();
            HideoutExtensionsBuildPanelHooks.Disable();
            hideoutExtensionsPanelHarmony?.UnpatchSelf();
            HideoutExtensionsInteractionMoverHooks.Disable();
            hideoutExtensionsExtraHarmony?.UnpatchSelf();
            HideoutExtensionsFloorPlanHooks.Disable();
            hideoutExtensionsFloorPlanHarmony?.UnpatchSelf();
            HideoutExtensionsRangeSignHooks.Disable();
            hideoutExtensionsRangeHarmony?.UnpatchSelf();
            ManimalIcebreakerDirectUiHooks.Disable();
            icebreakerDirectUiHarmony?.UnpatchSelf();
            HideoutInteriorsUiHooks.Disable();
            hideoutInteriorsHarmony?.UnpatchSelf();
            HideoutLastStandNativeLocaleHooks.Disable();
            hideoutLastStandNativeHarmony?.UnpatchSelf();
            HideoutLastStandUiHooks.Disable();
            hideoutLastStandHarmony?.UnpatchSelf();
            HideoutLastStandDefeatHooks.Disable();
            hideoutLastStandDefeatHarmony?.UnpatchSelf();
            HideoutLastStandInteractionHooks.Disable();
            hideoutLastStandInteractionHarmony?.UnpatchSelf();
            K9CompanionUiHooks.Disable();
            k9UiHarmony?.UnpatchSelf();
            K9CompanionLangHooks.Disable();
            k9LangHarmony?.UnpatchSelf();
            PitFireTeamButtonFontHooks.Disable();
            pitFireTeamFontHarmony?.UnpatchSelf();
            PitFireTeamToastHooks.Disable();
            pitFireTeamToastHarmony?.UnpatchSelf();
            PitFireTeamLoadoutFallbackHooks.Disable();
            pitFireTeamFallbackHarmony?.UnpatchSelf();
            PitFireTeamRepairFailureHooks.Disable();
            pitFireTeamRepairHarmony?.UnpatchSelf();
            CasinoUiHooks.Disable();
            casinoHarmony?.UnpatchSelf();
            DynamicMapsUiHooks.Disable();
            BetterBepInExUiHooks.Disable();
            betterBepInExUiHarmony?.UnpatchSelf();
            BetterBepInExF12Hooks.Disable();
            F12CustomDrawerHooks.Disable();
            ConfigurationManagerHooks.Disable();
            DirectorateMarkerUiHooks.Disable();
            directorateMarkerHarmony?.UnpatchSelf();
            harmony?.UnpatchSelf();
            displayHarmony?.UnpatchSelf();
            modUiHarmony?.UnpatchSelf();
            smallUiHarmony?.UnpatchSelf();
            dynamicMapsHarmony?.UnpatchSelf();
            configManagerHarmony?.UnpatchSelf();
        }
    }
}
