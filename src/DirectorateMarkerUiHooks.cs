using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using BepInEx.Bootstrap;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Black Division: Directorate 0.14.0 Marker. The gameplay transfer's Entry.Label is
    // an on-screen caption only; zone/quest IDs, timing and item transactions are untouched.
    // Only the verified Marker assembly and its exact methods are patched.
    internal static class DirectorateMarkerUiHooks
    {
        private const string Guid = "com.dark.bd.directorate";
        private const string Profile = "com.dark.bd.directorate";
        private const string Channel = "small_ui";
        private const string SourceLabel = "Transfer data";
        private const string KoreanLabel = "자료 전송";
        private const string MovingWarning = "You cannot do this while moving.";
        private static EditableProfiles profiles;
        private static MethodInfo trackerGet;

        internal static int Enable(Harmony harmony, Assembly[] assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(Profile, Channel)) return 0;
            if (!Chainloader.PluginInfos.TryGetValue(Guid, out var pluginInfo) || pluginInfo?.Instance == null)
                return 0;

            var assembly = pluginInfo.Instance.GetType().Assembly;
            if (!assemblies.Contains(assembly)) return 0;
            const BindingFlags flags = BindingFlags.Static | BindingFlags.Instance |
                                       BindingFlags.Public | BindingFlags.NonPublic;
            var marker = assembly.GetType("BlackDivision.Directorate.Marker.Plugin", false);
            var trigger = assembly.GetType("BlackDivision.Directorate.Marker.TransferTrigger", false);
            var tracker = assembly.GetType("BlackDivision.Directorate.Marker.TransferTracker", false);
            var show = assembly.GetType("BlackDivision.Directorate.Marker.ShowTransfer", false);
            if (marker == null || trigger == null || tracker == null || show == null)
                throw new MissingMemberException("Directorate 0.14.0 Marker display types changed");

            var configure = trigger.GetMethods(flags).Single(m => m.Name == "Configure" &&
                m.GetParameters().Length == 1 && m.ReturnType == typeof(void));
            var showPrefix = show.GetMethods(flags).Single(m => m.Name == "Prefix" && m.IsStatic &&
                m.ReturnType == typeof(bool) && m.GetParameters().Length == 1);
            var begin = show.GetMethods(flags).Single(m => m.Name == "Begin" && m.IsStatic &&
                m.ReturnType == typeof(void) && m.GetParameters().Length == 2);
            trackerGet = tracker.GetMethods(flags).Single(m => m.Name == "Get" && m.IsStatic &&
                m.GetParameters().Length == 1);

            // The three Action buttons use the closure created by Plugin.Button, not the
            // default ConfigurationManager field renderer. Patch only that closure's Button call.
            var drawer = marker.GetNestedTypes(BindingFlags.Public | BindingFlags.NonPublic)
                .SelectMany(t => t.GetMethods(flags))
                .Where(m => m.Name.StartsWith("<Button>b__", StringComparison.Ordinal) &&
                            m.ReturnType == typeof(void) && m.GetParameters().Length == 1)
                .ToArray();
            if (drawer.Length != 1)
                throw new MissingMemberException("Directorate 0.14.0 Button CustomDrawer changed");

            profiles = data;
            harmony.Patch(configure, postfix: Hook(nameof(AfterConfigure)));
            harmony.Patch(showPrefix, prefix: Hook(nameof(BeforeInteraction)));
            harmony.Patch(begin, prefix: Hook(nameof(BeforeBegin)),
                transpiler: Hook(nameof(TranslateMovingWarningCall)));
            harmony.Patch(drawer[0], transpiler: Hook(nameof(TranslateButtonCall)));
            return 4;
        }

        internal static void Disable()
        {
            profiles = null;
            trackerGet = null;
        }

        private static HarmonyMethod Hook(string name) => new HarmonyMethod(typeof(DirectorateMarkerUiHooks)
            .GetMethod(name, BindingFlags.NonPublic | BindingFlags.Static));

        private static void AfterConfigure(object __instance)
        {
            RefreshTrigger(__instance);
        }

        private static void BeforeInteraction(object __0)
        {
            if (trackerGet == null || __0 == null) return;
            try
            {
                var type = __0.GetType();
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                var player = type.GetProperty("Player", flags)?.GetValue(__0, null)
                    ?? type.GetField("Player", flags)?.GetValue(__0);
                if (player == null) return;
                RefreshTrigger(trackerGet.Invoke(null, new[] { player }));
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("DirectorateMarker:interactions",
                    () => "Directorate interaction label kept unchanged: " + ex.Message);
            }
        }

        private static void BeforeBegin(object __1)
        {
            RefreshTrigger(__1);
        }

        private static void RefreshTrigger(object trigger)
        {
            if (profiles == null || trigger == null) return;
            try
            {
                const BindingFlags flags = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
                var field = trigger.GetType().GetField("Entry", flags);
                var entry = field?.GetValue(trigger);
                var label = entry?.GetType().GetField("Label", flags);
                if (label == null || label.FieldType != typeof(string)) return;
                var current = label.GetValue(entry) as string;
                // One exact upstream transfer caption; leave every other label unchanged.
                if (!string.IsNullOrWhiteSpace(current) && current != SourceLabel && current != KoreanLabel)
                    return;
                var selected = profiles.Translate(Profile, Channel, SourceLabel, LocaleMode.Refresh());
                label.SetValue(entry, selected ?? SourceLabel);
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("DirectorateMarker:transfer",
                    () => "Directorate transfer caption kept unchanged: " + ex.Message);
            }
        }

        // Marker calls DisplaySingletonWarningNotification, which the generic DisplayHooks
        // does not patch. Translate only the warning literal passed from ShowTransfer.Begin;
        // preserve the original method call, duration and transfer/gameplay control flow.
        private static string TranslateMovingWarning(string source)
        {
            if (profiles == null || source != MovingWarning) return source;
            try
            {
                return profiles.Translate(Profile, "notifications", source, LocaleMode.Refresh()) ?? source;
            }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("DirectorateMarker:moving-warning",
                    () => "Directorate warning text kept unchanged: " + ex.Message);
                return source;
            }
        }

        private static IEnumerable<CodeInstruction> TranslateMovingWarningCall(IEnumerable<CodeInstruction> instructions)
        {
            var list = instructions.ToList();
            var warning = list.Where(x => x.opcode == OpCodes.Ldstr &&
                string.Equals(x.operand as string, MovingWarning, StringComparison.Ordinal)).ToList();
            if (warning.Count != 1)
                throw new MissingMemberException("Directorate movement warning literal changed");

            var translate = typeof(DirectorateMarkerUiHooks).GetMethod(nameof(TranslateMovingWarning),
                BindingFlags.NonPublic | BindingFlags.Static);
            for (var i = 0; i < list.Count; i++)
            {
                yield return list[i];
                if (ReferenceEquals(list[i], warning[0]))
                    yield return new CodeInstruction(OpCodes.Call, translate);
            }
        }

        private static bool DrawTranslatedButton(string label, GUILayoutOption[] options)
        {
            if (profiles != null && label != null)
            {
                try { label = profiles.Translate(Profile, Channel, label, LocaleMode.Refresh()); }
                catch (Exception ex)
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("DirectorateMarker:button",
                        () => "Directorate F12 button label kept unchanged: " + ex.Message);
                }
            }
            return GUILayout.Button(label, options);
        }

        private static IEnumerable<CodeInstruction> TranslateButtonCall(IEnumerable<CodeInstruction> instructions)
        {
            var source = typeof(GUILayout).GetMethod(nameof(GUILayout.Button),
                new[] { typeof(string), typeof(GUILayoutOption[]) });
            var replacement = typeof(DirectorateMarkerUiHooks).GetMethod(nameof(DrawTranslatedButton),
                BindingFlags.NonPublic | BindingFlags.Static);
            var list = instructions.ToList();
            var matched = list.Count(x => (x.opcode == OpCodes.Call || x.opcode == OpCodes.Callvirt)
                                          && Equals(x.operand, source));
            if (matched != 1)
                throw new MissingMethodException("Directorate Button drawer's single GUILayout.Button call changed");
            foreach (var instruction in list)
            {
                if ((instruction.opcode == OpCodes.Call || instruction.opcode == OpCodes.Callvirt)
                    && Equals(instruction.operand, source))
                {
                    instruction.opcode = OpCodes.Call;
                    instruction.operand = replacement;
                }
            }
            return list;
        }
    }
}
