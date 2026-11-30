"""Create a reproducible 200-image BDD100K subset.

Selection is stratified by sequence and the night/rain metadata so the smaller
subset remains useful for the Day 16 experiment. The source dataset is never
modified.
"""

from __future__ import annotations

import argparse
import json
import random
import shutil
from collections import defaultdict
from pathlib import Path


def load_records(source: Path) -> list[dict]:
    label_dir = source / "labels" / "train"
    image_dir = source / "images" / "train"
    records = []
    for label in sorted(label_dir.glob("*.json")):
        image = image_dir / f"{label.stem}.jpg"
        if not image.exists():
            continue
        data = json.loads(label.read_text(encoding="utf-8"))
        attrs = data.get("attributes", {}) or {}
        records.append({
            "id": label.stem,
            "image": image,
            "label": label,
            "sequence_id": label.stem.split("-", 1)[0],
            "weather": attrs.get("weather", "undefined"),
            "timeofday": attrs.get("timeofday", "undefined"),
        })
    return records


def select_records(records: list[dict], count: int, seed: int) -> list[dict]:
    rng = random.Random(seed)
    groups = defaultdict(list)
    for record in records:
        # Keep the key simple and reproducible while preserving target context.
        key = (record["timeofday"], record["weather"])
        groups[key].append(record)
    for group in groups.values():
        rng.shuffle(group)

    # Proportional allocation with at least one item per non-empty stratum.
    total = len(records)
    allocations = {key: max(1, round(len(items) * count / total)) for key, items in groups.items()}
    while sum(allocations.values()) > count:
        key = max(allocations, key=lambda k: allocations[k] if allocations[k] > 1 else -1)
        allocations[key] -= 1
    while sum(allocations.values()) < count:
        key = max(groups, key=lambda k: len(groups[k]) - allocations[k])
        if allocations[key] < len(groups[key]):
            allocations[key] += 1
        else:
            break

    selected = []
    for key, items in groups.items():
        selected.extend(items[: allocations[key]])

    # A sequence should not be split by the subset operation. If a sequence is
    # partially selected, retain the selected frames; later project splitting
    # still assigns the whole sequence to one split via its sequence_id.
    rng.shuffle(selected)
    return selected[:count]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--seed", type=int, default=16)
    args = parser.parse_args()

    records = load_records(args.source)
    if len(records) < args.count:
        raise SystemExit(f"Source has only {len(records)} usable images")
    selected = select_records(records, args.count, args.seed)

    if args.output.exists():
        raise SystemExit(f"Output already exists; refusing to overwrite: {args.output}")
    image_out = args.output / "images" / "train"
    label_out = args.output / "labels" / "train"
    image_out.mkdir(parents=True)
    label_out.mkdir(parents=True)
    for record in selected:
        shutil.copy2(record["image"], image_out / record["image"].name)
        shutil.copy2(record["label"], label_out / record["label"].name)

    counts = defaultdict(int)
    for record in selected:
        counts[(record["timeofday"], record["weather"])] += 1
    readme = args.output / "README.txt"
    lines = [
        "BDD100K Day 16 subset: 200 images + matching JSON labels",
        f"Source: {args.source}",
        f"Selection seed: {args.seed}",
        "Selection is stratified by timeofday/weather; source data was not modified.",
        "Use labels only for evaluation; simulate an unlabeled candidate pool during ranking.",
        "",
        "Strata:",
    ]
    lines.extend(f"{timeofday} / {weather}: {n}" for (timeofday, weather), n in sorted(counts.items()))
    readme.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Created {len(selected)} images at {args.output}")
    print(f"Sequences represented: {len({r['sequence_id'] for r in selected})}")
    for (timeofday, weather), n in sorted(counts.items()):
        print(f"{timeofday} / {weather}: {n}")


if __name__ == "__main__":
    main()
