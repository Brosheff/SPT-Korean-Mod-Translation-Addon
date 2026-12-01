#!/usr/bin/env python3
"""Optional, source-grounded audit of WTT CommonLib 3.0.6 Aishi clothing locale rows.

This is not a build requirement and does not establish runtime SPT registration.
"""
import argparse
import copy
import json
import pathlib
from collections import Counter

DIRS = {
    "db/CustomClothing": "always",
    "db/AishiAndFemaleClothes/Clothing": "dlc.femaleclothes",
    "db/AishiAndWAAC/Clothing": "com.wtt.waac",
}


def source_configs(aishi):
    rows = []
    for directory, condition in DIRS.items():
        folder = aishi / directory
        if not folder.is_dir():
            raise ValueError(f"Missing clothing folder: {folder}")
        for source in sorted(folder.glob("*.json")):
            raw = json.loads(source.read_text(encoding="utf-8-sig"))
            if not isinstance(raw, list):
                raise ValueError(f"Not a clothing configuration array: {source}")
            for ix, cfg in enumerate(raw):
                suite = cfg.get("suiteId")
                locale = (cfg.get("locales") or {}).get("en") or {}
                if not suite or not locale.get("name") or not locale.get("description"):
                    raise ValueError(f"Missing suite/English fields: {source}:{ix}")
                rows.append((suite, locale, str(source.relative_to(aishi)), condition))
    if len(rows) != 301 or len({item[0] for item in rows}) != len(rows):
        raise ValueError(f"Expected 301 unique Aishi suites; got {len(rows)}")
    return rows


def inspect(profile, configs):
    rows = profile["channels"]["locale"]
    by_key = {}
    for i, row in enumerate(rows):
        by_key.setdefault(row["key"], []).append((i, row))
    name_translations = {r["source"]: r["translation"] for r in profile["channels"]["small_ui"]
                         if r.get("id", "").startswith("aishi.wardrobe.clothing.name.")}
    description_translations = {r["source"]: r["translation"] for r in profile["channels"]["small_ui"]
                                if r.get("id", "").startswith("aishi.wardrobe.clothing.description.")}
    errors = []
    selected = []
    for suite, en, filename, cond in configs:
        for key, expected, kind in (
            (suite, en["name"], "item_name"),
            (suite + " Name", en["name"], "item_name"),
            (suite + " Description", en["description"], "item_description"),
        ):
            matches = by_key.get(key, [])
            if len(matches) != 1:
                errors.append(f"Missing/duplicate {key}: {len(matches)}")
                continue
            idx, row = matches[0]
            selected.append(key)
            if row.get("source") != expected:
                errors.append(f"Source mismatch {key} @ {filename}")
            if row.get("display_type") != kind:
                errors.append(f"Display type mismatch {key}")
            if row.get("match_mode") != "exact":
                errors.append(f"Match mode not exact {key}")
            if not row.get("translation"):
                errors.append(f"Missing Korean text {key}")
            expected_translation = (
                description_translations.get(expected) if kind == "item_description"
                else name_translations.get(expected, expected if expected == "USEC ISB TACRES" else None)
            )
            if expected_translation is None or row.get("translation") != expected_translation:
                errors.append(f"Korean translation differs from existing verified clothing text {key}")
            if kind == "item_description" and row.get("name_key") != suite + " Name":
                errors.append(f"Wrong description name link {key}")
    if len(selected) != 903 or len(set(selected)) != 903:
        errors.append(f"Coverage mismatch: {len(selected)} keys checked")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--aishi-source", type=pathlib.Path, required=True)
    parser.add_argument("--wtt-source", type=pathlib.Path, required=True)
    parser.add_argument("--profile", type=pathlib.Path, default=pathlib.Path("translations/ISB Aishi.json"))
    parser.add_argument("--negative-tests", action="store_true")
    args = parser.parse_args()
    aishi, wtt = args.aishi_source, args.wtt_source
    source = (wtt / "WTT-ServerCommonLib/Services/WTTCustomClothingService.cs").read_text(encoding="utf-8-sig")
    for fragment in (
        "HandleLocale(config, config.SuiteId!)",
        'var itemKey = clothingId;',
        'var nameKey = $"{clothingId} Name";',
        'var descriptionKey = $"{clothingId} Description";',
        'localeData[itemKey] = nameValue;',
        'localeData[nameKey] = nameValue;',
        'localeData[descriptionKey] = descriptionValue;',
        'config.Locales.GetValueOrDefault("en")',
    ):
        if fragment not in source:
            raise ValueError(f"WTT registration code differs: {fragment}")
    aishi_calls = (aishi / "aishi_trader.cs").read_text(encoding="utf-8-sig")
    for fragment in ('CreateCustomClothing(assembly);', '"AishiAndFemaleClothes"', '"AishiAndWAAC"'):
        if fragment not in aishi_calls:
            raise ValueError(f"Aishi registration code differs: {fragment}")
    configs = source_configs(aishi)
    profile = json.loads(args.profile.read_text(encoding="utf-8-sig"))
    errors = inspect(profile, configs)
    if errors:
        raise ValueError("Failed WTT clothing audit:\n" + "\n".join(errors[:25]))
    if args.negative_tests:
        for field, damage in (
            ("source", "intentionally broken English"),
            ("translation", "intentionally mistranslated"),
            ("display_type", "default"),
            ("match_mode", "item_decorated"),
            ("name_key", "wrong_name_key"),
        ):
            altered = copy.deepcopy(profile)
            rows = altered["channels"]["locale"]
            matching = next(row for row in rows if row["key"] == configs[0][0] + (" Description" if field == "name_key" else " Name"))
            matching[field] = damage
            if not inspect(altered, configs):
                raise ValueError(f"Negative test for {field} was not detected")
        altered = copy.deepcopy(profile)
        altered["channels"]["locale"] = [row for row in altered["channels"]["locale"] if row["key"] != configs[0][0]]
        if not inspect(altered, configs):
            raise ValueError("Negative test for omitted suite key was not detected")
        print("OK: 6 intentional regressions detected")
    counts=Counter("source_kept" if row["source"] == row["translation"] else "translated" for row in profile["channels"]["locale"] if row["key"] in {key for suite,_,_,_ in configs for key in (suite, suite + " Name",suite + " Description")})
    print(f"OK: {len(configs)} Aishi suites; 903 exact WTT locale keys; {counts['translated']} translated, {counts['source_kept']} preserved names")
    print("NOTE: no WTT server execution, load order, or game UI validation was performed")

if __name__ == "__main__":
    main()
