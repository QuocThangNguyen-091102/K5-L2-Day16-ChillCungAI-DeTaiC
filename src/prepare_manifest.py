"""Build a BDD100K manifest for the Day 16 active-learning PoC.

The candidate-pool labels are used only for offline evaluation. Ranking in a
future Colab notebook must use model predictions and image embeddings only.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def crossing_like(objects: list[dict], width: float = 1280, height: float = 720) -> bool:
    """Static-image proxy for a motorcycle crossing-like scenario.

    A still image cannot prove motion. We flag a target object (motor/rider)
    whose center is in the central road-facing band and whose bottom is in the
    lower half of the image. This rule is an evaluation proxy and is documented
    in the report as a limitation.
    """
    for obj in objects:
        if obj.get("category") not in {"motor", "rider"}:
            continue
        box = obj.get("box2d") or {}
        try:
            x1, y1 = float(box["x1"]), float(box["y1"])
            x2, y2 = float(box["x2"]), float(box["y2"])
        except (KeyError, TypeError, ValueError):
            continue
        cx = ((x1 + x2) / 2) / width
        bottom = y2 / height
        if 0.30 <= cx <= 0.70 and bottom >= 0.50:
            return True
    return False


def build_row(label_path: Path, image_root: Path) -> dict:
    data = json.loads(label_path.read_text(encoding="utf-8"))
    objects = data.get("frames", [{}])[0].get("objects", [])
    attrs = data.get("attributes", {}) or {}
    image_path = image_root / f"{label_path.stem}.jpg"
    categories = [str(o.get("category", "")) for o in objects]
    target_objects = [o for o in objects if o.get("category") in {"motor", "rider"}]
    seq_id = label_path.stem.split("-", 1)[0]
    return {
        "image_path": str(image_path),
        "label_path": str(label_path),
        "image_id": label_path.stem,
        "sequence_id": seq_id,
        "weather": attrs.get("weather", "undefined"),
        "timeofday": attrs.get("timeofday", "undefined"),
        "scene": attrs.get("scene", "undefined"),
        "num_objects": len(objects),
        "num_motor": sum(c == "motor" for c in categories),
        "num_rider": sum(c == "rider" for c in categories),
        "has_motor_or_rider": bool(target_objects),
        "is_night": attrs.get("timeofday") == "night",
        "is_rainy": attrs.get("weather") == "rainy",
        "is_night_or_rain": attrs.get("timeofday") == "night" or attrs.get("weather") == "rainy",
        "is_crossing_like": crossing_like(objects),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("data/manifests/all.csv"))
    args = parser.parse_args()

    label_root = args.dataset / "labels" / "train"
    image_root = args.dataset / "images" / "train"
    labels = sorted(label_root.glob("*.json"))
    if not labels:
        raise SystemExit(f"No JSON labels found under {label_root}")

    rows = [build_row(p, image_root) for p in labels]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} rows to {args.output}")
    print(f"Sequences: {len({r['sequence_id'] for r in rows})}")
    for key in ("has_motor_or_rider", "is_crossing_like", "is_night", "is_rainy", "is_night_or_rain"):
        print(f"{key}: {sum(bool(r[key]) for r in rows)}")


if __name__ == "__main__":
    main()
