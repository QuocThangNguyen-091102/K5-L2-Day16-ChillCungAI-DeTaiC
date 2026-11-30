"""Build the per-sample manifest required by the Day16 task-C template."""

from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selected", type=Path, default=Path("results/task_c_outputs/selected.csv"))
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    rows = list(csv.DictReader(args.selected.open(encoding="utf-8-sig", newline="")))
    unique = {}
    for row in rows:
        unique[row["sample_id"]] = row
    fields = [
        "sample_id", "source_name", "source_url", "source_version", "source_item_id",
        "access_date", "license_ref", "rights_status", "approved_use", "rights_checked_on",
        "rights_checked_by", "share_allowed", "transformations", "checksum", "role", "group_id",
    ]
    today = date.today().isoformat()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for sample_id in sorted(unique):
            row = unique[sample_id]
            writer.writerow({
                "sample_id": sample_id,
                "source_name": "BDD100K",
                "source_url": "https://www.bdd100k.com/",
                "source_version": "subset_200_final",
                "source_item_id": sample_id,
                "access_date": today,
                "license_ref": "BDD100K terms - verify",
                "rights_status": "review",
                "approved_use": "AI20K lab review",
                "rights_checked_on": today,
                "rights_checked_by": "group",
                "share_allowed": "review",
                "transformations": "subset and BDD-to-YOLO conversion",
                "checksum": "",
                "role": "pool",
                "group_id": row["scene_id"],
            })
    print(f"Wrote {len(unique)} per-sample rows to {args.output}")


if __name__ == "__main__":
    main()
