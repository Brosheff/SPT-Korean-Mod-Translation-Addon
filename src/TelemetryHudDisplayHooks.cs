using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Telemetry 1.0.0 draws its cached diagnostic status through one final GUI.Label call.
    // Translate only that displayed GUIContent. Never touch HudBanner's persistent/flash
    // state, priority, timing, capture paths, HTTP results, recorded events or logs.
    internal static class TelemetryHudDisplayHooks
    {
        private const string AssemblyName = "ODT-Telemetry";
        private const string TypeName = "OdtTelemetry.Core.HudBanner";
        private const string ProfileId = "com.odt.telemetry";
        private const string Channel = "small_ui";
        private static readonly BindingFlags MethodFlags = BindingFlags.Static | BindingFlags.NonPublic | BindingFlags.Public;
        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly MethodInfo OriginalLabel = typeof(GUI).GetMethod("Label",
            new[] { typeof(Rect), typeof(GUIContent), typeof(GUIStyle) });
        private static readonly MethodInfo DisplayLabel = typeof(TelemetryHudDisplayHooks)
            .GetMethod(nameof(DrawTranslatedLabel), BindingFlags.Static | BindingFlags.NonPublic);

        private static Harmony owner;
        private static EditableProfiles profiles;
        private static bool enabled;
        private static string lastText;
        private static string lastCulture;
        private static GUIContent cachedContent;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(ProfileId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                enabled = true;
                owner = harmony;
                profiles = data;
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
                owner = null;
                profiles = null;
                Patched.Clear();
                lastText = lastCulture = null;
                cachedContent = null;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("late-load", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal))
                return 0;
            lock (Gate)
            {
                if (!enabled || owner == null || !Patched.Add(assembly)) return 0;
                var type = assembly.GetType(TypeName, false);
                var draw = type?.GetMethod("DrawIfActive", MethodFlags, null, new[] { typeof(bool) }, null);
                if (draw == null || draw.ReturnType != typeof(void) || OriginalLabel == null || DisplayLabel == null)
                {
                    Patched.Remove(assembly);
                    return 0;
                }
                try
                {
                    owner.Patch(draw, transpiler: new HarmonyMethod(typeof(TelemetryHudDisplayHooks), nameof(TranslateDrawLabel)));
                    return 1;
                }
                catch (Exception ex)
                {
                    Patched.Remove(assembly);
                    try { owner.Unpatch(draw, HarmonyPatchType.All, owner.Id); }
                    catch { /* Preserve third-party original when patch installation fails. */ }
                    Warn("install", ex);
                    return 0;
                }
            }
        }

        private static IEnumerable<CodeInstruction> TranslateDrawLabel(IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            var matches = new List<int>();
            for (var i = 0; i < codes.Count; i++)
            {
                if ((codes[i].opcode == OpCodes.Call || codes[i].opcode == OpCodes.Callvirt) &&
                    codes[i].operand is MethodInfo called && called == OriginalLabel)
                    matches.Add(i);
            }
            // A mod update with a different GUI shape must retain the original method.
            if (matches.Count != 1) return codes;
            codes[matches[0]].operand = DisplayLabel;
            codes[matches[0]].opcode = OpCodes.Call;
            return codes;
        }

        private static void DrawTranslatedLabel(Rect rect, GUIContent content, GUIStyle style)
        {
            if (content == null || profiles == null || !LocaleMode.IsKoreanMode() ||
                string.IsNullOrEmpty(content.text) ||
                !content.text.StartsWith("[ODT-Telem] ", StringComparison.Ordinal))
            {
                GUI.Label(rect, content, style);
                return;
            }
            try
            {
                var culture = LocaleMode.CurrentCulture();
                if (!string.Equals(lastText, content.text, StringComparison.Ordinal) ||
                    !string.Equals(lastCulture, culture, StringComparison.Ordinal) || cachedContent == null)
                {
                    lastText = content.text;
                    lastCulture = culture;
                    var translated = profiles.Translate(ProfileId, Channel, content.text, culture);
                    cachedContent = string.Equals(translated, content.text, StringComparison.Ordinal)
                        ? content
                        : new GUIContent(content) { text = translated };
                }
                GUI.Label(rect, cachedContent, style);
            }
            catch (Exception ex)
            {
                Warn("draw", ex);
                GUI.Label(rect, content, style);
            }
        }

        private static void Warn(string key, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("telemetry-hud-" + key,
                () => "Telemetry display-only HUD translation skipped: " + ex.Message);
        }
    }
}
