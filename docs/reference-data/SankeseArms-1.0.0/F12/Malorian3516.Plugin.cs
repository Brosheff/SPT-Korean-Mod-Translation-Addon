using System.Reflection;
using BepInEx;
using BepInEx.Configuration;
using UnityEngine;
using Comfort.Common;
using EFT;
using EFT.InventoryLogic;
using HarmonyLib;
using SPT.Reflection.Patching;

namespace Malorian3516;

// Johnny never keeps his mags: every reload of the 3516 is a quick reload, and the old mag hits the floor.
[BepInPlugin("com.sankese.malorian3516", "Malorian Arms 3516", "1.0.0")]
[BepInDependency("com.SPT.core", "4.1.0")]
public class Plugin : BaseUnityPlugin
{
    internal const string GunTpl = "6af0eee5c46cf73ac21f8291";
    internal static BepInEx.Logging.ManualLogSource Log;

    // F12 menu: how see-through the red grip is. The grip uses Tarkov's glass shader, which takes its opacity from two
    // places (the tint's alpha and a mask texture); both are exposed because they do slightly different things.
    private static ConfigEntry<float> _gripOpacity, _gripMask, _gripRed, _gripGloss;
    private static Texture2D _maskTex;
    private bool _dirty = true;

    private void Awake()
    {
        new BaseReloadPatch().Enable();
        new ClientReloadPatch().Enable();
        new AssembleModsPatch().Enable();
        new IkProcessPatch().Enable();
        new SyncSkillsPatch().Enable();
        new FirstPersonGripPatch().Enable();
        new IkPostPatch().Enable();
        new ShotPatch().Enable();
        Log = Logger;
        AnimSet.Init(Config);
        HandDiag.Init(Config);
        try { RefreshIconCacheIfBundlesChanged(); } catch (System.Exception ex) { Logger.LogWarning("icon cache check failed: " + ex.Message); }
        _gripOpacity = Config.Bind("Grip", "Opacity", 0.55f, new ConfigDescription("How solid the red grip is. 0 = clear glass, 1 = as solid as this shader gets.", new AcceptableValueRange<float>(0f, 1f)));
        _gripMask = Config.Bind("Grip", "Glass mask", 0.55f, new ConfigDescription("The shader's second transparency control. If Opacity alone does not go far enough, move this one too.", new AcceptableValueRange<float>(0f, 1f)));
        _gripRed = Config.Bind("Grip", "Tint brightness", 0.95f, new ConfigDescription("Brightness of the red tint.", new AcceptableValueRange<float>(0f, 2f)));
        _gripGloss = Config.Bind("Grip", "Gloss", 0.85f, new ConfigDescription("How shiny the grip is.", new AcceptableValueRange<float>(0f, 1f)));
        Config.SettingChanged += (_, __) => _dirty = true;
    }

    // Tarkov caches every item icon on disk under a hash of the item's template id only, so a rebuilt model keeps its old
    // picture forever. When any of these mods' bundles has changed since the last start, drop the icon index so the game
    // draws them again (it rebuilds the whole cache on its own, as it does after a game update).
    private void RefreshIconCacheIfBundlesChanged()
    {
        string root = System.IO.Path.GetDirectoryName(Application.dataPath);
        string mods = System.IO.Path.Combine(root, "SPT_Runtime", "user", "mods");
        var sb = new System.Text.StringBuilder();
        foreach (var m in new[] { "Malorian3516", "USAS12", "Groza", "SG09R" })
        {
            string dir = System.IO.Path.Combine(mods, m, "bundles");
            if (!System.IO.Directory.Exists(dir)) continue;
            var files = System.IO.Directory.GetFiles(dir, "*.bundle", System.IO.SearchOption.AllDirectories);
            System.Array.Sort(files, System.StringComparer.OrdinalIgnoreCase);
            foreach (var f in files) { var fi = new System.IO.FileInfo(f); sb.Append(fi.Name).Append('|').Append(fi.Length).Append('|').Append(fi.LastWriteTimeUtc.Ticks).Append(';'); }
        }
        string stampFile = System.IO.Path.Combine(BepInEx.Paths.ConfigPath, "com.sankese.malorian3516.iconstamp.txt");
        string stamp = sb.ToString();
        string old = System.IO.File.Exists(stampFile) ? System.IO.File.ReadAllText(stampFile) : null;
        if (old == stamp) return;
        int n = 0;
        string cache = ItemIconCache.Path;
        if (System.IO.Directory.Exists(cache))
            foreach (var idx in System.IO.Directory.GetFiles(cache, "index.json", System.IO.SearchOption.AllDirectories))
            {
                if (idx.Replace('\\', '/').Contains("/PlayerIcons/") || idx.Replace('\\', '/').Contains("/Clothing/")) continue;
                System.IO.File.Delete(idx); n++;
            }
        System.IO.File.WriteAllText(stampFile, stamp);
        Logger.LogInfo("weapon bundles changed: item icon cache index reset (" + n + " file(s)) at " + cache);
    }

    // Every 3516 model the game builds goes through ObjectsFactory.AssembleMods (hands, bots, loot, inventory
    // previews); AssembleModsPatch hands us its root. Only those few objects are looked at afterwards, so nothing
    // here searches the whole scene (a FindObjectsOfType / Resources.FindObjectsOfTypeAll pass over a raid's tens
    // of thousands of objects is a visible hitch).
    private static readonly System.Collections.Generic.List<GameObject> _roots = new System.Collections.Generic.List<GameObject>();
    private static bool _newRoot;
    internal static void Register(GameObject go)
    {
        if (go == null || _roots.Contains(go)) return;
        _roots.Add(go); _newRoot = true;
    }

    private float _nextBox;
    private void Update()
    {
        if (Time.unscaledTime < _nextBox) return;
        _nextBox = Time.unscaledTime + 0.25f;
        try
        {
            _roots.RemoveAll(g => g == null);
            bool apply = _dirty || _newRoot; _newRoot = false;
            foreach (var root in _roots)
            {
                if (!root.activeInHierarchy && !apply) continue;
                // the light/laser box (renderer 'mk19_release_LOD0') shows only while the gun's mod_tactical holds the module
                var rs = root.GetComponentsInChildren<MeshRenderer>(true);
                foreach (var mr in rs)
                {
                    if (mr.gameObject.name == "mk19_release_LOD0")
                    {
                        Transform w = mr.transform;
                        while (w != null && w.name != "weapon") w = w.parent;
                        var slot = w != null ? w.Find("mod_tactical") : null;
                        if (slot == null) continue;
                        bool fitted = slot.childCount > 0;
                        if (mr.forceRenderingOff == fitted) mr.forceRenderingOff = !fitted;
                    }
                    if (apply) foreach (var m in mr.sharedMaterials) ApplyGrip(m);
                }
            }
            _dirty = false;
        }
        catch (System.Exception ex) { Logger.LogWarning("3516 update failed: " + ex.Message); _nextBox = Time.unscaledTime + 5f; _dirty = false; }
    }

    // grip: Tarkov's glass shader; opacity from the tint's alpha and a mask texture (both exposed in F12)
    private static void ApplyGrip(Material m)
    {
        if (m == null || !m.name.StartsWith("malorian3516_grip")) return;
        if (_maskTex == null) _maskTex = new Texture2D(4, 4, TextureFormat.RGBA32, false) { name = "malorian3516_grip_mask", hideFlags = HideFlags.HideAndDontSave };
        byte g = (byte)Mathf.RoundToInt(Mathf.Clamp01(_gripMask.Value) * 255f);
        var px = new Color32[16]; for (int i = 0; i < 16; i++) px[i] = new Color32(g, g, g, 255);
        _maskTex.SetPixels32(px); _maskTex.Apply(false);
        float r = _gripRed.Value;
        if (m.HasProperty("_Color")) m.SetColor("_Color", new Color(r, r * 0.105f, r * 0.075f, Mathf.Clamp01(_gripOpacity.Value)));
        if (m.HasProperty("_TransparentTex")) m.SetTexture("_TransparentTex", _maskTex);
        if (m.HasProperty("_Glossness")) m.SetFloat("_Glossness", _gripGloss.Value);
    }

    [System.ThreadStatic] internal static bool Redirecting;

    internal static bool Redirect(Player.FirearmController fc, Magazine magazine, Callback callback)
    {
        if (Redirecting || fc?.Item == null || fc.Item.TemplateId.ToString() != GunTpl) return true;
        Redirecting = true;
        try { ReloadVariant.Pick(fc); fc.QuickReloadMag(magazine, callback); }
        finally { Redirecting = false; }
        return false;
    }
}

internal class BaseReloadPatch : ModulePatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(Player.FirearmController), nameof(Player.FirearmController.ReloadMag),
        new[] { typeof(Magazine), typeof(ItemAddress), typeof(Callback) });

    [PatchPrefix]
    private static bool Prefix(Player.FirearmController __instance, Magazine magazine, Callback callback) =>
        Plugin.Redirect(__instance, magazine, callback);
}

internal class ClientReloadPatch : ModulePatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(ClientFirearmController), nameof(ClientFirearmController.ReloadMag),
        new[] { typeof(Magazine), typeof(ItemAddress), typeof(Callback) });

    [PatchPrefix]
    private static bool Prefix(ClientFirearmController __instance, Magazine magazine, Callback callback) =>
        Plugin.Redirect(__instance, magazine, callback);
}

internal class AssembleModsPatch : ModulePatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(ObjectsFactory), nameof(ObjectsFactory.AssembleMods));

    [PatchPrefix]
    private static void Prefix(ContainerCollection collection, GameObject itemGameObject)
    {
        try { if (collection != null && collection.TemplateId.ToString() == Plugin.GunTpl) Plugin.Register(itemGameObject); } catch { }
    }
}

// Random reloads (Cyberpunk sets): the weapon controller's reload states are blend trees on WeaponLevel, one child per
// Cyberpunk reload (10/11/12 = reload, reload_01, reload_02; 20/21/22 = empty_reload, _01, _02). Right before each
// reload one of the three is picked, from the empty-reload group when the chamber is empty. Tarkov writes the
// weapon's mastering level into WeaponLevel when the gun is drawn or skills change; on this gun nothing else reads it,
// so the pick is put back after that.
internal static class ReloadVariant
{
    private static readonly System.Random Rng = new System.Random();
    private static readonly System.Runtime.CompilerServices.ConditionalWeakTable<Player.FirearmController, object> Last =
        new System.Runtime.CompilerServices.ConditionalWeakTable<Player.FirearmController, object>();

    internal static void Pick(Player.FirearmController fc)
    {
        try
        {
            var w = fc.Item as Weapon;
            bool empty = w != null && w.ChamberAmmoCount == 0;
            float level = (empty ? 20f : 10f) + Rng.Next(3);
            Last.Remove(fc); Last.Add(fc, level);
            fc.FirearmsAnimator?.SetWeaponLevel(level);
        }
        catch (System.Exception ex) { Plugin.Log.LogWarning("[3516] reload variant: " + ex.Message); }
    }

    internal static void Restore(Player.FirearmController fc)
    {
        if (fc?.Item == null || fc.Item.TemplateId.ToString() != Plugin.GunTpl) return;
        if (Last.TryGetValue(fc, out var v)) fc.FirearmsAnimator?.SetWeaponLevel((float)v);
    }
}

internal class SyncSkillsPatch : ModulePatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(Player.FirearmController), nameof(Player.FirearmController.SyncWithCharacterSkills));

    [PatchPostfix]
    private static void Postfix(Player.FirearmController __instance)
    {
        try { ReloadVariant.Restore(__instance); } catch { }
    }
}
