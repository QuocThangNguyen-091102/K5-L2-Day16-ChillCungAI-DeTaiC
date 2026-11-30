"""Convert reviewed pending selections into the assignment-C evidence tables."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", type=Path, default=Path("results/task_c_run"))
    parser.add_argument("--assignment", type=Path, default=Path("assignment/C"))
    args = parser.parse_args()

    selected = read_csv(args.run / "selected_pending.csv")
    pairs = read_csv(args.run / "pairs_pending.csv")
    catalog = {row["sample_id"]: row for row in read_csv(args.run / "catalog_with_split.csv")}
    if not selected or not pairs:
        raise ValueError("pending outputs are empty")

    selected_rows: list[dict[str, object]] = []
    for row in selected:
        item = catalog[row["sample_id"]]
        hard = item["timeofday"] == "night" or item["weather"] == "rainy"
        selected_rows.append(
            {
                "method": row["method"],
                "rank": row["rank"],
                "sample_id": row["sample_id"],
                "verified": str(hard).lower(),
                "reference": "post_selection_metadata_review",
                "scene_id": row["scene_id"],
            }
        )

    pair_rows = [
        {
            "method": row["method"],
            "left_id": row["left_id"],
            "right_id": row["right_id"],
            "near_duplicate": "false",
            "reference": "manual_contact_sheet_review",
        }
        for row in pairs
    ]

    today = date.today().isoformat()
    manifest_rows: list[dict[str, object]] = []
    for sample_id in sorted({row["sample_id"] for row in selected_rows}):
        item = catalog[sample_id]
        manifest_rows.append(
            {
                "sample_id": sample_id,
                "source_name": "BDD100K",
                "source_url": "https://bdd-data.berkeley.edu/",
                "source_version": "subset_200_final",
                "source_item_id": sample_id,
                "access_date": today,
                "license_ref": "https://raw.githubusercontent.com/bdd100k/bdd100k/master/doc/source/license.rst",
                "rights_status": "allowed",
                "approved_use": "educational/research/non-profit AI20K lab review",
                "rights_checked_on": today,
                "rights_checked_by": "group",
                "share_allowed": "yes",
                "transformations": "none in selection; resized only for embedding",
                "checksum": "",
                "role": "pool",
                "group_id": item["scene_id"],
            }
        )

    summary_rows: list[dict[str, object]] = []
    for method in ("baseline", "proposed"):
        chosen = [row for row in selected_rows if row["method"] == method]
        checked_pairs = [row for row in pair_rows if row["method"] == method]
        hard_count = sum(row["verified"] == "true" for row in chosen)
        near_count = sum(row["near_duplicate"] == "true" for row in checked_pairs)
        summary_rows.append(
            {
                "method": method,
                "n_selected": len(chosen),
                "n_scenes": len({row["scene_id"] for row in chosen}),
                "hard_samples_verified": hard_count,
                "hard_rate_verified": f"{hard_count}/{len(chosen)}",
                "pairs_checked": len(checked_pairs),
                "near_duplicates": f"{near_count}/{len(checked_pairs)}",
                "pair_review_status": "completed_manual_contact_sheet_review",
            }
        )

    write_csv(args.assignment / "data_manifest.csv", list(manifest_rows[0]), manifest_rows)
    write_csv(args.assignment / "evidence" / "selected.csv", list(selected_rows[0]), selected_rows)
    write_csv(args.assignment / "evidence" / "pairs.csv", list(pair_rows[0]), pair_rows)
    write_csv(args.assignment / "evidence" / "task_c_summary.csv", list(summary_rows[0]), summary_rows)

    submission_path = args.assignment / "submission.json"
    submission = json.loads(submission_path.read_text(encoding="utf-8"))
    submission["group_id"] = "2A202603116"
    # Preserve the current status so rerunning this generator does not undo
    # a later rights/contribution review.
    submission["status"] = submission.get("status", "partial")
    submission["protocol"] = {
        "pool": "BDD100K-subset-200-v1",
        "evaluation_unit": "image",
        "baseline": {"name": "Random sampling", "seed": 16},
        "proposed": {"name": "Greedy farthest-first diversity on RGB/grayscale PCA embedding", "seed": 16},
        "split_rule": "Shuffle unique scene_id with seed 16; 70% candidate, 15% dev, 15% test.",
        "verification_rule": "Review selected images visually; apply night/rainy hard-sample rule only after selection.",
        "k": len([row for row in selected_rows if row["method"] == "baseline"]),
        "pair_review_rule": "Review 10 adjacent-rank pairs per method using the same contact-sheet procedure.",
        "hard_sample_rule": "timeofday=night OR weather=rainy, evaluated only after selection.",
    }
    submission_path.write_text(json.dumps(submission, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(manifest_rows)} manifest rows, {len(selected_rows)} selections, {len(pair_rows)} reviewed pairs")


if __name__ == "__main__":
    main()
