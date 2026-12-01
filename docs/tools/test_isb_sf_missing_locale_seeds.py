"""ISB Special Forces 2.0.2: historical en.json mappings and scoped seed regression.

Static assertions only. This does not execute the C# loader or the SPT game.
"""
from __future__ import annotations

import copy
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SF = ROOT / "translations" / "ISB Special Forces.json"
RECORD = (ROOT / "docs/records/work-history/20261031-screenshot-locale-failures"
          / "sf-original-en-coverage.tsv")
LOADER = ROOT / "src/ClientLocaleModOverlay.cs"


def is_target(item: dict[str, str]) -> bool:
    path = item["file"]
    quest = path.endswith("/CustomQuests/690766de550bc322a810ea1e/Locales/en.json")
    lab = (path.endswith("/CustomLocales/en.json")
           and item["key"].startswith("isb_labs_")
           and item["key"].rsplit(" ", 1)[-1] in {"Name", "Description", "Option"})
    return bool((quest and item["english"].strip()) or lab)


def check_row(row: dict, item: dict[str, str]) -> None:
    assert row["key"] == item["key"]
    assert row["source"] == item["english"], row["key"]
    assert row["translation"].strip(), row["key"]
    assert row.get("seed_missing") is True, row["key"]
    assert item["status"] == "exact_source_registered", row["key"]


def main() -> None:
    profile = json.loads(SF.read_text(encoding="utf-8-sig"))
    with RECORD.open(encoding="utf-8-sig", newline="") as stream:
        source_rows = [r for r in csv.DictReader(stream, delimiter="\t") if is_target(r)]
    assert len(source_rows) == 33
    assert len({r["key"] for r in source_rows}) == 33
    all_rows = profile["channels"]["locale"]
    index = {r["key"]: r for r in all_rows}
    assert len(index) == len(all_rows)
    for item in source_rows:
        check_row(index[item["key"]], item)

    assert sum(r["file"].endswith("/CustomQuests/690766de550bc322a810ea1e/Locales/en.json")
               for r in source_rows) == 24
    assert sum(r["key"].startswith("isb_labs_") for r in source_rows) == 9

    # Deliberately break each security check to verify that this test is sensitive to regressions.
    sample = source_rows[0]
    bad = copy.deepcopy(index[sample["key"]])
    bad.pop("seed_missing")
    try:
        check_row(bad, sample)
    except AssertionError:
        pass
    else:
        raise AssertionError("Missing seed_missing escaped detection")
    bad = copy.deepcopy(index[sample["key"]])
    bad["source"] = "wrong English"
    try:
        check_row(bad, sample)
    except AssertionError:
        pass
    else:
        raise AssertionError("Wrong original escaped detection")

    # C# source-branch check; runtime behavior is NOT asserted by this Python test.
    code = LOADER.read_text(encoding="utf-8-sig")
    for required in (
        'if (!candidates.Any(e => (bool)e["seed_missing"]))',
        'if (!presentInRaw && !(bool)e["seed_missing"]) continue;',
        'if (!LocaleMode.IsKoreanCulture(locale)) return;',
    ):
        assert required in code, "C# seed gate missing: " + required

    print("PASS: 33/33 audited keys (24 quest, 9 labs), translation/original exact")
    print("PASS: missing-flag and altered-English negative tests")
    print("PASS: C# missing-key/opt-in/Korean-culture guards exist (source inspection only)")


if __name__ == "__main__":
    main()
