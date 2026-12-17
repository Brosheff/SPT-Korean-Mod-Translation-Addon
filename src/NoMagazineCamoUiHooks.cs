using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // No Magazine Camo (JoelHauser/CamoPatch, public 1.3.2 source): its magazine
    // panel is a SEPARATE IMGUI window, not part of 7Bpencil's CamoEditor literals.
    // Change display-only GUIContent.Text/tooltip and Describe() return values;
    // never translate per-weapon magazine choice enums, item IDs or saved JSON.
    internal static class NoMagazineCamoUiHooks
    {
        private const string AssemblyName = "NoMagazineCamo.Client";
        private const string TypeName = "NoMagazineCamo.Client.EditorPanel";
        private const string ProfileId = "com.mybutthasarash.nomagazinecamo";
        private const string Channel = "ui_literals";
        private const BindingFlags StaticPrivate = BindingFlags.Static | BindingFlags.NonPublic;

        private static readonly object Gate = new object();
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static bool enabled;
        private static GUIContent[] options;
        private static GUIContent title;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(ProfileId, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                owner = harmony;
                profiles = data;
                enabled = true;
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
                // Restore display text in case the original UI survives this addon.
                SetOriginalText();
                enabled = false;
                owner = null;
                profiles = null;
                options = null;
                title = null;
                Patched.Clear();
            }
        }

        internal static void RefreshLanguage()
        {
            ApplyPanelText();
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("late-load", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || assembly.GetName().Name != AssemblyName) return 0;
            lock (Gate)
            {
                if (!enabled || owner == null || profiles == null || !Patched.Add(assembly)) return 0;
                try
                {
                    var type = assembly.GetType(TypeName, false);
                    var panelDraw = type?.GetMethod("Draw", StaticPrivate);
                    var describe = type?.GetMethod("Describe", StaticPrivate);
                    var array = type?.GetField("Options", StaticPrivate)?.GetValue(null) as GUIContent[];
                    var caption = type?.GetField("Title", StaticPrivate)?.GetValue(null) as GUIContent;

                    // Source 1.3.2: GUI.Window uses a GUIContent title, a GUIContent[2]
                    // toolbar and Draw calls a zero-argument string Describe().
                    // Future layouts fail open instead of changing unrelated UI.
                    if (panelDraw == null || describe == null ||
                        panelDraw.GetParameters().Length != 1 ||
                        panelDraw.GetParameters()[0].ParameterType != typeof(int) ||
                        describe.GetParameters().Length != 0 || describe.ReturnType != typeof(string) ||
                        array == null || array.Length != 2 || caption == null)
                    {
                        Patched.Remove(assembly);
                        return 0;
                    }

                    options = array;
                    title = caption;
                    var typeSelf = typeof(NoMagazineCamoUiHooks);
                    var pre = new HarmonyMethod(typeSelf.GetMethod(nameof(BeforePanelDraw), StaticPrivate));
                    var transpiler = new HarmonyMethod(typeSelf.GetMethod(nameof(TranslateDrawDescription), StaticPrivate));
                    try
                    {
                        // The static GUIContent is set on installation (for the first GUI.Window)
                        // and at each IMGUI Draw. The Draw transpiler localizes only the string
                        // returned by Describe(), not the persisted magazine choice.
                        owner.Patch(panelDraw, prefix: pre, transpiler: transpiler);
                        ApplyPanelText();
                        return 1;
                    }
                    catch (Exception)
                    {
                        try { owner.Unpatch(panelDraw, HarmonyPatchType.All, owner.Id); }
                        catch { /* The main activation is fail-open. */ }
                        options = null;
                        title = null;
                        throw;
                    }
                }
                catch (Exception ex)
                {
                    Patched.Remove(assembly);
                    Warn("hook-install", ex);
                    return 0;
                }
            }
        }

        private static void BeforePanelDraw()
        {
            try { ApplyPanelText(); }
            catch (Exception ex) { Warn("panel-text", ex); }
        }

        // Translate the last display-only return value at its GUI.Label consumer.
        // Do not patch MagazineChoices.For/Resolve/Set, which use persistent enum values.
        // This also avoids relying on a small Describe() method never being JIT-inlined.
        private static IEnumerable<CodeInstruction> TranslateDrawDescription(IEnumerable<CodeInstruction> instructions)
        {
            var codes = instructions.ToList();
            var matches = new List<int>();
            for (var index = 0; index < codes.Count; index++)
            {
                var instruction = codes[index];
                if ((instruction.opcode == OpCodes.Call || instruction.opcode == OpCodes.Callvirt) &&
                    instruction.operand is MethodInfo method && method.Name == "Describe" &&
                    method.ReturnType == typeof(string) && method.DeclaringType?.FullName == TypeName &&
                    method.GetParameters().Length == 0)
                    matches.Add(index);
            }
            if (matches.Count != 1) return codes; // Unknown UI shape: retain original behavior.
            var localize = typeof(NoMagazineCamoUiHooks).GetMethod(nameof(LocalizeDescription), StaticPrivate);
            codes.Insert(matches[0] + 1, new CodeInstruction(OpCodes.Call, localize));
            return codes;
        }

        private static string LocalizeDescription(string value)
        {
            if (value != "Following the F12 setting." && value != "Set on this weapon.")
                return value;
            try { return Translate(value); }
            catch (Exception ex) { Warn("description", ex); return value; }
        }

        private static void ApplyPanelText()
        {
            if (!enabled || profiles == null) return;
            if (options == null || options.Length != 2 || title == null) return;
            title.text = Translate("Magazine");
            UpdateOption(options[0], "Keep clean", "This weapon's magazine is never painted.");
            UpdateOption(options[1], "Stick", "This weapon's camo stays on its magazine through a reload.");
        }

        private static void UpdateOption(GUIContent content, string label, string tooltip)
        {
            if (content == null) return;
            content.text = Translate(label);
            content.tooltip = Translate(tooltip);
        }

        private static string Translate(string source)
        {
            return enabled && profiles != null && LocaleMode.IsKoreanMode()
                ? profiles.Translate(ProfileId, Channel, source)
                : source;
        }

        private static void SetOriginalText()
        {
            if (title != null) title.text = "Magazine";
            if (options == null || options.Length != 2) return;
            if (options[0] != null)
            {
                options[0].text = "Keep clean";
                options[0].tooltip = "This weapon's magazine is never painted.";
            }
            if (options[1] != null)
            {
                options[1].text = "Stick";
                options[1].tooltip = "This weapon's camo stays on its magazine through a reload.";
            }
        }

        private static void Warn(string stage, Exception error)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("no-magazine-camo-" + stage,
                () => "No Magazine Camo UI translation skipped (" + stage + "): " + error.Message);
        }
    }
}
