using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using HarmonyLib;

namespace SPT.ModKoreanAddon
{
    // Icebreaker 1.2.5: translate only the audited panel text, F9 IMGUI display literals,
    // and optional Fika diagnostic toast. Never change plant timing, config values,
    // GUI toggle/slider results, debug logs, networking or animation actions.
    internal static class ManimalIcebreakerDirectUiHooks
    {
        private const string Profile = "Icebreaker";
        private const string Channel = "small_ui";
        private static readonly Version SourceVersion = new Version(1, 2, 5, 0);
        private static readonly HashSet<string> FogLabels = new HashSet<string>(StringComparer.Ordinal)
        {
            "=== CUTSCENE PROFILE — edits only the cutscene look ===",
            "volumetric fog enabled",
            "— shape —",
            "density",
            "noise strength",
            "noise scale (billow size)",
            "height (m)",
            "baseline Y (m)",
            "max fog length (m)",
            "wall ramp width (opaque at max len)",
            "wall darkness (0=black gloom)",
            "void edge sharpness",
            "void blend (bridge gaps)",
            "void DEBUG (paint voids red)",
            "deep obscurance (darken w/ depth)",
            "sky haze",
            "alpha",
            "wind speed",
            "— color —",
            "— perf / misc —",
            "downsampling",
            "weather desaturate (-1 = vanilla)",
            "DUMP to log"
        };
        private static readonly HashSet<Assembly> Patched = new HashSet<Assembly>();
        private static readonly object Gate = new object();
        private static Harmony owner;
        private static EditableProfiles profiles;
        private static bool enabled;

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(Profile, Channel)) return 0;
            lock (Gate)
            {
                if (enabled) return 0;
                owner = patcher;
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
                enabled = false;
                Patched.Clear();
                owner = null;
                profiles = null;
            }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("IcebreakerDirectUi:AssemblyLoad",
                    () => "Icebreaker direct UI translation skipped: " + ex.Message);
            }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null) return 0;
            var name = assembly.GetName();
            var client = string.Equals(name.Name, "ManimalIcebreakerClient", StringComparison.Ordinal);
            var fika = string.Equals(name.Name, "ManimalIcebreakerFika", StringComparison.Ordinal);
            if ((!client && !fika) || !Equals(name.Version, SourceVersion)) return 0;
            lock (Gate)
            {
                if (!enabled || owner == null || profiles == null || Patched.Contains(assembly)) return 0;
                const BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic |
                                           BindingFlags.Instance | BindingFlags.Static | BindingFlags.DeclaredOnly;
                MethodInfo[] methods;
                if (client)
                {
                    var panel = assembly.GetType("Manimal.Icebreaker.PanelRepair", false);
                    var fog = assembly.GetType("Manimal.Icebreaker.FogTuner", false);
                    if (panel == null || fog == null) return 0;
                    var repair = ExactMethod(panel, "BeginRepair", typeof(void), 1, false);
                    var gui = ExactMethod(fog, "OnGUI", typeof(void), 0, false);
                    var window = ExactMethod(fog, "DrawWindow", typeof(void), 1, false);
                    if (repair == null || !string.Equals(repair.GetParameters()[0].ParameterType.Name,
                            "GamePlayerOwner", StringComparison.Ordinal) || gui == null || window == null ||
                        window.GetParameters()[0].ParameterType != typeof(int)) return 0;
                    methods = new[] { repair, gui, window };
                }
                else
                {
                    var toastType = assembly.GetType("Manimal.Icebreaker.Fika.IceBodyDiag", false);
                    var toast = toastType == null ? null : ExactMethod(toastType, "Toast", typeof(void), 1, true);
                    if (toast == null || toast.GetParameters()[0].ParameterType != typeof(string)) return 0;
                    methods = new[] { toast };
                }
                try
                {
                    if (client)
                    {
                        owner.Patch(methods[0], transpiler: Hook(nameof(PanelTranspiler)));
                        owner.Patch(methods[1], transpiler: Hook(nameof(FogWindowTranspiler)));
                        owner.Patch(methods[2], transpiler: Hook(nameof(FogContentsTranspiler)));
                    }
                    else owner.Patch(methods[0], prefix: Hook(nameof(BeforeBodyDiagnosticToast)));
                    Patched.Add(assembly);
                    return methods.Length;
                }
                catch (Exception ex)
                {
                    // Roll back this exact family on partial failure; no upstream method is suppressed.
                    foreach (var method in methods)
                    {
                        try { owner.Unpatch(method, HarmonyPatchType.All, owner.Id); }
                        catch (Exception) { /* Failed rollback is reported; original remains callable. */ }
                    }
                    SPT.EditableTranslations.MinimalLog.WarnOnce("IcebreakerDirectUi:Patch:" + name.Name,
                        () => "Icebreaker display-only hooks not installed: " + ex.Message);
                    return 0;
                }
            }
        }

        private static MethodInfo ExactMethod(Type type, string methodName, Type returnType, int args, bool isStatic)
        {
            const BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic |
                                       BindingFlags.Static | BindingFlags.Instance | BindingFlags.DeclaredOnly;
            var matches = type.GetMethods(flags).Where(m => m.Name == methodName &&
                m.ReturnType == returnType && m.IsStatic == isStatic && m.GetParameters().Length == args).ToArray();
            return matches.Length == 1 ? matches[0] : null;
        }

        private static HarmonyMethod Hook(string name)
        {
            return new HarmonyMethod(typeof(ManimalIcebreakerDirectUiHooks).GetMethod(name,
                BindingFlags.Static | BindingFlags.NonPublic));
        }

        private static IEnumerable<CodeInstruction> PanelTranspiler(IEnumerable<CodeInstruction> input)
        {
            return RewriteLiterals(input, new HashSet<string>(StringComparer.Ordinal)
                { "Repairing objective {0:F1}" }, 1, "PanelRepair.BeginRepair");
        }

        private static IEnumerable<CodeInstruction> FogWindowTranspiler(IEnumerable<CodeInstruction> input)
        {
            return RewriteLiterals(input, new HashSet<string>(StringComparer.Ordinal)
                { "icebreaker fog tuner (F9)" }, 1, "FogTuner.OnGUI");
        }

        private static IEnumerable<CodeInstruction> FogContentsTranspiler(IEnumerable<CodeInstruction> input)
        {
            return RewriteLiterals(input, new HashSet<string>(FogLabels, StringComparer.Ordinal),
                FogLabels.Count, "FogTuner.DrawWindow");
        }

        private static IEnumerable<CodeInstruction> RewriteLiterals(IEnumerable<CodeInstruction> source,
            HashSet<string> allow, int expected, string method)
        {
            var original = source.ToList();
            var matched = original.Where(i => i.opcode == OpCodes.Ldstr && i.operand is string s && allow.Contains(s))
                .Select(i => (string)i.operand).ToArray();
            // Discard the whole rewrite on any changed upstream IL contract.
            if (matched.Length != expected || matched.Distinct(StringComparer.Ordinal).Count() != expected)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("IcebreakerDirectUi:IL:" + method,
                    () => "Icebreaker display-only strings did not match the 1.2.5 contract: " + method);
                return original;
            }
            var translate = typeof(ManimalIcebreakerDirectUiHooks).GetMethod(nameof(TranslateDisplayLiteral),
                BindingFlags.Static | BindingFlags.NonPublic);
            if (translate == null) return original;
            var result = new List<CodeInstruction>(original.Count + expected);
            foreach (var instruction in original)
            {
                result.Add(instruction);
                if (instruction.opcode == OpCodes.Ldstr && instruction.operand is string s && allow.Contains(s))
                    result.Add(new CodeInstruction(OpCodes.Call, translate));
            }
            return result;
        }

        private static string TranslateDisplayLiteral(string source)
        {
            if (string.IsNullOrEmpty(source) || profiles == null) return source;
            try { return profiles.Translate(Profile, Channel, source, LocaleMode.CurrentCulture()); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("IcebreakerDirectUi:Literal",
                    () => "Icebreaker IMGUI source retained: " + ex.Message);
                return source;
            }
        }

        private static void BeforeBodyDiagnosticToast(ref string __0)
        {
            if (string.IsNullOrEmpty(__0) || profiles == null) return;
            // Source method is private, static, one string; this is presentation only.
            if (!(__0 == "BodyDiag: no observed player found" ||
                  (__0.StartsWith("BodyDiag captured '", StringComparison.Ordinal) &&
                   __0.EndsWith("' — in the log", StringComparison.Ordinal)))) return;
            try { __0 = profiles.Translate(Profile, Channel, __0, LocaleMode.Refresh()); }
            catch (Exception ex)
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("IcebreakerDirectUi:Toast",
                    () => "Icebreaker Fika diagnostic text retained: " + ex.Message);
            }
        }
    }
}
