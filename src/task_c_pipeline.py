"""Reproducible implementation for Day 16, Assignment C.

The selector never uses BDD metadata to rank candidates. Metadata is retained
only for post-selection review of the hard-sample rule.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.decomposition import PCA
from sklearn.metrics import pairwise_distances


def read_catalog(dataset: Path) -> pd.DataFrame:
    image_root = dataset / "images" / "train"
    label_root = dataset / "labels" / "train"
    rows: list[dict[str, str]] = []
    for label_path in sorted(label_root.glob("*.json")):
        data = json.loads(label_path.read_text(encoding="utf-8"))
        attrs = data.get("attributes") or {}
        image_path = image_root / f"{label_path.stem}.jpg"
        if not image_path.exists():
            raise FileNotFoundError(f"Missing image for {label_path.name}: {image_path}")
        rows.append(
            {
                "sample_id": label_path.stem,
                "image_path": str(image_path),
                "scene_id": label_path.stem.split("-", 1)[0],
                "weather": str(attrs.get("weather", "unknown")),
                "timeofday": str(attrs.get("timeofday", "unknown")),
            }
        )
    if not rows:
        raise FileNotFoundError(f"No labels found under {label_root}")
    return pd.DataFrame(rows).sort_values("sample_id").reset_index(drop=True)


def split_by_scene(catalog: pd.DataFrame, seed: int) -> pd.DataFrame:
    scenes = sorted(catalog["scene_id"].unique())
    random.Random(seed).shuffle(scenes)
    candidate_end = round(len(scenes) * 0.70)
    dev_end = round(len(scenes) * 0.85)
    split_by_id = {
        scene: "candidate" if i < candidate_end else "dev" if i < dev_end else "test"
        for i, scene in enumerate(scenes)
    }
    result = catalog.copy()
    result["split"] = result["scene_id"].map(split_by_id)
    return result


def pixel_embedding(path: str) -> np.ndarray:
    """A deterministic unlabeled image representation.

    RGB pixels and a small grayscale thumbnail make the representation
    transparent and runnable without downloading model weights.
    """
    with Image.open(path) as image:
        rgb = np.asarray(image.convert("RGB").resize((32, 32)), dtype=np.float32) / 255.0
    gray = rgb.mean(axis=2, keepdims=True)
    return np.concatenate([rgb, gray], axis=2).reshape(-1)


def select_indices(candidate: pd.DataFrame, k: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    if not 15 <= k <= 25:
        raise ValueError("Assignment C requires 15 <= K <= 25")
    if k > len(candidate):
        raise ValueError("K cannot exceed candidate pool size")

    features = np.stack([pixel_embedding(path) for path in candidate["image_path"]])
    components = min(32, len(candidate) - 1)
    embedded = PCA(n_components=components, random_state=seed).fit_transform(features)
    distances = pairwise_distances(embedded, metric="euclidean")

    # Baseline: random sample from the exact same candidate pool.
    baseline = np.random.default_rng(seed).choice(len(candidate), size=k, replace=False)

    # Proposed: deterministic greedy farthest-first selection.
    chosen = [0]
    while len(chosen) < k:
        remaining = [i for i in range(len(candidate)) if i not in chosen]
        best = max(remaining, key=lambda i: (min(distances[i, j] for j in chosen), -i))
        chosen.append(best)
    return baseline.astype(int), np.asarray(chosen, dtype=int)


def write_pending(catalog: pd.DataFrame, baseline: np.ndarray, proposed: np.ndarray, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    selections = {"baseline": baseline, "proposed": proposed}
    selected_rows: list[dict[str, object]] = []
    pair_rows: list[dict[str, object]] = []
    for method, indices in selections.items():
        rows = catalog.iloc[indices].reset_index(drop=True)
        for rank, row in rows.iterrows():
            selected_rows.append(
                {
                    "method": method,
                    "rank": rank + 1,
                    "sample_id": row.sample_id,
                    "verified": False,
                    "reference": "pending_manual_review",
                    "scene_id": row.scene_id,
                }
            )
        for left, right in zip(rows.iloc[::2].itertuples(), rows.iloc[1::2].itertuples()):
            pair_rows.append(
                {
                    "method": method,
                    "left_id": left.sample_id,
                    "right_id": right.sample_id,
                    "near_duplicate": False,
                    "reference": "pending_manual_review",
                }
            )
    pd.DataFrame(selected_rows).to_csv(output / "selected_pending.csv", index=False)
    pd.DataFrame(pair_rows).to_csv(output / "pairs_pending.csv", index=False)
    catalog.to_csv(output / "catalog_with_split.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results/task_c_run"))
    parser.add_argument("--k", type=int, default=20)
    parser.add_argument("--seed", type=int, default=16)
    args = parser.parse_args()

    catalog = split_by_scene(read_catalog(args.dataset), args.seed)
    candidate = catalog[catalog["split"] == "candidate"].reset_index(drop=True)
    baseline, proposed = select_indices(candidate, args.k, args.seed)
    write_pending(candidate, baseline, proposed, args.output)
    print(catalog.groupby("split").size().to_string())
    print(f"candidate={len(candidate)} K={args.k} seed={args.seed}")
    print(f"wrote pending outputs to {args.output}")


if __name__ == "__main__":
    main()
