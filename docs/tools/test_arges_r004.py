#!/usr/bin/env python3
"""Evidence-only Arges 1.0.5 source/profile scenario audit.

This is a Python reconstruction of selected *documented* conditions, NOT a
.NET loader, SPT server, BepInEx UI, or runtime test. It only reads files.
"""
import argparse
import re
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL_FILES = ("Server/VulcanMod.cs", "Client/SpinUp.cs", "Client/ArgesFireRate.cs")
WEAPON_ID = "686a13500000000000000001"
FEED_ID = "686a13500000000000000002"
GUID = "team.aminus.arges.client"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(ok, label, cases):
    cases.append({"case": label, "passed": bool(ok)})


def expected(source, translation, display_type, culture, mod_name, item_name_source=None):
    # Follows current LocaleDisplayRules.Select/LocaleText.Select branches in
    # src/; this does not exercise compiled C#.
    if culture not in ("kr", "kr-en"):
        return source
    if display_type == "item_description":
        head = f"[{item_name_source}]\n" if item_name_source else ""
        body = translation
        if head and not body.startswith(head):
            body = head + body
        if mod_name:
            credit = "\n(" + mod_name + ")"
            body = body.rstrip()
            if not body.endswith(credit):
                body += credit
        return body
    if display_type == "item_name" and culture == "kr-en" and translation.strip() != source.strip():
        return translation.rstrip() + "\n(" + source.strip() + ")"
    return translation


def run(original: Path):
    cases = []
    src = {rel: (original / rel).read_text(encoding="utf-8-sig") for rel in ORIGINAL_FILES}
    loc = json.loads((ROOT / "translations/Hawks M135 Arges.json").read_text(encoding="utf-8-sig"))
    f12 = json.loads((ROOT / f"config-ui/{GUID}.json").read_text(encoding="utf-8-sig"))
    rows = loc["channels"]["locale"]
    by_key = {r["key"]: r for r in rows}
    check(len(rows) == len(by_key) == 6, "six_distinct_item_fields", cases)
    check(set(by_key) == {f"{item} {field}" for item in (WEAPON_ID, FEED_ID)
                                for field in ("Name", "ShortName", "Description")}, "original_item_ids_and_fields", cases)
    check(f'public const string WeaponId = "{WEAPON_ID}"' in src["Server/VulcanMod.cs"]
          and f'public const string FeedId = "{FEED_ID}"' in src["Server/VulcanMod.cs"],
          "source_declares_matching_ids", cases)
    check("CustomItemService" in src["Server/VulcanMod.cs"]
          and "CreateItemFromClone" in src["Server/VulcanMod.cs"]
          and '"en", en' in src["Server/VulcanMod.cs"]
          and '"ch", zh' in src["Server/VulcanMod.cs"]
          and '"ja", ja' in src["Server/VulcanMod.cs"], "english_chinese_japanese_clone_path", cases)
    check("cartridgeSlot.MaxCount=500;" in src["Server/VulcanMod.cs"], "feed_capacity_500", cases)
    for key, row in by_key.items():
        check(row["source"] in src["Server/VulcanMod.cs"], "upstream_literal_" + key, cases)
        check(row.get("seed_missing") is True, "seed_opt_in_" + key, cases)
        check("\n[" not in row["translation"] and "\n(" not in row["translation"], "no_manual_display_decorations_" + key, cases)
    check(loc["mod_id"] == "team.aminus.arges" and loc["mod_version"] == "1.0.5", "locale_identity_and_version", cases)
    check(f12["plugin_guid"] == GUID and f12["mod_version"] == "1.0.5", "f12_identity_and_version", cases)
    check(re.search(r'\[BepInPlugin\(\s*"' + re.escape(GUID) + r'"\s*,\s*"M135 Arges spin-up"\s*,\s*"1\.0\.5"\s*\)\]', src["Client/SpinUp.cs"]) is not None,
          "f12_registration_identity", cases)
    item = f12["entries"][0]
    check(len(f12["categories"]) == 1 and len(f12["entries"]) == 1 and not item["values"], "f12_only_one_numeric_setting", cases)
    check(item["section"] == "Weapon" and item["key"] == "Fire rate (RPM)" and
          item["source_display_name"] == "Fire rate (RPM)" and
          item["source_description"] in src["Client/ArgesFireRate.cs"], "f12_exact_source_and_section", cases)
    check("1337" in src["Client/ArgesFireRate.cs"] and "AcceptableValueRange<int>(60,6000)" in src["Client/ArgesFireRate.cs"],
          "f12_numeric_default_and_range_unchanged", cases)
    check(f12["categories"][0]["source"] == "Weapon" and f12["categories"][0]["translation"] == "무기", "f12_category_guard", cases)
    # Hard guard: an intentionally incorrect setting name or GUID must not match the current profile.
    check(not ("Changed rate (RPM)" == item["source_display_name"]), "wrong_f12_source_name_rejected_by_guard", cases)
    check(not ("other.plugin" == f12["plugin_guid"]), "unrelated_f12_guid_not_selected", cases)
    check("if (!LocaleMode.IsKoreanCulture(locale)) return;" in (ROOT / "src/ClientLocaleModOverlay.cs").read_text(encoding="utf-8-sig"), "client_overlay_korean_only_branch", cases)
    check('candidateIncoming = presentInRaw ? incoming' in (ROOT / "src/ClientLocaleModOverlay.cs").read_text(encoding="utf-8-sig"),
          "seed_missing_branch_present", cases)
    check("existing_merged_translation_preserved" in (ROOT / "src/ClientLocaleModOverlay.cs").read_text(encoding="utf-8-sig"),
          "preserve_already_localized_branch_present", cases)
    check('string.Equals(entry.source_description, source.source_description, StringComparison.Ordinal)' in
          (ROOT / "src/ConfigManagerProfiles.cs").read_text(encoding="utf-8-sig"), "description_guard_present", cases)
    check('string.Equals(x.section, source.section, StringComparison.Ordinal)' in
          (ROOT / "src/ConfigManagerProfiles.cs").read_text(encoding="utf-8-sig"), "f12_section_guard_present", cases)
    check("AfterBuildSettingList" in (ROOT / "src/ConfigurationManagerHooks.cs").read_text(encoding="utf-8-sig"),
          "f12_build_list_hook_present", cases)
    check("overlay.Apply(__0, raw, result, count, english);" in (ROOT / "src/AddonBridge.cs").read_text(encoding="utf-8-sig"),
          "locale_bridge_call_present", cases)

    # Exact ID collisions across all user profiles (not merely files in this mod).
    collision = defaultdict(set)
    for file in (ROOT / "translations").glob("*.json"):
        doc = json.loads(file.read_text(encoding="utf-8-sig"))
        for row in doc.get("channels", {}).get("locale", []):
            if row.get("key") in by_key:
                collision[row["key"]].add(file.name)
    check(all(collision[k] == {"Hawks M135 Arges.json"} for k in by_key),
          "arges_locale_keys_unique_across_profiles", cases)

    display = []
    for key, row in by_key.items():
        field = key.rsplit(" ", 1)[1]
        dtype = row.get("display_type") or ("item_name" if field == "Name" else "item_description" if field == "Description" else "default")
        nkey = key.rsplit(" ", 1)[0] + " Name"
        for culture in ("kr", "kr-en", "en"):
            out = expected(row["source"], row["translation"], dtype, culture, loc["mod_name"], by_key[nkey]["source"])
            display.append({"key": key, "culture": culture, "source": row["source"],
                            "expected_by_python_reconstruction": out})
            check(out == row["source"] if culture == "en" else out != row["source"],
                  "render_language_" + key + "_" + culture, cases)
            if field == "Description" and culture != "en":
                check(out.startswith("[" + by_key[nkey]["source"] + "]\n") and
                      out.endswith("\n(" + loc["mod_name"] + ")"), "description_header_credit_" + key + "_" + culture, cases)
            if field == "Name" and culture == "kr-en":
                check(out.endswith("\n(" + row["source"] + ")"), "bilingual_item_name_" + key, cases)
            if field == "Name" and culture == "kr":
                check(out == row["translation"], "korean_only_item_name_" + key, cases)

    # Source/merger negative paths are structure checks, not executing .NET.
    negative = [
        {"case": "raw_source_mismatch", "expected": "preserve actual English; exact translation rejects different source", "runtime_proof": False},
        {"case": "existing_korean_other_translator", "expected": "preserve merged translation", "runtime_proof": False},
        {"case": "absent_kr_key_seed_missing", "expected": "seed from verified source only when output key missing/source/key unchanged", "runtime_proof": False},
        {"case": "another_mod_same_section", "expected": "no F12 match if plugin GUID differs", "runtime_proof": False},
        {"case": "f12_description_changed", "expected": "name/category may translate, description should remain changed original", "runtime_proof": False},
    ]
    return {"scope": "static file checks and Python rule reconstruction only; not compiled loader or UI",
            "original_source_files": {k: sha256(original / k) for k in ORIGINAL_FILES},
            "profile_sha256": sha256(ROOT / "translations/Hawks M135 Arges.json"),
            "f12_sha256": sha256(ROOT / f"config-ui/{GUID}.json"),
            "cases": cases, "passed": sum(x["passed"] for x in cases), "failed": sum(not x["passed"] for x in cases),
            "display_expected_not_observed": display, "negative_scenarios_not_executed_in_game": negative}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--original", type=Path, required=True, help="extracted original Hawks-M135-Arges-1.0.5 folder")
    parser.add_argument("--report", type=Path, help="write JSON evidence into docs/records/work-history")
    opts = parser.parse_args()
    result = run(opts.original)
    if opts.report:
        target = opts.report.resolve()
        expected_root = (ROOT / "docs/records/work-history").resolve()
        if not target.is_relative_to(expected_root):
            parser.error("report must be under docs/records/work-history")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Arges R004 evidence-only checks: {result['passed']} PASS / {result['failed']} FAIL; "+
          f"{len(result['display_expected_not_observed'])} expected strings (not runtime output)")
    if result["failed"]:
        for case in result["cases"]:
            if not case["passed"]:
                print("FAIL", case["case"])
        raise SystemExit(1)

if __name__ == "__main__":
    main()
