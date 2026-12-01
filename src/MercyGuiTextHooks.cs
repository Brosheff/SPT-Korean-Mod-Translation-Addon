using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Text;
using System.Text.RegularExpressions;
using HarmonyLib;
using SPT.EditableTranslations;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Mercy 1.0.0 R010: only Mercy's own debug GUI consumers. No global GUI
    // interception, no source SurrenderState/Kneel/Presence changes and no log
    // rewriting. A BigBrain BuildDebugText append is changed only in its portion.
    internal static class MercyGuiTextHooks
    {
        private const string AssemblyName = "Mercy";
        private const string PluginGuid = "com.mybutthasarash.mercy";
        private const string PluginVersion = "1.0.0";
        private const string Channel = "mercy_debug_ui";
        private const BindingFlags Instance = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        private const BindingFlags Static = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        private static readonly MethodInfo BoxMethod = typeof(GUI).GetMethod("Box", Static, null,
            new[] { typeof(Rect), typeof(string), typeof(GUIStyle) }, null);
        private static readonly MethodInfo LabelMethod = typeof(GUI).GetMethod("Label", Static, null,
            new[] { typeof(Rect), typeof(string), typeof(GUIStyle) }, null);
        private static readonly Regex DebugState = new Regex(
            @"^(?<head>(?:\[scenario\] )?.*?: )(?<phase>HandsUp|Retreating|Regrouping|Recovering|PickingUp|Hiding|Rearmed|Released)(?<asleep> \(asleep\))?(?<mid>, order )(?<order>None|Follow|Kneel|StepBack)(?<rest>, nerve .*)$",
            RegexOptions.CultureInvariant);
        private static readonly Regex BrainState = new Regex(
            @"(?<prefix>Mercy: )(?<phase>HandsUp|Retreating|Regrouping|Recovering|PickingUp|Hiding|Rearmed|Released)(?<middle>, order )(?<order>None|Follow|Kneel|StepBack)(?<suffix>, arms )",
            RegexOptions.CultureInvariant);
        private sealed class OriginalStyle
        {
            internal object Font;
            internal bool Wrap;
        }
        private static readonly Dictionary<GUIStyle, OriginalStyle> ChangedStyles = new Dictionary<GUIStyle, OriginalStyle>();
        private static object koreanFont;
        private static bool searchedFont;
        private static bool enabled;
        private static bool runtimeRewriteOk, markRewriteOk;
        private static EditableProfiles profiles;
        private static Harmony owner;
        private static Type runtimeGuiType;
        private static Type kneelType;
        private static Type surrenderLayerType;

        internal static int Enable(Harmony harmony, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (harmony == null || data == null || !data.HasRules(PluginGuid, Channel) || enabled) return 0;
            enabled = true;
            owner = harmony;
            profiles = data;
            AppDomain.CurrentDomain.AssemblyLoad += AssemblyLoaded;
            int count = 0;
            try
            {
                foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>()) count += PatchAssembly(assembly);
            }
            catch
            {
                harmony.UnpatchSelf();
                Disable();
                throw;
            }
            return count;
        }

        internal static void Disable()
        {
            if (enabled) AppDomain.CurrentDomain.AssemblyLoad -= AssemblyLoaded;
            enabled = false;
            RestoreStyles();
            if (koreanFont is UnityEngine.Object font) UnityEngine.Object.Destroy(font);
            koreanFont = null;
            searchedFont = false;
            runtimeGuiType = null;
            kneelType = null;
            surrenderLayerType = null;
            profiles = null;
            owner = null;
        }

        internal static void RefreshLanguage()
        {
            // The debug panel builds fresh source English on every repaint;
            // existing style fonts must be restored immediately in English.
            if (!LocaleMode.IsKoreanMode()) RestoreStyles();
        }

        private static void AssemblyLoaded(object sender, AssemblyLoadEventArgs args)
        {
            try { PatchAssembly(args.LoadedAssembly); }
            catch (Exception ex)
            {
                Warn("late-install", ex);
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
            var gui = assembly.GetType("Mercy.RuntimeGui", false);
            var kneel = assembly.GetType("Mercy.Kneel", false);
            var layer = assembly.GetType("Mercy.SurrenderLayer", false);
            if (gui == null || kneel == null || layer == null) throw new MissingMemberException("Mercy debug UI types changed");
            if (runtimeGuiType == gui) return 0;
            var draw = gui.GetMethod("Draw", Instance, null, Type.EmptyTypes, null);
            var mark = kneel.GetMethod("Mark", Static, null, new[] { typeof(Camera), typeof(Vector3), typeof(string) }, null);
            var brain = layer.GetMethod("BuildDebugText", Instance, null, new[] { typeof(StringBuilder) }, null);
            if (draw == null || draw.ReturnType != typeof(void) || mark == null || mark.ReturnType != typeof(void) ||
                brain == null || brain.ReturnType != typeof(void) || BoxMethod == null || LabelMethod == null)
                throw new MissingMemberException("Mercy 1.0.0 debug draw signatures changed");
            runtimeRewriteOk = false;
            markRewriteOk = false;
            owner.Patch(draw, transpiler: new HarmonyMethod(typeof(MercyGuiTextHooks), nameof(TranspileRuntime)));
            owner.Patch(mark, transpiler: new HarmonyMethod(typeof(MercyGuiTextHooks), nameof(TranspileMark)));
            if (!runtimeRewriteOk || !markRewriteOk)
                throw new InvalidOperationException("Mercy debug UI draw call count changed; refusing partial hooks");
            // BigBrain only consumes the text appended by this override; preserve
            // the pre-existing StringBuilder and all SurrenderState fields.
            owner.Patch(brain,
                prefix: new HarmonyMethod(typeof(MercyGuiTextHooks), nameof(BeforeBrainText)),
                postfix: new HarmonyMethod(typeof(MercyGuiTextHooks), nameof(AfterBrainText)));
            runtimeGuiType = gui;
            kneelType = kneel;
            surrenderLayerType = layer;
            return 3;
        }

        private static IEnumerable<CodeInstruction> TranspileRuntime(IEnumerable<CodeInstruction> source)
        {
            return ReplaceGuiCall(source, BoxMethod, nameof(DrawRuntimeBox), ref runtimeRewriteOk);
        }
        private static IEnumerable<CodeInstruction> TranspileMark(IEnumerable<CodeInstruction> source)
        {
            return ReplaceGuiCall(source, LabelMethod, nameof(DrawKneelMark), ref markRewriteOk);
        }
        private static IEnumerable<CodeInstruction> ReplaceGuiCall(IEnumerable<CodeInstruction> source,
            MethodInfo target, string replacement, ref bool verified)
        {
            var list = source.ToList();
            var sites = list.Select((instruction, i) => new { instruction, i })
                .Where(x => (x.instruction.opcode == OpCodes.Call || x.instruction.opcode == OpCodes.Callvirt) &&
                            Equals(x.instruction.operand, target)).Select(x => x.i).ToArray();
            var writer = AccessTools.Method(typeof(MercyGuiTextHooks), replacement);
            verified = sites.Length == 1 && writer != null;
            if (!verified) return list;
            // Both signatures are precisely (Rect, string, GUIStyle) => void;
            // retain the original evaluation stack, branch labels and EH blocks.
            list[sites[0]].opcode = OpCodes.Call;
            list[sites[0]].operand = writer;
            return list;
        }

        private static void DrawRuntimeBox(Rect rect, string source, GUIStyle style)
        {
            string localized = LocalizeRuntime(source);
            EnsureStyleFont(style, wrap: true);
            if (!string.Equals(localized, source, StringComparison.Ordinal) && style != null)
            {
                // Mercy's original fixed-height box is too short if CJK wraps.
                float needed = style.CalcHeight(new GUIContent(localized), Math.Max(1f, rect.width));
                if (needed > rect.height) rect.height = Math.Min(needed + 6f, Math.Max(rect.height, Screen.height - rect.y - 8f));
            }
            GUI.Box(rect, localized, style);
        }

        private static void DrawKneelMark(Rect rect, string source, GUIStyle style)
        {
            // K/F/H are symbolic knee/foot/hand markers, not English prose.
            string localized = source == "kneel spot" ? Translate("kneel spot") :
                source == "fade" ? Translate("fade") : LocalizeKneel(source);
            EnsureStyleFont(style, wrap: false);
            GUI.Label(rect, localized, style);
        }

        // ScenarioUi uses one private style shared by its menu and overlay.
        // Called only from its exact Draw(Rect,string) hook in R009.
        internal static void EnsureScenarioFont(GUIStyle style)
        {
            EnsureStyleFont(style, wrap: false);
        }

        private static void EnsureStyleFont(GUIStyle style, bool wrap)
        {
            if (!enabled || style == null) return;
            if (!LocaleMode.IsKoreanMode()) { RestoreStyle(style); return; }
            try
            {
                if (!ChangedStyles.ContainsKey(style)) ChangedStyles.Add(style, new OriginalStyle
                {
                    Font = ImguiFontCompat.GetStyleFont(style), Wrap = style.wordWrap
                });
                if (wrap) style.wordWrap = true;
                if (ImguiFontCompat.HasKoreanGlyphs(ImguiFontCompat.GetStyleFont(style))) return;
                if (!searchedFont)
                {
                    searchedFont = true;
                    var choices = new List<string> { "Malgun Gothic", "맑은 고딕", "Noto Sans CJK KR", "NanumGothic", "Noto Sans KR" };
                    foreach (var name in ImguiFontCompat.InstalledFontNames())
                        if (name.IndexOf("Gothic", StringComparison.OrdinalIgnoreCase) >= 0 ||
                            name.IndexOf("Korean", StringComparison.OrdinalIgnoreCase) >= 0 ||
                            name.IndexOf("Hangul", StringComparison.OrdinalIgnoreCase) >= 0)
                            choices.Add(name);
                    foreach (var name in choices.Distinct(StringComparer.OrdinalIgnoreCase))
                    {
                        koreanFont = ImguiFontCompat.CreateOSFont(name, 18, persist: true);
                        if (koreanFont != null) break;
                    }
                    if (koreanFont == null)
                        MinimalLog.WarnOnce("mercy-r010-font-missing", () => "Mercy debug/scenario Korean font not found; Korean glyph rendering unverified.");
                }
                if (koreanFont != null) ImguiFontCompat.SetStyleFont(style, koreanFont);
            }
            catch (Exception ex) { Warn("font", ex); }
        }

        private static void RestoreStyle(GUIStyle style)
        {
            if (style == null || !ChangedStyles.TryGetValue(style, out var old)) return;
            try { ImguiFontCompat.SetStyleFont(style, old.Font); style.wordWrap = old.Wrap; }
            catch (Exception) { /* destroyed Unity GUIStyle */ }
            ChangedStyles.Remove(style);
        }
        private static void RestoreStyles()
        {
            foreach (var style in ChangedStyles.Keys.ToArray()) RestoreStyle(style);
        }

        private static string Translate(string input)
        {
            if (input == null || !enabled || profiles == null || !LocaleMode.IsKoreanMode()) return input;
            try { return profiles.Translate(PluginGuid, Channel, input) ?? input; }
            catch (Exception ex) { Warn("translate", ex); return input; }
        }
        private static string LocalizeRuntime(string original)
        {
            if (string.IsNullOrEmpty(original) || !enabled || !LocaleMode.IsKoreanMode() ||
                !original.StartsWith("Mercy\n", StringComparison.Ordinal)) return original;
            try
            {
                var lines = original.Split('\n');
                for (int i = 1; i < lines.Length; i++)
                {
                    string line = lines[i];
                    var match = DebugState.Match(line);
                    if (!match.Success) continue; // names/unknown states remain untouched
                    string phase = Translate(match.Groups["phase"].Value);
                    string asleep = Translate(match.Groups["asleep"].Value);
                    string order = Translate(match.Groups["order"].Value);
                    string tail = match.Groups["rest"].Value;
                    foreach (var prefix in new[] { ", nerve ", ", arms ", ", going for ", ", opening: ", ", complying ",
                        ", gesture pending", ", to say ", ", glances: ", " (asleep)", "[scenario] " })
                        tail = tail.Replace(prefix, Translate(prefix));
                    // Status values originate in fixed Mercy enum/profile lists;
                    // never inspect or alter the nickname or translated weapon name.
                    foreach (var gesture in new[] { "Wiggle", "Defiant" })
                        tail = tail.Replace(", " + gesture, ", " + Translate(gesture));
                    foreach (var demeanor in new[] { "resigned", "frightened", "cautious", "defiant" })
                        tail = tail.Replace(", " + demeanor, ", " + Translate(demeanor));
                    foreach (var look in new[] { "Captor", "Weapon", "Threat", "Squad", "Escape", "Down" })
                        tail = tail.Replace(Translate(", glances: ") + look,
                            Translate(", glances: ") + Translate(look));
                    foreach (var voice in new[] { "Surrender", "Acknowledge", "Refuse", "Break", "Hurt", "Plead",
                        "Threatened", "Approached", "Released", "Idle", "Defiant" })
                        tail = tail.Replace(Translate(", to say ") + voice,
                            Translate(", to say ") + Translate(voice));
                    tail = LocalizeOpening(tail);
                    tail = LocalizeKneelWithin(tail);
                    lines[i] = match.Groups["head"].Value.Replace("[scenario] ", Translate("[scenario] ")) +
                        phase + asleep + Translate(match.Groups["mid"].Value) + order + tail;
                }
                return string.Join("\n", lines);
            }
            catch (Exception ex) { Warn("runtime-text", ex); return original; }
        }
        // Translate only original Decisions.CoveredBy opening explanations,
        // never prisoner nicknames, weapon names or log data.
        private static string LocalizeOpening(string text)
        {
            var literal = new[]
            {
                "his captor can't see him", "he can't see you", "he hears his captor reload",
                "he hears you reload", "his captor fires at someone else, behind him",
                "you fire at someone else, behind him", "his captor runs off behind him",
                "you run off behind him", "he hears his captor switch weapons",
                "his captor's gun isn't up", "your gun isn't up", "you're in your inventory",
                "his captor reloads", "you're reloading", "his captor stopped moving",
                "his captor switches weapons", "his captor is running",
                "his captor is shooting at someone else", "you're shooting at someone else",
                "something is between them", "his captor is ", "he hears his captor "
            };
            // Anchoring prevents accidental translation of unrelated dynamic text.
            if (!text.Contains(Translate(", opening: "))) return text;
            foreach (var phrase in literal.OrderByDescending(x => x.Length))
                text = text.Replace(Translate(", opening: ") + phrase,
                    Translate(", opening: ") + Translate(phrase));
            // Only the known angle-formatted producer in Decisions.CoveredBy.
            text = Regex.Replace(text, @"(?:his captor looks|you look) (\d+) deg away", m =>
                (m.Value.StartsWith("his captor looks", StringComparison.Ordinal)
                    ? Translate("his captor looks {angle} deg away")
                    : Translate("you look {angle} deg away")).Replace("{angle}", m.Groups[1].Value));
            return text;
        }
        private static string LocalizeKneelWithin(string text)
        {
            foreach (var prefix in new[] { "kneeling down (", "kneeling (", "getting up (",
                "stepping to room to kneel (", "looking for room to kneel", "can't kneel: " })
                text = text.Replace(prefix, Translate(prefix));
            foreach (var term in new[] { ", brace", ", Compliant", ", Defensive", ", Escape" })
                text = text.Replace(term, Translate(term));
            // KneelStyle.Name comes from the three fixed profiles in Kneel.cs.
            // Translate only text within kneel status parentheses, not arbitrary names.
            foreach (var style in new[] { "steady", "frightened", "one knee first", "compliant", "defensive", "escape" })
            {
                text = text.Replace("(" + style + ")", "(" + Translate(style) + ")");
                text = text.Replace("(" + style + ",", "(" + Translate(style) + ",");
            }
            return text;
        }
        private static string LocalizeKneel(string source)
        {
            if (string.IsNullOrEmpty(source) || !LocaleMode.IsKoreanMode()) return source;
            if (source.StartsWith("kneeling ", StringComparison.Ordinal) ||
                source.StartsWith("getting up ", StringComparison.Ordinal) ||
                source.StartsWith("stepping to room", StringComparison.Ordinal) ||
                source.StartsWith("looking for room", StringComparison.Ordinal) ||
                source.StartsWith("can't kneel:", StringComparison.Ordinal))
                return LocalizeKneelWithin(source);
            return source;
        }
        private static void BeforeBrainText(StringBuilder sb, out int __state)
        {
            __state = sb != null ? sb.Length : -1;
        }
        private static void AfterBrainText(StringBuilder sb, int __state)
        {
            if (sb == null || __state < 0 || !LocaleMode.IsKoreanMode() || !enabled || sb.Length <= __state) return;
            try
            {
                string added = sb.ToString(__state, sb.Length - __state);
                if (!added.StartsWith("Mercy: ", StringComparison.Ordinal)) return;
                string localized = BrainState.Replace(added, m => m.Groups["prefix"].Value +
                    Translate(m.Groups["phase"].Value) + Translate(m.Groups["middle"].Value) +
                    Translate(m.Groups["order"].Value) + Translate(m.Groups["suffix"].Value));
                localized = localized.Replace(", nerve ", Translate(", nerve "));
                localized = LocalizeKneelWithin(localized);
                if (localized == added) return;
                sb.Length = __state;
                sb.Append(localized);
            }
            catch (Exception ex) { Warn("bigbrain-text", ex); }
        }
        private static void Warn(string stage, Exception ex)
        {
            MinimalLog.WarnOnce("mercy-r010-" + stage, () => "Mercy debug UI localization skipped (" + stage + "): " + ex.Message);
        }
    }
}
