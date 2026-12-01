#!/usr/bin/env python3
"""Source-side SF global-locales gap inventory, not a runtime coverage test."""
import argparse
import csv
import json
from pathlib import Path


def run(source: Path, profile: Path, output: Path):
    root = source / "Server" / "db"
    if not root.is_dir():
        raise SystemExit(f"No Special Forces source db directory: {root}")
    document = json.loads(profile.read_text(encoding="utf-8"))
    if document.get("mod_id") != "com.samc137.isbspecialforces":
        raise SystemExit("Unexpected SF profile mod_id")
    locale = document["channels"]["locale"]
    by_key = {}
    for row in locale:
        by_key.setdefault(row["key"], []).append(row)
    results = []
    for path in sorted(root.rglob("en.json")):
        values = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(values, dict):
            continue
        for key, source_text in values.items():
            if not isinstance(source_text, str) or not source_text:
                continue
            matches = by_key.get(key, [])
            if not matches:
                status = "unregistered_review_required"
            elif any(r["source"] == source_text for r in matches):
                status = "exact_source_registered"
            else:
                status = "key_present_source_mismatch"
            results.append({"file": path.relative_to(source).as_posix(), "key": key,
                            "english": source_text, "status": status})
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=["file", "key", "english", "status"], delimiter="\t")
        writer.writeheader()
        writer.writerows(results)
    from collections import Counter
    counts = Counter(r["status"] for r in results)
    print(f"Reviewed source rows: {len(results)}; {dict(counts)}")
    print(f"Inventory: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Unpacked ISB Special Forces root")
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.source, args.profile, args.output)
