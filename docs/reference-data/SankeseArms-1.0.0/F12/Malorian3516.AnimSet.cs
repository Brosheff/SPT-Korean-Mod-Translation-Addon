using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using BepInEx.Configuration;
using EFT;
using HarmonyLib;
using SPT.Reflection.Patching;
using UnityEngine;

namespace Malorian3516;

public enum AnimationSet { Cyberpunk, CyberpunkLeftHanded, EFT_Experimental }

// F12 "Animation set": which assets bundle the server hands out. EFT = Cyberpunk motion on the Deagle's two-handed
// idle; Cyberpunk = V's own poses (one hand at the hip, two hands when aiming); CyberpunkLeftHanded = the same,
// mirrored. The three bundles live in user/mods/Malorian3516/anim_sets; the chosen one is copied over the served
// malorian3516_assets.bundle. The server reads bundles when it starts, so a change needs a server + game restart.
internal static class AnimSet
{
    internal static ConfigEntry<AnimationSet> Set;
    private static string ModDir => Path.Combine(Path.GetDirectoryName(Application.dataPath), "SPT_Runtime", "user", "mods", "Malorian3516");
    private static string FileFor(AnimationSet s) => s switch
    {
        AnimationSet.Cyberpunk => "malorian3516_assets_cp.bundle",
        AnimationSet.CyberpunkLeftHanded => "malorian3516_assets_cp_lh.bundle",
        _ => "malorian3516_assets_eft.bundle"
    };

    internal static void Init(ConfigFile cfg)
    {
        Set = cfg.Bind("Animations", "Animation set", AnimationSet.Cyberpunk, new ConfigDescription(
            "Cyberpunk: V's own animations (one hand at the hip, both hands when aiming; the reloads play at random). " +
            "CyberpunkLeftHanded: the same, mirrored. " +
            "EFT_Experimental: Cyberpunk moves on Tarkov's two-handed pistol idle (experimental). " +
            "Takes effect after restarting the SPT server AND the game."));
        LoadAds();   // what the server is serving right now = what this session plays
        Set.SettingChanged += (_, __) => Apply();
        Apply();
    }

    // the set the game is actually running with (decided when the bundle was loaded, i.e. at the last restart)
    internal static AnimationSet Running = AnimationSet.EFT_Experimental;

    private static void Apply()
    {
        try
        {
            string src = Path.Combine(ModDir, "anim_sets", FileFor(Set.Value));
            string dst = Path.Combine(ModDir, "bundles", "Malorian", "malorian3516_assets.bundle");
            if (!File.Exists(src)) { Plugin.Log.LogWarning("[3516] animation set file missing: " + src); return; }
            string marker = Path.Combine(ModDir, "anim_sets", "current.txt");
            bool same = File.Exists(dst) && new FileInfo(dst).Length == new FileInfo(src).Length && Same(src, dst);
            if (same) { Plugin.Log.LogInfo("[3516] animation set: " + Set.Value); }
            else
            {
                File.Copy(src, dst, true);
                Plugin.Log.LogWarning("[3516] animation set switched to " + Set.Value + ": restart the SPT server and the game to use it");
            }
            File.WriteAllText(marker, Set.Value.ToString());
        }
        catch (Exception ex) { Plugin.Log.LogWarning("[3516] could not switch the animation set (close the server first?): " + ex.Message); }
    }

    private static bool Same(string a, string b)
    {
        using var md5 = System.Security.Cryptography.MD5.Create();
        using var fa = File.OpenRead(a); using var fb = File.OpenRead(b);
        return BitConverter.ToString(md5.ComputeHash(fa)) == BitConverter.ToString(md5.ComputeHash(fb));
    }

    // ---------------------------------------------------------------- two-handed aiming (Cyberpunk sets)
    private struct Pose { public bool HasPos; public Vector3 Pos; public bool HasRot; public Quaternion Rot; }
    private static Dictionary<string, Pose> _ads;
    private static void LoadAds()
    {
        // which set is live = which bundle is being served now
        try
        {
            string dst = Path.Combine(ModDir, "bundles", "Malorian", "malorian3516_assets.bundle");
            foreach (AnimationSet s in Enum.GetValues(typeof(AnimationSet)))
            {
                string f = Path.Combine(ModDir, "anim_sets", FileFor(s));
                if (File.Exists(f) && new FileInfo(f).Length == new FileInfo(dst).Length && Same(f, dst)) { Running = s; break; }
            }
            if (Running == AnimationSet.EFT_Experimental) return;
            string json = Path.Combine(ModDir, "anim_sets", Running == AnimationSet.Cyberpunk ? "ads_cp.json" : "ads_cp_lh.json");
            var raw = Newtonsoft.Json.JsonConvert.DeserializeObject<Dictionary<string, Dictionary<string, float[]>>>(File.ReadAllText(json));
            _ads = new Dictionary<string, Pose>();
            foreach (var kv in raw)
            {
                var p = new Pose();
                if (kv.Value.TryGetValue("pos", out var v)) { p.HasPos = true; p.Pos = new Vector3(v[0], v[1], v[2]); }
                if (kv.Value.TryGetValue("rot", out var q)) { p.HasRot = true; p.Rot = new Quaternion(q[0], q[1], q[2], q[3]); }
                _ads[kv.Key] = p;
            }
            Plugin.Log.LogInfo($"[3516] running animation set {Running}; two-handed aim pose: {_ads.Count} bones");
        }
        catch (Exception ex) { Plugin.Log.LogWarning("[3516] aim pose not loaded: " + ex.Message); _ads = null; }
    }

    private static float _w;
    private static TransformLinks _links;
    private static readonly List<KeyValuePair<Transform, Pose>> _targets = new List<KeyValuePair<Transform, Pose>>();

    internal static void BeforeIk(Player p)
    {
        if (_ads == null || p == null || !p.IsYourPlayer) return;
        var hc = p.HandsController;
        if (hc == null || hc.Item == null || hc.Item.TemplateId.ToString() != Plugin.GunTpl) { _w = 0f; return; }
        bool aiming = p.ProceduralWeaponAnimation != null && p.ProceduralWeaponAnimation.IsAiming;
        _w = Mathf.MoveTowards(_w, aiming ? 1f : 0f, Time.deltaTime / 0.18f);
        if (_w <= 0f) return;
        var links = hc.HandsHierarchy;
        if (links == null) return;
        if (links != _links)
        {
            _links = links; _targets.Clear();
            var root = links.Self != null ? links.Self : links.transform;
            foreach (var kv in _ads)
            {
                var t = Find(root, kv.Key);
                if (t != null) _targets.Add(new KeyValuePair<Transform, Pose>(t, kv.Value));
            }
            Plugin.Log.LogInfo($"[3516] aim pose bound to {_targets.Count}/{_ads.Count} bones");
        }
        float w = _w * _w * (3f - 2f * _w);
        foreach (var kv in _targets)
        {
            var t = kv.Key; if (t == null) continue;
            if (kv.Value.HasPos) t.localPosition = Vector3.Lerp(t.localPosition, kv.Value.Pos, w);
            if (kv.Value.HasRot) t.localRotation = Quaternion.Slerp(t.localRotation, kv.Value.Rot, w);
        }
    }

    private static Transform Find(Transform t, string name)
    {
        if (t.name == name) return t;
        for (int i = 0; i < t.childCount; i++) { var r = Find(t.GetChild(i), name); if (r != null) return r; }
        return null;
    }
}

internal class IkProcessPatch : ModulePatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(Player), nameof(Player.IkProcess));

    [PatchPrefix]
    private static void Prefix(Player __instance)
    {
        try { AnimSet.BeforeIk(__instance); } catch { }
        try { RotatorDriver.Apply(__instance); } catch { }
    }
}

// Cyberpunk sets: V's support hand is free (it only grips while aiming, from the ads pose). Tarkov pulls the left hand onto
// the weapon's left GripPose, and curls its fingers into that grip, whenever the clip's left IK marker comes within 10 cm of
// the grip reference (Player.IkProcess / HandPoser.GetFingerRotation). With the Deagle base that grip sits beside the
// frame, so every reload, inspect and their ends flashed a stiff "thumbs-up" support hand next to the gun and swung the
// arm across the camera. Postfix on Player.UpdateFirstPersonGrip (runs on every weapon/grip change): for the 3516 in a
// Cyberpunk set the left hand gets no grip target and no grip finger pose, so it follows the animation exactly.
internal class FirstPersonGripPatch : ModulePatch
{
    private static readonly AccessTools.FieldRef<Player, Transform[]> IkTargets = AccessTools.FieldRefAccess<Player, Transform[]>("_ikTargets");

    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(Player), nameof(Player.UpdateFirstPersonGrip));

    [PatchPostfix]
    private static void Postfix(Player __instance, TransformLinks transforms)
    {
        try
        {
            if (AnimSet.Running == AnimationSet.EFT_Experimental || __instance == null || !__instance.IsYourPlayer) return;
            if (!IsMalorian(__instance, transforms)) return;
            var t = IkTargets(__instance);
            if (t != null && t.Length > 0) t[0] = null;
            if (__instance.HandPosers != null && __instance.HandPosers.Length > 0 && __instance.HandPosers[0] != null) __instance.HandPosers[0].SetGrip(null);
            if (!_logged) { _logged = true; Plugin.Log.LogInfo("[3516] Cyberpunk set: left hand released from the weapon's grip pose"); }
        }
        catch (Exception ex) { Plugin.Log.LogWarning("[3516] left grip release failed: " + ex.Message); }
    }

    private static bool _logged;
    private static readonly AccessTools.FieldRef<WeaponPrefab, EFT.InventoryLogic.Weapon> WeaponData = AccessTools.FieldRefAccess<WeaponPrefab, EFT.InventoryLogic.Weapon>("_weaponData");

    private static bool IsMalorian(Player p, TransformLinks transforms)
    {
        try
        {
            var wp = transforms != null ? transforms.GetComponentInParent<WeaponPrefab>() : null;
            var w = wp != null ? WeaponData(wp) : null;
            if (w != null) return w.TemplateId.ToString() == Plugin.GunTpl;
        }
        catch { }
        for (Transform t = transforms != null ? transforms.transform : null; t != null; t = t.parent)
            if (t.name.IndexOf("malorian3516", StringComparison.OrdinalIgnoreCase) >= 0) return true;
        var root = p.PlayerBones?.WeaponRoot?.Original;
        if (root == null) return false;
        for (int i = 0; i < root.childCount; i++)
            if (root.GetChild(i).name.IndexOf("malorian3516", StringComparison.OrdinalIgnoreCase) >= 0) return true;
        return false;
    }
}

// TEMPORARY diagnostics (F12 Animations -> "Log hand data"): while the 3516 is not idle, one line per frame with the
// weapon state, where the left hand's IK marker and the solved left palm are in camera space, and whether Tarkov's
// grip/left-action logic is pulling the hand. Capped at 6000 lines per game start.
internal static class HandDiag
{
    internal static ConfigEntry<bool> Enabled;
    private static readonly string[] Names = { "CHECK", "CHECK CHAMBER", "CHECK CHAMBER CATCHED", "CLOSE INVENTORY", "DISCHARGE", "DRY FIRE", "DRY FIRE CATCH", "DRY FIRE DISARMED", "FAST IDLE TO OUT", "FEED", "FEED_REPAIR", "FIRE", "HANDS IN", "HANDS OUT", "HARD_SLIDE", "HARD_SLIDE_REPAIR", "IDLE", "IDLE TO OUT", "IN INVENTORY", "INV TO RELOAD", "JAM", "JAM_LOOK", "JAM_REPAIR", "L ACTIONS END", "L ACTIONS START", "LOAD ONE", "LOAD ONE CATCH ON", "LOOK", "MISFIRE", "MISFIRE REPAIR", "MISFIRE REPAIR CATCH", "MISFIRE REPAIR NO MAG", "MOD SETUP", "MOD SWITCH", "OPEN INVENTORY", "OUT TO IDLE", "OUT TO IDLE ARM", "OUT TO IDLE SPEEN", "PATROL", "PATROL IN", "PATROL OUT", "RECHAMBER", "RECHAMBER CATCH", "RELOAD ADMIN", "RELOAD CATCH END", "RELOAD CATCH END TO IDLE", "RELOAD CHARGE END", "RELOAD CHARGE END TO IDLE", "RELOAD END", "RELOAD IN", "RELOAD INVENTORY END", "RELOAD OUT", "RELOAD OUT ALL", "RELOAD PROGRESSIVE", "RELOAD START", "RELOAD START EMPTY", "SOFT_SLIDE", "SOFT_SLIDE_REPAIR", "SPAWN", "TOO IDLE", "weapon_root_anim_fix" };
    private static Dictionary<int, string> _byHash;
    private static int _lines;
    private static readonly AccessTools.FieldRef<Player, float> LeftW = AccessTools.FieldRefAccess<Player, float>("_firstPersonLeftHand");
    private static readonly AccessTools.FieldRef<Player, Transform[]> Markers = AccessTools.FieldRefAccess<Player, Transform[]>("_markers");
    private static readonly AccessTools.FieldRef<Player, Transform[]> Targets = AccessTools.FieldRefAccess<Player, Transform[]>("_ikTargets");
    private static readonly AccessTools.FieldRef<Player, Transform[]> Bends = AccessTools.FieldRefAccess<Player, Transform[]>("_elbowBends");

    internal static void Init(ConfigFile cfg)
    {
        Enabled = cfg.Bind("Animations", "Log hand data", true, "Temporary: logs the 3516's left-hand data to the BepInEx log during reloads/inspects (max 6000 lines per start). Turn off when asked.");
    }

    private static string Name(int h)
    {
        if (_byHash == null) { _byHash = new Dictionary<int, string>(); foreach (var n in Names) _byHash[Animator.StringToHash(n)] = n; }
        return _byHash.TryGetValue(h, out var s) ? s : h.ToString();
    }

    internal static void Log(Player p, string phase)
    {
        if (Enabled == null || !Enabled.Value || _lines >= 6000 || p == null || !p.IsYourPlayer) return;
        var fc = p.HandsController as Player.FirearmController;
        if (fc?.Item == null || fc.Item.TemplateId.ToString() != Plugin.GunTpl) return;
        var a = fc.FirearmsAnimator?.Animator; if (a == null) return;
        var cur = a.GetCurrentAnimatorStateInfo(1);
        string st = Name(cur.shortNameHash);
        bool tr = a.IsInTransition(1);
        if (st == "IDLE" && !tr) return;
        string nx = tr ? Name(a.GetNextAnimatorStateInfo(1).shortNameHash) : "";
        var cam = EFT.CameraControl.CameraManager.Instance?.Camera; if (cam == null) return;
        var ct = cam.transform;
        var mk = Markers(p); var tg = Targets(p); var bd = Bends(p);
        Transform palm = null;
        try { palm = fc.HandsHierarchy != null ? Find(fc.HandsHierarchy.transform, "Base HumanLPalm") : null; } catch { }
        string V(Transform t) => t == null ? "-" : ct.InverseTransformPoint(t.position).ToString("F3");
        int lact = fc.FirearmsAnimator.LACTIONS_LAYER_INDEX;
        _lines++;
        Plugin.Log.LogInfo($"[3516diag] {phase} f{Time.frameCount} {st} {cur.normalizedTime:F3}{(tr ? " -> " + nx : "")} wl={a.GetFloat("WeaponLevel"):F0} lw={LeftW(p):F2} lact={(lact >= 0 ? a.GetLayerWeight(lact) : -1):F2} grip={(p.HandPosers != null && p.HandPosers.Length > 0 ? p.HandPosers[0].GripWeight : -1):F2} tgt0={(tg != null && tg.Length > 0 && tg[0] != null ? tg[0].name : "null")} mk={V(mk != null && mk.Length > 0 ? mk[0] : null)} bend={V(bd != null && bd.Length > 0 ? bd[0] : null)} palm={V(palm)} fov={cam.fieldOfView:F0}");
    }

    private static Transform Find(Transform t, string name)
    {
        if (t.name == name) return t;
        for (int i = 0; i < t.childCount; i++) { var r = Find(t.GetChild(i), name); if (r != null) return r; }
        return null;
    }
}

internal class IkPostPatch : ModulePatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(Player), nameof(Player.IkProcess));

    [PatchPostfix]
    private static void Postfix(Player __instance)
    {
        try { HandDiag.Log(__instance, "ik"); } catch (Exception ex) { if (!_warned) { _warned = true; Plugin.Log.LogWarning("[3516diag] " + ex); } }
    }
    private static bool _warned;
}

// Cyberpunk sets: the rear rotator (weapon_bolt_mk19) turns half a turn per shot with the same motion it makes in the
// inspect (Cyberpunk first_equip 0.87-1.07 s: 0, 13, 47, 90, 133, 167, 180 degrees at 30 fps). The fire clip leaves the
// rotator alone; this adds the turn on top of whatever the animator posed, every frame before IK. The total keeps
// counting up (180 per shot), so the next shot starts where the last one ended instead of snapping back.
internal static class RotatorDriver
{
    private static readonly float[] Curve = { 0f, 13f, 47f, 90f, 133f, 167f, 180f };
    private const float Step = 1f / 30f;
    private static float _from, _to, _t0 = -1f;
    private static TransformLinks _links;
    private static Transform _bolt;

    internal static void OnShot()
    {
        _from = Current();
        _to += 180f;
        _t0 = Time.time;
        _dur = (Curve.Length - 1) * Step * Mathf.Max(1f, (_to - _from) / 180f);
    }

    private static float _dur = 0.2f;

    private static float Current()
    {
        if (_t0 < 0f) return _to;
        float u = (Time.time - _t0) / _dur;
        if (u >= 1f) return _to;
        float x = Mathf.Clamp01(u) * (Curve.Length - 1); int i = Mathf.Min((int)x, Curve.Length - 2);
        float c = Mathf.Lerp(Curve[i], Curve[i + 1], x - i) / 180f;      // 0..1 along the inspect's turn
        return _from + (_to - _from) * c;
    }

    internal static void Apply(Player p)
    {
        if (AnimSet.Running == AnimationSet.EFT_Experimental || p == null || !p.IsYourPlayer) return;
        var hc = p.HandsController;
        if (hc?.Item == null || hc.Item.TemplateId.ToString() != Plugin.GunTpl) return;
        var links = hc.HandsHierarchy; if (links == null) return;
        if (links != _links) { _links = links; _bolt = Find(links.transform, "weapon_bolt_mk19"); }
        if (_bolt == null) return;
        float a = Current() % 360f;
        if (a != 0f) _bolt.localRotation = _bolt.localRotation * Quaternion.AngleAxis(a, Vector3.up);
    }

    private static Transform Find(Transform t, string name)
    {
        if (t.name == name) return t;
        for (int i = 0; i < t.childCount; i++) { var r = Find(t.GetChild(i), name); if (r != null) return r; }
        return null;
    }
}

internal class ShotPatch : ModulePatch
{
    protected override MethodBase GetTargetMethod() => AccessTools.Method(typeof(Player.FirearmController), "InitiateShot");

    [PatchPostfix]
    private static void Postfix(Player.FirearmController __instance)
    {
        try
        {
            if (__instance?.Item == null || __instance.Item.TemplateId.ToString() != Plugin.GunTpl) return;
            var p = AccessTools.Field(typeof(Player.FirearmController), "_player")?.GetValue(__instance) as Player;
            if (p != null && p.IsYourPlayer) RotatorDriver.OnShot();
        }
        catch { }
    }
}
