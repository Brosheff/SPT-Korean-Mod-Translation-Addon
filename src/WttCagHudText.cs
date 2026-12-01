using System;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UI;

namespace SPT.ModKoreanAddon
{
    // Owns only the two source-audited CAG legacy Text labels. The original writer
    // still sets the text; the mode/connection state and all rendering controls stay upstream.
    internal static class WttCagHudText
    {
        private sealed class Saved
        {
            internal UnityEngine.Object OriginalFont, AppliedFont;
            internal string Source, Translated;
        }

        private static ConditionalWeakTable<Text, Saved> saved = new ConditionalWeakTable<Text, Saved>();
        private static readonly List<WeakReference> labels = new List<WeakReference>();
        private static PropertyInfo fontProperty;
        private static MethodInfo hasCharacter;
        private static UnityEngine.Object[] availableFonts;
        private static int searchedFrame = -1000;

        // The supplied addon references omit TextRenderingModule. Do not add a build-time
        // dependency on Font; consult the actual legacy Text font property at runtime.
        private static bool ResolveFontApi()
        {
            if (fontProperty == null)
                fontProperty = typeof(Text).GetProperty("font", BindingFlags.Public | BindingFlags.Instance);
            if (fontProperty == null || !fontProperty.CanWrite) return false;
            if (hasCharacter == null)
                hasCharacter = fontProperty.PropertyType.GetMethod("HasCharacter", new[] { typeof(char) });
            return hasCharacter != null && hasCharacter.ReturnType == typeof(bool);
        }

        private static bool Supports(UnityEngine.Object font, string value)
        {
            if (font == null) return false;
            foreach (char c in value)
                if (!char.IsWhiteSpace(c) && !(bool)hasCharacter.Invoke(font, new object[] { c })) return false;
            return true;
        }

        private static void RestoreFont(Text label, Saved state)
        {
            if (state.AppliedFont != null && fontProperty != null &&
                (fontProperty.GetValue(label, null) as UnityEngine.Object) == state.AppliedFont)
                fontProperty.SetValue(label, state.OriginalFont, null);
            state.AppliedFont = null;
            state.OriginalFont = null;
        }

        internal static string Prepare(Text label, string source, string translated)
        {
            saved.TryGetValue(label, out var state);
            if (string.IsNullOrEmpty(translated) || string.Equals(source, translated, StringComparison.Ordinal))
            {
                if (state != null) { RestoreFont(label, state); state.Translated = null; }
                return source;
            }
            if (!ResolveFontApi()) return source;
            var current = fontProperty.GetValue(label, null) as UnityEngine.Object;
            if (!Supports(current, translated))
            {
                // No custom material replacement: an unknown authored shader or material
                // may rely on the original font. Only default-material legacy labels qualify.
                if (state != null && state.AppliedFont != null)
                {
                    RestoreFont(label, state);
                    current = fontProperty.GetValue(label, null) as UnityEngine.Object;
                }
                if (!Supports(current, translated))
                {
                    UnityEngine.Object compatible = null;
                    if (current != null && label.material == label.defaultMaterial)
                    {
                        if (availableFonts == null || Time.frameCount - searchedFrame >= 300)
                        {
                            availableFonts = Resources.FindObjectsOfTypeAll(fontProperty.PropertyType);
                            searchedFrame = Time.frameCount;
                        }
                        foreach (var candidate in availableFonts)
                            if (Supports(candidate, translated)) { compatible = candidate; break; }
                    }
                    if (compatible == null)
                    {
                        if (state != null) state.Translated = null;
                        SPT.EditableTranslations.MinimalLog.WarnOnce("wtt-cag:hud-font", () =>
                            "CAG HUD has no confirmed compatible legacy font; original label retained.");
                        return source;
                    }
                    state = Track(label, state);
                    state.OriginalFont = current;
                    state.AppliedFont = compatible;
                    try { fontProperty.SetValue(label, compatible, null); }
                    catch { RestoreFont(label, state); throw; }
                }
            }
            state = Track(label, state);
            state.Source = source;
            state.Translated = translated;
            return translated;
        }

        private static Saved Track(Text label, Saved state)
        {
            if (state != null) return state;
            state = new Saved();
            saved.Add(label, state);
            labels.RemoveAll(reference => reference.Target as Text == null);
            labels.Add(new WeakReference(label));
            return state;
        }

        internal static void RestoreAll()
        {
            foreach (var reference in labels)
            {
                var label = reference.Target as Text;
                if (label == null || !saved.TryGetValue(label, out var state)) continue;
                try
                {
                    RestoreFont(label, state);
                    if (state.Translated != null && label.text == state.Translated) label.text = state.Source;
                }
                catch (Exception ex)
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("wtt-cag:hud-restore", () => "CAG HUD restore skipped: " + ex.Message);
                }
            }
            labels.Clear();
            saved = new ConditionalWeakTable<Text, Saved>();
            availableFonts = null;
            fontProperty = null;
            hasCharacter = null;
            searchedFrame = -1000;
        }
    }
}
