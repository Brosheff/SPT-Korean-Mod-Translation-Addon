using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    // PitFireTeam 1.1.3 returns these known failure reasons through Task<IResult>.
    // Transform only literal operands in PitFireTeam's six owning methods;
    // do not intercept the global FailedResult constructor, EFT repair calls,
    // request/response payloads, conditions, status flags, or result codes.
    // The final EFT UI rendering of IResult.Error still needs in-game verification.
    internal static class PitFireTeamRepairFailureHooks
    {
        private const string AssemblyName = "pitFireTeam";
        private const string ProfileId = "pitfireteam.trader.locale";
        private const string Channel = "small_ui";
        private const string Owner = "pitTeam.Patches.OtherPlayerProfileScreenPatch";
        private static readonly HashSet<string> Reasons = new HashSet<string>(StringComparer.Ordinal)
        {
            "This teammate loadout item cannot be repaired from the editor",
            "This teammate loadout item must remain on teammate equipment to be repaired",
            "The teammate repair response was empty",
            "The teammate trader repair response was empty",
            "Failed to repair teammate loadout item",
            "Loadout editor default equipment was unavailable for save."
        };
        private static EditableProfiles profiles;

        internal static int Enable(Harmony harmony, Assembly[] assemblies, EditableProfiles data)
        {
            if (harmony == null || assemblies == null || data == null ||
                !data.HasRules(ProfileId, Channel)) return 0;

            var assembly = assemblies.FirstOrDefault(item => item != null &&
                string.Equals(item.GetName().Name, AssemblyName, StringComparison.Ordinal));
            var owner = assembly?.GetType(Owner, false);
            var kit = assembly?.GetType("pitTeam.Patches.LoadoutEditorRepairByKitPatch", false);
            var trader = assembly?.GetType("pitTeam.Patches.LoadoutEditorRepairByTraderPatch", false);
            if (owner == null || kit == null || trader == null) return 0;

            var targets = new List<MethodInfo>();
            foreach (var entry in new[]
            {
                new { Type = owner, Name = "RepairLoadoutEditorEquipmentWithKitAsync", Parameters = 2 },
                new { Type = owner, Name = "RepairLoadoutEditorEquipmentWithTraderAsync", Parameters = 3 },
                new { Type = owner, Name = "PrepareLoadoutEditorRepairTargetAsync", Parameters = 2 },
                new { Type = owner, Name = "CommitLoadoutEditorStateBeforeServiceAsync", Parameters = 2 }
            })
            {
                var method = FindUnique(entry.Type, entry.Name, entry.Parameters, false);
                if (method == null) return 0;
                var attribute = method.GetCustomAttributes(typeof(AsyncStateMachineAttribute), false)
                    .OfType<AsyncStateMachineAttribute>().SingleOrDefault();
                var stateMachine = attribute?.StateMachineType;
                var moveNext = stateMachine?.GetMethod("MoveNext",
                    BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                if (moveNext == null || moveNext.ReturnType != typeof(void) ||
                    moveNext.GetParameters().Length != 0) return 0;
                targets.Add(moveNext);
            }
            foreach (var entry in new[] { kit, trader })
            {
                var prefix = FindUnique(entry, "PatchPrefix", 3, true);
                if (prefix == null) return 0;
                targets.Add(prefix);
            }
            // Perform all signature checks before installing any patch.
            profiles = data;
            var transpiler = new HarmonyMethod(typeof(PitFireTeamRepairFailureHooks), nameof(TranslateLiterals));
            foreach (var target in targets)
                harmony.Patch(target, transpiler: transpiler);
            return targets.Count;
        }

        private static MethodInfo FindUnique(Type owner, string name, int parameterCount, bool booleanReturn)
        {
            var matches = owner.GetMethods(BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic)
                .Where(method => string.Equals(method.Name, name, StringComparison.Ordinal)
                    && method.GetParameters().Length == parameterCount
                    && (!booleanReturn || method.ReturnType == typeof(bool))).ToArray();
            return matches.Length == 1 ? matches[0] : null;
        }

        internal static void Disable()
        {
            profiles = null;
        }

        private static IEnumerable<CodeInstruction> TranslateLiterals(IEnumerable<CodeInstruction> instructions)
        {
            var translate = AccessTools.Method(typeof(PitFireTeamRepairFailureHooks), nameof(TranslateLiteral));
            foreach (var instruction in instructions)
            {
                yield return instruction;
                if (instruction.opcode == OpCodes.Ldstr && instruction.operand is string source &&
                    Reasons.Contains(source))
                    yield return new CodeInstruction(OpCodes.Call, translate);
            }
        }

        private static string TranslateLiteral(string source)
        {
            var data = profiles;
            if (data == null || string.IsNullOrEmpty(source) || !Reasons.Contains(source))
                return source;
            try
            {
                var culture = LocaleMode.Refresh();
                if (!LocaleMode.IsKoreanCulture(culture)) return source;
                var translated = data.Translate(ProfileId, Channel, source, culture);
                return string.IsNullOrEmpty(translated) ? source : translated;
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("pit-repair-error-translation", () =>
                    "PitFireTeam repair error translation skipped: " + ex.Message);
                return source;
            }
        }
    }
}
