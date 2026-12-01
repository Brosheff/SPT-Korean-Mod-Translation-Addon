using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Reflection.Emit;
using System.Runtime.CompilerServices;
using HarmonyLib;
using TMPro;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // Hideout Posters 0.5.22: the independently created world mystery cards and
    // the shooting-TV ammo caption do not pass FreePlace.Txt or RDTranslate.LateUpdate.
    // Do not touch item names, saved rewards, random tiers, choice logic or textures.
    internal static class HideoutPostersAuxDisplayHooks
    {
        private const string Profile = "praedlab.hideoutposters";
        private const string Channel = "small_ui";
        private static EditableProfiles profiles;
        private static Harmony harmony;
        private static bool active;
        private static readonly HashSet<Assembly> patched = new HashSet<Assembly>();
        private static readonly Dictionary<Assembly, PropertyInfo> language = new Dictionary<Assembly, PropertyInfo>();
        private static ConditionalWeakTable<TMP_Text, LabelState> states = new ConditionalWeakTable<TMP_Text, LabelState>();
        private static readonly List<WeakReference> live = new List<WeakReference>();
        private static TMP_FontAsset koreanFont;
        private static int nextFontSearchFrame;
        private sealed class LabelState
        {
            internal string Source, Applied;
            internal TMP_FontAsset OriginalFont, AppliedFont;
        }

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null || data == null || !data.HasRules(Profile, Channel)) return 0;
            harmony = patcher; profiles = data; active = true;
            AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
            int count = 0;
            foreach (var a in assemblies ?? Enumerable.Empty<Assembly>()) count += Patch(a);
            return count;
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs e)
        {
            if (!active) return;
            try { Patch(e.LoadedAssembly); }
            catch (Exception ex) { Warn("load", ex.Message); }
        }

        private static int Patch(Assembly a)
        {
            if (a == null || patched.Contains(a)) return 0;
            Type plugin = a.GetType("PraEDLab.HideoutPosters.PostersPlugin", false);
            Type world = a.GetType("PraEDLab.HideoutPosters.MysteryCards", false);
            Type ammo = a.GetType("PraEDLab.HideoutPosters.AmmoCard", false);
            Type rd = a.GetType("PraEDLab.HideoutPosters.RDTranslate", false);
            if (plugin == null || world == null || ammo == null || rd == null) return 0;
            var common = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;
            var version = plugin.GetField("Ver", common);
            var code = rd.GetProperty("Code", common);
            var w = world.GetMethod("Update", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance, null, Type.EmptyTypes, null);
            var r = ammo.GetMethod("Render", common, null, new[] { typeof(RenderTexture) }, null);
            if (version == null || !version.IsLiteral || !Equals(version.GetRawConstantValue(), "0.5.22") ||
                code == null || code.PropertyType != typeof(string) || code.GetMethod == null || !code.GetMethod.IsStatic ||
                w == null || w.ReturnType != typeof(void) || r == null || r.ReturnType != typeof(RenderTexture))
            { Warn("signature", "Hideout Posters 0.5.22 world card/ammo display signature differs; skipped."); return 0; }
            try
            {
                var hook = typeof(HideoutPostersAuxDisplayHooks);
                var flags = BindingFlags.Static | BindingFlags.NonPublic;
                harmony.Patch(w, postfix: new HarmonyMethod(hook.GetMethod(nameof(AfterWorldUpdate), flags)));
                harmony.Patch(r, transpiler: new HarmonyMethod(hook.GetMethod(nameof(TranslateAmmoSetter), flags)));
                language[a] = code; patched.Add(a);
                return 2;
            }
            catch (Exception ex)
            {
                Warn("patch", ex.Message);
                harmony.UnpatchSelf(); language.Remove(a); patched.Remove(a);
                return 0;
            }
        }

        private static void AfterWorldUpdate(object __instance)
        {
            if (!active || __instance == null) return;
            try
            {
                var t = __instance.GetType();
                var flags = BindingFlags.Instance | BindingFlags.NonPublic;
                var labels = t.GetField("texts", flags)?.GetValue(__instance) as TextMeshPro[];
                var shown = t.GetField("shown", flags)?.GetValue(__instance) as bool[];
                if (labels == null || shown == null) return;
                PropertyInfo code;
                bool ownKorean = language.TryGetValue(t.Assembly, out code) &&
                    string.Equals(code.GetValue(null) as string, "ko", StringComparison.Ordinal);
                for (int i = 0; i < labels.Length && i < shown.Length; i++)
                    if (shown[i] && labels[i] != null) Apply(labels[i], labels[i].text, ownKorean);
            }
            catch (Exception ex) { Warn("world", ex.Message); }
        }

        // Only the single TMP_Text.text setter in AmmoCard.Render is replaced.
        // It occurs after the item name/statistics are composed and before bcam.Render().
        // Intercepting a whole game-wide TMP setter or rewriting log messages is forbidden.
        private static IEnumerable<CodeInstruction> TranslateAmmoSetter(IEnumerable<CodeInstruction> instructions)
        {
            var list = instructions.ToList();
            var replacement = typeof(HideoutPostersAuxDisplayHooks).GetMethod(nameof(SetAmmoText), BindingFlags.Static | BindingFlags.NonPublic);
            int count = 0;
            foreach (var ins in list)
            {
                if ((ins.opcode == OpCodes.Call || ins.opcode == OpCodes.Callvirt) && ins.operand is MethodInfo m &&
                    m.Name == "set_text" && m.ReturnType == typeof(void) &&
                    m.GetParameters().Length == 1 && m.GetParameters()[0].ParameterType == typeof(string) &&
                    m.DeclaringType != null && typeof(TMP_Text).IsAssignableFrom(m.DeclaringType))
                { ins.opcode = OpCodes.Call; ins.operand = replacement; count++; }
            }
            if (count != 1) throw new InvalidOperationException("Expected exactly one AmmoCard.Render label setter; encountered " + count);
            return list;
        }

        private static void SetAmmoText(TMP_Text label, string source)
        {
            if (label == null) return;
            Apply(label, source, true);
        }

        private static void Apply(TMP_Text label, string current, bool sourceLanguageKorean)
        {
            if (label == null || current == null) return;
            try
            {
                if (!states.TryGetValue(label, out var state))
                {
                    state = new LabelState { Source = current, Applied = current, OriginalFont = label.font };
                    states.Add(label, state); live.Add(new WeakReference(label));
                }
                else if (current != state.Applied && current != state.Source)
                    state.Source = current; // upstream rewrote this display object
                bool korean = active && profiles != null && LocaleMode.IsKoreanMode() && sourceLanguageKorean;
                string translated = korean ? profiles.Translate(Profile, Channel, state.Source) : state.Source;
                if (string.IsNullOrEmpty(translated)) translated = state.Source;
                if (korean && translated != state.Source && HasHangul(translated))
                {
                    if (!EnsureFont(label, state, translated))
                    {
                        translated = state.Source;
                        Warn("font", "No loaded TMP font covers Hideout Posters world/caption Korean characters; original text retained.");
                    }
                }
                else if (state.AppliedFont != null && label.font == state.AppliedFont)
                { label.font = state.OriginalFont; state.AppliedFont = null; }
                if (label.text != translated) label.text = translated;
                state.Applied = translated;
            }
            catch (Exception ex) { Warn("label", ex.Message); label.text = current; }
        }

        private static bool HasHangul(string s) => s.Any(c => c >= '\uac00' && c <= '\ud7a3');
        private static bool Supports(TMP_FontAsset font, string s)
        {
            if (font == null || font.material == null) return false;
            return s.All(c => (c < '\uac00' || c > '\ud7a3') || font.HasCharacter(c));
        }
        private static bool EnsureFont(TMP_Text label, LabelState state, string value)
        {
            if (Supports(label.font, value)) return true;
            TMP_FontAsset font = Supports(koreanFont, value) ? koreanFont : null;
            if (font == null && Time.frameCount >= nextFontSearchFrame)
            {
                nextFontSearchFrame = Time.frameCount + 300;
                foreach (var candidate in Resources.FindObjectsOfTypeAll<TMP_FontAsset>())
                    if (Supports(candidate, value)) { font = candidate; break; }
            }
            if (font == null) return false;
            koreanFont = font;
            if (state.AppliedFont == null) state.OriginalFont = label.font;
            label.font = font; state.AppliedFont = font;
            return true;
        }

        private static void Warn(string key, string reason)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("hideout-posters-r005-" + key, () => reason);
        }
        internal static void RefreshLanguage()
        {
            // World labels are updated by MysteryCards.Update. AmmoCard rewrites its
            // caption on the next shot; restoring stale textures is not possible here.
            // Avoid forcing a repaint or mutating any player-owned field.
        }
        internal static void Disable()
        {
            if (active) AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
            active = false;
            foreach (var reference in live)
            {
                var label = reference.Target as TMP_Text;
                if (label == null || !states.TryGetValue(label, out var state)) continue;
                if (label.text == state.Applied) label.text = state.Source;
                if (state.AppliedFont != null && label.font == state.AppliedFont) label.font = state.OriginalFont;
            }
            live.Clear(); states = new ConditionalWeakTable<TMP_Text, LabelState>();
            patched.Clear(); language.Clear(); profiles = null; harmony = null;
            koreanFont = null; nextFontSearchFrame = 0;
        }
    }
}
