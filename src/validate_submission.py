"""Validate the Day 16 C submission tables without judging visual labels."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--submission", type=Path, default=Path("assignment/C/submission.json"))
    args = parser.parse_args()
    root = args.submission.parent
    submission = json.loads(args.submission.read_text(encoding="utf-8"))
    protocol = submission["protocol"]
    k = protocol["k"]
    if submission["schema"] != "day16-codex-v1" or submission["track"] != "C":
        raise ValueError("invalid schema or track")
    if not isinstance(k, int) or not 15 <= k <= 25:
        raise ValueError("protocol.k must be between 15 and 25")

    manifest = {row["sample_id"]: row for row in rows(root / "data_manifest.csv")}
    selected = rows(root / "evidence" / "selected.csv")
    pairs = rows(root / "evidence" / "pairs.csv")
    summary = rows(root / "evidence" / "task_c_summary.csv")
    if not selected:
        raise ValueError("selected.csv is still empty")
    if len(summary) != 2:
        raise ValueError("summary must contain baseline and proposed")

    for method in ("baseline", "proposed"):
        chosen = [row for row in selected if row["method"] == method]
        if len(chosen) != k:
            raise ValueError(f"{method}: expected {k} selected rows, got {len(chosen)}")
        if [int(row["rank"]) for row in chosen] != list(range(1, k + 1)):
            raise ValueError(f"{method}: ranks must be 1..K")
        if any(row["sample_id"] not in manifest for row in chosen):
            raise ValueError(f"{method}: selected sample missing from manifest")
        method_pairs = [row for row in pairs if row["method"] == method]
        ids = {row["sample_id"] for row in chosen}
        if any(row["left_id"] not in ids or row["right_id"] not in ids for row in method_pairs):
            raise ValueError(f"{method}: pair references unknown sample")
    print("PASS: submission schema, K, ranks, manifest links, and pair references")


if __name__ == "__main__":
    main()
