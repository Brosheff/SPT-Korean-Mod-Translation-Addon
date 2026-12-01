using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using HarmonyLib;
using UnityEngine;
using SPT.EditableTranslations;

namespace SPT.ModKoreanAddon
{
    // Mercy 1.0.0/R007. Translate *only* the GUIContent written by the verified
    // OrderMenu.MenuView Build/Measure/BuildNote paths, before CalcSize/Anchor.
    // Never change OrderKind, Option.Reason, Notify's stored source, key bindings,
    // names, AI state or the game-wide GUI/GUIContent methods.
    internal static class MercyOrderMenuHooks
    {
        private const string AssemblyName = "Mercy";
        private const string PluginGuid = "com.mybutthasarash.mercy";
        private const string PluginVersion = "1.0.0";
        private const string Channel = "small_ui";
        private const BindingFlags Fields = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        private static readonly string[] StyleNames =
            { "_title", "_tag", "_sub", "_row", "_badge", "_reason", "_footer", "_toast", "_hint" };
        private static readonly Dictionary<GUIStyle, object> OriginalFonts = new Dictionary<GUIStyle, object>();
        private static readonly MethodInfo SetText = AccessTools.PropertySetter(typeof(GUIContent), "text");
        private static EditableProfiles profiles;
        private static Harmony owner;
        private static bool enabled;
        private static bool buildOk, measureOk, noteOk;
        private static Type viewType;
        private static WeakReference currentView;
        private static object koreanFont;
        private static bool searchedFont;
        private static object styledView;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(PluginGuid, Channel)) return 0;
            if (enabled) return 0;
            profiles = data;
            owner = harmony;
            enabled = true;
            AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            var count = 0;
            try
            {
                foreach (var a in assemblies ?? Enumerable.Empty<Assembly>())
                    count += PatchAssembly(a);
            }
            catch
            {
                Disable();
                harmony.UnpatchSelf(); // this mod's dedicated Harmony owner only
                throw;
            }
            return count;
        }

        internal static void Disable()
        {
            if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            enabled = false;
            RestoreFonts();
            currentView = null;
            viewType = null;
            koreanFont = null;
            searchedFont = false;
            styledView = null;
            profiles = null;
            owner = null;
        }

        internal static void RefreshLanguage()
        {
            // Mercy caches GUIContent and panel dimensions. Next repaint must
            // rebuild in the selected language, including note and measuring.
            var view = currentView?.Target;
            if (view == null || viewType == null) return;
            try
            {
                SetViewInt(view, "_builtVersion", -1);
                SetViewInt(view, "_builtNote", -1);
                if (!LocaleMode.IsKoreanMode()) RestoreFonts();
                styledView = null;
            }
            catch (Exception ex) { Warn("refresh", ex); }
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex)
            {
                Warn("late-install", ex);
                // A partially patched MenuView must not remain active.
                owner?.UnpatchSelf();
                Disable();
            }
        }

        private static int PatchAssembly(Assembly assembly)
        {
            if (assembly == null || !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal)) return 0;
            var plugin = assembly.GetType("Mercy.MercyPlugin", false);
            var guid = plugin?.GetField("PluginGuid", BindingFlags.Static | BindingFlags.Public);
            var version = plugin?.GetField("PluginVersion", BindingFlags.Static | BindingFlags.Public);
            if (guid == null || version == null || !guid.IsLiteral || !version.IsLiteral ||
                !Equals(guid.GetRawConstantValue(), PluginGuid) || !Equals(version.GetRawConstantValue(), PluginVersion)) return 0;
            var menu = assembly.GetType("Mercy.OrderMenu", false);
            var view = menu?.GetNestedType("MenuView", BindingFlags.NonPublic);
            if (menu == null || view == null) return 0;
            if (viewType == view) return 0;
            var build = Exact(view, "Build", typeof(void), menu);
            var measure = Exact(view, "Measure", typeof(void), menu, typeof(float).MakeByRefType(), typeof(float).MakeByRefType());
            var note = Exact(view, "BuildNote", typeof(void), menu);
            var styles = Exact(view, "EnsureStyles", typeof(void));
            var draw = Exact(view, "Draw", typeof(void), menu);
            if (build == null || measure == null || note == null || styles == null || draw == null || SetText == null)
                throw new MissingMethodException("Mercy 1.0.0 MenuView method or GUIContent setter changed");
            buildOk = measureOk = noteOk = false;
            owner.Patch(build, transpiler: new HarmonyMethod(typeof(MercyOrderMenuHooks), nameof(TranspileBuild)));
            owner.Patch(measure, transpiler: new HarmonyMethod(typeof(MercyOrderMenuHooks), nameof(TranspileMeasure)));
            owner.Patch(note, transpiler: new HarmonyMethod(typeof(MercyOrderMenuHooks), nameof(TranspileNote)));
            if (!buildOk || !measureOk || !noteOk)
                throw new InvalidOperationException("Mercy MenuView GUIContent write shape changed; refusing partial translation");
            owner.Patch(styles, postfix: new HarmonyMethod(typeof(MercyOrderMenuHooks), nameof(AfterStyles)));
            owner.Patch(draw, postfix: new HarmonyMethod(typeof(MercyOrderMenuHooks), nameof(AfterDraw)));
            viewType = view;
            return 5;
        }

        private static MethodInfo Exact(Type type, string name, Type result, params Type[] parameters)
        {
            var method = type.GetMethod(name, Fields, null, parameters, null);
            return method != null && !method.IsStatic && method.ReturnType == result ? method : null;
        }

        // Each array slot matches one *source-verified* GUIContent.text setter
        // in the exact original function. Nickname, shortcut and empty subheading
        // writes are deliberately left untouched (null slots).
        private static IEnumerable<CodeInstruction> TranspileBuild(IEnumerable<CodeInstruction> source)
        {
            return ReplaceWrites(source, new[] { (string)null, nameof(WriteTag), null, null, nameof(WriteHint) }, ref buildOk);
        }
        private static IEnumerable<CodeInstruction> TranspileMeasure(IEnumerable<CodeInstruction> source)
        {
            return ReplaceWrites(source, new[] { nameof(WriteRow), nameof(WriteRow), nameof(WriteFooter), nameof(WriteFooter) }, ref measureOk);
        }
        private static IEnumerable<CodeInstruction> TranspileNote(IEnumerable<CodeInstruction> source)
        {
            return ReplaceWrites(source, new[] { nameof(WriteNote) }, ref noteOk);
        }
        private static IEnumerable<CodeInstruction> ReplaceWrites(IEnumerable<CodeInstruction> source, string[] replacements, ref bool verified)
        {
            var code = source.ToList();
            var sites = code.Select((instruction, i) => new { instruction, i })
                .Where(x => (x.instruction.opcode == OpCodes.Call || x.instruction.opcode == OpCodes.Callvirt) &&
                            Equals(x.instruction.operand, SetText)).Select(x => x.i).ToList();
            verified = sites.Count == replacements.Length &&
                replacements.Where(x => x != null).All(x => AccessTools.Method(typeof(MercyOrderMenuHooks), x) != null);
            if (!verified) return code; // preserve original code on signature/IL drift
            for (var n = 0; n < replacements.Length; n++)
            {
                if (replacements[n] == null) continue;
                // (GUIContent, string) stack is preserved; do not touch branch
                // labels, exception blocks, or original control flow.
                code[sites[n]].opcode = OpCodes.Call;
                code[sites[n]].operand = AccessTools.Method(typeof(MercyOrderMenuHooks), replacements[n]);
            }
            return code;
        }

        private static void WriteTag(GUIContent content, string source) => Write(content, source);
        private static void WriteHint(GUIContent content, string source) => Write(content, source);
        private static void WriteRow(GUIContent content, string source) => Write(content, source);
        private static void WriteNote(GUIContent content, string source)
        {
            if (content == null) return;
            string translated = Translate(source);
            // ScenarioUi.Launch/Act and Scenarios.Cleanup also post through this
            // same toast. Only when the ordinary Mercy order rules do not match
            // do we use the scenario display dictionary, without changing the
            // original _note or the logging/launch result.
            if (source != null && translated == source && LocaleMode.IsKoreanMode() && profiles != null &&
                profiles.HasRules(PluginGuid, "scenario_ui"))
            {
                try
                {
                    translated = MercyScenarioDisplayText.Notification(source,
                        v => profiles.Translate(PluginGuid, "scenario_ui", v) ?? v);
                }
                catch (Exception ex) { Warn("scenario-toast", ex); translated = source; }
            }
            content.text = translated;
        }
        private static void WriteFooter(GUIContent content, string source)
        {
            if (content == null) return;
            // Footer("<command>: <reason>") combines two *already audited*
            // source fragments. Resolve both only for the exact English parts;
            // never mutate Option.Reason, Label or the stored footer source.
            if (LocaleMode.IsKoreanMode() && source != null)
            {
                var colon = source.IndexOf(": ", StringComparison.Ordinal);
                if (colon > 0)
                {
                    var command = source.Substring(0, colon);
                    var reason = source.Substring(colon + 2);
                    var left = Translate(command);
                    var right = Translate(reason);
                    if (left != command || right != reason)
                    {
                        content.text = left + ": " + right;
                        return;
                    }
                }
            }
            Write(content, source);
        }
        private static void Write(GUIContent content, string source)
        {
            if (content != null) content.text = Translate(source);
        }
        private static string Translate(string source)
        {
            if (source == null || !LocaleMode.IsKoreanMode() || profiles == null) return source;
            try { return profiles.Translate(PluginGuid, Channel, source) ?? source; }
            catch (Exception ex) { Warn("translate", ex); return source; }
        }

        // The upstream DrawMenu expiry check compares English _footerMsg to
        // GUIContent.text. After translating that content the comparison is
        // necessarily false; invalidate once while the translated footer is
        // still visible, so the original hint is restored on the next repaint.
        private static void AfterDraw(object __instance, object __0)
        {
            if (!enabled || __instance == null || __0 == null) return;
            if (currentView == null || !ReferenceEquals(currentView.Target, __instance)) currentView = new WeakReference(__instance);
            try
            {
                var msg = __0.GetType().GetField("_footerMsg", Fields)?.GetValue(__0) as string;
                if (string.IsNullOrEmpty(msg)) return;
                var until = __0.GetType().GetField("_footerUntil", Fields)?.GetValue(__0);
                if (!(until is float t) || Time.realtimeSinceStartup < t) return;
                var footer = viewType?.GetField("_footerC", Fields)?.GetValue(__instance) as GUIContent;
                if (footer == null || !string.Equals(footer.text, TranslateFooterForComparison(msg), StringComparison.Ordinal)) return;
                SetViewInt(__instance, "_builtVersion", -1);
            }
            catch (Exception ex) { Warn("footer-expiry", ex); }
        }
        private static string TranslateFooterForComparison(string source)
        {
            if (source == null || !LocaleMode.IsKoreanMode()) return source;
            var colon = source.IndexOf(": ", StringComparison.Ordinal);
            if (colon > 0)
            {
                var left = source.Substring(0, colon);
                var right = source.Substring(colon + 2);
                var a = Translate(left); var b = Translate(right);
                if (a != left || b != right) return a + ": " + b;
            }
            return Translate(source);
        }
        private static void SetViewInt(object view, string name, int value)
        {
            viewType?.GetField(name, Fields)?.SetValue(view, value);
        }

        // Only Mercy's privately allocated GUIStyles are touched; all source
        // styles, sizes, colors and input handlers remain intact. The fallback
        // is optional and is released/restored when English mode is selected.
        private static void AfterStyles(object __instance)
        {
            if (!enabled || __instance == null) return;
            if (currentView == null || !ReferenceEquals(currentView.Target, __instance)) currentView = new WeakReference(__instance);
            if (!LocaleMode.IsKoreanMode()) { if (styledView != null) RestoreFonts(); styledView = null; return; }
            if (ReferenceEquals(styledView, __instance)) return;
            try
            {
                if (!searchedFont)
                {
                    searchedFont = true;
                    var candidates = new List<string> { "Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "NanumGothic", "Noto Sans KR" };
                    foreach (var name in ImguiFontCompat.InstalledFontNames())
                        if (name.IndexOf("Gothic", StringComparison.OrdinalIgnoreCase) >= 0 ||
                            name.IndexOf("Hangul", StringComparison.OrdinalIgnoreCase) >= 0 ||
                            name.IndexOf("Korean", StringComparison.OrdinalIgnoreCase) >= 0)
                            candidates.Add(name);
                    foreach (var name in candidates.Distinct(StringComparer.OrdinalIgnoreCase))
                    {
                        koreanFont = ImguiFontCompat.CreateOSFont(name, 18, persist: true);
                        if (koreanFont != null) break;
                    }
                    if (koreanFont == null)
                        MinimalLog.WarnOnce("mercy-r007-font", () => "Mercy order menu Korean glyph font not found; text may be missing until a Korean-capable OS font is installed.");
                }
                foreach (var fieldName in StyleNames)
                {
                    var style = viewType?.GetField(fieldName, Fields)?.GetValue(__instance) as GUIStyle;
                    if (style == null) continue;
                    if (!OriginalFonts.ContainsKey(style)) OriginalFonts.Add(style, ImguiFontCompat.GetStyleFont(style));
                    var original = OriginalFonts[style];
                    if (ImguiFontCompat.HasKoreanGlyphs(original)) continue;
                    if (koreanFont != null) ImguiFontCompat.SetStyleFont(style, koreanFont);
                }
                styledView = __instance;
            }
            catch (Exception ex) { Warn("font", ex); }
        }
        private static void RestoreFonts()
        {
            foreach (var entry in OriginalFonts)
            {
                try { ImguiFontCompat.SetStyleFont(entry.Key, entry.Value); }
                catch (Exception) { /* disappearing Unity object */ }
            }
            OriginalFonts.Clear();
        }
        private static void Warn(string stage, Exception ex)
        {
            MinimalLog.WarnOnce("mercy-r007-" + stage, () => "Mercy order menu translation skipped (" + stage + "): " + ex.Message);
        }
    }
}
