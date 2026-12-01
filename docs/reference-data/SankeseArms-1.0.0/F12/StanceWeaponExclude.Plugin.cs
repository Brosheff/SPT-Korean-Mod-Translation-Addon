using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using BepInEx;
using BepInEx.Bootstrap;
using BepInEx.Configuration;
using BepInEx.Logging;
using Comfort.Common;
using EFT;
using HarmonyLib;
using UnityEngine;

namespace StanceWeaponExclude
{
    /// <summary>
    /// Stance Overhaul off for chosen weapons (Yama, 2026-11-14; Yama: it breaks the Malorian's animations).
    /// While you hold a listed weapon, every Stance Overhaul patch (com.fontaine.spt-stance-overhaul, namespace StanceOverhaul.Patches)
    /// is skipped so the game's own code runs, and no stance can be entered (StanceInputHandler.IsAllowedOnCurrentWeapon = false).
    /// Any other weapon: Stance Overhaul as normal. F12 [Excluded weapons] = item template ids, comma separated.
    /// </summary>
    [BepInPlugin("com.yama.stanceweaponexclude", "Stance Weapon Exclude", "1.1.0")]
    [BepInDependency("com.fontaine.spt-stance-overhaul", BepInDependency.DependencyFlags.SoftDependency)]
    public class Plugin : BaseUnityPlugin
    {
        internal static ManualLogSource Log;
        static ConfigEntry<string> _ids;
        static HashSet<string> _set = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        static int _frame = -1; static bool _excluded;

        void Awake()
        {
            Log = Logger;
            _ids = Config.Bind("Excluded weapons", "Weapon template ids", "6af0eee5c46cf73ac21f8291,6a7e5a1e0c0de00000000a01,6c96a0de0c0de00000000a01",
                "Stance Overhaul is switched off while you hold one of these weapons (item template ids, comma separated). Default: the Sankese Arms guns with their own animations (Malorian Arms 3516, Pale Rider, Mauser C96).");
            Parse(); _ids.SettingChanged += (s, e) => Parse();
        }

        void Start()
        {
            // after every plugin has loaded (the stance mod applies its patches in its own Awake)
            var asm = AppDomain.CurrentDomain.GetAssemblies().FirstOrDefault(a => a.GetName().Name == "spt-stance-overhaul");
            if (asm == null) { Log.LogWarning("Stance Overhaul (spt-stance-overhaul.dll) not loaded: nothing to do"); return; }
            var h = new Harmony("com.yama.stanceweaponexclude");
            int n = 0;
            Type[] types; try { types = asm.GetTypes(); } catch (ReflectionTypeLoadException e) { types = e.Types.Where(t => t != null).ToArray(); }
            foreach (var t in types.Where(t => t.Namespace != null && t.Namespace.StartsWith("StanceOverhaul.Patches")))
                foreach (var m in t.GetMethods(BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly))
                {
                    if (!m.GetCustomAttributes(false).Any(a => { var an = a.GetType().Name; return an == "PatchPrefixAttribute" || an == "PatchPostfixAttribute"; })) continue;
                    try
                    {
                        var skip = m.ReturnType == typeof(bool) ? nameof(SkipBool) : m.ReturnType == typeof(void) ? nameof(SkipVoid) : null;
                        if (skip == null) continue;
                        h.Patch(m, prefix: new HarmonyMethod(typeof(Plugin), skip)); n++;
                    }
                    catch (Exception e) { Log.LogWarning($"{t.Name}.{m.Name}: {e.Message}"); }
                }
            var allowed = asm.GetType("StanceOverhaul.SubSystem.StanceInput.StanceInputHandler")?.GetMethod("IsAllowedOnCurrentWeapon", BindingFlags.Static | BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
            if (allowed != null) { h.Patch(allowed, prefix: new HarmonyMethod(typeof(Plugin), nameof(NotAllowed))); n++; }
            else Log.LogWarning("StanceInputHandler.IsAllowedOnCurrentWeapon not found: stances can still be entered with an excluded weapon");
            Log.LogInfo($"Stance Overhaul skipped for {_set.Count} weapon(s): {n} of its patch methods gated");
        }

        static void Parse() => _set = new HashSet<string>((_ids.Value ?? "").Split(new[] { ',', ';', ' ' }, StringSplitOptions.RemoveEmptyEntries), StringComparer.OrdinalIgnoreCase);

        // the main player's weapon in hands, checked once a frame
        static bool Excluded()
        {
            if (Time.frameCount == _frame) return _excluded;
            _frame = Time.frameCount; _excluded = false;
            try
            {
                if (_set.Count == 0 || !Singleton<GameWorld>.Instantiated) return false;
                var item = Singleton<GameWorld>.Instance.MainPlayer?.HandsController?.Item;
                _excluded = item != null && _set.Contains(item.TemplateId.ToString());
            }
            catch { }
            return _excluded;
        }

        // a stance patch that is a prefix deciding "run the game's code?": answer yes, skip the patch
        static bool SkipBool(ref bool __result) { if (!Excluded()) return true; __result = true; return false; }
        static bool SkipVoid() => !Excluded();
        static bool NotAllowed(ref bool __result) { if (!Excluded()) return true; __result = false; return false; }
    }
}
