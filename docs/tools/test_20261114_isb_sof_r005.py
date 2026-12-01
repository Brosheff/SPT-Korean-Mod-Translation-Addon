#!/usr/bin/env python3
"""ISB SF 2.0.4 R005 source/profile contract checks (NOT SPT runtime tests).

Run from addon root:
  python -B docs/tools/test_20261114_isb_sof_r005.py --aishi path/to/ISB-Aishi-v.2.0.7.zip --sof path/to/ISB-Special-Forces-2.0.4.zip
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "com.samc137.isbspecialforces.json": ("Plugin/Plugin.cs",),
    "com.samc137.isbsofextras.json": ("ISBSOFExtras/ISBSOFExtrasPlugin.cs", "ISBSOFExtras/ContainmentChanceSettings.cs"),
    "com.samc137.ISBinfo.json": ("ISBNotify/ISBNotify.cs",),
}
NON_LANGUAGE = {"separator", "operator_line", "list_separator", "remaining_member"}


def read_zip_json(archive, suffix):
    paths = [n for n in archive.namelist() if n.endswith(suffix)]
    if len(paths) != 1:
        raise AssertionError((suffix, paths))
    return json.loads(archive.read(paths[0]))


def file_from_zip(archive, suffix):
    paths = [n for n in archive.namelist() if n.endswith(suffix)]
    if len(paths) != 1:
        raise AssertionError((suffix, paths))
    return archive.read(paths[0]).decode("utf-8-sig")


def run(aishi, sof):
    with zipfile.ZipFile(aishi) as aa, zipfile.ZipFile(sof) as ss:
        en = read_zip_json(aa, "/db/CustomLocales/en.json")
        profile = json.loads((ROOT / "translations/ISB Special Forces.json").read_text(encoding="utf-8"))
        assert profile["mod_version"] == "2.0.4"
        locale = {r["key"]: r for r in profile["channels"]["locale"]}
        all_notifiers = {k: v for k, v in en.items() if k.startswith("isb_notifier_")}
        included = {}
        for key, source in all_notifiers.items():
            tail = key[len("isb_notifier_"):]
            if tail in NON_LANGUAGE:
                assert key not in locale
                continue
            r = locale[key]
            assert r["source"] == source, key
            assert r["match_mode"] == "exact" and r.get("seed_missing") is True, key
            assert r.get("translation") and r["translation"] != source, key
            tokens = lambda value: set(re.findall(r"\{\d+\}", value))
            assert tokens(r["source"]) == tokens(r["translation"]), key
            included[key] = r
        assert len(all_notifiers) == 58 and len(included) == 54
        missing = locale["ISB/Labs/UnlockRequirement"]
        assert missing["source"] == en["ISB/Labs/UnlockRequirement"] and missing.get("seed_missing") is True
        notifier = file_from_zip(ss, "/ISBNotify/ISBNotify.cs")
        assert 'ISB.Compatibility.ISBLocalizedText.Format("isb_notifier_" + key, fallback, arguments)' in notifier
        assert "DisplayMessageNotification(sb.ToString()" in notifier
        labs = file_from_zip(ss, "/ISBSOFExtras/LabsVariantMenu.cs")
        assert 'ISBLocalizedText.Get("ISB/Labs/UnlockRequirement"' in labs
        assert "_selector.SetTooltips(" in labs and "choice.SetRawText(" in labs
        sub = read_zip_json(ss, "/Subtitles/locales/en.json")
        assert sub["locale"] == "en"
        rules = {r["source"] for r in profile["channels"]["small_ui"] if r.get("enabled", True)}
        subtitle_values = [entry["text"] for entry in sub["entries"]]
        assert len(subtitle_values) == 222
        missing_subs = [entry["key"] for entry in sub["entries"] if entry["text"] not in rules]
        assert not missing_subs, missing_subs
        source_sub = file_from_zip(ss, "/ISBSOFExtras/SubtitleSystem.cs")
        assert "string displayText = ResolveText(cue.key, cue.fallback);" in source_sub
        assert "_nativeRenderer.Show(displayText)" in source_sub
        hooks = (ROOT / "src/SmallUiLiteralHooks.cs").read_text(encoding="utf-8")
        assert 'assembly.GetType("ISBSSOFExtra.ISBSubtitleSystem"' in hooks
        assert 'type?.GetMethod("Notify"' in hooks
        assert '"ISBSSOFExtra.LabsVariantMenu", "UpdateButton", 0)' in hooks
        f12 = {}
        for name, filenames in FILES.items():
            p = json.loads((ROOT / "config-ui" / name).read_text(encoding="utf-8"))
            assert p["mod_version"] == "2.0.4"
            keys = [(e["section"], e["key"]) for e in p["entries"]]
            assert len(keys) == len(set(keys))
            assert all(e.get("source_display_name") == e["key"] for e in p["entries"])
            f12[name] = len(keys)
        assert f12 == {"com.samc137.isbspecialforces.json": 2, "com.samc137.isbsofextras.json": 22, "com.samc137.ISBinfo.json": 5}
        extras = json.loads((ROOT / "config-ui/com.samc137.isbsofextras.json").read_text(encoding="utf-8"))
        names = {(e["section"], e["key"]) for e in extras["entries"]}
        for key in ("Laboratory Announcements Volume", "ISB Radio Volume", "Blackout Sound Volume", "ContainmentBreach Volume"):
            assert ("Audio", key) in names
        source_volume = file_from_zip(ss, "/ISBSOFExtras/AudioVolumeConfig.cs")
        assert 'config.Remove(previous.Definition);' in source_volume
        assert 'config.Bind("Audio", key, previous.Value, description)' in source_volume
        return {"source":"Aishi 2.0.7 en.json + SF 2.0.4 original ZIP", "static_result":"passed", "aishi_notifier_sources":58,"notifier_localized":54,"format_only_kept":4,"labs_unlock_added":1,"subtitle_english_entries":222,"subtitle_exact_source_present":222,"f12_effective_entries":f12,"scope":"Source, profile, hook text static checks only; no SPT runtime or .NET compile"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--aishi", type=Path, required=True)
    ap.add_argument("--sof", type=Path, required=True)
    a = ap.parse_args()
    print(json.dumps(run(a.aishi,a.sof),ensure_ascii=False,indent=2))
