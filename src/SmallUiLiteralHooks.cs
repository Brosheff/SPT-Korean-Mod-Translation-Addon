using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;
using HarmonyLib;
using UnityEngine;
using TMPro;

namespace SPT.ModKoreanAddon
{
    // Localizes short hard-coded labels/buttons inserted by explicitly scoped third-party mods.
    // IMPORTANT: never enumerate and patch every method in a third-party assembly. The previous
    // implementation did that and crashed while entering Tyfon.UIFixes on the user's SPT 4.1.6
    // installation. All targets below are source-audited, exact assembly/type/method scopes.
    internal static class SmallUiLiteralHooks
    {
        private const string Channel = "small_ui";
        private const string UseItemsAnywhereProfileId = "smallui.useitemsanywhere";
        private const string UseItemsAnywhereAssemblyName = "UseItemsAnywhere";
        // Accessibility Indicators 2.2.0: version-error-only F12 CustomDrawer.
        private const string AccessibilityIndicatorsProfileId = "com.acidphantasm.accessibilityindicators";
        private const string AccessibilityIndicatorsAssemblyName = "acidphantasm-accessibilityindicators";
        private const string WttCagProfileId = "com.wtt.cag";
        private const string WttCagAssemblyName = "WTT-CAG";
        private const string ArenaProfileId = "com.maschine.ArenaMode";
        private const string ArenaAssemblyName = "maschine-ArenaMode.Client";
        private const string CotiProfileId = "mod_3b2b877cc80c";
        private const string CotiDpadChannel = "coti_dpad";
        private const string CotiAssemblyName = "Coti.Client";
        private const string HideoutUiRevampProfileId = "smallui.hideoutuirevamp";
        private const string HideoutUiRevampAssemblyName = "tarkin.hideoutuirevamp";
        private const string UnloadAllMagazinesProfileId = "UnloadAllMagazines";
        private const string UnloadAllMagazinesAssemblyName = "maschine-UnloadAllMagazines";
        private const string TraumaCoreProfileId = "smallui.traumacore";
        private const string TraumaCoreAssemblyName = "TraumaCore";
        private const string BossNotifierProfileId = "BossNotifier";
        private const string BossNotifierAssemblyName = "BossNotifier";
        private const string SainProfileId = "smallui.sain";
        private const string SainAssemblyName = "SAIN";
        private const string StatTrackProfileId = "StatTrack";
        private const string StatTrackAssemblyName = "acidphantasm-stattrack";
        private const string CineKitProfileId = "smallui.cinekit";
        private const string CineKitAssemblyName = "CineKit";
        private const string SuomiPrtProfileId = "source3.suomi_prt";
        private const string SuomiPrtAssemblyName = "RadioMod.Client";
        private const string DoomArcadeProfileId = "source3.wtt_doomarcade";
        private const string DoomArcadeAssemblyName = "DoomArcade.Runtime";
        // ISB Special Forces 2.0.0 source: explicit notification methods and subtitle lookup only.
        private const string IsbSfProfileId = "com.samc137.isbspecialforces";
        private const string IsbNotifierAssemblyName = "ISBNotify";
        private const string IsbSubtitleAssemblyName = "ISBSOF_Extras";
        // Aishi 2.0.5: direct wardrobe UI labels (not item locale or clothing family data).
        private const string RippersCasinoProfileId = "com.itsripper.ripperscasino";
        private const string RippersCasinoAssemblyName = "RippersCasino.Client";
        private const string TransmogProfileId = "com.fums.transmogged";
        private const string TransmogAssemblyName = "transMOGGED";
        private const string BackpackSlotProfileId = "com.20fpsguy.backpackgunslot";
        private const string BackpackSlotAssemblyName = "BackpackGunSlot";
        private const string AishiWardrobeProfileId = "com.samc137.aishi";
        private const string AishiWardrobeAssemblyName = "AishiKeysV2";
        // Under Fire 1.0.0 registers its effect label from one exact Awake literal.
        // Exact 2026-10-31 source-audited screen owners; no EFT-wide UI interceptions.
        private const string FiveModPlateProfileId = "com.mybutthasarash.platedurability";
        private const string FiveModForecastProfileId = "com.mybutthasarash.forecaster";
        private const string FiveModPlateAssembly = "PlateDurabilityUI";
        private const string FiveModForecastAssembly = "Forecaster";
        private const string UnderFireProfileId = "com.harmonyzt.underfire";
        private const string UnderFireAssemblyName = "UnderFire";


        private sealed class Target
        {
            internal readonly string ProfileId;
            internal readonly string AssemblyName;
            internal readonly string TypeName;
            internal readonly string MethodName;
            internal readonly int ParameterCount;
            internal readonly bool IncludeNestedTypes;
            // Only the explicitly audited Skipper click callback uses this option.
            // Compiler-generated suffix numbers may differ between builds.
            internal readonly bool GeneratedLambdaPrefix;

            internal Target(string profileId, string assemblyName, string typeName, string methodName,
                int parameterCount = -1, bool includeNestedTypes = false, bool generatedLambdaPrefix = false)
            {
                ProfileId = profileId;
                AssemblyName = assemblyName;
                TypeName = typeName;
                MethodName = methodName;
                ParameterCount = parameterCount;
                IncludeNestedTypes = includeNestedTypes;
                GeneratedLambdaPrefix = generatedLambdaPrefix;
            }
        }

        private sealed class TrackedGeneratedLabel
        {
            internal readonly WeakReference Target;
            internal readonly string Source;

            internal TrackedGeneratedLabel(object target, string source)
            {
                Target = new WeakReference(target);
                Source = source;
            }
        }

        private sealed class TrackedTextPropertyLabel
        {
            internal readonly WeakReference Target;
            internal readonly string ProfileId;
            internal readonly string Source;

            internal TrackedTextPropertyLabel(object target, string profileId, string source)
            {
                Target = new WeakReference(target);
                ProfileId = profileId;
                Source = source;
            }
        }

        private sealed class SainTabSelectionState
        {
            internal readonly string[] SourceOptions;
            internal readonly string[] DisplayOptions;

            internal SainTabSelectionState(string[] sourceOptions, string[] displayOptions)
            {
                SourceOptions = sourceOptions;
                DisplayOptions = displayOptions;
            }
        }

        private static readonly Target[] Targets =
        {
            new Target("AmandsGraphics", "AmandsGraphics", "AmandsGraphics.AmandsGraphicsClass", "AmandsToggleText", 1),
            new Target("CookingGrenades", "CookingGrenades", "CookingGrenades.Patches.MenuScreenPatch", "PatchPostfix", 1),
            // SPT Casino 1.3.3: the cloned task-bar tooltip bypasses CasinoLobby.NewText.
            new Target("com.mybutthasarash.sptcasino", "Casino.Client", "Casino.Client.CasinoTab", "Neuter", 1),

            // transMOGGED 1.0.0: source-audited inventory context menu and appearance picker surfaces.
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Menu", "Postfix", 4),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Picker", "Build", 1),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Picker", "Grid", 2),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Picker", "UpdateState", 0),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Picker", "Filter", 1),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Picker", "Search", 1),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.SpotlightPicker", "Draw", 1),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.SpotlightCard", "Build", 2),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.SpotlightCard", "Header", 4),
            // transMOGGED 1.0.0: inspect-row and badge tooltips build their own visible
            // dynamic text. Do not intercept item/template identifiers or saved look IDs.
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Card", "Build", 2),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.Card", "Tip", 2),
            new Target("com.fums.transmogged", "transMOGGED", "Transmogged.LookTip", "Show", 1),
            // RippersCasino 1.0.1 draws all static and dynamic captions through
            // CasinoPlugin.Label. Translate only the final display argument in the
            // exact Label prefix below; never transpile gameplay/screen methods.

            // ArenaMode 0.1.1: these two exact direct-literal surfaces do not have
            // final-output hooks. Character selection uses ArenaModeUiHooks instead.
            new Target("com.maschine.ArenaMode", "maschine-ArenaMode.Client", "ArenaMode.Hud.ArenaPanel", "*"),
            new Target("com.maschine.ArenaMode", "maschine-ArenaMode.Client", "ArenaMode.Hud.TacticalBuyPanel", "*"),

            // COTI's standalone pose/mask editors are ordinary IMGUI owned entirely by Coti.Client.
            // Keep every hook on an audited COTI method: no GUI/GUILayout global patch and no type scan.
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiInspectButton", "AddButton", 1),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "Draw", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawWindow", 1),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawHeader", 1),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawViewport", 1),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawAnchorRow", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawFlipTestRow", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawPads", 3),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawReadout", 2),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiTunerPanel", "DrawFooter", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiMaskPanel", "Reset", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiMaskPanel", "Publish", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiMaskPanel", "Draw", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiMaskPanel", "DrawContents", 1),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiPoseTuner", "get_OpenHostName", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiPoseTuner", "FormatAnchorBone", 1),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiPoseTuner", "get_FlipUnavailableReason", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiPoseTuner", "get_MeasuredBoundsLabel", 0),
            new Target("mod_3b2b877cc80c", "Coti.Client", "Coti.Client.CotiPublishReport", "Describe", 3),

            // Inventory Organizing Features builds its confirmation callbacks as compiler-generated
            // nested methods. Scope the wildcard to this one audited UI helper type and its direct
            // generated closures; ContainsTranslatableLiteral still gates every individual method.
            new Target("InventoryOrganizingFeatures", "flir.iof", "flir.iof.UI.UserInterfaceElements", "*", -1, true),

            // ChooChoo's Postfix is declared async. Its direct TMP labels live in the generated
            // state-machine MoveNext, so search only this one audited patch type and its nested types.
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.EditBuildScreenPatch", "*", -1, true),
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.EditBuildScreenShowPatch", "Postfix", 2),
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.EditBuildScreenClosePatch", "Postfix", 1),
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.TraderModdingUtils", "UpdateBuildCost", 0),
            // ChooChoo 2.2.0: these methods only supply visible TMP labels.
            // Keep source IDs, button state, trader offers, money and sort enums unchanged.
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.TraderModdingUtils", "UpdateQuickBuyLabel", 0),
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.BuildCostPanelStyle", "AddCaptionAndFrame", 2),
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.ModStats", "HintText", 0),
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.ModStats", "SortModeName", 1),
            new Target("ChooChoo.TraderModding", "ChooChoo-TraderModding", "TraderModding.ModStats", "StatName", 1),

            new Target("ItemPreviewQoL", "JBOBYH_ItemPreviewQoL", "JBOBYH_ItemPreviewQoL.Patches.ItemSpecifications_Show_Patch", "Postfix", 2),
            new Target("mod_b776e1dd87a1", "Trenchfoot-BeltSlot", "BeltSlot.Helpers.UI_Mappings", "setBeltSlot_Settings", 1),
            new Target("QuickSellFlea", "QuickSellFlea", "QuickSellFlea.MultiSell", "HandleMultiSelectSell", 3),
            new Target("QuickSellFlea", "QuickSellFlea", "QuickSellFlea.Patches.ItemUiContext_GetItemContextInteractions_Patch", "Postfix", 5),
            new Target("QuickSellFlea", "QuickSellFlea", "QuickSellFlea.MultiSell", "SetPrices", 0),
            new Target("QuickSellFlea", "QuickSellFlea", "QuickSellFlea.Patches.ItemUiContext_GetItemContextInteractions_Patch", "SetPrices", 1),
            // The Quartermaster: community screen is built directly in its client UI class.
            // Restrict translation to the explicit UI type and compiler-generated closures.
            new Target("TheQuartermaster", "TheQuartermaster.Client", "TheQuartermaster.Client.UI.CommunityPanel", "*", -1, true),
            // Armor Expert 2.0.0: item attribute labels and details are constructed in these audited helpers.
            // Compiler-generated display delegates are nested in ArmorAttributes.
            new Target("smallui.armorexpert", "Liquidwarp.ArmorExpert", "Liquidwarp.ArmorExpert.ArmorAttributes", "*", -1, true),
            new Target("smallui.armorexpert", "Liquidwarp.ArmorExpert", "Liquidwarp.ArmorExpert.Tone", "*", -1, true),
            new Target("smallui.armorexpert", "Liquidwarp.ArmorExpert", "Liquidwarp.ArmorExpert.Deflection", "*", -1, true),
            new Target("smallui.armorexpert", "Liquidwarp.ArmorExpert", "Liquidwarp.ArmorExpert.Blunt", "*", -1, true),
            new Target("smallui.armorexpert", "Liquidwarp.ArmorExpert", "Liquidwarp.ArmorExpert.Hearing", "*", -1, true),
            new Target("smallui.armorexpert", "Liquidwarp.ArmorExpert", "Liquidwarp.ArmorExpert.Durability", "*", -1, true),
            new Target("smallui.transparentsights", "7Bpencil.TransparentSights", "SevenBoldPencil.TransparentSights.Plugin", "GetScopeTransparencyModeName", 1),
            new Target("UnloadAllMagazines", "maschine-UnloadAllMagazines", "UnloadAllMagazines.Patches.UnloadAllMagazinesButtonPatch", "Postfix", 1),
            new Target("smallui.weaponbuildersearch", "maschine-WeaponBuilderSearch", "WeaponBuilderSearch.UI.AttachmentSearchController", "EnsureSearchField", 1),
            new Target("smallui.hideoutcat", "hideoutcat", "HideoutCat.Patches.BonusPanelPatches.UpdateViewPatch", "Postfix", 1),
            new Target("smallui.hideoutcat", "hideoutcat", "HideoutCat.Utils.InteractionStateUtils", "GetCatAvailableActions", 2),
            new Target("smallui.ladders", "tarkin.ladders.bep", "tarkin.ladders.bep.Patch_InteractionContextHelper_GetAvailableActions", "PatchPrefix", 3),
            new Target("smallui.flareeventnotifier", "Terkoiz-FlareEventNotifier", "Terkoiz.FlareEventNotifier.ExfilFlareSuccessNotification", "get_Description", 0),
            new Target("smallui.holstereverything", "HolsterEverything", "HolsterEverything.F12Config.HolsterEverythingClientPlugin+HolsterSlotSizeClientPatch", "SetIncompatibleOperation", 1),
            new Target("smallui.holstereverything", "HolsterEverything", "HolsterEverything.F12Config.HolsterEverythingClientPlugin+HolsterInventoryMoveSizePatch", "CreateFailureResult", 1),
            new Target("Vagabond", "Vagabond.Client", "Vagabond.Client.Patches.HealthTreatmentScreenShowPatch", "PatchPostfix", 5),
            new Target("Vagabond", "Vagabond.Client", "Vagabond.Client.Patches.MatchMakerSideSelectionScreenPatch", "PatchPostfix", 4),

            // TraumaCore health-effect text is produced by these exact source-audited methods.
            // Keep these scoped to TraumaCore's own presentation helpers; never patch EFT HealthHelper globally.
            new Target("smallui.traumacore", "TraumaCore", "TraumaCore.Patches.HealthEffects.NativeEffectLabels", "BuildBleedLabels", 1),
            new Target("smallui.traumacore", "TraumaCore", "TraumaCore.Patches.HealthEffects.NativeEffectLabels", "BuildActiveLabels", 1),
            new Target("smallui.traumacore", "TraumaCore", "TraumaCore.Patches.HealthEffects.NativeEffectDisplayPatch", "ReplaceNativeEffectText", 2),
            new Target("smallui.traumacore", "TraumaCore", "TraumaCore.Patches.HealthEffects.BloodLossStimDescriptionPatch", "PatchPostfix", 2),
            new Target("smallui.traumacore", "TraumaCore", "TraumaCore.Patches.HealthEffects.BloodLossStimBuffRowPatch", "PatchPostfix", 2),
            // The exam-panel display-name/value delegates compile into nested generated methods.
            // Search only this one audited patch type and its direct generated closures.
            new Target("smallui.traumacore", "TraumaCore", "TraumaCore.Patches.HealthEffects.BloodLossStimExamPanelPatch", "*", -1, true),
            new Target("smallui.traumacore", "TraumaCore", "TraumaCore.Patches.WoundInspection.AddCorpseWoundInspectionActionPatch", "AddWoundInspectionActions", 3),

            // SOURCE2: source-audited custom presentation surfaces only.
            new Target("smallui.mapvariants", "MapVariants.Client", "MapVariants.Client.MapChoiceWindow", "Build", 5),
            new Target("smallui.mapvariants", "MapVariants.Shared", "MapVariants.Shared.WarningPolicy", "AcceptCaption", 2),
            new Target("smallui.mapvariants", "MapVariants.Client", "MapVariants.Client.MapVariantPrompt", "Ask", 3),
            new Target("smallui.mapvariants", "MapVariants.Client", "MapVariants.Client.TransitChoicePrompt+OnScreen", "Postfix", 2),
            new Target("smallui.questbriefingapi", "QuestBriefingAPI", "Manimal.QuestBriefingAPI.Briefings.BriefingPlayer", "*", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.Configuration", "EquipmentSlotListDrawer", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.ItemUseDelayTimer.ItemUseDelayTimerView", "*", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.QuickUseWheel.QuickUseWheelView", "*", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.QuickUseWheel.QuickUseWheelController", "*", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.QuickUseWheel.QuickUseWheelInventory", "*", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.QuickUseWheel.WeaponDeviceWheelInventory", "*", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.QuickUseWheel.QuickUseCategoryNames", "DisplayName", 1),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.UI.ItemAccessDelayText", "*", -1, false),
            new Target("smallui.useitemsanywhere", "UseItemsAnywhere", "UseItemsAnywhere.UI.RuntimeUiService", "GetSlotName", 1),
            new Target("smallui.wttcommonlib", "WTT-ClientCommonLib", "WTTClientCommonLib.Helpers.ZoneUiHelpers", "*", -1, false),
            new Target("mod_700ec7e0d1d4", "C11-TN4-Client", "C11_TN4_Client.amp_arms.AmpArmsEditor", "DrawHud", 0),
            // True North AMP editor: the six part names come from the exact display-only property.
            new Target("mod_700ec7e0d1d4", "C11-TN4-Client", "C11_TN4_Client.amp_arms.HelmetSlotTuner", "get_PartLabel", 0),
            // MODS.zip phase 3: hard-coded ammo attribute labels live in compiler-generated lambdas
            // under this audited extension type. Include only its direct generated nested types.
            new Target("smallui.munitionsexpert", "IcyClawz.MunitionsExpert", "IcyClawz.MunitionsExpert.AmmoTemplateExtensions", "*", -1, true),
            // SOURCE3 CineKit 1.2.0: standalone IMGUI. Every target below is an exact source-audited draw method.
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "OnGUI", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawMovementKey", 2),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawStandaloneHotkey", 1),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawToggleWithHotkey", 2),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawWindow", 1),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawFreecamPanel", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawPathPanel", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawSelectedPointStartStop", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawRecordingPanel", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawOtherPanel", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawSchematicsPanel", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawSelectedPointInspector", 0),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawEntityPointSettings", 1),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawEntityChoice", 2),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawCurveEditor", 1),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawCurveProjection", 2),
            new Target("smallui.cinekit", "CineKit", "CineKit.Plugin", "DrawPathPointRow", 1),
            // SOURCE3: Terkoiz.Skipper hard-codes the quest-objective button and confirmation dialog in this audited postfix.
            // SOURCE3 Blackout 4.1.1: fixed emergency announcement subtitle, its visible speaker label,
            // and the blackout-only keycard-door interaction that opens the emergency-code keypad.
            new Target("smallui.blackout", "Blackout", "Blackout.BlackoutPlugin", "Update", 0),
            new Target("smallui.blackout", "Blackout", "Blackout.BlackoutPlugin", "OnGUI", 0),
            new Target("smallui.blackout", "Blackout", "Blackout.BlackoutPlugin+KeycardActionsPatch", "Postfix", 4),
            // SOURCE3 Menu Overhaul 1.3.0: custom TMP experience label created in this exact method.
            new Target("smallui.menuoverhaul", "MoxoPixel.MenuOverhaul", "MoxoPixel.MenuOverhaul.Helpers.Services.PlayerProfileViewService", "CreateExperienceRow", 1),
            new Target("smallui.skipper", "terkoiz-skipper", "Terkoiz.Skipper.QuestObjectiveViewPatch", "PatchPostfix", 5),
            // Skipper 1.1.5 stores its confirmation description/caption in an
            // OnClick lambda, not in PatchPostfix's own IL. Only the callback
            // generated for that exact source method is eligible. Do not patch
            // EFT.UI.ItemUiContext.ShowMessageWindow or other mods' click events.
            new Target("smallui.skipper", "terkoiz-skipper", "Terkoiz.Skipper.QuestObjectiveViewPatch",
                "<PatchPostfix>b__", includeNestedTypes: true, generatedLambdaPrefix: true),
            // SOURCE4 Realism Common Lib 0.0.2: dedicated curve editor IMGUI literals only.
            // Never translate generated curve IDs or axis enum values, which are data, not captions.
            new Target("smallui.realismcurveeditor", "spt-realism-common-lib", "RealismCommonLib.Utils.CurveDrawer", "DrawGUI", 0),
            new Target("smallui.realismcurveeditor", "spt-realism-common-lib", "RealismCommonLib.Utils.CurveDrawer", "DrawContents", 0),
            // Aishi 2.0.5: literal-only translations in its own wardrobe view.
            // The variant count is concatenated by LateUpdate; translate its trailing caption only.
            new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiWardrobeView", "LateUpdate", 0),
            new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiWardrobeView", "CreateBack", 3),
            // Aishi 2.0.7: exact original Harmony postfix owners. Only displayed literals:
            // charged helmet name suffix and stash-only tape context menu caption.
            // Never alter item state, the "aishi_change_tape" action ID, or the EFT getters.
            new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiHammerheadStatus", "Postfix", 2),
            new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiTapeConversion", "Postfix", 2),
            // Aishi 2.0.7 context-menu action: translate its display literal only.
            // Do not translate the `aishi_reveal_properties` interaction ID or click callback.
            new Target(AishiWardrobeProfileId, AishiWardrobeAssemblyName, "AishiKeys.AishiRevealPropertiesMenu", "Postfix", 2),
            // ISB SOF 2.0.2: Portuguese tooltip fallbacks in the exact Labs selector update.
            new Target(IsbSfProfileId, IsbSubtitleAssemblyName, "ISBSSOFExtra.LabsVariantMenu", "UpdateButton", 0),
            // ISB SOF 2.0.2 Fika mismatch warning: exact visible notification literal.
            // Do not intercept the method's logger messages, content signatures, or Fika protocol.
            new Target(IsbSfProfileId, IsbSubtitleAssemblyName, "ISBSSOFExtra.ISBSpecialForcesAudio", "CheckEventContent", 1),
            // ISB SOF Notifier 1.0.3: only the five actual notification builders.
            // Never alter role keys, spawn tracking, enum values or notification API globally.
            new Target(IsbSfProfileId, IsbNotifierAssemblyName, "ISBInfo.ISBInfoPlugin", "ShowCurrentAliveMessage", 0),
            new Target(IsbSfProfileId, IsbNotifierAssemblyName, "ISBInfo.ISBInfoPlugin", "ShowNoAliveISBMessage", 0),
            new Target(IsbSfProfileId, IsbNotifierAssemblyName, "ISBInfo.ISBInfoPlugin", "ShowCommanderStatus", 0),
            new Target(IsbSfProfileId, IsbNotifierAssemblyName, "ISBInfo.ISBInfoPlugin", "ShowCommanderAlert", 0),
            new Target(IsbSfProfileId, IsbNotifierAssemblyName, "ISBInfo.ISBInfoPlugin", "ShowCommanderKIA", 1),
            // EffectOptions.DisplayName = "Adrenaline" in the source-audited effect registration.
            // No generic EFT health panel/EffectManager interception. Requires patch before Awake runs.
            new Target(UnderFireProfileId, UnderFireAssemblyName, "UnderFire.Plugin", "Awake", 0),

            // Plate Durability 1.0.0: its own constructed armor tooltip and worn-plate notification.
            // These methods do not own the durability calculation or generic game tooltips.
            new Target(FiveModPlateProfileId, FiveModPlateAssembly, "PlateDurabilityUI.PlateTooltip", "Build", 1),
            new Target(FiveModPlateProfileId, FiveModPlateAssembly, "PlateDurabilityUI.PlateTooltip", "Row", 1),
            new Target(FiveModPlateProfileId, FiveModPlateAssembly, "PlateDurabilityUI.PlateAlerts", "Poll", 0),

            // SOURCE3 Suomi-PRT 1.0.2: these are the only visible English literals that bypass
            // the mod's own L(...) localization helper. Scope both to their exact source methods.
            new Target("source3.suomi_prt", "RadioMod.Client", "RadioMod.Client.Plugin", "DrawClearRecordingsButton", 1),
            new Target("source3.suomi_prt", "RadioMod.Client", "RadioMod.Client.Plugin", "StopRadioTransmit", 1)
        };

        private const string WikiLinksProfileId = "smallui.wikilinks";
        private const string WikiLinksAssemblyName = "Tyfon.WikiLinks";

        private static readonly object Gate = new object();
        private static readonly HashSet<MethodBase> PatchedMethods = new HashSet<MethodBase>();
        private static readonly List<TrackedGeneratedLabel> GeneratedLabels = new List<TrackedGeneratedLabel>();
        private static readonly List<TrackedTextPropertyLabel> TextPropertyLabels = new List<TrackedTextPropertyLabel>();
        private static readonly MethodInfo RuntimeTranslator = typeof(SmallUiLiteralHooks).GetMethod(
            nameof(TranslateRuntime), BindingFlags.Static | BindingFlags.NonPublic);
        // Aishi wardrobe caches English clothing names, descriptions and group families.
        // Track only the inspected AishiWardrobeView instance and preserve its grouping data.
        private sealed class AishiWardrobeCulture { internal string Value; }
        private sealed class BackpackTooltipSource { internal string Value; }
        private static readonly ConditionalWeakTable<object, BackpackTooltipSource> BackpackTooltipSources =
            new ConditionalWeakTable<object, BackpackTooltipSource>();
        private static readonly ConditionalWeakTable<object, AishiWardrobeCulture> AishiWardrobeCultures =
            new ConditionalWeakTable<object, AishiWardrobeCulture>();
        private static Harmony harmony;
        private static EditableProfiles profiles;
        private static PropertyInfo bossNotifierInfoTextMeshProperty;
        private static PropertyInfo bossNotifierTextProperty;
        private static FieldInfo sainSaveContentField;
        private static PropertyInfo sainGuiContentTextProperty;
        private static FieldInfo cineKitPanelNamesField;
        private static FieldInfo cineKitAntialiasingNamesField;
        private static FieldInfo cineKitRecordingFpsNamesField;
        private static FieldInfo cineKitFreecamContentField;
        private static FieldInfo cineKitRecordingStatusField;
        private static MethodInfo cineKitRecordingStatusMethod;
        private static FieldInfo suomiPrtUiLanguageOverrideField;
        [ThreadStatic] private static int sainPresetListDepth;
        private static bool enabled;
        // During Plugin.Awake only the source-audited Under Fire effect registration
        // is eligible for patching. Other optional mod hooks retain their Start phase.
        private static bool earlyUnderFireOnly;

        internal static int EnableUnderFireEarly(Harmony patcher, IEnumerable<Assembly> loadedAssemblies, EditableProfiles data)
        {
            if (patcher == null) throw new ArgumentNullException(nameof(patcher));
            if (data == null) throw new ArgumentNullException(nameof(data));
            if (!data.HasRules(UnderFireProfileId, Channel)) return 0;

            lock (Gate)
            {
                if (enabled) return 0;
                harmony = patcher;
                profiles = data;
                enabled = true;
                earlyUnderFireOnly = true;
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            }

            var target = Targets.Single(t =>
                t.ProfileId == UnderFireProfileId && t.AssemblyName == UnderFireAssemblyName &&
                t.TypeName == "UnderFire.Plugin" && t.MethodName == "Awake" && t.ParameterCount == 0);
            var assembly = (loadedAssemblies ?? Enumerable.Empty<Assembly>())
                .FirstOrDefault(a => a != null && string.Equals(a.GetName().Name,
                    UnderFireAssemblyName, StringComparison.OrdinalIgnoreCase));
            if (assembly == null) return 0;

            // The EFTEffectManager source stores the registered label separately in
            // EffectsManager.DisplayNames. A previous UnderFire.Awake cannot be replayed;
            // update only its already-registered label, never the effect itself.
            SyncUnderFireDisplayName(assembly);
            return PatchTarget(assembly, target);
        }

        // EFTEffectManager.Patches.UiPatches.LocalizedValuePatch looks this string up
        // each time LocalizationManager.LocalizedValue(id, prefix) is called. Only the
        // proven Under Fire registration and its exact dictionary key may be changed.
        // No patch of EFT's global health UI or effect registration is required.
        private static bool SyncUnderFireDisplayName(Assembly underFireAssembly)
        {
            try
            {
                EditableProfiles data;
                lock (Gate) data = enabled ? profiles : null;
                if (data == null || !data.HasRules(UnderFireProfileId, Channel)) return false;
                var pluginType = underFireAssembly?.GetType("UnderFire.Plugin", false);
                var effectType = underFireAssembly?.GetType("UnderFire.Adrenaline", false);
                if (pluginType == null || effectType == null) return false;
                var registeredField = pluginType.GetField("_adrenaline",
                    BindingFlags.NonPublic | BindingFlags.Static);
                var registration = registeredField?.GetValue(null);
                if (registration == null) return false;

                // Fail closed if upstream has a different registration type/instance.
                var registrationType = registration.GetType();
                if (!string.Equals(registrationType.FullName, "EFTEffectManager.EffectRegistration", StringComparison.Ordinal))
                    return false;
                var registeredEffectType = registrationType.GetProperty("EffectType",
                    BindingFlags.Public | BindingFlags.Instance)?.GetValue(registration, null) as Type;
                if (registeredEffectType != effectType) return false;
                var options = registrationType.GetProperty("Options",
                    BindingFlags.Public | BindingFlags.Instance)?.GetValue(registration, null);
                var optionName = options?.GetType().GetProperty("DisplayName",
                    BindingFlags.Public | BindingFlags.Instance)?.GetValue(options, null) as string;
                if (!string.Equals(optionName, "Adrenaline", StringComparison.Ordinal) &&
                    !string.Equals(optionName, "아드레날린", StringComparison.Ordinal)) return false;

                var managerType = registrationType.Assembly.GetType("EFTEffectManager.EffectsManager", false);
                if (managerType == null) return false;
                var registered = managerType.GetField("Registrations", BindingFlags.Public | BindingFlags.Static)
                    ?.GetValue(null) as IDictionary;
                if (registered == null || !registered.Contains(effectType) ||
                    !ReferenceEquals(registered[effectType], registration)) return false;
                var names = managerType.GetField("DisplayNames",
                    BindingFlags.Static | BindingFlags.NonPublic)?.GetValue(null) as IDictionary;
                if (names == null || !names.Contains("Adrenaline")) return false;
                var current = names["Adrenaline"] as string;
                if (!string.Equals(current, "Adrenaline", StringComparison.Ordinal) &&
                    !string.Equals(current, "아드레날린", StringComparison.Ordinal)) return false;

                // The original source is stable; switching away from kr/kr-en restores it.
                var localized = data.Translate(UnderFireProfileId, Channel, "Adrenaline", LocaleMode.CurrentCulture());
                if (!string.Equals(localized, "Adrenaline", StringComparison.Ordinal) &&
                    !string.Equals(localized, "아드레날린", StringComparison.Ordinal)) return false;
                if (string.Equals(current, localized, StringComparison.Ordinal)) return false;
                names["Adrenaline"] = localized;
                return true;
            }
            catch (Exception) { return false; }
        }

        private static void RefreshUnderFireRegisteredDisplayName()
        {
            Assembly assembly;
            try
            {
                assembly = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a => a != null &&
                    string.Equals(a.GetName().Name, UnderFireAssemblyName, StringComparison.OrdinalIgnoreCase));
            }
            catch { return; }
            if (assembly != null) SyncUnderFireDisplayName(assembly);
        }

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> loadedAssemblies, EditableProfiles data)
        {
            if (patcher == null) throw new ArgumentNullException(nameof(patcher));
            if (data == null) throw new ArgumentNullException(nameof(data));

            lock (Gate)
            {
                if (enabled)
                {
                    if (!earlyUnderFireOnly) return 0;
                    if (!ReferenceEquals(harmony, patcher) || !ReferenceEquals(profiles, data))
                        throw new InvalidOperationException("Early Under Fire and normal Small UI hooks must share the same Harmony and profiles");
                    earlyUnderFireOnly = false;
                }
                else
                {
                    harmony = patcher;
                    profiles = data;
                    enabled = true;
                    AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
                }
            }

            var assemblies = (loadedAssemblies ?? Enumerable.Empty<Assembly>())
                .Where(a => a != null)
                .GroupBy(a => a.GetName().Name, StringComparer.OrdinalIgnoreCase)
                .ToDictionary(g => g.Key, g => g.First(), StringComparer.OrdinalIgnoreCase);

            var total = 0;
            if (profiles.HasRules(WttCagProfileId, Channel) &&
                assemblies.TryGetValue(WttCagAssemblyName, out var cagAssembly))
                total += PatchWttCagHud(cagAssembly);

            if (profiles.HasRules(AishiWardrobeProfileId, Channel) &&
                assemblies.TryGetValue(AishiWardrobeAssemblyName, out var aishiAssembly))
            {
                total += PatchAishiWardrobeLabels(aishiAssembly);
                total += PatchAishiTapeOptions(aishiAssembly);
                total += PatchAishiPlaylistErrorLabel(aishiAssembly);
                total += PatchAishiAnomalyWarning(aishiAssembly);
            }

            if (profiles.HasRules(BackpackSlotProfileId, Channel) &&
                assemblies.TryGetValue(BackpackSlotAssemblyName, out var backpackAssembly))
                total += PatchBackpackSlotDisplay(backpackAssembly);
            if (profiles.HasRules(TransmogProfileId, Channel) &&
                assemblies.TryGetValue(TransmogAssemblyName, out var transmogAssembly))
                total += PatchTransmogDynamicDisplay(transmogAssembly);

            if (profiles.HasRules(RippersCasinoProfileId, Channel) &&
                assemblies.TryGetValue(RippersCasinoAssemblyName, out var rippersAssembly))
                total += PatchRippersCasinoLabel(rippersAssembly);
            // Presentation-only postfixes: input IDs and option values remain untouched.
            if (profiles.HasRules(FiveModForecastProfileId, Channel) &&
                assemblies.TryGetValue(FiveModForecastAssembly, out var forecastAssembly))
                total += PatchFiveModForecast(forecastAssembly) + PatchFiveModRadar(forecastAssembly);

            foreach (var target in Targets)
            {
                if (!profiles.HasRules(target.ProfileId, Channel)) continue;
                if (!assemblies.TryGetValue(target.AssemblyName, out var assembly)) continue;
                total += PatchTarget(assembly, target);
            }

            // "Sort" also names the upstream sorting GameObjects: change only the final TMP label.
            if (profiles.HasRules("ChooChoo.TraderModding", Channel) &&
                assemblies.TryGetValue("ChooChoo-TraderModding", out var chooChooAssembly))
                total += PatchChooChooSortLabel(chooChooAssembly);

            // 2.1.6 F12 CustomDrawer: its five button captions are stored in the
            // ConfigurableSlots data tuples, not in EquipmentSlotListDrawer's IL literals.
            // Replace only DrawSlotToggle's GUILayout.Toggle display call; leave the
            // equipment slot enum, selected set, and serialized configuration intact.
            if (profiles.HasRules(UseItemsAnywhereProfileId, Channel) &&
                assemblies.TryGetValue(UseItemsAnywhereAssemblyName, out var useItemsAnywhereAssembly))
            {
                total += PatchUseItemsAnywhereSlotToggle(useItemsAnywhereAssembly);
                total += PatchUseItemsAnywhereVersionErrorDrawer(useItemsAnywhereAssembly);
            }

            if (profiles.HasRules(AccessibilityIndicatorsProfileId, Channel) &&
                assemblies.TryGetValue(AccessibilityIndicatorsAssemblyName, out var accessibilityIndicatorsAssembly))
                total += PatchAccessibilityIndicatorsVersionErrorDrawer(accessibilityIndicatorsAssembly);

            // Unlike literal notifications, SOF audio subtitles are loaded from external
            // JSON at runtime. Patch only its explicit ResolveText(string,string) result.
            if (profiles.HasRules(IsbSfProfileId, Channel) &&
                assemblies.TryGetValue(IsbSubtitleAssemblyName, out var isbSubtitleAssembly))
            {
                total += PatchIsbSubtitleLookup(isbSubtitleAssembly);
                total += PatchIsbLabsMenuNotification(isbSubtitleAssembly);
            }

            // SOURCE3 WikiLinks 2.0.0 builds its visible label as Localized("OPEN") + " WIKI".
            // Translate only the final rendered label so the internal action key "OPEN WIKI" remains untouched.
            if (profiles.HasRules(WikiLinksProfileId, Channel) &&
                assemblies.TryGetValue(WikiLinksAssemblyName, out var wikiLinksAssembly))
                total += PatchWikiLinksOpenLabels(wikiLinksAssembly);

            if (profiles.HasRules(CotiProfileId, CotiDpadChannel) &&
                assemblies.TryGetValue(CotiAssemblyName, out var cotiAssembly))
                total += PatchCotiDpadLabels(cotiAssembly);

            if (profiles.HasRules(HideoutUiRevampProfileId, Channel) &&
                assemblies.TryGetValue(HideoutUiRevampAssemblyName, out var hideoutUiRevampAssembly))
                total += PatchHideoutUiRevamp(hideoutUiRevampAssembly);

            if (profiles.HasRules(UnloadAllMagazinesProfileId, Channel) &&
                assemblies.TryGetValue(UnloadAllMagazinesAssemblyName, out var unloadAllMagazinesAssembly))
                total += PatchUnloadAllMagazinesTooltip(unloadAllMagazinesAssembly);

            if (profiles.HasRules(TraumaCoreProfileId, Channel) &&
                assemblies.TryGetValue(TraumaCoreAssemblyName, out var traumaCoreAssembly))
            {
                total += PatchTraumaCoreWoundLabels(traumaCoreAssembly);
                total += PatchTraumaCoreDeathScreenText(traumaCoreAssembly);
            }

            if (profiles.HasRules(BossNotifierProfileId, Channel) &&
                assemblies.TryGetValue(BossNotifierAssemblyName, out var bossNotifierAssembly))
                total += PatchBossNotifierMarkerText(bossNotifierAssembly);

            if (profiles.HasRules(StatTrackProfileId, Channel) &&
                assemblies.TryGetValue(StatTrackAssemblyName, out var statTrackAssembly))
                total += PatchStatTrack(statTrackAssembly);

            if (profiles.HasRules(SainProfileId, Channel) &&
                assemblies.TryGetValue(SainAssemblyName, out var sainAssembly))
                total += PatchSainEditor(sainAssembly);

            if (profiles.HasRules(CineKitProfileId, Channel) &&
                assemblies.TryGetValue(CineKitAssemblyName, out var cineKitAssembly))
            {
                PatchCineKitCachedText(cineKitAssembly);
                total += PatchCineKitRecordingStatus(cineKitAssembly);
            }

            // Suomi-PRT already centralises all 8 built-in languages through Plugin.L. Patch that
            // one language boundary instead of transpiling every IMGUI draw method. Auto falls back
            // to English for Korean in the upstream mod, so the addon translates only that fallback.
            if (profiles.HasRules(SuomiPrtProfileId, Channel) &&
                assemblies.TryGetValue(SuomiPrtAssemblyName, out var suomiPrtAssembly))
                total += PatchSuomiPrtLocalization(suomiPrtAssembly);

            // WTT DoomArcade loads DoomArcade.Runtime.dll dynamically from its client plugin Awake.
            // Patch the already-loaded copy here when present; OnAssemblyLoad below handles the normal
            // late-load path without scanning or modifying unrelated assemblies.
            if (profiles.HasRules(DoomArcadeProfileId, Channel) &&
                assemblies.TryGetValue(DoomArcadeAssemblyName, out var doomArcadeAssembly))
                total += PatchDoomArcadeMenu(doomArcadeAssembly);

            if (profiles.HasRules("com.manimal.terminal", Channel) &&
                assemblies.TryGetValue("ManimalTerminalClient", out var manimalTerminalAssembly))
                total += ManimalTerminalUiHooks.Enable(patcher, data, manimalTerminalAssembly);

            if (profiles.HasRules(ArenaProfileId, Channel))
            {
                assemblies.TryGetValue(ArenaAssemblyName, out var arenaAssembly);
                total += ArenaModeUiHooks.Enable(patcher, data, arenaAssembly);
            }

            return total;
        }

        internal static void Disable()
        {
            WttCagHudText.RestoreAll();
            ArenaModeUiHooks.Disable();
            ManimalTerminalUiHooks.Disable();
            lock (Gate)
            {
                if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                enabled = false;
                earlyUnderFireOnly = false;
                harmony = null;
                profiles = null;
                PatchedMethods.Clear();
                TransmogDynamicPatchedMethods.Clear();
                GeneratedLabels.Clear();
                TextPropertyLabels.Clear();
                bossNotifierInfoTextMeshProperty = null;
                bossNotifierTextProperty = null;
                sainSaveContentField = null;
                sainGuiContentTextProperty = null;
                cineKitPanelNamesField = null;
                cineKitAntialiasingNamesField = null;
                cineKitRecordingFpsNamesField = null;
                cineKitFreecamContentField = null;
                cineKitRecordingStatusField = null;
                cineKitRecordingStatusMethod = null;
                suomiPrtUiLanguageOverrideField = null;
            }
        }

        internal static void RefreshLanguage()
        {
            // Refresh even without tracked labels; this is an external effect manager
            // dictionary entry, not a locally cached TMP label.
            RefreshUnderFireRegisteredDisplayName();
            ArenaModeUiHooks.RefreshLanguage();
            RefreshChooChooUi();
            EditableProfiles data;
            TrackedGeneratedLabel[] generatedLabels;
            TrackedTextPropertyLabel[] textPropertyLabels;
            lock (Gate)
            {
                if (!enabled || profiles == null) return;
                if (GeneratedLabels.Count == 0 && TextPropertyLabels.Count == 0 &&
                    cineKitPanelNamesField == null && cineKitAntialiasingNamesField == null &&
                    cineKitRecordingFpsNamesField == null && cineKitFreecamContentField == null) return;
                data = profiles;
                generatedLabels = GeneratedLabels.ToArray();
                textPropertyLabels = TextPropertyLabels.ToArray();
            }

            var staleGenerated = new List<TrackedGeneratedLabel>();
            var staleText = new List<TrackedTextPropertyLabel>();
            foreach (var entry in generatedLabels)
            {
                var target = entry.Target.Target;
                if (target == null || !ApplyGeneratedLabel(target, entry.Source, data))
                {
                    staleGenerated.Add(entry);
                    continue;
                }
            }

            foreach (var entry in textPropertyLabels)
            {
                var target = entry.Target.Target;
                // transMOGGED rewrites these labels when the selected look changes.
                // A cached source from a previous look must not replace newer text on
                // a language change; let the next audited UI writer track its new source.
                if (target == null ||
                    (string.Equals(entry.ProfileId, TransmogProfileId, StringComparison.Ordinal) &&
                     !IsCurrentTransmogLabelFromSource(target, entry.Source, data)) ||
                    !ApplyTextPropertyLabel(target, entry.ProfileId, entry.Source, data))
                {
                    staleText.Add(entry);
                    continue;
                }
            }

            if (staleGenerated.Count > 0 || staleText.Count > 0)
            {
                lock (Gate)
                {
                    foreach (var entry in staleGenerated) GeneratedLabels.Remove(entry);
                    foreach (var entry in staleText) TextPropertyLabels.Remove(entry);
                }
            }

            RefreshCineKitCachedText();

        }

        private static void PatchCineKitCachedText(Assembly assembly)
        {
            try
            {
                var type = assembly?.GetType("CineKit.Plugin", false);
                if (type == null) return;
                const BindingFlags flags = BindingFlags.Static | BindingFlags.NonPublic;
                cineKitPanelNamesField = type.GetField("PanelNames", flags);
                cineKitAntialiasingNamesField = type.GetField("AntialiasingNames", flags);
                cineKitRecordingFpsNamesField = type.GetField("RecordingFpsNames", flags);
                cineKitFreecamContentField = type.GetField("FreecamContent", flags);
                cineKitRecordingStatusField = type.GetField("_recordingStatus", BindingFlags.Instance | BindingFlags.NonPublic);
                RefreshCineKitCachedText();
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:436", () => "CineKit cached UI translation skipped: " + ex.Message);
            }
        }

        private static void RefreshCineKitCachedText()
        {
            if (profiles == null) return;
            try
            {
                TranslateCineKitArray(cineKitPanelNamesField,
                    new[] { "CAMERA", "PATH", "SCHEMATICS", "RECORD / PLAY", "OTHER" });
                TranslateCineKitArray(cineKitAntialiasingNamesField,
                    new[] { "Gameplay", "Off", "FXAA", "TAA Low", "TAA High" });
                TranslateCineKitArray(cineKitRecordingFpsNamesField,
                    new[] { "Native FPS", "Custom FPS" });

                var content = cineKitFreecamContentField?.GetValue(null) as GUIContent;
                if (content != null)
                {
                    content.text = profiles.Translate(CineKitProfileId, Channel,
                        "Freecam — Enable in raid after loading finishes");
                    content.tooltip = profiles.Translate(CineKitProfileId, Channel,
                        "Freecam can only be enabled after the raid has fully started.");
                }
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:463", () => "CineKit cached UI refresh skipped: " + ex.Message);
            }
        }

        private static void TranslateCineKitArray(FieldInfo field, string[] sources)
        {
            var values = field?.GetValue(null) as string[];
            if (values == null || sources == null) return;
            var count = Math.Min(values.Length, sources.Length);
            for (var i = 0; i < count; i++)
                values[i] = profiles.Translate(CineKitProfileId, Channel, sources[i]);
        }

        private static int PatchCineKitRecordingStatus(Assembly assembly)
        {
            try
            {
                var type = assembly?.GetType("CineKit.Plugin", false);
                if (type == null || cineKitRecordingStatusField == null) return 0;
                var method = type.GetMethod("DrawRecordingPanel",
                    BindingFlags.Instance | BindingFlags.NonPublic, null, Type.EmptyTypes, null);
                if (method == null || ReferenceEquals(cineKitRecordingStatusMethod, method)) return 0;

                harmony.Patch(method,
                    prefix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                        nameof(BeforeCineKitRecordingPanel), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last },
                    postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                        nameof(AfterCineKitRecordingPanel), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.First });
                cineKitRecordingStatusMethod = method;
                return 1;
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:500", () => "Small UI CineKit recording-status patch skipped: " + ex.Message);
                return 0;
            }
        }

        private static void BeforeCineKitRecordingPanel(object __instance, out string __state)
        {
            __state = null;
            if (__instance == null || profiles == null || cineKitRecordingStatusField == null) return;
            try
            {
                var source = cineKitRecordingStatusField.GetValue(__instance) as string;
                if (source == null) return;
                var translated = profiles.Translate(CineKitProfileId, Channel, source);
                if (string.Equals(source, translated, StringComparison.Ordinal)) return;
                __state = source;
                cineKitRecordingStatusField.SetValue(__instance, translated);
            }
            catch { __state = null; }
        }

        private static void AfterCineKitRecordingPanel(object __instance, string __state)
        {
            if (__instance == null || __state == null || cineKitRecordingStatusField == null) return;
            try { cineKitRecordingStatusField.SetValue(__instance, __state); }
            catch { }
        }

        private static int PatchSuomiPrtLocalization(Assembly assembly)
        {
            var type = assembly?.GetType("RadioMod.Client.Plugin", false);
            if (type == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:533", () => "Small UI Suomi-PRT hook skipped: RadioMod.Client.Plugin missing");
                return 0;
            }

            suomiPrtUiLanguageOverrideField = type.GetField("_uiLanguageOverride",
                BindingFlags.Static | BindingFlags.NonPublic);

            var patched = 0;
            var string8 = new[]
            {
                typeof(string), typeof(string), typeof(string), typeof(string),
                typeof(string), typeof(string), typeof(string), typeof(string)
            };
            var languageMethod = type.GetMethod("L",
                BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic,
                null, string8, null);
            if (languageMethod != null)
                patched += PatchSuomiPrtPostfix(languageMethod, nameof(AfterSuomiPrtLanguage));

            var historyMethod = type.GetMethod("GetRadioHistory",
                BindingFlags.Instance | BindingFlags.NonPublic,
                null, new[] { typeof(string) }, null);
            if (historyMethod != null)
                patched += PatchSuomiPrtPostfix(historyMethod, nameof(AfterSuomiPrtHistory));

            if (languageMethod == null)
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:559", () => "Small UI Suomi-PRT hook skipped: exact Plugin.L signature missing");
            if (historyMethod == null)
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:561", () => "Small UI Suomi-PRT history hook skipped: GetRadioHistory(string) missing");

            return patched;
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try
            {
                var assembly = args?.LoadedAssembly;
                if (assembly == null) return;

                var assemblyName = assembly.GetName().Name;
                var isDoomArcade = string.Equals(assemblyName, DoomArcadeAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                // Explicit opt-in for the two ISB assemblies and Under Fire; never scan unrelated DLLs.
                var isIsbNotifier = string.Equals(assemblyName, IsbNotifierAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isIsbSubtitle = string.Equals(assemblyName, IsbSubtitleAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isAishiWardrobe = string.Equals(assemblyName, AishiWardrobeAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isUnderFire = string.Equals(assemblyName, UnderFireAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                // Limit late-load hooks to previously audited assemblies/methods;
                // never wildcard-patch other assemblies after Plugin.Start.
                var isQuartermaster = string.Equals(assemblyName, "TheQuartermaster.Client",
                    StringComparison.OrdinalIgnoreCase);
                var isArmorExpert = string.Equals(assemblyName, "Liquidwarp.ArmorExpert",
                    StringComparison.OrdinalIgnoreCase);
                var isTransmog = string.Equals(assemblyName, TransmogAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isBackpackSlot = string.Equals(assemblyName, BackpackSlotAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isRippersCasino = string.Equals(assemblyName, RippersCasinoAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isFiveModPlate = string.Equals(assemblyName, FiveModPlateAssembly, StringComparison.OrdinalIgnoreCase);
                var isFiveModForecast = string.Equals(assemblyName, FiveModForecastAssembly, StringComparison.OrdinalIgnoreCase);
                var isArenaMode = string.Equals(assemblyName, "maschine-ArenaMode.Client",
                    StringComparison.OrdinalIgnoreCase);
                var isManimalTerminal = string.Equals(assemblyName, "ManimalTerminalClient",
                    StringComparison.OrdinalIgnoreCase);
                // Skipper can load after our initial scan; keep its hooks eligible
                // for the same exact-target late-load registration.
                var isSkipper = string.Equals(assemblyName, "terkoiz-skipper", StringComparison.OrdinalIgnoreCase);
                var isWttCag = string.Equals(assemblyName, WttCagAssemblyName, StringComparison.OrdinalIgnoreCase);
                var isUseItemsAnywhere = string.Equals(assemblyName, UseItemsAnywhereAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isAccessibilityIndicators = string.Equals(assemblyName, AccessibilityIndicatorsAssemblyName,
                    StringComparison.OrdinalIgnoreCase);
                var isChooChoo = string.Equals(assemblyName, "ChooChoo-TraderModding",
                    StringComparison.OrdinalIgnoreCase);
                if (!isChooChoo && !isAccessibilityIndicators && !isUseItemsAnywhere && !isWttCag && !isSkipper && !isDoomArcade && !isQuartermaster && !isArmorExpert && !isIsbNotifier && !isIsbSubtitle && !isAishiWardrobe && !isUnderFire && !isArenaMode && !isManimalTerminal && !isBackpackSlot && !isRippersCasino && !isTransmog && !isFiveModPlate && !isFiveModForecast) return;

                EditableProfiles data;
                lock (Gate)
                {
                    if (!enabled || harmony == null || profiles == null) return;
                    if (earlyUnderFireOnly && !isUnderFire) return;
                    data = profiles;
                }

                if (isUseItemsAnywhere && data.HasRules(UseItemsAnywhereProfileId, Channel))
                {
                    PatchUseItemsAnywhereSlotToggle(assembly);
                    PatchUseItemsAnywhereVersionErrorDrawer(assembly);
                }

                if (isAccessibilityIndicators && data.HasRules(AccessibilityIndicatorsProfileId, Channel))
                    PatchAccessibilityIndicatorsVersionErrorDrawer(assembly);

                if (isWttCag)
                {
                    if (data.HasRules(WttCagProfileId, Channel)) PatchWttCagHud(assembly);
                    return;
                }

                if (isManimalTerminal)
                {
                    if (!data.HasRules("com.manimal.terminal", Channel)) return;
                    ManimalTerminalUiHooks.Enable(harmony, data, assembly);
                    return;
                }

                if (isDoomArcade)
                {
                    if (!data.HasRules(DoomArcadeProfileId, Channel)) return;
                    PatchDoomArcadeMenu(assembly);
                    return;
                }

                if (isIsbSubtitle && data.HasRules(IsbSfProfileId, Channel))
                {
                    PatchIsbSubtitleLookup(assembly);
                    PatchIsbLabsMenuNotification(assembly);
                }

                if (isTransmog && data.HasRules(TransmogProfileId, Channel))
                    PatchTransmogDynamicDisplay(assembly);
                if (isBackpackSlot && data.HasRules(BackpackSlotProfileId, Channel))
                    PatchBackpackSlotDisplay(assembly);
                if (isRippersCasino && data.HasRules(RippersCasinoProfileId, Channel))
                    PatchRippersCasinoLabel(assembly);
                if (isFiveModForecast && data.HasRules(FiveModForecastProfileId, Channel))
                {
                    PatchFiveModForecast(assembly);
                    PatchFiveModRadar(assembly);
                }
                if (isAishiWardrobe && data.HasRules(AishiWardrobeProfileId, Channel))
                {
                    PatchAishiWardrobeLabels(assembly);
                    PatchAishiTapeOptions(assembly);
                    PatchAishiPlaylistErrorLabel(assembly);
                    PatchAishiAnomalyWarning(assembly);
                }

                // PatchTarget and PatchedMethods share the same duplicate guard as
                // startup registration, so an assembly seen twice is not repatched.
                foreach (var target in Targets)
                {
                    if (!string.Equals(target.AssemblyName, assemblyName, StringComparison.OrdinalIgnoreCase) ||
                        !data.HasRules(target.ProfileId, Channel)) continue;
                    PatchTarget(assembly, target);
                }
                if (isChooChoo && data.HasRules("ChooChoo.TraderModding", Channel))
                    PatchChooChooSortLabel(assembly);

                if (isArenaMode && data.HasRules(ArenaProfileId, Channel))
                    ArenaModeUiHooks.Patch(assembly);

            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:597", () => "Small UI late-load hook skipped: " + ex.Message);
            }
        }

        // RippersCasino 1.0.1: CasinoDrawing.Label is the one audited display-only
        // gateway shared by buttons, status bar and all six game screens. Intercept
        // its text argument only; never edit _message, table state, wire JSON or receipts.
        // transMOGGED 1.0.0 builds numeric count/status text at runtime (for example
        // "3 LOOKS" / "2 OF 5 LOOKS"). A literal transpiler cannot see these finished
        // strings, so patch only the source-audited UI writers, after their own writes.
        // This guard is deliberately separate from PatchedMethods: a method can have
        // BOTH a constant-literal transpiler and a generated-text postfix.
        private static readonly HashSet<MethodBase> TransmogDynamicPatchedMethods = new HashSet<MethodBase>();

        private static int PatchTransmogDynamicDisplay(Assembly assembly)
        {
            var picker = assembly?.GetType("Transmogged.Picker", false);
            var tip = assembly?.GetType("Transmogged.LookTip", false);
            var card = assembly?.GetType("Transmogged.Card", false);
            var spotlight = assembly?.GetType("Transmogged.SpotlightCard", false);
            var n = 0;
            n += PatchTransmogDisplayWriter(picker, "Build", 1, nameof(AfterTransmogPicker), false);
            n += PatchTransmogDisplayWriter(picker, "Filter", 1, nameof(AfterTransmogPicker), false);
            n += PatchTransmogDisplayWriter(picker, "UpdateState", 0, nameof(AfterTransmogPicker), false);
            n += PatchTransmogDisplayWriter(tip, "Show", 1, nameof(AfterTransmogLookTip), false);
            n += PatchTransmogDisplayWriter(card, "Build", 2, nameof(AfterTransmogCard), false);
            n += PatchTransmogDisplayWriter(spotlight, "Header", 4, nameof(BeforeTransmogSpotlightHeader), true);
            return n;
        }

        private static int PatchTransmogDisplayWriter(Type type, string name, int argumentCount,
            string callback, bool prefix)
        {
            if (type == null) return 0;
            MethodInfo method;
            try
            {
                method = type.GetMethods(BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly)
                    .SingleOrDefault(m => m.Name == name && m.GetParameters().Length == argumentCount &&
                        m.ReturnType == typeof(void) && !m.IsAbstract && !m.ContainsGenericParameters);
            }
            catch (InvalidOperationException) { return 0; }
            if (method == null) return 0;
            lock (Gate)
            {
                if (!enabled || harmony == null || !TransmogDynamicPatchedMethods.Add(method)) return 0;
            }
            try
            {
                var patch = new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(callback,
                    BindingFlags.Static | BindingFlags.NonPublic)) { priority = Priority.Last };
                harmony.Patch(method, prefix: prefix ? patch : null, postfix: prefix ? null : patch);
                return 1;
            }
            catch (Exception e)
            {
                lock (Gate) TransmogDynamicPatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("transMOGGED:Dynamic:" + callback,
                    () => "Scoped dynamic UI hook skipped: " + method.Name + " - " + e.Message);
                return 0;
            }
        }

        // Only explicit Picker text fields; never change item names, template IDs or search tokens.
        private static void AfterTransmogPicker(object __instance)
        {
            if (__instance == null || profiles == null || !LocaleMode.IsKoreanMode()) return;
            try
            {
                const BindingFlags flags = BindingFlags.NonPublic | BindingFlags.Instance;
                foreach (var fieldName in new[] { "_count", "_state" })
                {
                    var text = __instance.GetType().GetField(fieldName, flags)?.GetValue(__instance) as TMP_Text;
                    TranslateTransmogText(text);
                }
            }
            catch (Exception e)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("transMOGGED:PickerDisplay",
                    () => "Picker display translation skipped: " + e.Message);
            }
        }

        private static void AfterTransmogLookTip()
        {
            if (profiles == null || !LocaleMode.IsKoreanMode()) return;
            try
            {
                var type = AppDomain.CurrentDomain.GetAssemblies()
                    .FirstOrDefault(a => string.Equals(a.GetName().Name, TransmogAssemblyName,
                        StringComparison.OrdinalIgnoreCase))?.GetType("Transmogged.LookTip", false);
                if (type == null) return;
                const BindingFlags flags = BindingFlags.Static | BindingFlags.NonPublic;
                TranslateTransmogText(type.GetField("_title", flags)?.GetValue(null) as TMP_Text);
                TranslateTransmogText(type.GetField("_name", flags)?.GetValue(null) as TMP_Text);
            }
            catch (Exception e)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("transMOGGED:BadgeDisplay",
                    () => "Badge display translation skipped: " + e.Message);
            }
        }

        private static void AfterTransmogCard(object __0)
        {
            if (__0 == null || profiles == null || !LocaleMode.IsKoreanMode()) return;
            try
            {
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                var compact = __0.GetType().GetField("_compactPanel", flags)?.GetValue(__0) as Transform;
                var row = compact?.Find("transMOGGED.Row");
                if (row == null) return;
                foreach (var label in row.GetComponentsInChildren<TMP_Text>(true))
                    TranslateTransmogText(label);
            }
            catch (Exception e)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("transMOGGED:CardDisplay",
                    () => "Inspection card display translation skipped: " + e.Message);
            }
        }

        private static void BeforeTransmogSpotlightHeader(ref string __2)
        {
            if (profiles == null || !LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(__2)) return;
            try { __2 = profiles.Translate(TransmogProfileId, Channel, __2); }
            catch (Exception e)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("transMOGGED:SpotlightHeader",
                    () => "Spotlight header translation skipped: " + e.Message);
            }
        }

        private static void TranslateTransmogText(TMP_Text label)
        {
            if (label == null || profiles == null || string.IsNullOrEmpty(label.text)) return;
            var source = label.text;
            // Preserve the original English for kr -> en -> kr changes. Tracking only
            // source-backed display labels avoids changing the selected appearance,
            // item name/ID or the mod's saved data.
            if (!profiles.CanTranslate(TransmogProfileId, Channel, source)) return;
            TrackOrUpdateTextPropertyLabel(label, TransmogProfileId, source);
            var translated = profiles.Translate(TransmogProfileId, Channel, source);
            if (!string.Equals(translated, source, StringComparison.Ordinal))
                label.text = translated;
        }

        private static bool IsCurrentTransmogLabelFromSource(
            object target, string source, EditableProfiles data)
        {
            try
            {
                var property = target.GetType().GetProperty("text",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                var current = property?.GetValue(target, null) as string;
                if (current == null) return false;
                // If the mod has written a new status since we last saw it, discard
                // this stale tracking entry rather than undo its live UI state.
                return string.Equals(current, source, StringComparison.Ordinal) ||
                    string.Equals(current, data.Translate(TransmogProfileId, Channel, source, "kr"), StringComparison.Ordinal) ||
                    string.Equals(current, data.Translate(TransmogProfileId, Channel, source, "kr-en"), StringComparison.Ordinal) ||
                    string.Equals(current, data.Translate(TransmogProfileId, Channel, source, "en"), StringComparison.Ordinal);
            }
            catch { return false; }
        }

        private static int PatchRippersCasinoLabel(Assembly assembly)
        {
            var type = assembly?.GetType("RippersCasino.Client.CasinoPlugin", false);
            var method = type?.GetMethod("Label", BindingFlags.Instance | BindingFlags.NonPublic,
                null, new[] { typeof(Rect), typeof(string), typeof(GUIStyle) }, null);
            if (method == null || method.ReturnType != typeof(void)) return 0;
            return PatchAdditionalDisplayMethod(method, nameof(BeforeRippersCasinoLabel), true);
        }

        private static void BeforeRippersCasinoLabel(ref string __1)
        {
            if (profiles == null || !LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(__1)) return;
            const string prefix = "AUTO  /  ";
            if (__1.StartsWith(prefix, StringComparison.Ordinal))
            {
                // Status is display-only and may originate from a server response.
                var status = __1.Substring(prefix.Length);
                var translated = profiles.Translate(RippersCasinoProfileId, Channel, status);
                __1 = "자동  /  " + translated;
            }
            else
            {
                // The cashier constructs its display line from a localized prefix,
                // a numeric amount and an invariant currency code. The on-wire
                // receipt and the original _message remain completely untouched.
                var cash = TranslateRippersCasinoCashLabel(__1);
                __1 = cash ?? profiles.Translate(RippersCasinoProfileId, Channel, __1);
            }
        }

        private static string TranslateRippersCasinoCashLabel(string source)
        {
            var deposited = source.StartsWith("Deposited ", StringComparison.Ordinal);
            var paid = !deposited && source.StartsWith("Paid ", StringComparison.Ordinal);
            if (!deposited && !paid) return null;
            var prefix = deposited ? "Deposited " : "Paid ";
            if (!source.EndsWith(".", StringComparison.Ordinal)) return null;
            var end = source.LastIndexOf(' ');
            if (end <= prefix.Length) return null;
            var currency = source.Substring(end + 1, source.Length - end - 2);
            if (currency != "RUB" && currency != "USD" && currency != "EUR") return null;
            var amount = source.Substring(prefix.Length, end - prefix.Length);
            if (amount.Length == 0 || amount.Any(c => !char.IsDigit(c) && c != ',' && c != '.')) return null;
            return (deposited ? "입금 완료: " : "지급 완료: ") + amount + " " + currency;
        }

        // BackpackGunSlot 1.1.0 renders the config's *raw* caption into the
        // cloned SlotView each refresh. Localize only the default caption at the
        // final display location; never change Plugin.Caption.Value / SlotName.Value.
        private static int PatchBackpackSlotDisplay(Assembly assembly)
        {
            var binding = assembly?.GetType("BackpackGunSlot.BackpackSlotBinding", false);
            var tooltip = assembly?.GetType("BackpackGunSlot.BackpackSlotTooltip", false);
            var refresh = binding?.GetMethod("Refresh", BindingFlags.Instance | BindingFlags.NonPublic,
                null, Type.EmptyTypes, null);
            var enter = tooltip?.GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.DeclaredOnly)
                .SingleOrDefault(m => m.Name == "OnPointerEnter" && m.GetParameters().Length == 1);
            var count = 0;
            if (refresh != null && refresh.ReturnType == typeof(void))
                count += PatchAdditionalDisplayMethod(refresh, nameof(AfterBackpackSlotRefresh), false);
            if (enter != null && enter.ReturnType == typeof(void))
                count += PatchAdditionalDisplayMethod(enter, nameof(BeforeBackpackSlotTooltip), true);
            return count;
        }

        // Exact source-verified UI method only; shared guard also handles late assemblies.
        private static int PatchAdditionalDisplayMethod(MethodInfo method, string callback, bool prefix)
        {
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                var patch = new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(callback,
                    BindingFlags.Static | BindingFlags.NonPublic)) { priority = Priority.Last };
                harmony.Patch(method, prefix: prefix ? patch : null, postfix: prefix ? null : patch);
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:AdditionalDisplay:" + callback,
                    () => "Scoped display patch skipped: " + method.DeclaringType?.FullName + "." + method.Name + " - " + ex.Message);
                return 0;
            }
        }

        private static void AfterBackpackSlotRefresh(object __instance)
        {
            if (__instance == null || profiles == null) return;
            try
            {
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
                var type = __instance.GetType();
                var raw = type.GetField("_caption", flags)?.GetValue(__instance) as string;
                if (!string.Equals(raw, "ON PACK", StringComparison.Ordinal)) return;
                var slot = type.GetField("_view", flags)?.GetValue(__instance);
                if (!(slot is Component component) || component == null) return;
                var displayed = LocaleMode.IsKoreanMode()
                    ? profiles.Translate(BackpackSlotProfileId, Channel, raw) : raw;
                var slotType = component.GetType();
                var primaryLabel = slotType.GetField("_headerText", flags)?.GetValue(slot);
                SetBackpackHeaderText(primaryLabel, displayed);
                if (primaryLabel is TMP_Text || primaryLabel is UnityEngine.UI.Text)
                    TrackOrUpdateTextPropertyLabel(primaryLabel, BackpackSlotProfileId, raw);
                var header = slotType.GetField("_slotHeader", flags)?.GetValue(slot);
                if (header != null)
                {
                    var secondaryLabel = header.GetType().GetField("_headerText", flags)?.GetValue(header);
                    SetBackpackHeaderText(secondaryLabel, displayed);
                    if (secondaryLabel is TMP_Text || secondaryLabel is UnityEngine.UI.Text)
                        TrackOrUpdateTextPropertyLabel(secondaryLabel, BackpackSlotProfileId, raw);
                }
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("BackpackGunSlot:Header", () =>
                    "Backpack slot header translation skipped: " + ex.Message);
            }
        }

        private static void SetBackpackHeaderText(object header, string value)
        {
            if (header is TMP_Text tmp && tmp != null && !string.Equals(tmp.text, value, StringComparison.Ordinal))
                tmp.text = value;
            else if (header is UnityEngine.UI.Text legacy && legacy != null &&
                     !string.Equals(legacy.text, value, StringComparison.Ordinal))
                legacy.text = value;
        }

        // The tooltip binds its class names in English once and shows _text on hover.
        // Cache the actual bound source and modify only that text, never Slot.Filters.
        private static void BeforeBackpackSlotTooltip(object __instance)
        {
            if (__instance == null || profiles == null) return;
            try
            {
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic;
                var field = __instance.GetType().GetField("_text", flags);
                var current = field?.GetValue(__instance) as string;
                if (string.IsNullOrEmpty(current)) return;
                var state = BackpackTooltipSources.GetValue(__instance, _ => new BackpackTooltipSource());
                if (current.StartsWith("Fits: ", StringComparison.Ordinal)) state.Value = current;
                var source = state.Value;
                if (source == null || !source.StartsWith("Fits: ", StringComparison.Ordinal)) return;
                if (!LocaleMode.IsKoreanMode()) { field.SetValue(__instance, source); return; }
                var classes = source.Substring("Fits: ".Length).Split(new[] { ", " }, StringSplitOptions.None);
                for (var i = 0; i < classes.Length; i++)
                    classes[i] = profiles.Translate(BackpackSlotProfileId, Channel, classes[i]);
                var prefix = profiles.Translate(BackpackSlotProfileId, Channel, "Fits: ");
                field.SetValue(__instance, prefix + string.Join(", ", classes));
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("BackpackGunSlot:Tooltip", () =>
                    "Backpack slot tooltip translation skipped: " + ex.Message);
            }
        }

        // Aishi 2.0.7: playlist creation catches AishiMusicLibrary.Create's four
        // fixed exception messages, appends them to the already-localized status
        // prefix and AishiMusicPanel.Update writes the completed text to _status.
        // Localize only that final TMP label. Never modify the exception object,
        // folder validation, path, return value, or source-owned cached status.
        private static readonly string[] AishiPlaylistCreationErrors =
        {
            "Use a folder name of 1–64 characters without path separators or reserved names.",
            "Invalid playlist folder.",
            "A file or playlist with this name already exists.",
            "Limit of 200 playlist folders reached."
        };

        private static int PatchAishiPlaylistErrorLabel(Assembly assembly)
        {
            var type = assembly?.GetType("AishiKeys.AishiMusicPanel", false);
            var method = type?.GetMethod("Update", BindingFlags.Instance | BindingFlags.NonPublic,
                null, Type.EmptyTypes, null);
            var statusField = type?.GetField("_status", BindingFlags.Instance | BindingFlags.NonPublic);
            if (method == null || method.ReturnType != typeof(void) ||
                statusField == null || !typeof(TMP_Text).IsAssignableFrom(statusField.FieldType))
                return 0;
            return PatchAdditionalDisplayMethod(method, nameof(AfterAishiPlaylistErrorLabel), false);
        }

        private static void AfterAishiPlaylistErrorLabel(object __instance)
        {
            if (__instance == null || profiles == null || !LocaleMode.IsKoreanMode()) return;
            try
            {
                var statusField = __instance.GetType().GetField("_status",
                    BindingFlags.Instance | BindingFlags.NonPublic);
                var statusLabel = statusField?.GetValue(__instance) as TMP_Text;
                if (statusLabel == null) return;
                var visible = statusLabel.text;
                if (string.IsNullOrEmpty(visible)) return;
                const string originalPrefix = "Cannot create playlist: ";
                const string koreanPrefix = "재생 목록을 만들 수 없습니다: ";
                var prefix = visible.StartsWith(koreanPrefix, StringComparison.Ordinal)
                    ? koreanPrefix : visible.StartsWith(originalPrefix, StringComparison.Ordinal)
                    ? originalPrefix : null;
                if (prefix == null) return;
                var error = visible.Substring(prefix.Length);
                if (!AishiPlaylistCreationErrors.Contains(error, StringComparer.Ordinal) ||
                    !profiles.CanTranslate(AishiWardrobeProfileId, Channel, error)) return;
                var translated = profiles.Translate(AishiWardrobeProfileId, Channel, error,
                    LocaleMode.CurrentCulture());
                if (!string.Equals(error, translated, StringComparison.Ordinal))
                    statusLabel.text = prefix + translated;
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-music-playlist-status", () =>
                    "Aishi playlist status label preserved: " + ex.Message);
            }
        }

        // Aishi 2.0.7: Reveal(Item) is async void: the actual warning display calls
        // are in its compiler-generated IAsyncStateMachine.MoveNext, not in Reveal's
        // wrapper. Patch only the verified state machine for that exact method.
        // This wraps the string immediately before Aishi's TWO notification calls,
        // preserving all exceptions, server responses, logs, validation and callbacks.
        private static readonly HashSet<string> AishiAnalysisErrors = new HashSet<string>(StringComparer.Ordinal)
        {
            "The inventory session is not ready. Try again.",
            "Equip the analyser in a special slot.",
            "The analyser has no charges remaining.",
            "The server rejected the analysis.",
            "Invalid analysis response.",
            "Invalid anomaly.",
            "Invalid analyser charges.",
            "The active inventory is unavailable.",
            "The active profile changed. Try again.",
            "The anomaly is no longer in your inventory.",
            "Profile saving failed; analysis was not charged."
        };

        private static int PatchAishiAnomalyWarning(Assembly assembly)
        {
            var type = assembly?.GetType("AishiKeys.AnomalyRevealClient", false);
            if (type == null) return 0;
            var candidates = type.GetMethods(BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic)
                .Where(method => method.Name == "Reveal" && method.ReturnType == typeof(void) &&
                    method.GetParameters().Length == 1 &&
                    method.GetParameters()[0].ParameterType.FullName == "EFT.InventoryLogic.Item").ToArray();
            if (candidates.Length != 1) return 0;
            var stateMachine = candidates[0].GetCustomAttribute<AsyncStateMachineAttribute>()?.StateMachineType;
            if (stateMachine == null || !typeof(IAsyncStateMachine).IsAssignableFrom(stateMachine)) return 0;
            var moveNextCandidates = stateMachine.GetMethods(BindingFlags.Instance | BindingFlags.Public |
                BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                .Where(method => method.Name == "MoveNext" && method.ReturnType == typeof(void) &&
                    method.GetParameters().Length == 0).ToArray();
            if (moveNextCandidates.Length != 1) return 0;
            var moveNext = moveNextCandidates[0];
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(moveNext)) return 0;
            }
            try
            {
                harmony.Patch(moveNext, transpiler: new HarmonyMethod(typeof(SmallUiLiteralHooks)
                    .GetMethod(nameof(TranslateAishiAnomalyWarningCalls),
                        BindingFlags.Static | BindingFlags.NonPublic)));
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(moveNext);
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-analysis-warning-hook", () =>
                    "Aishi analysis notification translation skipped: " + ex.Message);
                return 0;
            }
        }

        private static bool IsAishiWarningCall(CodeInstruction instruction)
        {
            if (instruction.opcode != OpCodes.Call || !(instruction.operand is MethodInfo method) ||
                !method.IsStatic || method.Name != "DisplayWarningNotification" ||
                method.DeclaringType?.FullName != "EFT.Communications.NotificationManager" ||
                method.ReturnType != typeof(void)) return false;
            var parameters = method.GetParameters();
            return parameters.Length == 1 && parameters[0].ParameterType == typeof(string);
        }

        private static IEnumerable<CodeInstruction> TranslateAishiAnomalyWarningCalls(
            IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            // Aishi's original Reveal state machine has one success notification
            // and one error notification; refuse a changed or ambiguous IL contract.
            if (codes.Count(IsAishiWarningCall) != 2)
                throw new InvalidOperationException("Aishi Reveal notification call shape changed.");
            var displayOnly = typeof(SmallUiLiteralHooks).GetMethod(
                nameof(TranslateAishiAnomalyWarningForDisplay), BindingFlags.Static | BindingFlags.NonPublic);
            foreach (var code in codes)
            {
                if (IsAishiWarningCall(code))
                    yield return new CodeInstruction(OpCodes.Call, displayOnly)
                        .MoveLabelsFrom(code).MoveBlocksFrom(code);
                yield return code;
            }
        }

        private static string TranslateAishiAnomalyWarningForDisplay(string message)
        {
            if (string.IsNullOrEmpty(message) || profiles == null || !LocaleMode.IsKoreanMode() ||
                !AishiAnalysisErrors.Contains(message)) return message;
            try
            {
                if (!profiles.CanTranslate(AishiWardrobeProfileId, Channel, message)) return message;
                return profiles.Translate(AishiWardrobeProfileId, Channel, message,
                    LocaleMode.CurrentCulture());
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-analysis-warning-translate", () =>
                    "Aishi analysis error message kept unchanged: " + ex.Message);
                return message;
            }
        }

        // Aishi 2.0.5: source-audited AishiWardrobeView.LateUpdate only.
        // Its Row objects retain the original strings while LateUpdate replaces visible
        // names with cached row.Name / row.Family, so patch AFTER that method writes TMP.
        // Aishi 2.0.7 tape picker: AishiTapeConversion.Open creates fresh display-only
        // TapeOption objects from MagazineVariants.json and passes them to this method.
        // Translate only the Label field used for the context menu's visible option text;
        // do not touch option.Select, Color, Selected, index/TagColor or source JSON.
        private static int PatchAishiTapeOptions(Assembly assembly)
        {
            var type = assembly?.GetType("AishiKeys.AishiTapeMenu", false);
            var optionType = assembly?.GetType("AishiKeys.TapeOption", false);
            if (type == null || optionType == null) return 0;
            var method = type.GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                .FirstOrDefault(m => m.Name == "Open" && m.ReturnType == typeof(void) &&
                    m.GetParameters().Length == 3 &&
                    m.GetParameters()[0].ParameterType == typeof(string) &&
                    m.GetParameters()[1].ParameterType == optionType.MakeArrayType() &&
                    m.GetParameters()[2].ParameterType == typeof(TMP_FontAsset));
            if (method == null || optionType.GetField("Label", BindingFlags.Public | BindingFlags.NonPublic |
                    BindingFlags.Instance)?.FieldType != typeof(string)) return 0;
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method, prefix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(BeforeAishiTapeOptions), BindingFlags.Static | BindingFlags.NonPublic)));
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-tape-option-hook", () =>
                    "Aishi tape option display hook skipped: " + ex.Message);
                return 0;
            }
        }

        private static void BeforeAishiTapeOptions(object[] __args)
        {
            if (profiles == null || !LocaleMode.IsKoreanMode() || __args == null || __args.Length != 3)
                return;
            var options = __args[1] as Array;
            if (options == null || options.Length == 0) return;
            try
            {
                var labelField = options.GetType().GetElementType()?.GetField("Label",
                    BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
                if (labelField == null || labelField.FieldType != typeof(string)) return;
                foreach (var option in options)
                {
                    if (option == null) continue;
                    var source = labelField.GetValue(option) as string;
                    if (string.IsNullOrEmpty(source) ||
                        !profiles.CanTranslate(AishiWardrobeProfileId, Channel, source)) continue;
                    var translated = profiles.Translate(AishiWardrobeProfileId, Channel, source,
                        LocaleMode.CurrentCulture());
                    if (!string.Equals(source, translated, StringComparison.Ordinal))
                        labelField.SetValue(option, translated);
                }
            }
            catch (Exception ex)
            {
                // Translation must not prevent the original picker/click callbacks from running.
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-tape-option-translate", () =>
                    "Aishi tape option labels kept where translation failed: " + ex.Message);
            }
        }

        private static int PatchAishiWardrobeLabels(Assembly assembly)
        {
            var type = assembly?.GetType("AishiKeys.AishiWardrobeView", false);
            var method = type?.GetMethod("LateUpdate", BindingFlags.NonPublic | BindingFlags.Instance,
                null, Type.EmptyTypes, null);
            if (method == null || method.ReturnType != typeof(void) ||
                type.GetField("_dirty", BindingFlags.NonPublic | BindingFlags.Instance) == null ||
                type.GetField("_rows", BindingFlags.NonPublic | BindingFlags.Instance) == null)
                return 0;
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method,
                    prefix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                        nameof(BeforeAishiWardrobeRefresh), BindingFlags.NonPublic | BindingFlags.Static)),
                    postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                        nameof(AfterAishiWardrobeRefresh), BindingFlags.NonPublic | BindingFlags.Static))
                        { priority = Priority.Last },
                    // This method also contains the pre-existing translated collapse caption.
                    // It must receive BOTH patches under the single PatchedMethods guard.
                    transpiler: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                        nameof(TranslateSmallUiLiterals), BindingFlags.NonPublic | BindingFlags.Static))
                        { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-wardrobe-display-hook", () =>
                    "Aishi wardrobe exact display hook skipped: " + ex.Message);
                return 0;
            }
        }

        private static void BeforeAishiWardrobeRefresh(object __instance, out bool __state)
        {
            __state = false;
            if (__instance == null || profiles == null) return;
            try
            {
                var dirtyField = __instance.GetType().GetField("_dirty",
                    BindingFlags.NonPublic | BindingFlags.Instance);
                if (dirtyField == null) return;
                var state = AishiWardrobeCultures.GetValue(__instance, _ => new AishiWardrobeCulture());
                var culture = LocaleMode.CurrentCulture() ?? "en";
                if (!string.Equals(state.Value, culture, StringComparison.OrdinalIgnoreCase))
                {
                    state.Value = culture;
                    // Refresh original cached labels on language change, without modifying
                    // suite IDs, group memberships or any source data.
                    dirtyField.SetValue(__instance, true);
                }
                // Aishi's LateUpdate only renders labels when _dirty is true.
                // Skip scanning 301 rows every other frame.
                __state = dirtyField.GetValue(__instance) is bool dirty && dirty;
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-wardrobe-refresh", () =>
                    "Aishi wardrobe language refresh skipped: " + ex.Message);
            }
        }

        private static void AfterAishiWardrobeRefresh(object __instance, bool __state)
        {
            if (!__state || __instance == null || profiles == null || !LocaleMode.IsKoreanMode()) return;
            try
            {
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
                var rows = __instance.GetType().GetField("_rows", flags)?.GetValue(__instance) as IEnumerable;
                if (rows == null) return;
                foreach (var row in rows)
                {
                    if (row == null) continue;
                    var rowType = row.GetType();
                    var item = rowType.GetField("Item", flags)?.GetValue(row) as Component;
                    if (item == null || !item.gameObject.activeSelf) continue;
                    var name = item.GetType().GetField("_clothingName", flags)?.GetValue(item) as TMP_Text;
                    var description = item.GetType().GetField("_clothingDescription", flags)?.GetValue(item) as TMP_Text;
                    var originalName = rowType.GetField("Name", flags)?.GetValue(row) as string;
                    var family = rowType.GetField("Family", flags)?.GetValue(row) as string;
                    var originalDescription = rowType.GetField("Description", flags)?.GetValue(row) as string;
                    // Never translate group IDs or modify row.Family: it is used for grouping.
                    if (name != null && (string.Equals(name.text, originalName, StringComparison.Ordinal) ||
                                         string.Equals(name.text, family, StringComparison.Ordinal)))
                        TranslateAishiWardrobeLabel(name);
                    if (description != null && string.Equals(description.text, originalDescription, StringComparison.Ordinal))
                        TranslateAishiWardrobeLabel(description);
                }
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("aishi-wardrobe-labels", () =>
                    "Aishi wardrobe labels left unchanged: " + ex.Message);
            }
        }

        private static void TranslateAishiWardrobeLabel(TMP_Text label)
        {
            if (label == null || string.IsNullOrEmpty(label.text)) return;
            var source = label.text;
            if (!profiles.CanTranslate(AishiWardrobeProfileId, Channel, source)) return;
            var translated = profiles.Translate(AishiWardrobeProfileId, Channel, source);
            if (!string.Equals(source, translated, StringComparison.Ordinal)) label.text = translated;
        }

        private static int PatchIsbSubtitleLookup(Assembly assembly)
        {
            var type = assembly.GetType("ISBSSOFExtra.ISBSubtitleSystem", false);
            if (type == null) return 0;
            var method = type.GetMethod("ResolveText", BindingFlags.Instance | BindingFlags.NonPublic,
                null, new[] { typeof(string), typeof(string) }, null);
            if (method == null || method.ReturnType != typeof(string)) return 0;

            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(AfterIsbSubtitleResolveText), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("ISB-Subtitle-hook", () =>
                    "ISB SOF subtitle hook skipped: " + ex.Message);
                return 0;
            }
        }

        // Translates only the text actually returned by the SOF subtitle lookup.
        // Non-Korean modes and unknown/non-English resource values retain upstream text.
        private static void AfterIsbSubtitleResolveText(ref string __result)
        {
            if (string.IsNullOrEmpty(__result) || profiles == null || !LocaleMode.IsKoreanMode()) return;
            if (!profiles.CanTranslate(IsbSfProfileId, Channel, __result)) return;
            __result = profiles.Translate(IsbSfProfileId, Channel, __result);
        }

        // Only the ISB Labs selector's notification entry point: messages returned from
        // Server/LabsVariants.cs arrive as runtime strings rather than IL constants.
        private static int PatchIsbLabsMenuNotification(Assembly assembly)
        {
            var type = assembly?.GetType("ISBSSOFExtra.LabsVariantMenu", false);
            var method = type?.GetMethod("Notify", BindingFlags.Static | BindingFlags.NonPublic,
                null, new[] { typeof(string) }, null);
            if (method == null || method.ReturnType != typeof(void)) return 0;

            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method, prefix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(BeforeIsbLabsMenuNotification), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("ISB-Labs-notification-hook", () =>
                    "ISB SOF Labs notification hook skipped: " + ex.Message);
                return 0;
            }
        }

        private static void BeforeIsbLabsMenuNotification(ref string __0)
        {
            if (string.IsNullOrEmpty(__0) || profiles == null || !LocaleMode.IsKoreanMode()) return;
            if (profiles.CanTranslate(IsbSfProfileId, Channel, __0))
                __0 = profiles.Translate(IsbSfProfileId, Channel, __0);
        }

        private static int PatchDoomArcadeMenu(Assembly assembly)
        {
            var type = assembly?.GetType("DoomArcade.Scripts.Arcade.DoomArcadeUI", false);
            if (type == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:606", () => "Small UI WTT DoomArcade hook skipped: DoomArcadeUI type missing");
                return 0;
            }

            var method = FindExactDeclaredMethod(type, "RefreshPage", 0, typeof(void));
            if (method == null) return 0;

            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                var postfix = typeof(SmallUiLiteralHooks).GetMethod(nameof(AfterDoomArcadeRefreshPage),
                    BindingFlags.Static | BindingFlags.NonPublic);
                harmony.Patch(method, postfix: new HarmonyMethod(postfix) { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:629", () => "Small UI WTT DoomArcade patch skipped: " +
                    FormatMethod(method) + " - " + ex.Message);
                return 0;
            }
        }

        private static void AfterDoomArcadeRefreshPage(object __instance)
        {
            if (__instance == null || profiles == null) return;

            try
            {
                var type = __instance.GetType();
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;

                var menuItems = type.GetField("_menuItems", flags)?.GetValue(__instance) as System.Collections.IEnumerable;
                if (menuItems != null)
                {
                    foreach (var entry in menuItems)
                    {
                        if (entry == null) continue;
                        var label = entry.GetType().GetField("Label", flags)?.GetValue(entry);
                        TranslateAndTrackDoomArcadeText(label);
                    }
                }

                var description = type.GetField("descriptionText", flags)?.GetValue(__instance);
                TranslateAndTrackDoomArcadeText(description);
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:660", () => "Small UI WTT DoomArcade text kept unchanged: " + ex.Message);
            }
        }

        private static void TranslateAndTrackDoomArcadeText(object textTarget)
        {
            if (textTarget == null || profiles == null) return;
            var textProperty = textTarget.GetType().GetProperty("text",
                BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
            if (textProperty == null || textProperty.PropertyType != typeof(string) || !textProperty.CanRead ||
                !textProperty.CanWrite) return;

            var source = textProperty.GetValue(textTarget, null) as string;
            if (string.IsNullOrEmpty(source) || !profiles.CanTranslate(DoomArcadeProfileId, Channel, source)) return;

            if (!ApplyTextPropertyLabel(textTarget, DoomArcadeProfileId, source, profiles)) return;
            TrackOrUpdateTextPropertyLabel(textTarget, DoomArcadeProfileId, source);
        }

        // Five-mod display-only interception: never translate weather model strings inside
        // Forecaster.Forecast.Read/Change (they drive state comparisons and glyph selection).
        // Only finished TMP label output is touched, after Forecaster itself paints the UI.
        private static int PatchFiveModForecast(Assembly assembly)
        {
            var type = assembly?.GetType("Forecaster.ForecastView", false);
            if (type == null) return 0;
            var method = type.GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)
                .FirstOrDefault(m => m.Name == "Show" && m.GetParameters().Length == 2);
            if (method == null) return 0;
            lock (Gate) { if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0; }
            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(AfterFiveModForecastShow), BindingFlags.Static | BindingFlags.NonPublic)));
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("FiveModForecast:Show", () => "[FiveMod] Forecast display skipped: " + ex.Message);
                return 0;
            }
        }

        private static void AfterFiveModForecastShow(object __instance)
        {
            if (profiles == null || __instance == null) return;
            try
            {
                var flags = BindingFlags.Instance | BindingFlags.NonPublic;
                var type = __instance.GetType();
                foreach (var name in new[] { "_heading", "_headText", "_wind" })
                {
                    var label = type.GetField(name, flags)?.GetValue(__instance) as TMP_Text;
                    TranslateFiveModOutputLabel(label, FiveModForecastProfileId);
                }
            }
            catch { /* UI must remain usable even if the mod changes its private fields. */ }
        }

        // RadarKey changes the readout text on each playback update; hook only its
        // own painter, not the radar renderer or game/weather simulation.
        private static int PatchFiveModRadar(Assembly assembly)
        {
            var type = assembly?.GetType("Forecaster.RadarKey", false);
            if (type == null) return 0;
            var total = 0;
            const BindingFlags flags = BindingFlags.Static | BindingFlags.Instance |
                BindingFlags.Public | BindingFlags.NonPublic;
            foreach (var name in new[] { "Attach", "Update" })
            {
                var count = name == "Attach" ? 2 : 0;
                var method = type.GetMethods(flags).FirstOrDefault(m => m.Name == name &&
                    m.GetParameters().Length == count);
                if (method == null) continue;
                lock (Gate) { if (!enabled || harmony == null || !PatchedMethods.Add(method)) continue; }
                try
                {
                    var callback = name == "Attach" ? nameof(AfterFiveModRadarAttach) : nameof(AfterFiveModRadarUpdate);
                    harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                        callback, BindingFlags.Static | BindingFlags.NonPublic)));
                    total++;
                }
                catch (Exception ex)
                {
                    lock (Gate) PatchedMethods.Remove(method);
                    SPT.EditableTranslations.MinimalLog.WarnOnce("FiveModRadar:" + name, () =>
                        "[FiveMod] Radar UI hook skipped: " + ex.Message);
                }
            }
            return total;
        }

        private static void AfterFiveModRadarAttach()
        {
            if (profiles == null) return;
            try
            {
                var type = AppDomain.CurrentDomain.GetAssemblies()
                    .FirstOrDefault(a => a.GetName().Name == FiveModForecastAssembly)?
                    .GetType("Forecaster.RadarKey", false);
                var instance = type?.GetField("_live", BindingFlags.Static | BindingFlags.NonPublic)?
                    .GetValue(null);
                if (instance == null) return;
                var root = type.GetField("_keyRect", BindingFlags.Instance | BindingFlags.NonPublic)?
                    .GetValue(instance) as Transform;
                if (root == null) return;
                foreach (var label in root.GetComponentsInChildren<TMP_Text>(true))
                    TranslateFiveModOutputLabel(label, FiveModForecastProfileId);
            }
            catch { /* UI should remain functional if this optional presentation moves. */ }
        }

        private static void AfterFiveModRadarUpdate(object __instance)
        {
            if (profiles == null || __instance == null) return;
            try
            {
                var type = __instance.GetType();
                foreach (var name in new[] { "_fallingLabel", "_readoutText" })
                {
                    var label = type.GetField(name, BindingFlags.Instance | BindingFlags.NonPublic)?
                        .GetValue(__instance) as TMP_Text;
                    TranslateFiveModOutputLabel(label, FiveModForecastProfileId);
                }
            }
            catch { }
        }

        private static void TranslateFiveModOutputLabel(TMP_Text label, string profileId)
        {
            if (label == null || profiles == null || string.IsNullOrEmpty(label.text)) return;
            var source = label.text;
            if (!profiles.CanTranslate(profileId, Channel, source)) return;
            TrackOrUpdateTextPropertyLabel(label, profileId, source);
            label.text = profiles.Translate(profileId, Channel, source, LocaleMode.CurrentCulture());
        }

        private static void TrackOrUpdateTextPropertyLabel(object target, string profileId, string source)
        {
            if (target == null || string.IsNullOrEmpty(source)) return;
            lock (Gate)
            {
                if (!enabled) return;
                for (var i = TextPropertyLabels.Count - 1; i >= 0; i--)
                {
                    var existing = TextPropertyLabels[i].Target.Target;
                    if (existing == null)
                    {
                        TextPropertyLabels.RemoveAt(i);
                        continue;
                    }
                    if (!ReferenceEquals(existing, target)) continue;
                    if (string.Equals(TextPropertyLabels[i].ProfileId, profileId, StringComparison.Ordinal) &&
                        string.Equals(TextPropertyLabels[i].Source, source, StringComparison.Ordinal))
                        return;
                    TextPropertyLabels[i] = new TrackedTextPropertyLabel(target, profileId, source);
                    return;
                }
                TextPropertyLabels.Add(new TrackedTextPropertyLabel(target, profileId, source));
            }
        }

        private static int PatchSuomiPrtPostfix(MethodInfo method, string postfixName)
        {
            if (method == null) return 0;
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                var postfix = typeof(SmallUiLiteralHooks).GetMethod(postfixName,
                    BindingFlags.Static | BindingFlags.NonPublic);
                if (postfix == null) throw new MissingMethodException(typeof(SmallUiLiteralHooks).FullName, postfixName);
                harmony.Patch(method, postfix: new HarmonyMethod(postfix) { priority = Priority.First });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:724", () => "Small UI Suomi-PRT patch skipped: " + FormatMethod(method) + " - " + ex.Message);
                return 0;
            }
        }

        private static bool SuomiPrtUsesAutomaticLanguage()
        {
            if (!LocaleMode.IsKoreanMode()) return false;

            try
            {
                var entry = suomiPrtUiLanguageOverrideField?.GetValue(null);
                if (entry == null) return true;

                var property = entry.GetType().GetProperty("Value", BindingFlags.Instance | BindingFlags.Public);
                var value = property?.GetValue(entry, null);
                return value == null || string.Equals(value.ToString(), "Auto", StringComparison.Ordinal);
            }
            catch
            {
                // Failing open is safer here: this hook only runs in Korean Patch Fix's Korean modes,
                // and the upstream Auto path otherwise falls back to English.
                return true;
            }
        }

        private static void AfterSuomiPrtLanguage(object[] __args, ref string __result)
        {
            if (profiles == null || !SuomiPrtUsesAutomaticLanguage() || __args == null || __args.Length < 2)
                return;

            var english = __args[1] as string;
            if (string.IsNullOrEmpty(english) || !string.Equals(__result, english, StringComparison.Ordinal))
                return;

            __result = profiles.Translate(SuomiPrtProfileId, Channel, english);
        }

        private static void AfterSuomiPrtHistory(ref string __result)
        {
            if (profiles == null || !SuomiPrtUsesAutomaticLanguage() || string.IsNullOrEmpty(__result))
                return;

            __result = profiles.Translate(SuomiPrtProfileId, Channel, __result);
        }

        private static int PatchWikiLinksOpenLabels(Assembly assembly)
        {
            var patched = 0;
            patched += PatchWikiLinksOpenLabelMethod(assembly,
                "WikiLinks.ContextMenuPatches+AddWikiButtonPatch", "Prefix", 2);
            patched += PatchWikiLinksOpenLabelMethod(assembly,
                "WikiLinks.QuestPatches", "GetOrCreateButton", 3);
            return patched;
        }

        private static int PatchWikiLinksOpenLabelMethod(Assembly assembly, string typeName, string methodName, int parameterCount)
        {
            var type = assembly?.GetType(typeName, false);
            if (type == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:785", () => "Small UI WikiLinks hook skipped: type missing " + typeName);
                return 0;
            }

            MethodInfo[] candidates;
            try
            {
                candidates = type.GetMethods(BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public |
                                             BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                    .Where(method => method != null && !method.IsAbstract && !method.ContainsGenericParameters &&
                        string.Equals(method.Name, methodName, StringComparison.Ordinal) &&
                        method.GetParameters().Length == parameterCount)
                    .ToArray();
            }
            catch { return 0; }

            if (candidates.Length != 1)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:803", () => "Small UI WikiLinks hook skipped: expected one exact target " +
                    typeName + "." + methodName + ", found " + candidates.Length);
                return 0;
            }

            var method = candidates[0];
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                harmony.Patch(method,
                    transpiler: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                        nameof(TranslateWikiLinksOpenLabelConcat), BindingFlags.Static | BindingFlags.NonPublic))
                        { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:827", () => "Small UI WikiLinks patch skipped: " + FormatMethod(method) + " - " + ex.Message);
                return 0;
            }
        }

        private static IEnumerable<CodeInstruction> TranslateWikiLinksOpenLabelConcat(IEnumerable<CodeInstruction> instructions)
        {
            var concat = typeof(string).GetMethod(nameof(string.Concat), new[] { typeof(string), typeof(string) });
            var runtime = typeof(SmallUiLiteralHooks).GetMethod(nameof(TranslateWikiLinksOpenLabelRuntime),
                BindingFlags.Static | BindingFlags.NonPublic);

            foreach (var instruction in instructions)
            {
                yield return instruction;
                if ((instruction.opcode == OpCodes.Call || instruction.opcode == OpCodes.Callvirt) &&
                    instruction.operand is MethodInfo called && concat != null && called.Equals(concat))
                {
                    yield return new CodeInstruction(OpCodes.Call, runtime);
                }
            }
        }

        private static string TranslateWikiLinksOpenLabelRuntime(string rendered)
        {
            if (profiles == null || !LocaleMode.IsKoreanMode() || string.IsNullOrEmpty(rendered)) return rendered;
            if (!rendered.EndsWith(" WIKI", StringComparison.Ordinal)) return rendered;
            return profiles.Translate(WikiLinksProfileId, Channel, "OPEN WIKI");
        }

        // RippersCasino display arrays stay untouched. CasinoPlugin.Label receives
        // their values for rendering, while PageNames is also used by performance
        // logs. Translating the shared arrays would modify source-owned state.

        // Use Items Anywhere 2.1.6: DrawSlotToggle loads option.DisplayName from a
        // (EquipmentSlot, string) tuple supplied by Configuration.ConfigurableSlots.
        // There is no ldstr inside this method to translate via the usual Target list.
        // Intercept only its GUILayout.Toggle(bool,string,GUILayoutOption[]) call.
        private static int PatchUseItemsAnywhereSlotToggle(Assembly assembly)
        {
            if (assembly == null || profiles == null || !profiles.HasRules(UseItemsAnywhereProfileId, Channel))
                return 0;
            var type = assembly.GetType("UseItemsAnywhere.Configuration", false);
            var method = type?.GetMethod("DrawSlotToggle",
                BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.DeclaredOnly);
            var parameters = method?.GetParameters();
            if (method == null || method.ReturnType != typeof(bool) || parameters == null ||
                parameters.Length != 2 || !parameters[0].ParameterType.IsGenericType ||
                parameters[0].ParameterType.GetGenericTypeDefinition() != typeof(ValueTuple<,>) ||
                parameters[0].ParameterType.GetGenericArguments()[1] != typeof(string) ||
                !parameters[1].ParameterType.IsGenericType ||
                parameters[1].ParameterType.GetGenericTypeDefinition() != typeof(ISet<>))
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("UseItemsAnywhere:SlotToggleSignature",
                    () => "Use Items Anywhere F12 slot toggle translation skipped: 2.1.6 signature not found.");
                return 0;
            }

            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method, transpiler: new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(nameof(TranslateUseItemsAnywhereSlotToggleCall),
                        BindingFlags.NonPublic | BindingFlags.Static)) { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("UseItemsAnywhere:SlotTogglePatch",
                    () => "Use Items Anywhere F12 slot toggle patch skipped: " + ex.Message);
                return 0;
            }
        }

        private static IEnumerable<CodeInstruction> TranslateUseItemsAnywhereSlotToggleCall(
            IEnumerable<CodeInstruction> instructions)
        {
            var original = typeof(GUILayout).GetMethod(nameof(GUILayout.Toggle),
                new[] { typeof(bool), typeof(string), typeof(GUILayoutOption[]) });
            var replacement = typeof(SmallUiLiteralHooks).GetMethod(
                nameof(DrawTranslatedUseItemsAnywhereSlotToggle),
                BindingFlags.NonPublic | BindingFlags.Static);
            foreach (var instruction in instructions)
            {
                if (original != null && replacement != null &&
                    (instruction.opcode == OpCodes.Call || instruction.opcode == OpCodes.Callvirt) &&
                    instruction.operand is MethodInfo called && called.Equals(original))
                {
                    // Retain CodeInstruction labels/exception blocks on the callsite.
                    instruction.opcode = OpCodes.Call;
                    instruction.operand = replacement;
                }
                yield return instruction;
            }
        }

        private static bool DrawTranslatedUseItemsAnywhereSlotToggle(
            bool selected, string englishLabel, GUILayoutOption[] options)
        {
            // Only the renderer's text argument is localized. The returned bool and
            // original selection/serialization logic are entirely unchanged.
            return GUILayout.Toggle(selected,
                TranslateRuntime(englishLabel, UseItemsAnywhereProfileId), options);
        }

        // Use Items Anywhere 2.1.6: on an incompatible EFT build, VersionChecker
        // binds a special F12 CustomDrawer before Plugin.Awake throws. Its description
        // is also used in dependency errors/logs, so translate only the TWO rendered
        // GUILayout.Label arguments, never the ConfigEntry or error-message source.
        private static int PatchUseItemsAnywhereVersionErrorDrawer(Assembly assembly)
        {
            if (assembly == null || profiles == null ||
                !profiles.HasRules(UseItemsAnywhereProfileId, Channel)) return 0;
            var plugin = assembly.GetType("UseItemsAnywhere.Plugin", false);
            var versionField = plugin?.GetField("PluginVersion", BindingFlags.Public | BindingFlags.Static);
            if (versionField == null || !versionField.IsLiteral ||
                !string.Equals(versionField.GetRawConstantValue() as string, "2.1.6", StringComparison.Ordinal))
                return 0;

            var checker = assembly.GetType("DrakiaXYZ.VersionChecker.VersionChecker", false);
            var method = checker?.GetMethod("ErrorLabelDrawer", BindingFlags.Static | BindingFlags.NonPublic,
                null, new[] { typeof(BepInEx.Configuration.ConfigEntryBase) }, null);
            if (method == null || method.ReturnType != typeof(void)) return 0;

            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method, transpiler: new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(nameof(TranslateUseItemsAnywhereVersionErrorLabels),
                        BindingFlags.NonPublic | BindingFlags.Static)) { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("UseItemsAnywhere:VersionErrorDrawerPatch",
                    () => "Use Items Anywhere version error F12 translation skipped: " + ex.Message);
                return 0;
            }
        }

        private static IEnumerable<CodeInstruction> TranslateUseItemsAnywhereVersionErrorLabels(
            IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            var source = typeof(GUILayout).GetMethod(nameof(GUILayout.Label),
                new[] { typeof(string), typeof(GUIStyle), typeof(GUILayoutOption[]) });
            var translator = typeof(SmallUiLiteralHooks).GetMethod(
                nameof(DrawTranslatedUseItemsAnywhereVersionErrorLabel),
                BindingFlags.NonPublic | BindingFlags.Static);
            if (source == null || translator == null ||
                !codes.Any(code => code.opcode == OpCodes.Ldstr &&
                    string.Equals(code.operand as string, "Plugin has been disabled!", StringComparison.Ordinal)) ||
                codes.Count(code => (code.opcode == OpCodes.Call || code.opcode == OpCodes.Callvirt) &&
                    code.operand is MethodInfo called && called.Equals(source)) != 2)
                throw new InvalidOperationException("Use Items Anywhere 2.1.6 version error drawer IL shape changed.");
            foreach (var code in codes)
            {
                if ((code.opcode == OpCodes.Call || code.opcode == OpCodes.Callvirt) &&
                    code.operand is MethodInfo called && called.Equals(source))
                {
                    code.opcode = OpCodes.Call;
                    code.operand = translator;
                }
                yield return code;
            }
        }

        private static void DrawTranslatedUseItemsAnywhereVersionErrorLabel(
            string english, GUIStyle style, GUILayoutOption[] options)
        {
            var visible = english;
            try { visible = TranslateRuntime(english, UseItemsAnywhereProfileId); }
            catch (Exception ex)
            {
                // Translation must never prevent the original error notice from rendering.
                SPT.EditableTranslations.MinimalLog.WarnOnce("UseItemsAnywhere:VersionErrorDrawerText",
                    () => "Use Items Anywhere version error text kept unchanged: " + ex.Message);
            }
            GUILayout.Label(visible, style, options);
        }

        // Accessibility Indicators 2.2.0: CheckEftVersion constructs a diagnostic
        // string before Plugin.Awake throws. Translate only the two F12 draw calls,
        // never the ConfigDescription, dependency error, logger or version check.
        private static int PatchAccessibilityIndicatorsVersionErrorDrawer(Assembly assembly)
        {
            if (assembly == null || profiles == null ||
                !profiles.HasRules(AccessibilityIndicatorsProfileId, Channel)) return 0;
            var plugin = assembly.GetType("AccessibilityIndicators.Plugin", false);
            if (plugin == null) return 0;

            // BepInPlugin metadata is the verified release identifier, not
            // AssemblyName.Version (the original project disables assembly info).
            var is220 = CustomAttributeData.GetCustomAttributes(plugin).Any(attribute =>
                attribute.AttributeType.FullName == "BepInEx.BepInPlugin" &&
                attribute.ConstructorArguments.Count == 3 &&
                string.Equals(attribute.ConstructorArguments[0].Value as string,
                    "com.acidphantasm.accessibilityindicators", StringComparison.Ordinal) &&
                string.Equals(attribute.ConstructorArguments[1].Value as string,
                    "acidphantasm-AccessibilityIndicators", StringComparison.Ordinal) &&
                string.Equals(attribute.ConstructorArguments[2].Value as string,
                    "2.2.0", StringComparison.Ordinal));
            if (!is220) return 0;

            var checker = assembly.GetType("AccessibilityIndicators.VersionChecker", false);
            var method = checker?.GetMethod("ErrorLabelDrawer",
                BindingFlags.NonPublic | BindingFlags.Static, null,
                new[] { typeof(BepInEx.Configuration.ConfigEntryBase) }, null);
            if (method == null || method.ReturnType != typeof(void)) return 0;

            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method, transpiler: new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(
                        nameof(TranslateAccessibilityIndicatorsVersionErrorLabels),
                        BindingFlags.NonPublic | BindingFlags.Static)) { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("AccessibilityIndicators:VersionErrorDrawerPatch",
                    () => "Accessibility Indicators 2.2.0 F12 error translation skipped: " + ex.Message);
                return 0;
            }
        }

        private static IEnumerable<CodeInstruction> TranslateAccessibilityIndicatorsVersionErrorLabels(
            IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            var original = typeof(GUILayout).GetMethod(nameof(GUILayout.Label),
                new[] { typeof(string), typeof(GUIStyle), typeof(GUILayoutOption[]) });
            var replacement = typeof(SmallUiLiteralHooks).GetMethod(
                nameof(DrawTranslatedAccessibilityIndicatorsVersionErrorLabel),
                BindingFlags.NonPublic | BindingFlags.Static);
            // Fail closed if the upstream drawer changes: do not translate
            // only part of an otherwise unknown error screen.
            if (original == null || replacement == null ||
                !codes.Any(i => i.opcode == OpCodes.Ldstr &&
                    string.Equals(i.operand as string, "Plugin has been disabled!", StringComparison.Ordinal)) ||
                codes.Count(i => (i.opcode == OpCodes.Call || i.opcode == OpCodes.Callvirt) &&
                    i.operand is MethodInfo called && called.Equals(original)) != 2)
                throw new InvalidOperationException(
                    "Accessibility Indicators 2.2.0 ErrorLabelDrawer IL shape changed.");

            foreach (var code in codes)
            {
                if ((code.opcode == OpCodes.Call || code.opcode == OpCodes.Callvirt) &&
                    code.operand is MethodInfo called && called.Equals(original))
                {
                    code.opcode = OpCodes.Call;
                    code.operand = replacement;
                }
                yield return code;
            }
        }

        private static void DrawTranslatedAccessibilityIndicatorsVersionErrorLabel(
            string english, GUIStyle style, GUILayoutOption[] options)
        {
            var visible = english;
            try { visible = TranslateRuntime(english, AccessibilityIndicatorsProfileId); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("AccessibilityIndicators:VersionErrorDrawerText",
                    () => "Accessibility Indicators version error text kept unchanged: " + ex.Message);
            }
            GUILayout.Label(visible, style, options);
        }

        private static int PatchTarget(Assembly assembly, Target target)
        {
            var rootType = assembly.GetType(target.TypeName, false);
            if (rootType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:861", () => "Small UI exact hook skipped: type missing " + target.TypeName);
                return 0;
            }

            var scope = new List<Type> { rootType };
            if (target.IncludeNestedTypes)
            {
                try { scope.AddRange(rootType.GetNestedTypes(BindingFlags.Public | BindingFlags.NonPublic)); }
                catch { }
            }

            var patched = 0;
            foreach (var type in scope)
            {
                MethodInfo[] methods;
                try
                {
                    methods = type.GetMethods(BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public |
                                              BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
                }
                catch { continue; }

                foreach (var method in methods)
                {
                    if (method == null || method.IsAbstract || method.ContainsGenericParameters) continue;
                    if (target.GeneratedLambdaPrefix)
                    {
                        // A callback must be inside the audited owner, never its
                        // direct methods or an unrelated compiler-generated type.
                        if (type == rootType || !method.Name.StartsWith(target.MethodName, StringComparison.Ordinal)) continue;
                    }
                    else if (target.MethodName != "*" && !string.Equals(method.Name, target.MethodName, StringComparison.Ordinal)) continue;
                    if (target.ParameterCount >= 0 && method.GetParameters().Length != target.ParameterCount) continue;
                    if (!ContainsTranslatableLiteral(method, target.ProfileId)) continue;

                    lock (Gate)
                    {
                        if (!enabled || harmony == null || !PatchedMethods.Add(method)) continue;
                    }

                    // This log is deliberately emitted before Harmony.Patch. If a native detour failure
                    // ever occurs again, LogOutput identifies the exact method instead of only the family.
                    try
                    {
                        harmony.Patch(method,
                            prefix: null,
                            postfix: null,
                            transpiler: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                                nameof(TranslateSmallUiLiterals), BindingFlags.Static | BindingFlags.NonPublic))
                                { priority = Priority.Last },
                            finalizer: null,
                            ilmanipulator: null);
                        patched++;
                    }
                    catch (Exception ex)
                    {
                        lock (Gate) PatchedMethods.Remove(method);
                        SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:916", () => "Small UI exact patch skipped: " + assembly.GetName().Name + " :: " +
                            type.FullName + "." + method.Name + " - " + ex.Message);
                    }
                }
            }

            return patched;
        }

        // ChooChoo 2.2.0's EnsureDropdownHint uses "Sort" twice: as an object-name prefix
        // ("SortName") and a visible TMP label. The ordinary literal transpiler would rename
        // the GameObject. Patch only this exact writer's visible child after creation instead.
        private static int PatchChooChooSortLabel(Assembly assembly)
        {
            var type = assembly?.GetType("TraderModding.TraderModdingUtils", false);
            var method = type?.GetMethods(BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static)
                .SingleOrDefault(m => m.Name == "EnsureDropdownHint" && m.ReturnType == typeof(void) &&
                    m.GetParameters().Length == 2);
            if (method == null) return 0;
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }
            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(nameof(AfterChooChooEnsureDropdownHint),
                        BindingFlags.Static | BindingFlags.NonPublic)));
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("ChooChoo:SortLabelHook", () =>
                    "ChooChoo sort text hook skipped: " + ex.Message);
                return 0;
            }
        }

        private static void AfterChooChooEnsureDropdownHint(object[] __args)
        {
            if (__args == null || __args.Length != 2 || profiles == null) return;
            try
            {
                var menu = __args[0] as Component;
                if (menu == null) return;
                var root = menu.transform.Find("TraderModdingDropdownHint");
                if (root == null) return;
                SetChooChooText(root, "SortRow/Label", "Sort");
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("ChooChoo:SortLabel", () =>
                    "ChooChoo sort label kept unchanged: " + ex.Message);
            }
        }

        private static void SetChooChooText(Transform root, string path, string source)
        {
            var label = root?.Find(path)?.GetComponent<TextMeshProUGUI>();
            if (label == null) return;
            label.text = TranslateRuntime(source, "ChooChoo.TraderModding");
        }

        // Source-audited display-only refresh. Upstream continues to own all button actions,
        // sorting enums and build-cost calculations. Never rerun screen creation.
        private static void RefreshChooChooUi()
        {
            if (profiles == null || !profiles.HasRules("ChooChoo.TraderModding", Channel)) return;
            try
            {
                var assembly = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a =>
                    a != null && string.Equals(a.GetName().Name, "ChooChoo-TraderModding",
                        StringComparison.OrdinalIgnoreCase));
                var globals = assembly?.GetType("TraderModding.Globals", false);
                var utils = assembly?.GetType("TraderModding.TraderModdingUtils", false);
                if (globals == null || utils == null) return;
                const BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;
                if (!(globals.GetField("isOnModdingScreen", flags)?.GetValue(null) is bool active) || !active)
                    return;
                utils.GetMethod("UpdateQuickBuyLabel", flags, null, Type.EmptyTypes, null)
                    ?.Invoke(null, null);
                utils.GetMethod("UpdateDropdownHint", flags, null, Type.EmptyTypes, null)
                    ?.Invoke(null, null);
                var panel = globals.GetField("buildCostPanelGO", flags)?.GetValue(null) as GameObject;
                if (panel != null)
                    SetChooChooText(panel.transform, "Caption/Text", "BUILD COST");
                var hint = globals.GetField("dropdownHint", flags)?.GetValue(null) as TextMeshProUGUI;
                if (hint == null) return;
                var root = hint.transform.parent;
                SetChooChooText(root, "SortRow/Label", "Sort");
                SetChooChooText(root, "SortRow/SortName/Text", "NAME");
                SetChooChooText(root, "SortRow/SortPrice/Text", "PRICE");
                SetChooChooText(root, "SortRow/SortGame/Text", "GAME");
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("ChooChoo:RefreshLanguage", () =>
                    "ChooChoo existing UI refresh skipped: " + ex.Message);
            }
        }

        private static int PatchStatTrack(Assembly assembly)
        {
            var patched = 0;

            var utilityType = assembly.GetType("StattrackClient.Utils.Utility", false);
            if (utilityType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:932", () => "Small UI StatTrack hook skipped: Utility type missing");
                return 0;
            }

            var statIdType = utilityType.GetNestedType("EStatTrackAttributeId", BindingFlags.Public | BindingFlags.NonPublic);
            if (statIdType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:939", () => "Small UI StatTrack hook skipped: EStatTrackAttributeId type missing");
                return 0;
            }

            var getName = FindExactDeclaredMethod(utilityType, "GetName", typeof(string), statIdType);
            if (getName != null)
                patched += PatchSainMethod(assembly, utilityType, getName, null, nameof(AfterStatTrackGetName), null);

            var jsonType = assembly.GetType("StattrackClient.Utils.JsonFileUtils", false);
            if (jsonType != null)
            {
                var getData = FindExactDeclaredMethod(jsonType, "GetData", typeof(string),
                    typeof(string), statIdType, typeof(bool), typeof(string), typeof(bool));
                if (getData != null)
                    patched += PatchSainMethod(assembly, jsonType, getData, null, null, nameof(TranslateStatTrackLiterals));
            }

            return patched;
        }

        private static void AfterStatTrackGetName(ref string __result)
        {
            if (string.IsNullOrEmpty(__result) || profiles == null) return;
            __result = profiles.Translate(StatTrackProfileId, Channel, __result);
        }

        private static IEnumerable<CodeInstruction> TranslateStatTrackLiterals(IEnumerable<CodeInstruction> instructions)
        {
            foreach (var instruction in instructions)
            {
                var shouldTranslate = instruction.opcode == OpCodes.Ldstr &&
                    instruction.operand is string source &&
                    profiles?.CanTranslate(StatTrackProfileId, Channel, source) == true;
                yield return instruction;
                if (shouldTranslate)
                {
                    yield return new CodeInstruction(OpCodes.Ldstr, StatTrackProfileId);
                    yield return new CodeInstruction(OpCodes.Call, RuntimeTranslator);
                }
            }
        }

        private static int PatchSainEditor(Assembly assembly)
        {
            var patched = 0;

            // SAIN owns a standalone IMGUI editor. Translate only SAIN's own layout wrappers and
            // a handful of audited direct-GUI methods; never patch UnityEngine.GUI/GUILayout globally.
            var layoutType = assembly.GetType("SAIN.Editor.SAINLayout", false);
            if (layoutType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:990", () => "Small UI SAIN hook skipped: SAIN.Editor.SAINLayout missing");
                return 0;
            }

            MethodInfo[] layoutMethods;
            try
            {
                layoutMethods = layoutType.GetMethods(BindingFlags.Static | BindingFlags.Public | BindingFlags.DeclaredOnly)
                    .Where(IsSainLayoutSurfaceTarget)
                    .ToArray();
            }
            catch { layoutMethods = Array.Empty<MethodInfo>(); }

            // SAIN 4.5.1 source contract: patch only methods that actually call Unity GUI/GUILayout.
            // Chained Label/Button/Toggle wrappers are deliberately excluded so the same text is not
            // translated two or three times during one IMGUI draw. Box overloads all render directly.
            // Expected render surfaces: 5 Box + 3 Label + 1 Button + 1 Toggle = 10.
            // TextField/TextArea remain excluded: user-entered text must never be translated.
            if (layoutMethods.Length != 10)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1010", () => "Small UI SAIN hook skipped: expected 10 audited SAINLayout render surfaces, found " + layoutMethods.Length);
                return 0;
            }

            foreach (var method in layoutMethods)
            {
                lock (Gate)
                {
                    if (!enabled || harmony == null || !PatchedMethods.Add(method)) continue;
                }

                try
                {
                    var prefixMethod = GetSainLayoutTypedPrefix(method);
                    if (prefixMethod == null)
                        throw new InvalidOperationException("No typed SAINLayout prefix for " + FormatMethod(method));
                    harmony.Patch(method,
                        prefix: new HarmonyMethod(prefixMethod) { priority = Priority.Last });
                    patched++;
                }
                catch (Exception ex)
                {
                    lock (Gate) PatchedMethods.Remove(method);
                    SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1035", () => "Small UI SAIN layout patch skipped: " + FormatMethod(method) + " - " + ex.Message);
                }
            }

            patched += PatchSainTabSelectionGrid(assembly);

            var editorType = assembly.GetType("SAIN.Editor.SAINEditor", false);
            if (editorType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1044", () => "Small UI SAIN direct hook skipped: SAIN.Editor.SAINEditor missing");
            }
            else
            {
                patched += PatchSainLiteralMethod(assembly, editorType, "OnGUI", 0);
                patched += PatchSainLiteralMethod(assembly, editorType, "CreateDragBar", 0);
                patched += PatchSainTopBar(assembly, editorType);
            }

            var presetType = assembly.GetType("SAIN.Editor.GUISections.PresetSelection", false);
            var presetDefinitionType = FindLoadedType("SAIN.Preset.Shared.Preset.SAINPresetDefinition");
            if (presetType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1057", () => "Small UI SAIN preset hook skipped: PresetSelection missing");
            }
            else
            {
                // These callers contain display-only literals that are visible in the Home tab.
                // Patch the literals directly as a fallback to the final SAINLayout boundary.
                patched += PatchSainLiteralMethod(assembly, presetType, "PresetSelectionMenu", 0);
                patched += PatchSainLiteralMethod(assembly, presetType, "baseSelectionOptions", 0);

                if (presetDefinitionType == null)
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1068", () => "Small UI SAIN preset detail hooks skipped: SAINPresetDefinition missing");
                }
                else
                {
                    var warning = FindExactDeclaredMethod(presetType, "checkCreateWarning", typeof(void), presetDefinitionType);
                    if (warning != null)
                        patched += PatchSainMethod(assembly, presetType, warning, null, null, nameof(TranslateSainLiterals));

                    foreach (var name in new[] { "selectDefault", "selectCustom" })
                    {
                        var method = FindExactDeclaredMethod(presetType, name, presetDefinitionType, presetDefinitionType);
                        if (method != null)
                        {
                            // Keep preset.Name exactly as SAIN supplied it. Only the section heading and
                            // preset description are localized while these methods render their Toggle rows.
                            patched += PatchSainMethod(assembly, presetType, method,
                                nameof(BeforeSainPresetList), nameof(AfterSainPresetList),
                                nameof(TranslateSainLiterals), nameof(RestoreSainPresetOnException));
                        }
                    }
                }
            }

            // The source-audited callers below contain the exact English literals visible in the
            // user's Home/Bot Settings screenshots. Keeping these targeted fallbacks costs very little
            // with the 1.7.6 translation cache and avoids depending on one renderer path for static labels.
            var botSettingsEditorType = assembly.GetType("SAIN.Editor.GUISections.BotSettingsEditor", false);
            if (botSettingsEditorType != null)
            {
                patched += PatchSainLiteralMethod(assembly, botSettingsEditorType, "ShowAllSettingsGUI", 6);
                patched += PatchSainLiteralMethod(assembly, botSettingsEditorType, "CheckIfOpen", 2);
            }

            var botSelectionType = assembly.GetType("SAIN.Editor.BotSelectionClass", false);
            if (botSelectionType != null)
            {
                patched += PatchSainLiteralMethod(assembly, botSelectionType, "Menu", 0);
                patched += PatchSainLiteralMethod(assembly, botSelectionType, "SelectProperties", 0);
            }

            var builderType = assembly.GetType("SAIN.Editor.BuilderClass", false);
            if (builderType != null)
            {
                var searchParamsType = builderType.GetNestedType("SearchParams", BindingFlags.Public | BindingFlags.NonPublic);
                if (searchParamsType != null)
                {
                    var searchBox = FindExactDeclaredMethod(builderType, "SearchBox", typeof(string),
                        typeof(string), typeof(float), searchParamsType);
                    if (searchBox != null)
                        patched += PatchSainMethod(assembly, builderType, searchBox, null, null, nameof(TranslateSainLiterals));
                }

                var saveChanges = FindExactDeclaredMethod(builderType, "SaveChanges", typeof(bool), typeof(string), typeof(float));
                if (saveChanges != null)
                    patched += PatchSainMethod(assembly, builderType, saveChanges, null, null, nameof(TranslateSainLiterals));
            }

            var trackerType = assembly.GetType("SAIN.Plugin.ConfigEditingTracker", false);
            if (trackerType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1127", () => "Small UI SAIN unsaved-tooltip hook skipped: ConfigEditingTracker missing");
            }
            else
            {
                var method = FindExactDeclaredMethod(trackerType, "GetUnsavedValuesString", 0, typeof(string));
                if (method != null)
                    patched += PatchSainMethod(assembly, trackerType, method, null,
                        nameof(AfterSainUnsavedValuesString), null);
            }

            // Runtime values (category names, bot sections, bot names and enum difficulties) still
            // localize at the 10 final SAINLayout render surfaces. The small caller list above exists
            // only for source-audited static literals and is cheap because TextRules caches exact hits.

            return patched;
        }

        private static bool IsSainLayoutSurfaceTarget(MethodInfo method)
        {
            if (method == null || method.IsGenericMethod || method.ContainsGenericParameters) return false;
            if (!method.IsStatic || !method.IsPublic) return false;

            var parameters = method.GetParameters();
            if (string.Equals(method.Name, "Box", StringComparison.Ordinal))
            {
                // All five Box overloads render directly to GUILayout.Box in SAIN 4.5.1.
                return true;
            }

            if (string.Equals(method.Name, "Label", StringComparison.Ordinal))
            {
                // Direct renderers are Label(GUIContent, GUIStyle, ...), Label(Rect, GUIContent, GUIStyle),
                // and Label(Rect, string, GUIStyle). Other Label overloads delegate to the first one.
                var hasRect = parameters.Any(p => string.Equals(p.ParameterType.FullName, "UnityEngine.Rect", StringComparison.Ordinal));
                if (hasRect) return true;
                return parameters.Any(p => p.ParameterType == typeof(GUIContent)) &&
                       parameters.Any(p => p.ParameterType == typeof(GUIStyle));
            }

            if (string.Equals(method.Name, "Button", StringComparison.Ordinal))
            {
                // Only the GUIContent + GUIStyle overload calls GUILayout.Button; all others delegate to it.
                return parameters.Any(p => p.ParameterType == typeof(GUIContent)) &&
                       parameters.Any(p => p.ParameterType == typeof(GUIStyle));
            }

            if (string.Equals(method.Name, "Toggle", StringComparison.Ordinal))
            {
                // Only the GUIContent + GUIStyle overload calls GUILayout.Toggle; all others delegate to it.
                return parameters.Any(p => p.ParameterType == typeof(GUIContent)) &&
                       parameters.Any(p => p.ParameterType == typeof(GUIStyle));
            }

            return false;
        }

        private static int PatchSainTabSelectionGrid(Assembly assembly)
        {
            var builderType = assembly.GetType("SAIN.Editor.BuilderClass", false);
            if (builderType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1188", () => "Small UI SAIN tab hook skipped: SAIN.Editor.BuilderClass missing");
                return 0;
            }

            MethodInfo[] candidates;
            try
            {
                candidates = builderType.GetMethods(BindingFlags.Static | BindingFlags.Public | BindingFlags.DeclaredOnly)
                    .Where(method =>
                    {
                        if (!string.Equals(method.Name, "SelectionGridExpandHeight", StringComparison.Ordinal) ||
                            method.ReturnType != typeof(string)) return false;
                        var p = method.GetParameters();
                        return p.Length == 8 &&
                            string.Equals(p[0].ParameterType.FullName, "UnityEngine.Rect", StringComparison.Ordinal) &&
                            p[1].ParameterType == typeof(string[]) &&
                            p[2].ParameterType == typeof(string) &&
                            string.Equals(p[3].ParameterType.FullName, "UnityEngine.Rect[]", StringComparison.Ordinal) &&
                            p[4].ParameterType == typeof(float) &&
                            p[5].ParameterType == typeof(float) &&
                            p[6].ParameterType == typeof(float) &&
                            p[7].ParameterType == typeof(string[]);
                    })
                    .ToArray();
            }
            catch { candidates = Array.Empty<MethodInfo>(); }

            if (candidates.Length != 1)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1217", () => "Small UI SAIN tab hook skipped: expected one exact SelectionGridExpandHeight target, found " + candidates.Length);
                return 0;
            }

            return PatchSainMethod(assembly, builderType, candidates[0],
                nameof(BeforeSainTabSelectionGrid), nameof(AfterSainTabSelectionGrid), null);
        }

        private static void BeforeSainTabSelectionGrid(ref string[] __1, ref string __2, ref string[] __7,
            out SainTabSelectionState __state)
        {
            __state = null;
            if (profiles == null || __1 == null || __1.Length == 0) return;

            var sourceOptions = __1;
            var displayOptions = TranslateSainStringArray(sourceOptions);
            // If two distinct tabs resolve to the same display label, the original grid
            // cannot distinguish them by string. Keep the original tab labels/identifiers
            // rather than changing which tab a click selects.
            if (!SainTabLabelsAreUnique(displayOptions))
                displayOptions = sourceOptions;
            var displayTooltips = TranslateSainStringArray(__7);
            var displaySelected = ReferenceEquals(displayOptions, sourceOptions) || string.IsNullOrEmpty(__2)
                ? __2 : profiles.Translate(SainProfileId, Channel, __2);

            var optionsChanged = !ReferenceEquals(sourceOptions, displayOptions);
            var tooltipsChanged = !ReferenceEquals(__7, displayTooltips);
            var selectedChanged = !string.Equals(__2, displaySelected, StringComparison.Ordinal);
            if (!optionsChanged && !tooltipsChanged && !selectedChanged) return;

            __state = new SainTabSelectionState(sourceOptions, displayOptions);
            __1 = displayOptions;
            __2 = displaySelected;
            __7 = displayTooltips;
        }

        private static void AfterSainTabSelectionGrid(ref string __result, SainTabSelectionState __state)
        {
            if (__state == null || string.IsNullOrEmpty(__result)) return;
            var source = __state.SourceOptions;
            var display = __state.DisplayOptions;
            if (source == null || display == null || source.Length != display.Length) return;

            for (var i = 0; i < display.Length; i++)
            {
                if (!string.Equals(__result, display[i], StringComparison.Ordinal)) continue;
                __result = source[i];
                return;
            }
        }

        private static bool SainTabLabelsAreUnique(string[] labels)
        {
            if (labels == null) return true;
            var seen = new HashSet<string>(StringComparer.Ordinal);
            foreach (var label in labels)
                if (!seen.Add(label ?? string.Empty)) return false;
            return true;
        }

        private static string[] TranslateSainStringArray(string[] source)
        {
            if (source == null || source.Length == 0 || profiles == null) return source;
            string[] translated = null;
            for (var i = 0; i < source.Length; i++)
            {
                var value = source[i];
                var replacement = string.IsNullOrEmpty(value) ? value : profiles.Translate(SainProfileId, Channel, value);
                if (translated == null && string.Equals(value, replacement, StringComparison.Ordinal)) continue;
                if (translated == null) translated = (string[])source.Clone();
                translated[i] = replacement;
            }
            return translated ?? source;
        }

        private static int PatchSainTopBar(Assembly assembly, Type editorType)
        {
            var method = FindExactDeclaredMethod(editorType, "CreateTopBarOptions", 0, typeof(void));
            if (method == null) return 0;

            try
            {
                var field = editorType.GetField("SaveContent", BindingFlags.Static | BindingFlags.NonPublic);
                var contentType = field?.FieldType;
                var textProperty = contentType?.GetProperty("text", BindingFlags.Instance | BindingFlags.Public);
                if (field != null && textProperty != null && textProperty.CanRead && textProperty.CanWrite)
                {
                    sainSaveContentField = field;
                    sainGuiContentTextProperty = textProperty;
                }
                else
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1294", () => "Small UI SAIN top-bar note: SaveContent GUIContent contract missing; literal hook only");
                }
            }
            catch { }

            return PatchSainMethod(assembly, editorType, method,
                nameof(BeforeSainCreateTopBarOptions), nameof(AfterSainCreateTopBarOptions),
                nameof(TranslateSainLiterals), nameof(RestoreSainTopBarOnException));
        }

        private static int PatchSainLiteralMethod(Assembly assembly, Type type, string name, int parameterCount)
        {
            var method = FindExactDeclaredMethod(type, name, parameterCount, null);
            if (method == null) return 0;
            // Exact SAIN 4.5.1 methods are source-audited. Do not gate the Harmony patch on the
            // hand-written IL scanner: newer compiler IL can make the pre-scan fail even though the
            // transpiler itself is safe and only rewrites ldstr values that have an exact rule.
            return PatchSainMethod(assembly, type, method, null, null, nameof(TranslateSainLiterals));
        }

        private static int PatchSainMethod(Assembly assembly, Type type, MethodInfo method,
            string prefixName, string postfixName, string transpilerName, string finalizerName = null)
        {
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                var prefix = string.IsNullOrEmpty(prefixName) ? null : new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(prefixName, BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last };
                var postfix = string.IsNullOrEmpty(postfixName) ? null : new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(postfixName, BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last };
                var transpiler = string.IsNullOrEmpty(transpilerName) ? null : new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(transpilerName, BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last };
                var finalizer = string.IsNullOrEmpty(finalizerName) ? null : new HarmonyMethod(
                    typeof(SmallUiLiteralHooks).GetMethod(finalizerName, BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last };
                harmony.Patch(method, prefix: prefix, postfix: postfix, transpiler: transpiler,
                    finalizer: finalizer, ilmanipulator: null);
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1340", () => "Small UI SAIN exact patch skipped: " + assembly.GetName().Name + " :: " +
                    FormatMethod(method) + " - " + ex.Message);
                return 0;
            }
        }


        private static Type FindLoadedType(string fullName)
        {
            if (string.IsNullOrEmpty(fullName)) return null;
            foreach (var loaded in AppDomain.CurrentDomain.GetAssemblies())
            {
                try
                {
                    var type = loaded?.GetType(fullName, false);
                    if (type != null) return type;
                }
                catch { }
            }
            return null;
        }

        private static MethodInfo FindExactDeclaredMethod(Type type, string name, Type returnType, params Type[] parameterTypes)
        {
            const BindingFlags flags = BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public |
                                       BindingFlags.NonPublic | BindingFlags.DeclaredOnly;
            try
            {
                var method = type.GetMethod(name, flags, null, parameterTypes ?? Type.EmptyTypes, null);
                if (method != null && method.DeclaringType == type &&
                    (returnType == null || method.ReturnType == returnType))
                    return method;
            }
            catch { }

            var signature = string.Join(",", (parameterTypes ?? Type.EmptyTypes).Select(x => x?.Name ?? "<null>"));
            SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1376", () => "Small UI exact hook skipped: missing exact " + type.FullName + "." +
                name + "(" + signature + ")");
            return null;
        }

        private static MethodInfo FindExactDeclaredMethod(Type type, string name, int parameterCount, Type returnType)
        {
            MethodInfo[] methods;
            try
            {
                methods = type.GetMethods(BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public |
                                          BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                    .Where(method => string.Equals(method.Name, name, StringComparison.Ordinal) &&
                        method.GetParameters().Length == parameterCount &&
                        (returnType == null || method.ReturnType == returnType))
                    .ToArray();
            }
            catch { return null; }

            if (methods.Length == 1) return methods[0];
            SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1396", () => "Small UI SAIN exact hook skipped: expected one " + type.FullName + "." +
                name + "/" + parameterCount + ", found " + methods.Length);
            return null;
        }

        private static string FormatMethod(MethodBase method)
        {
            if (method == null) return "<null>";
            string parameters;
            try
            {
                parameters = string.Join(",", method.GetParameters().Select(parameter => parameter.ParameterType.Name));
            }
            catch { parameters = "?"; }
            return method.DeclaringType?.FullName + "." + method.Name + "(" + parameters + ")";
        }

        private static MethodInfo GetSainLayoutTypedPrefix(MethodInfo method)
        {
            if (method == null) return null;
            var p = method.GetParameters();
            string prefixName = null;

            // Use Harmony's numeric argument aliases (__0, __1) rather than compiled parameter names.
            // This keeps the patch stable even if a release build changes/strips parameter-name metadata.
            if (string.Equals(method.Name, "Box", StringComparison.Ordinal))
            {
                if (p.Length > 0 && p[0].ParameterType == typeof(GUIContent))
                    prefixName = nameof(BeforeSainArg0Content);
                else if (p.Length > 1 && p[0].ParameterType == typeof(string) && p[1].ParameterType == typeof(string))
                    prefixName = nameof(BeforeSainArg0TextArg1Tooltip);
                else if (p.Length > 0 && p[0].ParameterType == typeof(string))
                    prefixName = nameof(BeforeSainArg0Text);
            }
            else if (string.Equals(method.Name, "Label", StringComparison.Ordinal))
            {
                if (p.Length > 1 && p[0].ParameterType == typeof(Rect) && p[1].ParameterType == typeof(GUIContent))
                    prefixName = nameof(BeforeSainArg1Content);
                else if (p.Length > 1 && p[0].ParameterType == typeof(Rect) && p[1].ParameterType == typeof(string))
                    prefixName = nameof(BeforeSainArg1Text);
                else if (p.Length > 0 && p[0].ParameterType == typeof(GUIContent))
                    prefixName = nameof(BeforeSainArg0Content);
            }
            else if (string.Equals(method.Name, "Button", StringComparison.Ordinal))
            {
                if (p.Length > 0 && p[0].ParameterType == typeof(GUIContent))
                    prefixName = nameof(BeforeSainArg0Content);
            }
            else if (string.Equals(method.Name, "Toggle", StringComparison.Ordinal))
            {
                if (p.Length > 1 && p[1].ParameterType == typeof(GUIContent))
                    prefixName = nameof(BeforeSainToggleArg1Content);
            }

            return prefixName == null
                ? null
                : typeof(SmallUiLiteralHooks).GetMethod(prefixName, BindingFlags.Static | BindingFlags.NonPublic);
        }

        private static string TranslateSainDisplayText(string value)
        {
            if (profiles == null || string.IsNullOrEmpty(value)) return value;
            return profiles.Translate(SainProfileId, Channel, value);
        }

        private static GUIContent TranslateSainContent(GUIContent content, bool preserveText = false)
        {
            if (profiles == null || content == null) return content;

            var sourceText = content.text;
            var sourceTooltip = content.tooltip;
            var translatedText = preserveText ? sourceText : TranslateSainDisplayText(sourceText);
            var translatedTooltip = TranslateSainDisplayText(sourceTooltip);

            if (string.Equals(sourceText, translatedText, StringComparison.Ordinal) &&
                string.Equals(sourceTooltip, translatedTooltip, StringComparison.Ordinal))
                return content;

            // Never mutate SAIN's shared GUIContent instances. Clone only when visible text changes.
            return new GUIContent(content)
            {
                text = translatedText,
                tooltip = translatedTooltip
            };
        }

        private static void BeforeSainArg0Text(ref string __0)
        {
            __0 = TranslateSainDisplayText(__0);
        }

        private static void BeforeSainArg1Text(ref string __1)
        {
            __1 = TranslateSainDisplayText(__1);
        }

        private static void BeforeSainArg0TextArg1Tooltip(ref string __0, ref string __1)
        {
            __0 = TranslateSainDisplayText(__0);
            __1 = TranslateSainDisplayText(__1);
        }

        private static void BeforeSainArg0Content(ref GUIContent __0)
        {
            __0 = TranslateSainContent(__0);
        }

        private static void BeforeSainArg1Content(ref GUIContent __1)
        {
            __1 = TranslateSainContent(__1);
        }

        private static void BeforeSainToggleArg1Content(ref GUIContent __1)
        {
            // selectDefault/selectCustom use Toggle text for preset.Name. Preset names are user/data
            // identifiers and must stay exactly as SAIN supplied them; their descriptions may localize.
            __1 = TranslateSainContent(__1, sainPresetListDepth > 0);
        }

        private static void BeforeSainPresetList()
        {
            sainPresetListDepth++;
        }

        private static void AfterSainPresetList()
        {
            if (sainPresetListDepth > 0) sainPresetListDepth--;
        }

        private static Exception RestoreSainPresetOnException(Exception __exception)
        {
            // Normal calls use the postfix; Harmony skips it when the target throws.
            // Do not let an IMGUI exception keep preset-name protection active globally.
            if (__exception != null) AfterSainPresetList();
            return __exception;
        }

        private static void BeforeSainCreateTopBarOptions(out string __state)
        {
            __state = null;
            if (profiles == null || sainSaveContentField == null || sainGuiContentTextProperty == null) return;
            try
            {
                var content = sainSaveContentField.GetValue(null);
                if (content == null) return;
                __state = sainGuiContentTextProperty.GetValue(content, null) as string;
                var source = string.IsNullOrEmpty(__state) ? "Save All Changes" : __state;
                sainGuiContentTextProperty.SetValue(content,
                    profiles.Translate(SainProfileId, Channel, source), null);
            }
            catch { __state = null; }
        }

        private static void AfterSainCreateTopBarOptions(string __state)
        {
            if (__state == null || sainSaveContentField == null || sainGuiContentTextProperty == null) return;
            try
            {
                var content = sainSaveContentField.GetValue(null);
                if (content != null) sainGuiContentTextProperty.SetValue(content, __state, null);
            }
            catch { }
        }

        private static Exception RestoreSainTopBarOnException(Exception __exception, string __state)
        {
            if (__exception != null) AfterSainCreateTopBarOptions(__state);
            return __exception;
        }

        private static void AfterSainUnsavedValuesString(ref string __result)
        {
            if (string.IsNullOrEmpty(__result) || profiles == null) return;
            // ConfigEditingTracker returns a display-only snapshot. Its dictionary keys are
            // also used for change tracking, so translate only this returned string.
            var translated = profiles.Translate(SainProfileId, Channel, __result);
            var lines = translated.Split('\n');
            for (var i = 1; i < lines.Length; i++)
            {
                var line = lines[i];
                var hasCr = line.EndsWith("\r", StringComparison.Ordinal);
                var content = hasCr ? line.Substring(0, line.Length - 1) : line;
                if (content.Length == 0) continue;
                var colon = content.IndexOf(": ", StringComparison.Ordinal);
                // The source tracker writes "setting name: value" for floats/bools and
                // "setting name" for other types. Leave the value and punctuation alone.
                var englishName = colon >= 0 ? content.Substring(0, colon) : content;
                var koreanName = profiles.Translate(SainProfileId, Channel, englishName);
                if (string.Equals(koreanName, englishName, StringComparison.Ordinal)) continue;
                lines[i] = koreanName + content.Substring(englishName.Length) + (hasCr ? "\r" : string.Empty);
            }
            __result = string.Join("\n", lines);
        }

        private static IEnumerable<CodeInstruction> TranslateSainLiterals(IEnumerable<CodeInstruction> instructions)
        {
            // These methods are exact SAIN 4.5.1 UI methods. Do not decide at patch time whether a
            // literal is translatable; always defer that decision to TranslateRuntime. This prevents
            // a registered transpiler from becoming a permanent no-op because of initialization timing.
            foreach (var instruction in instructions)
            {
                var shouldTranslate = instruction.opcode == OpCodes.Ldstr && instruction.operand is string;
                yield return instruction;
                if (shouldTranslate)
                {
                    yield return new CodeInstruction(OpCodes.Ldstr, SainProfileId);
                    yield return new CodeInstruction(OpCodes.Call, RuntimeTranslator);
                }
            }
        }

        private static bool ContainsSainTranslatableLiteral(MethodBase method)
        {
            return ContainsTranslatableLiteral(method, SainProfileId);
        }

        private static int PatchBossNotifierMarkerText(Assembly assembly)
        {
            var monoType = assembly.GetType("BossNotifier.BossNotifierMono", false);
            var markerInfoType = assembly.GetType("BossNotifier.BossMarkerInfo", false);
            if (monoType == null || markerInfoType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1586", () => "Small UI BossNotifier marker hook skipped: exact types missing");
                return 0;
            }

            MethodInfo[] candidates;
            try
            {
                candidates = monoType.GetMethods(BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                    .Where(method =>
                    {
                        var parameters = method.GetParameters();
                        return string.Equals(method.Name, "UpdateMarkerText", StringComparison.Ordinal) &&
                            method.ReturnType == typeof(void) && parameters.Length == 2 &&
                            parameters[0].ParameterType == markerInfoType &&
                            parameters[1].ParameterType == typeof(float);
                    }).ToArray();
            }
            catch { return 0; }

            if (candidates.Length != 1)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1607", () => "Small UI BossNotifier marker hook skipped: expected one exact UpdateMarkerText target, found " + candidates.Length);
                return 0;
            }

            var infoProperty = markerInfoType.GetProperty("InfoTextMesh", BindingFlags.Instance | BindingFlags.Public);
            var textMeshType = infoProperty?.PropertyType;
            var textProperty = textMeshType?.GetProperty("text", BindingFlags.Instance | BindingFlags.Public);
            if (infoProperty == null || textProperty == null || textProperty.PropertyType != typeof(string) || !textProperty.CanRead || !textProperty.CanWrite)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1616", () => "Small UI BossNotifier marker hook skipped: InfoTextMesh.text contract missing");
                return 0;
            }

            var method = candidates[0];
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
                bossNotifierInfoTextMeshProperty = infoProperty;
                bossNotifierTextProperty = textProperty;
            }

            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(AfterBossNotifierUpdateMarkerText), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate)
                {
                    PatchedMethods.Remove(method);
                    bossNotifierInfoTextMeshProperty = null;
                    bossNotifierTextProperty = null;
                }
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1647", () => "Small UI exact patch skipped: " + assembly.GetName().Name + " :: " +
                    monoType.FullName + "." + method.Name + " - " + ex.Message);
                return 0;
            }
        }

        private static void AfterBossNotifierUpdateMarkerText(object __0)
        {
            if (__0 == null || profiles == null || !LocaleMode.IsKoreanMode()) return;
            try
            {
                var infoText = bossNotifierInfoTextMeshProperty?.GetValue(__0, null);
                if (infoText == null) return;
                var source = bossNotifierTextProperty?.GetValue(infoText, null) as string;
                if (string.IsNullOrEmpty(source)) return;
                var translated = profiles.Translate(BossNotifierProfileId, Channel, source);
                if (!string.Equals(source, translated, StringComparison.Ordinal))
                    bossNotifierTextProperty.SetValue(infoText, translated, null);
            }
            catch { }
        }

        private static int PatchCotiDpadLabels(Assembly assembly)
        {
            var type = assembly.GetType("Coti.Client.CotiDpad", false);
            if (type == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1674", () => "Small UI exact hook skipped: type missing Coti.Client.CotiDpad");
                return 0;
            }

            MethodInfo[] pads;
            MethodInfo[] pairs;
            try
            {
                var methods = type.GetMethods(BindingFlags.Static | BindingFlags.Public | BindingFlags.DeclaredOnly);
                pads = methods.Where(method =>
                {
                    var parameters = method.GetParameters();
                    return string.Equals(method.Name, "Pad", StringComparison.Ordinal) &&
                        parameters.Length == 8 &&
                        parameters.Take(6).All(p => p.ParameterType == typeof(string)) &&
                        parameters.Skip(6).All(p => p.ParameterType == typeof(float)) &&
                        string.Equals(method.ReturnType.FullName, "UnityEngine.Vector2", StringComparison.Ordinal);
                }).ToArray();
                pairs = methods.Where(method =>
                {
                    var parameters = method.GetParameters();
                    return string.Equals(method.Name, "Pair", StringComparison.Ordinal) &&
                        parameters.Length == 7 &&
                        parameters.Take(4).All(p => p.ParameterType == typeof(string)) &&
                        parameters.Skip(4).All(p => p.ParameterType == typeof(float)) &&
                        method.ReturnType == typeof(float);
                }).ToArray();
            }
            catch { return 0; }

            if (pads.Length != 1 || pairs.Length != 1)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1706", () => "Small UI COTI D-pad hook skipped: exact Pad/Pair target missing or ambiguous");
                return 0;
            }

            var patched = 0;
            patched += PatchExactPrefix(assembly, type, pads[0], nameof(BeforeCotiDpadPad));
            patched += PatchExactPrefix(assembly, type, pairs[0], nameof(BeforeCotiDpadPair));
            return patched;
        }

        // WTT-CAG 1.2.0: instance SetText(Text, string) is the final HUD label writer.
        // Do not intercept device mode state, zoom, compass, timers or any renderer controls.
        private static int PatchWttCagHud(Assembly assembly)
        {
            try
            {
                var version = assembly.GetName().Version;
                if (version == null || version.Major != 1 || version.Minor != 2 || version.Build != 0) return 0;
                var type = assembly.GetType("WTT_CAG.Client.Content.Thermals.Fusion.FusionThermalHud", false);
                if (type == null) return 0;
                var method = type.GetMethod("SetText", BindingFlags.Instance | BindingFlags.NonPublic,
                    null, new[] { typeof(UnityEngine.UI.Text), typeof(string) }, null);
                if (method == null || method.IsStatic || method.ReturnType != typeof(void)) return 0;
                return PatchExactPrefix(assembly, type, method, nameof(BeforeWttCagHudText));
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("wtt-cag:hud-install", () => "CAG HUD hook skipped: " + ex.Message);
                return 0;
            }
        }

        private static void BeforeWttCagHudText(UnityEngine.UI.Text __0, ref string __1)
        {
            if (profiles == null || __0 == null || string.IsNullOrEmpty(__1)) return;
            try
            {
                var name = __0.gameObject.name;
                // Restrict each fixed source to the label that receives it in the original Update.
                bool isMode = name == "Mode" && (__1 == "WHITE HOT" || __1 == "BLACK HOT" ||
                    __1 == "OUTLINE" || __1 == "TRACE" || __1 == "EDGE DETECT" || __1 == "I2 ONLY");
                bool isRta = name == "RtaStatus" && (__1 == "RTA LINKED" || __1 == "RTA NO LINK");
                if (!isMode && !isRta) return;
                var translated = profiles.Translate(WttCagProfileId, Channel, __1);
                __1 = WttCagHudText.Prepare(__0, __1, translated);
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("wtt-cag:hud-text", () => "CAG HUD translation skipped: " + ex.Message);
            }
        }

        private static int PatchExactPrefix(Assembly assembly, Type type, MethodInfo method, string prefixName)
        {
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                harmony.Patch(method, prefix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    prefixName, BindingFlags.Static | BindingFlags.NonPublic)) { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1736", () => "Small UI exact patch skipped: " + assembly.GetName().Name + " :: " +
                    type.FullName + "." + method.Name + " - " + ex.Message);
                return 0;
            }
        }

        private static void BeforeCotiDpadPad(ref string __1, ref string __2, ref string __3,
            ref string __4, ref string __5)
        {
            if (profiles == null) return;
            __1 = profiles.Translate(CotiProfileId, CotiDpadChannel, __1);
            __2 = profiles.Translate(CotiProfileId, CotiDpadChannel, __2);
            __3 = profiles.Translate(CotiProfileId, CotiDpadChannel, __3);
            __4 = profiles.Translate(CotiProfileId, CotiDpadChannel, __4);
            __5 = profiles.Translate(CotiProfileId, CotiDpadChannel, __5);
        }

        private static void BeforeCotiDpadPair(ref string __1, ref string __2, ref string __3)
        {
            if (profiles == null) return;
            __1 = profiles.Translate(CotiProfileId, CotiDpadChannel, __1);
            __2 = profiles.Translate(CotiProfileId, CotiDpadChannel, __2);
            __3 = profiles.Translate(CotiProfileId, CotiDpadChannel, __3);
        }

        private static int PatchUnloadAllMagazinesTooltip(Assembly assembly)
        {
            var type = assembly.GetType("UnloadAllMagazines.Patches.UnloadAllMagazinesButtonPatch", false);
            if (type == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1766", () => "Small UI exact hook skipped: type missing UnloadAllMagazines.Patches.UnloadAllMagazinesButtonPatch");
                return 0;
            }

            MethodInfo[] candidates;
            try
            {
                candidates = type.GetMethods(BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                    .Where(m => string.Equals(m.Name, "DescribeAction", StringComparison.Ordinal) &&
                                m.ReturnType == typeof(string) &&
                                m.GetParameters().Length == 0 &&
                                ContainsTranslatableLiteral(m, UnloadAllMagazinesProfileId))
                    .ToArray();
            }
            catch { return 0; }

            if (candidates.Length != 1)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1784", () => "Small UI Unload All Magazines tooltip hook skipped: expected one exact DescribeAction target, found " + candidates.Length);
                return 0;
            }

            var method = candidates[0];
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(AfterUnloadAllMagazinesDescribeAction), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1808", () => "Small UI exact patch skipped: " + assembly.GetName().Name + " :: " +
                    type.FullName + "." + method.Name + " - " + ex.Message);
                return 0;
            }
        }

        private static void AfterUnloadAllMagazinesDescribeAction(ref string __result)
        {
            if (string.IsNullOrEmpty(__result) || profiles == null) return;
            __result = profiles.Translate(UnloadAllMagazinesProfileId, Channel, __result);
        }

        private static int PatchTraumaCoreDeathScreenText(Assembly assembly)
        {
            var patched = 0;

            var presenterType = assembly.GetType(
                "TraumaCore.Features.DeathScreen.HitMarkers.DeathScreenHitMarkerPresenter", false);
            if (presenterType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1828", () => "Small UI TraumaCore death-screen hook skipped: presenter type missing");
            }
            else
            {
                MethodInfo[] woundDescriptions;
                MethodInfo[] markerVisuals;
                try
                {
                    var methods = presenterType.GetMethods(
                        BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
                    woundDescriptions = methods.Where(method =>
                        string.Equals(method.Name, "BuildWoundDescription", StringComparison.Ordinal) &&
                        method.ReturnType == typeof(string) &&
                        method.GetParameters().Length == 4).ToArray();
                    markerVisuals = methods.Where(method =>
                        string.Equals(method.Name, "CreateMarkerVisuals", StringComparison.Ordinal) &&
                        method.ReturnType == typeof(void) &&
                        method.GetParameters().Length == 2).ToArray();
                }
                catch
                {
                    woundDescriptions = Array.Empty<MethodInfo>();
                    markerVisuals = Array.Empty<MethodInfo>();
                }

                if (woundDescriptions.Length == 1)
                    patched += PatchExactPostfix(assembly, presenterType, woundDescriptions[0],
                        nameof(AfterTraumaCoreStringResult));
                else
                    SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1857", () => "Small UI TraumaCore wound-description hook skipped: expected one exact target, found " + woundDescriptions.Length);

                if (markerVisuals.Length == 1)
                    patched += PatchExactPostfix(assembly, presenterType, markerVisuals[0],
                        nameof(AfterTraumaCoreCreateMarkerVisuals));
                else
                    SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1863", () => "Small UI TraumaCore marker-label hook skipped: expected one exact target, found " + markerVisuals.Length);
            }

            var tooltipType = assembly.GetType(
                "TraumaCore.Features.DeathScreen.Tooltips.BleedDamageTooltipBuilder", false);
            if (tooltipType == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1870", () => "Small UI TraumaCore bleed-tooltip hook skipped: tooltip type missing");
            }
            else
            {
                MethodInfo[] tooltipMethods;
                try
                {
                    tooltipMethods = tooltipType.GetMethods(
                            BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                        .Where(method =>
                        {
                            var parameters = method.GetParameters();
                            return string.Equals(method.Name, "TryBuildTooltip", StringComparison.Ordinal) &&
                                method.ReturnType == typeof(bool) &&
                                parameters.Length == 2 &&
                                parameters[1].ParameterType == typeof(string).MakeByRefType();
                        }).ToArray();
                }
                catch { tooltipMethods = Array.Empty<MethodInfo>(); }

                if (tooltipMethods.Length == 1)
                    patched += PatchExactPostfix(assembly, tooltipType, tooltipMethods[0],
                        nameof(AfterTraumaCoreBleedTooltip));
                else
                    SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1894", () => "Small UI TraumaCore bleed-tooltip hook skipped: expected one exact target, found " + tooltipMethods.Length);
            }

            return patched;
        }

        private static int PatchExactPostfix(
            Assembly assembly, Type type, MethodInfo method, string postfixName)
        {
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    postfixName, BindingFlags.Static | BindingFlags.NonPublic)) { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1921", () => "Small UI exact patch skipped: " + assembly.GetName().Name + " :: " +
                    type.FullName + "." + method.Name + " - " + ex.Message);
                return 0;
            }
        }

        private static void AfterTraumaCoreStringResult(ref string __result)
        {
            if (string.IsNullOrEmpty(__result) || profiles == null) return;
            __result = profiles.Translate(TraumaCoreProfileId, Channel, __result);
        }

        private static void AfterTraumaCoreBleedTooltip(bool __result, ref string __1)
        {
            if (!__result || string.IsNullOrEmpty(__1) || profiles == null) return;
            __1 = profiles.Translate(TraumaCoreProfileId, Channel, __1);
        }

        private static void AfterTraumaCoreCreateMarkerVisuals(object __1)
        {
            if (__1 == null || profiles == null) return;

            try
            {
                var markerType = __1.GetType();
                object textTarget = markerType.GetField("Text",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)?.GetValue(__1);
                if (textTarget == null)
                    textTarget = markerType.GetProperty("Text",
                        BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic)?.GetValue(__1, null);
                if (textTarget == null) return;

                var textProperty = textTarget.GetType().GetProperty("text",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (textProperty == null || textProperty.PropertyType != typeof(string) ||
                    !textProperty.CanRead || !textProperty.CanWrite) return;

                var source = textProperty.GetValue(textTarget, null) as string;
                if (string.IsNullOrEmpty(source) ||
                    !profiles.CanTranslate(TraumaCoreProfileId, Channel, source)) return;

                if (!ApplyTextPropertyLabel(
                    textTarget, TraumaCoreProfileId, source, profiles)) return;
                TrackTextPropertyLabel(textTarget, TraumaCoreProfileId, source);
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1968", () => "Small UI TraumaCore marker label kept unchanged: " + ex.Message);
            }
        }

        private static int PatchTraumaCoreWoundLabels(Assembly assembly)
        {
            var type = assembly.GetType("TraumaCore.Features.WoundInspection.WoundInspectionView", false);
            if (type == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:1977", () => "Small UI exact hook skipped: type missing TraumaCore.Features.WoundInspection.WoundInspectionView");
                return 0;
            }

            MethodInfo[] candidates;
            try
            {
                candidates = type.GetMethods(BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                    .Where(method =>
                    {
                        var parameters = method.GetParameters();
                        return string.Equals(method.Name, "CreateLabel", StringComparison.Ordinal) &&
                            string.Equals(method.ReturnType.FullName, "TMPro.TMP_Text", StringComparison.Ordinal) &&
                            parameters.Length == 3 &&
                            string.Equals(parameters[0].ParameterType.FullName, "TMPro.TMP_Text", StringComparison.Ordinal) &&
                            string.Equals(parameters[1].ParameterType.FullName, "UnityEngine.Transform", StringComparison.Ordinal) &&
                            parameters[2].ParameterType == typeof(string);
                    }).ToArray();
            }
            catch { return 0; }

            if (candidates.Length != 1)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:2000", () => "Small UI TraumaCore wound-label hook skipped: expected one exact CreateLabel target, found " + candidates.Length);
                return 0;
            }

            var method = candidates[0];
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(AfterTraumaCoreCreateLabel), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:2024", () => "Small UI exact patch skipped: " + assembly.GetName().Name + " :: " +
                    type.FullName + "." + method.Name + " - " + ex.Message);
                return 0;
            }
        }

        private static void AfterTraumaCoreCreateLabel(object __result, string __2)
        {
            if (__result == null || string.IsNullOrEmpty(__2) || profiles == null ||
                !profiles.CanTranslate(TraumaCoreProfileId, Channel, __2)) return;

            if (!ApplyTextPropertyLabel(__result, TraumaCoreProfileId, __2, profiles)) return;

            TrackTextPropertyLabel(__result, TraumaCoreProfileId, __2);
        }

        private static void TrackTextPropertyLabel(
            object target, string profileId, string source)
        {
            if (target == null || string.IsNullOrEmpty(source)) return;

            lock (Gate)
            {
                if (!enabled) return;
                for (var i = TextPropertyLabels.Count - 1; i >= 0; i--)
                {
                    var existing = TextPropertyLabels[i].Target.Target;
                    if (existing == null)
                    {
                        TextPropertyLabels.RemoveAt(i);
                        continue;
                    }
                    if (ReferenceEquals(existing, target)) return;
                }
                TextPropertyLabels.Add(new TrackedTextPropertyLabel(
                    target, profileId, source));
            }
        }

        private static bool ApplyTextPropertyLabel(
            object target, string profileId, string source, EditableProfiles data)
        {
            try
            {
                var textProperty = target.GetType().GetProperty("text",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (textProperty == null || textProperty.PropertyType != typeof(string) ||
                    !textProperty.CanWrite) return false;

                var text = data.Translate(profileId, Channel, source, LocaleMode.CurrentCulture());
                textProperty.SetValue(target, text, null);
                return true;
            }
            catch { return false; }
        }

        private static int PatchHideoutUiRevamp(Assembly assembly)
        {
            var type = assembly.GetType("tarkin.hideoutuirevamp.UIFactory", false);
            if (type == null)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:2085", () => "Small UI exact hook skipped: type missing tarkin.hideoutuirevamp.UIFactory");
                return 0;
            }

            MethodInfo[] candidates;
            try
            {
                candidates = type.GetMethods(BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.DeclaredOnly)
                    .Where(m => string.Equals(m.Name, "CreateTab", StringComparison.Ordinal) &&
                                string.Equals(m.ReturnType.FullName, "EFT.UI.Tab", StringComparison.Ordinal) &&
                                m.GetParameters().Length == 4 &&
                                string.Equals(m.GetParameters()[0].ParameterType.FullName, "UnityEngine.GameObject", StringComparison.Ordinal) &&
                                string.Equals(m.GetParameters()[1].ParameterType.FullName, "EFT.UI.Tab", StringComparison.Ordinal) &&
                                string.Equals(m.GetParameters()[2].ParameterType.FullName,
                                    "tarkin.hideoutuirevamp.Category", StringComparison.Ordinal))
                    .ToArray();
            }
            catch { return 0; }

            if (candidates.Length != 1)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:2106", () => "Small UI Hideout UI Revamp hook skipped: expected one exact CreateTab target, found " + candidates.Length);
                return 0;
            }

            var method = candidates[0];
            lock (Gate)
            {
                if (!enabled || harmony == null || !PatchedMethods.Add(method)) return 0;
            }

            try
            {
                harmony.Patch(method, postfix: new HarmonyMethod(typeof(SmallUiLiteralHooks).GetMethod(
                    nameof(AfterHideoutUiRevampCreateTab), BindingFlags.Static | BindingFlags.NonPublic))
                    { priority = Priority.Last });
                return 1;
            }
            catch (Exception ex)
            {
                lock (Gate) PatchedMethods.Remove(method);
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:2130", () => "Small UI exact patch skipped: " + assembly.GetName().Name + " :: " +
                    type.FullName + "." + method.Name + " - " + ex.Message);
                return 0;
            }
        }

        private static void AfterHideoutUiRevampCreateTab(object __result, object __2)
        {
            if (__result == null || __2 == null || profiles == null) return;

            try
            {
                var source = __2.ToString().ToUpperInvariant();
                if (!profiles.CanTranslate(HideoutUiRevampProfileId, Channel, source)) return;

                var localizedText = FindLocalizedTextOnTab(__result);
                if (localizedText == null || !ApplyGeneratedLabel(localizedText, source, profiles)) return;

                lock (Gate)
                {
                    if (!enabled) return;
                    for (var i = GeneratedLabels.Count - 1; i >= 0; i--)
                    {
                        var existing = GeneratedLabels[i].Target.Target;
                        if (existing == null)
                        {
                            GeneratedLabels.RemoveAt(i);
                            continue;
                        }
                        if (ReferenceEquals(existing, localizedText)) return;
                    }
                    GeneratedLabels.Add(new TrackedGeneratedLabel(localizedText, source));
                }
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("SmallUiLiteralHooks:2166", () => "Small UI Hideout UI Revamp label kept unchanged: " + ex.Message);
            }
        }

        private static object FindLocalizedTextOnTab(object tab)
        {
            var gameObjectProperty = tab.GetType().GetProperty("gameObject",
                BindingFlags.Instance | BindingFlags.Public);
            var gameObject = gameObjectProperty?.GetValue(tab, null);
            if (gameObject == null) return null;

            var localizedTextType = tab.GetType().Assembly.GetType("EFT.UI.LocalizedText", false);
            if (localizedTextType == null) return null;

            var getComponent = gameObject.GetType().GetMethod("GetComponent",
                BindingFlags.Instance | BindingFlags.Public, null, new[] { typeof(Type) }, null);
            return getComponent?.Invoke(gameObject, new object[] { localizedTextType });
        }

        private static bool ApplyGeneratedLabel(object target, string source, EditableProfiles data)
        {
            try
            {
                var setLabelText = target.GetType().GetMethod("SetLabelText",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic,
                    null, new[] { typeof(string) }, null);
                if (setLabelText == null) return false;

                var culture = LocaleMode.CurrentCulture();
                var text = data.Translate(HideoutUiRevampProfileId, Channel, source, culture);
                setLabelText.Invoke(target, new object[] { text });
                return true;
            }
            catch { return false; }
        }

        private static IEnumerable<CodeInstruction> TranslateSmallUiLiterals(
            IEnumerable<CodeInstruction> instructions, MethodBase __originalMethod)
        {
            var assemblyName = __originalMethod?.DeclaringType?.Assembly?.GetName().Name;
            var target = Targets.FirstOrDefault(t => string.Equals(t.AssemblyName, assemblyName,
                StringComparison.OrdinalIgnoreCase) && profiles?.HasRules(t.ProfileId, Channel) == true &&
                IsInTargetScope(__originalMethod, t));

            if (target == null || profiles == null)
            {
                foreach (var i in instructions) yield return i;
                yield break;
            }

            foreach (var instruction in instructions)
            {
                var shouldTranslate = instruction.opcode == OpCodes.Ldstr &&
                                      instruction.operand is string source &&
                                      profiles.CanTranslate(target.ProfileId, Channel, source) &&
                                      !(string.Equals(target.ProfileId, ArenaProfileId, StringComparison.Ordinal) &&
                                        (source == "Instant" || source == "Free-for-all" || source == "All vs player" ||
                                         source == "Off" || source == "None"));
                yield return instruction;
                if (shouldTranslate)
                {
                    yield return new CodeInstruction(OpCodes.Ldstr, target.ProfileId);
                    yield return new CodeInstruction(OpCodes.Call, RuntimeTranslator);
                }
            }
        }

        private static bool IsInTargetScope(MethodBase method, Target target)
        {
            var type = method?.DeclaringType;
            if (type == null) return false;
            if (string.Equals(type.FullName, target.TypeName, StringComparison.Ordinal)) return true;
            if (!target.IncludeNestedTypes) return false;
            var parent = type.DeclaringType;
            while (parent != null)
            {
                if (string.Equals(parent.FullName, target.TypeName, StringComparison.Ordinal)) return true;
                parent = parent.DeclaringType;
            }
            return false;
        }

        private static string TranslateRuntime(string source, string profileId)
        {
            if (profiles == null || !LocaleMode.IsKoreanMode()) return source;
            return profiles.Translate(profileId, Channel, source);
        }

        internal static bool ContainsTranslatableLiteral(MethodBase method, string profileId, EditableProfiles data = null)
        {
            MethodBody body;
            try { body = method?.GetMethodBody(); }
            catch { return false; }
            var il = body?.GetILAsByteArray();
            if (il == null) return false;

            // Only resolve real ldstr instructions. The decoder advances by each opcode's defined
            // operand width, so arbitrary bytes inside other operands are never treated as string tokens.
            var offset = 0;
            while (offset < il.Length)
            {
                OpCode op;
                var first = il[offset++];
                if (first == 0xfe)
                {
                    if (offset >= il.Length) return false;
                    op = TwoByteOpCodes[il[offset++]];
                }
                else op = OneByteOpCodes[first];

                var operandStart = offset;
                var size = GetOperandSize(op.OperandType, il, operandStart);
                if (size < 0 || operandStart + size > il.Length) return false;
                if (op.OperandType == OperandType.InlineString && size == 4)
                {
                    try
                    {
                        var source = method.Module.ResolveString(BitConverter.ToInt32(il, operandStart));
                        if ((data ?? profiles)?.CanTranslate(profileId, Channel, source) == true) return true;
                    }
                    catch { }
                }
                offset += size;
            }
            return false;
        }

        private static readonly OpCode[] OneByteOpCodes = BuildOneByteOpcodes();
        private static readonly OpCode[] TwoByteOpCodes = BuildTwoByteOpcodes();

        private static OpCode[] BuildOneByteOpcodes()
        {
            var result = new OpCode[0x100];
            foreach (var field in typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static))
            {
                if (field.FieldType != typeof(OpCode)) continue;
                var op = (OpCode)field.GetValue(null);
                var value = unchecked((ushort)op.Value);
                if (value < 0x100) result[value] = op;
            }
            return result;
        }

        private static OpCode[] BuildTwoByteOpcodes()
        {
            var result = new OpCode[0x100];
            foreach (var field in typeof(OpCodes).GetFields(BindingFlags.Public | BindingFlags.Static))
            {
                if (field.FieldType != typeof(OpCode)) continue;
                var op = (OpCode)field.GetValue(null);
                var value = unchecked((ushort)op.Value);
                if ((value & 0xff00) == 0xfe00) result[value & 0xff] = op;
            }
            return result;
        }

        private static int GetOperandSize(OperandType type, byte[] il, int offset)
        {
            switch (type)
            {
                case OperandType.InlineNone: return 0;
                case OperandType.ShortInlineBrTarget:
                case OperandType.ShortInlineI:
                case OperandType.ShortInlineVar: return 1;
                case OperandType.InlineVar: return 2;
                case OperandType.InlineBrTarget:
                case OperandType.InlineField:
                case OperandType.InlineI:
                case OperandType.InlineMethod:
                case OperandType.InlineSig:
                case OperandType.InlineString:
                case OperandType.InlineTok:
                case OperandType.InlineType:
                case OperandType.ShortInlineR: return 4;
                case OperandType.InlineI8:
                case OperandType.InlineR: return 8;
                case OperandType.InlineSwitch:
                    if (offset + 4 > il.Length) return -1;
                    var count = BitConverter.ToInt32(il, offset);
                    if (count < 0 || count > (il.Length - offset - 4) / 4) return -1;
                    return 4 + count * 4;
                default: return -1;
            }
        }
    }
}
