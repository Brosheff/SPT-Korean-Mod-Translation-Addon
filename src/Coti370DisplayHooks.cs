using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using BepInEx;
using HarmonyLib;
using UnityEngine;

namespace SPT.ModKoreanAddon
{
    // ECOTI 3.7.0 (SPT 4.1): the riser draws text into a RenderTexture with
    // Nunito (no proven Hangul glyph coverage). The main device reads bitmap
    // text from its own textures/ directory. Neither is a TMP/UI label.
    // Embedded rasterised Korean ONLY replaces four verified display messages.
    // Slots ECOTI L/R/OL/OR are position identifiers and remain unchanged.
    internal static class Coti370DisplayHooks
    {
        private const string ProfileId = "mod_3b2b877cc80c";
        private const string Channel = "small_ui";
        private const string AssemblyName = "Coti.Client";
        private const string ExpectedVersion = "3.7.0";
        private const string ModGuid = "com.lennoxp90.coti";
        private static readonly BindingFlags StaticAll = BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic;
        private static readonly Dictionary<string, string> Names = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            { "Initializing...", "initializing" },
            { "Power Off...", "power_off" },
            { "Full", "full" },
            { "Outline", "outline" },
        };
        private static readonly Dictionary<string, string> Images = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            { "coti_text_initializing", "initializing" },
            { "coti_text_power_off", "power_off" },
            { "coti_text_mode_full", "full" },
            { "coti_text_mode_outline", "outline" },
        };
        private static readonly Dictionary<string, Texture2D> Cached = new Dictionary<string, Texture2D>(StringComparer.Ordinal);

        private static Harmony harmony;
        private static EditableProfiles profiles;
        private static Assembly patchedAssembly;
        private static FieldInfo displayDrawn;
        private static bool subscribed;

        internal static int Enable(Harmony patcher, IEnumerable<Assembly> assemblies, EditableProfiles data)
        {
            if (patcher == null) throw new ArgumentNullException(nameof(patcher));
            if (data == null) throw new ArgumentNullException(nameof(data));
            if (!data.HasRules(ProfileId, Channel)) return 0;

            harmony = patcher;
            profiles = data;
            if (!subscribed)
            {
                AppDomain.CurrentDomain.AssemblyLoad += OnAssemblyLoad;
                subscribed = true;
            }
            var count = 0;
            foreach (var assembly in assemblies ?? Enumerable.Empty<Assembly>())
                count += TryPatch(assembly);
            return count;
        }

        private static void OnAssemblyLoad(object sender, AssemblyLoadEventArgs args)
        {
            try { TryPatch(args.LoadedAssembly); }
            catch (Exception ex) { Warn("late-load", ex); }
        }

        private static int TryPatch(Assembly assembly)
        {
            if (assembly == null || assembly == patchedAssembly || harmony == null || profiles == null ||
                !string.Equals(assembly.GetName().Name, AssemblyName, StringComparison.Ordinal))
                return 0;

            var plugin = assembly.GetType("Coti.Client.Plugin", false);
            var meta = plugin == null ? null : plugin.GetCustomAttributes(typeof(BepInPlugin), false)
                .OfType<BepInPlugin>().FirstOrDefault();
            if (meta == null || !string.Equals(meta.GUID, ModGuid, StringComparison.Ordinal) ||
                !string.Equals(meta.Version.ToString(), ExpectedVersion, StringComparison.Ordinal))
                return 0;

            var sight = assembly.GetType("Coti.Client.CotiSightFont", false);
            var display = assembly.GetType("Coti.Client.CotiDisplayText", false);
            var sightDraw = sight?.GetMethod("Draw", StaticAll, null,
                new[] { typeof(string), typeof(float), typeof(Vector2) }, null);
            var imageFor = display?.GetMethod("ImageFor", StaticAll);
            var drawn = display?.GetField("_drawn", StaticAll);
            if (sightDraw == null || sightDraw.ReturnType != typeof(void) ||
                imageFor == null || imageFor.ReturnType != typeof(Texture2D) ||
                imageFor.GetParameters().Length != 1 ||
                imageFor.GetParameters()[0].ParameterType.Name != "CotiDisplayMessage" ||
                drawn == null || drawn.FieldType != typeof(bool))
            {
                SPT.EditableTranslations.MinimalLog.WarnOnce("coti-370-display-signature", () =>
                    "COTI 3.7.0 display signature differs; Korean display texture hooks skipped.");
                return 0;
            }

            // Do not create Unity textures during AssemblyLoad: asset decoding
            // must happen on the rendering/main thread, inside the callbacks.
            var resources = typeof(Coti370DisplayHooks).Assembly.GetManifestResourceNames();
            foreach (var id in Names.Values.Distinct())
                if (!resources.Any(n => n.EndsWith(".assets.coti-370.display_" + id + ".rgba",
                          StringComparison.OrdinalIgnoreCase)) ||
                    !resources.Any(n => n.EndsWith(".assets.coti-370.sight_" + id + ".rgba",
                          StringComparison.OrdinalIgnoreCase)))
                {
                    SPT.EditableTranslations.MinimalLog.WarnOnce("coti-370-display-asset", () =>
                        "COTI 3.7.0 Korean text asset missing; original display left intact.");
                    return 0;
                }

            try
            {
                harmony.Patch(sightDraw, prefix: new HarmonyMethod(typeof(Coti370DisplayHooks)
                    .GetMethod(nameof(BeforeSightDraw), StaticAll)));
                harmony.Patch(imageFor, postfix: new HarmonyMethod(typeof(Coti370DisplayHooks)
                    .GetMethod(nameof(AfterImageFor), StaticAll)));
                patchedAssembly = assembly;
                displayDrawn = drawn;
                RefreshLanguage();
                return 2;
            }
            catch (Exception ex)
            {
                harmony.UnpatchSelf();
                patchedAssembly = null;
                displayDrawn = null;
                Warn("patch", ex);
                return 0;
            }
        }

        // Source call: CotiSightText.Words(message, mode) -> CotiSightFont.Draw
        // invoked inside GL.LoadPixelMatrix. Do not mutate CotiThermalMode, power
        // state or em/centre. Leave English and missing sprites on the original path.
        private static bool BeforeSightDraw(string __0, float __1, Vector2 __2)
        {
            if (!LocaleMode.IsKoreanMode() || profiles == null || __1 <= 0f)
                return true;
            if (string.IsNullOrEmpty(__0) || !Names.TryGetValue(__0, out var id))
                return true;
            if (profiles.Translate(ProfileId, Channel, __0) == __0)
                return true;
            var texture = Load("sight_" + id);
            if (texture == null) return true;
            try
            {
                // Each sprite is authored at a 96px em. Keep the upstream
                // widest-message bound, so the scope glass is not overrun.
                var scale = __1 / 96f;
                if (texture.width * scale > __1 * 5.58f)
                    scale = __1 * 5.58f / texture.width;
                var width = texture.width * scale;
                var height = texture.height * scale;
                Graphics.DrawTexture(new Rect(__2.x - width / 2f,
                    __2.y - height / 2f, width, height), texture);
                return false;
            }
            catch (Exception ex)
            {
                Warn("sight-draw", ex);
                return true;
            }
        }

        // Source call: CotiDisplayText.ImageFor -> DrawCopies -> Graphics.DrawTexture.
        // If upstream had no image, preserve its intentional blank/missing fallback.
        private static void AfterImageFor(ref Texture2D __result)
        {
            if (!LocaleMode.IsKoreanMode() || profiles == null || __result == null)
                return;
            if (!Images.TryGetValue(__result.name ?? string.Empty, out var id))
                return;
            var source = Names.FirstOrDefault(pair => pair.Value == id).Key;
            if (string.IsNullOrEmpty(source) || profiles.Translate(ProfileId, Channel, source) == source)
                return;
            var texture = Load("display_" + id);
            if (texture != null) __result = texture;
        }

        // Current CotiDisplayText caches the rendered image without culture in
        // its redraw key; invalidate ONLY that key upon a parent locale change.
        internal static void RefreshLanguage()
        {
            try { displayDrawn?.SetValue(null, false); }
            catch (Exception ex) { Warn("refresh", ex); }
        }

        private static Texture2D Load(string id)
        {
            if (Cached.TryGetValue(id, out var found)) return found;
            Texture2D texture = null;
            try
            {
                var assembly = typeof(Coti370DisplayHooks).Assembly;
                var suffix = ".assets.coti-370." + id + ".rgba";
                var name = assembly.GetManifestResourceNames().FirstOrDefault(n =>
                    n.EndsWith(suffix, StringComparison.OrdinalIgnoreCase));
                if (name != null)
                {
                    using (var stream = assembly.GetManifestResourceStream(name))
                    using (var reader = new BinaryReader(stream))
                    {
                        var width = reader.ReadInt32();
                        var height = reader.ReadInt32();
                        if (width > 0 && width <= 1024 && height > 0 && height <= 512)
                        {
                            var bytes = reader.ReadBytes(checked(width * height * 4));
                            if (bytes.Length == width * height * 4)
                            {
                                var displayImage = id.StartsWith("display_", StringComparison.Ordinal);
                                if (displayImage)
                                {
                                    // CotiDisplayText.WithMipChain uses mipmaps and
                                    // trilinear sampling: its screen text is reduced
                                    // substantially by CotiDisplayLayout.TryRect.
                                    // LoadRawTextureData needs mip-level data when
                                    // the destination has a mip chain, so decode the
                                    // supplied base level into a temporary first.
                                    Texture2D baseLevel = null;
                                    try
                                    {
                                        baseLevel = new Texture2D(width, height, TextureFormat.RGBA32, false);
                                        baseLevel.LoadRawTextureData(bytes);
                                        baseLevel.Apply(false, false);
                                        texture = new Texture2D(width, height, TextureFormat.RGBA32, true)
                                        {
                                            name = "SPT_Korean_COTI_" + id,
                                            wrapMode = TextureWrapMode.Clamp,
                                            filterMode = FilterMode.Trilinear,
                                            hideFlags = HideFlags.DontUnloadUnusedAsset,
                                        };
                                        texture.SetPixels32(baseLevel.GetPixels32());
                                        texture.Apply(true, true);
                                    }
                                    finally
                                    {
                                        if (baseLevel != null)
                                            UnityEngine.Object.Destroy(baseLevel);
                                    }
                                }
                                else
                                {
                                    // Sight text uses an em-scaled overlay, not
                                    // CotiDisplayLayout's heavily reduced PNG path.
                                    texture = new Texture2D(width, height, TextureFormat.RGBA32, false)
                                    {
                                        name = "SPT_Korean_COTI_" + id,
                                        wrapMode = TextureWrapMode.Clamp,
                                        filterMode = FilterMode.Bilinear,
                                        hideFlags = HideFlags.DontUnloadUnusedAsset,
                                    };
                                    texture.LoadRawTextureData(bytes);
                                    texture.Apply(false, true);
                                }
                            }
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Warn("asset-" + id, ex);
                if (texture != null) UnityEngine.Object.Destroy(texture);
                texture = null;
            }
            Cached[id] = texture;
            return texture;
        }

        internal static void Disable()
        {
            if (subscribed)
            {
                AppDomain.CurrentDomain.AssemblyLoad -= OnAssemblyLoad;
                subscribed = false;
            }
            harmony = null;
            profiles = null;
            patchedAssembly = null;
            displayDrawn = null;
            foreach (var texture in Cached.Values)
                if (texture != null) UnityEngine.Object.Destroy(texture);
            Cached.Clear();
        }

        private static void Warn(string reason, Exception ex)
        {
            SPT.EditableTranslations.MinimalLog.WarnOnce("coti-370-" + reason, () =>
                "COTI 3.7.0 display text translation kept original: " + ex.Message);
        }
    }
}
