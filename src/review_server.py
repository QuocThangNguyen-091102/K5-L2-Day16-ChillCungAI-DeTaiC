"""Serve the HTML reviewer and save submitted labels into Task C evidence."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import subprocess
import sys
import threading
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SUBMIT_LOCK = threading.Lock()


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def summarize(selected: list[dict[str, str]], pairs: list[dict[str, str]]) -> list[dict[str, str]]:
    result = []
    for method in ("baseline", "proposed"):
        chosen = [row for row in selected if row.get("method") == method]
        checked = [row for row in pairs if row.get("method") == method]
        hard = sum(row.get("verified") == "true" for row in chosen)
        near = sum(row.get("near_duplicate") == "true" for row in checked)
        result.append(
            {
                "method": method,
                "n_selected": str(len(chosen)),
                "n_scenes": str(len({row.get("scene_id", "") for row in chosen})),
                "hard_samples_verified": str(hard),
                "hard_rate_verified": f"{hard}/{len(chosen)}",
                "pairs_checked": str(len(checked)),
                "near_duplicates": f"{near}/{len(checked)}",
                "pair_review_status": "completed_manual_html_review",
            }
        )
    return result


class ReviewHandler(SimpleHTTPRequestHandler):
    server_version = "TaskCReview/1.0"

    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.end_headers()

    def do_POST(self) -> None:
        if self.path != "/api/submit":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(size))
            selected = payload["selected"]
            pairs = payload["pairs"]
            if not isinstance(selected, list) or not isinstance(pairs, list):
                raise ValueError("selected and pairs must be arrays")

            with SUBMIT_LOCK:
                evidence = ROOT / "assignment" / "C" / "evidence"
                output = ROOT / "results" / "review_html" / "submitted"
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                backup = output / f"backup_{stamp}"
                backup.mkdir(parents=True, exist_ok=False)
                for name in ("selected.csv", "pairs.csv", "task_c_summary.csv"):
                    source = evidence / name
                    if source.exists():
                        shutil.copy2(source, backup / name)

                selected_fields = ["method", "rank", "sample_id", "verified", "reference", "scene_id"]
                pair_fields = ["method", "left_id", "right_id", "near_duplicate", "reference"]
                selected_rows = [{field: str(row.get(field, "")) for field in selected_fields} for row in selected]
                pair_rows = [{field: str(row.get(field, "")) for field in pair_fields} for row in pairs]
                write_csv(output / "selected_reviewed.csv", selected_fields, selected_rows)
                write_csv(output / "pairs_reviewed.csv", pair_fields, pair_rows)
                write_csv(evidence / "selected.csv", selected_fields, selected_rows)
                write_csv(evidence / "pairs.csv", pair_fields, pair_rows)
                write_csv(evidence / "task_c_summary.csv", list(summarize(selected_rows, pair_rows)[0]), summarize(selected_rows, pair_rows))

                validation = subprocess.run(
                    [sys.executable, "src/validate_submission.py"],
                    cwd=ROOT,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if validation.returncode != 0:
                    raise RuntimeError(validation.stderr.strip() or validation.stdout.strip())
                self._json(200, {"ok": True, "message": "review saved", "backup": str(backup.relative_to(ROOT))})
        except Exception as exc:  # noqa: BLE001 - return a readable browser error
            self._json(400, {"ok": False, "error": str(exc)})

    def _json(self, status: int, value: dict[str, object]) -> None:
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    print(f"Review server: http://{args.host}:{args.port}/results/review_html/review.html")
    print("Click Submit review in the browser; Ctrl+C stops the server.")
    server = ThreadingHTTPServer((args.host, args.port), lambda *a, **kw: ReviewHandler(*a, directory=str(ROOT), **kw))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
