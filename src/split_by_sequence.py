"""Split a manifest by video sequence to prevent near-duplicate leakage."""

from __future__ import annotations

import argparse
import csv
import random
from collections import defaultdict
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, default=Path("data/manifests/all.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/manifests"))
    parser.add_argument("--seed", type=int, default=16)
    args = parser.parse_args()

    with args.manifest.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(list)
    for row in rows:
        groups[row["sequence_id"]].append(row)
    sequences = sorted(groups)
    random.Random(args.seed).shuffle(sequences)
    n = len(sequences)
    cut1, cut2 = round(n * 0.70), round(n * 0.85)
    assignments = {
        "candidate": set(sequences[:cut1]),
        "validation": set(sequences[cut1:cut2]),
        "test": set(sequences[cut2:]),
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for split, seqs in assignments.items():
        out = args.output_dir / f"{split}.csv"
        split_rows = [r for r in rows if r["sequence_id"] in seqs]
        with out.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(split_rows)
        print(f"{split}: {len(seqs)} sequences, {len(split_rows)} images -> {out}")


if __name__ == "__main__":
    main()
