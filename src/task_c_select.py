"""Reproducible selector for Day 16 assignment C.

Ranking uses only image pixels/embeddings. BDD metadata is used after selection
to describe hard samples, never to rank the candidate pool.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from sklearn.decomposition import PCA
from sklearn.metrics import pairwise_distances


def build_table(data_root: Path) -> pd.DataFrame:
    image_root = data_root / "images" / "train"
    label_root = data_root / "labels" / "train"
    rows = []
    for label_path in sorted(label_root.glob("*.json")):
        data = json.loads(label_path.read_text(encoding="utf-8"))
        attrs = data.get("attributes", {}) or {}
        rows.append(
            {
                "sample_id": label_path.stem,
                "image_path": str(image_root / f"{label_path.stem}.jpg"),
                "scene_id": label_path.stem.split("-", 1)[0],
                "weather": attrs.get("weather", "unknown"),
                "timeofday": attrs.get("timeofday", "unknown"),
            }
        )
    if not rows:
        raise FileNotFoundError(f"No BDD100K JSON labels found under {label_root}")
    return pd.DataFrame(rows)


def split_by_scene(df: pd.DataFrame, seed: int) -> pd.DataFrame:
    rng = random.Random(seed)
    scenes = sorted(df.scene_id.unique())
    rng.shuffle(scenes)
    n1, n2 = round(len(scenes) * 0.70), round(len(scenes) * 0.85)
    candidate = set(scenes[:n1])
    dev = set(scenes[n1:n2])
    result = df.copy()
    result["split"] = result.scene_id.map(
        lambda value: "candidate" if value in candidate else ("dev" if value in dev else "test")
    )
    return result


def image_embedding(path: str) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB").resize((32, 32)), dtype=np.float32).reshape(-1) / 255.0


def select_diverse(candidate: pd.DataFrame, k: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    vectors = np.stack([image_embedding(path) for path in candidate.image_path])
    reduced = PCA(n_components=min(32, len(candidate) - 1), random_state=seed).fit_transform(vectors)
    distances = pairwise_distances(reduced)
    start = int(np.argmax(np.linalg.norm(reduced, axis=1)))
    chosen = [start]
    while len(chosen) < min(k, len(candidate)):
        remaining = [i for i in range(len(candidate)) if i not in chosen]
        chosen.append(max(remaining, key=lambda i: min(distances[i, j] for j in chosen)))
    baseline = np.random.default_rng(seed).choice(len(candidate), size=min(k, len(candidate)), replace=False)
    return baseline, np.asarray(chosen, dtype=int)


def write_outputs(df: pd.DataFrame, baseline: np.ndarray, proposed: np.ndarray, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    selections = {"baseline": baseline, "proposed": proposed}
    selected_frames = []
    for method, indices in selections.items():
        method_dir = output / method
        method_dir.mkdir(parents=True, exist_ok=True)
        selected = df.iloc[indices].copy()
        selected["method"] = method
        selected["rank"] = range(1, len(selected) + 1)
        selected["verified"] = False
        selected["reference"] = "manual_review_required"
        selected_frames.append(selected[["method", "rank", "sample_id", "verified", "reference", "scene_id"]])
        selected[["method", "rank", "sample_id", "verified", "reference", "scene_id"]].to_csv(
            method_dir / "selected.csv", index=False
        )
    pd.concat(selected_frames, ignore_index=True).to_csv(output / "selected.csv", index=False)

    pair_rows = []
    for method, indices in selections.items():
        for left, right in zip(indices[::2], indices[1::2]):
            pair_rows.append(
                {
                    "method": method,
                    "left_id": df.iloc[left].sample_id,
                    "right_id": df.iloc[right].sample_id,
                    "near_duplicate": False,
                    "reference": "manual_review_required",
                }
            )
    pd.DataFrame(pair_rows).to_csv(output / "pairs.csv", index=False)

    summary = []
    for method, indices in selections.items():
        selected = df.iloc[indices]
        hard = (selected.timeofday == "night") | (selected.weather == "rainy")
        summary.append(
            {
                "method": method,
                "n_selected": len(selected),
                "n_scenes": selected.scene_id.nunique(),
                "hard_samples_pending_review": int(hard.sum()),
                "hard_rate_pending_review": float(hard.mean()),
                "pair_review_status": "pending_manual_review",
            }
        )
    pd.DataFrame(summary).to_csv(output / "task_c_summary.csv", index=False)
    print(f"Wrote Task C outputs to {output}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results/task_c_outputs"))
    parser.add_argument("--k", type=int, default=20)
    parser.add_argument("--seed", type=int, default=16)
    args = parser.parse_args()
    if not 15 <= args.k <= 25:
        raise ValueError("Task C requires 15 <= K <= 25")
    df = split_by_scene(build_table(args.dataset), args.seed)
    candidate = df[df.split == "candidate"].reset_index(drop=True)
    baseline, proposed = select_diverse(candidate, args.k, args.seed)
    write_outputs(candidate, baseline, proposed, args.output)
    print(df.groupby("split").size())


if __name__ == "__main__":
    main()
