"""Create a local HTML reviewer for selected images and image pairs.

The generated HTML is a local review artifact and is intentionally ignored by
Git. Images can come from the local BDD100K directory or from a CSV map of
Drive file URLs.
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
from pathlib import Path


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def file_uri(path: Path) -> str:
    return path.resolve().as_uri()


def read_image_map(path: Path | None) -> dict[str, str]:
    if path is None:
        return {}
    rows = read_csv(path)
    result = {}
    for row in rows:
        sample_id = row.get("sample_id")
        image_url = row.get("image_url")
        if not sample_id or not image_url:
            continue
        match = re.search(r"/file/d/([^/]+)", image_url)
        result[sample_id] = (
            f"https://drive.google.com/uc?export=view&id={match.group(1)}"
            if match
            else image_url
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--selected", type=Path, required=True)
    parser.add_argument("--pairs", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument(
        "--image-map",
        type=Path,
        help="Optional CSV with sample_id,image_url; mapped IDs use these URLs instead of local files.",
    )
    parser.add_argument(
        "--image-dir",
        type=Path,
        help="Optional local review cache directory; when present it takes priority over Drive URLs.",
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    selected = read_csv(args.selected)
    pairs = read_csv(args.pairs)
    by_id = {row["sample_id"]: row for row in selected}
    image_root = args.dataset / "images" / "train"
    image_map = read_image_map(args.image_map)
    output = args.output

    def image_url(sample_id: str) -> str:
        if args.image_dir is not None:
            cached = args.image_dir / f"{sample_id}.jpg"
            if cached.exists():
                try:
                    return cached.resolve().relative_to(output.parent.resolve()).as_posix()
                except ValueError:
                    return file_uri(cached)
        return image_map.get(sample_id, file_uri(image_root / f"{sample_id}.jpg"))

    selected_payload = []
    for row in selected:
        item = dict(row)
        item["image"] = image_url(row["sample_id"])
        selected_payload.append(item)

    pair_payload = []
    for row in pairs:
        item = dict(row)
        item["left_image"] = image_url(row["left_id"])
        item["right_image"] = image_url(row["right_id"])
        item["left_label"] = f"{row['left_id']} ({by_id.get(row['left_id'], {}).get('method', '?')})"
        item["right_label"] = f"{row['right_id']} ({by_id.get(row['right_id'], {}).get('method', '?')})"
        pair_payload.append(item)

    payload = json.dumps({"selected": selected_payload, "pairs": pair_payload}, ensure_ascii=False)
    output.parent.mkdir(parents=True, exist_ok=True)
    document = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Day 16 Task C review</title>
<style>
body{font:15px system-ui;margin:24px;color:#17202a}h1{margin-bottom:4px}.note{color:#53606d}.grid{display:grid;grid-template-columns:repeat(4,minmax(180px,1fr));gap:12px}.card{border:1px solid #ccd3da;border-radius:8px;padding:8px}.card img{width:100%;height:130px;object-fit:cover;background:#eee}.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px;border:1px solid #ccd3da;border-radius:8px;padding:10px;margin:12px 0}.pair img{width:100%;height:220px;object-fit:contain;background:#111}.controls{margin:8px 0}.method{color:#0b5cad;font-weight:700}button{padding:8px 12px;margin:4px 4px 12px 0;cursor:pointer}label{margin-right:12px}
</style></head><body>
<h1>Day 16 — Đề C visual review</h1><p class="note">Review selected hard-sample labels and near-duplicate pairs. Images may be local files or Drive links; keep this generated HTML out of Git.</p>
<button onclick="submitReview()">Submit review</button><button onclick="downloadSelected()">Download selected_reviewed.csv</button><button onclick="downloadPairs()">Download pairs_reviewed.csv</button><span id="status" class="note"></span>
<h2>Selected images</h2><div id="selected" class="grid"></div><h2>Pairs</h2><div id="pairs"></div>
<script>
const data=__PAYLOAD__;
const esc=s=>String(s??'').replace(/[&<>\"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
document.getElementById('selected').innerHTML=data.selected.map((r,i)=>`<div class="card"><img src="${r.image}"><div class="method">${esc(r.method)} #${esc(r.rank)}</div><div>${esc(r.sample_id)}</div><label><input type="checkbox" id="hard-${i}" ${r.verified==='true'?'checked':''}> hard: night/rainy</label></div>`).join('');
document.getElementById('pairs').innerHTML=data.pairs.map((r,i)=>`<div class="pair"><div><img src="${r.left_image}"><div>${esc(r.left_label)}</div></div><div><img src="${r.right_image}"><div>${esc(r.right_label)}</div></div><div class="controls"><label><input type="radio" name="near-${i}" value="true" ${r.near_duplicate==='true'?'checked':''}> near duplicate</label><label><input type="radio" name="near-${i}" value="false" ${r.near_duplicate!=='true'?'checked':''}> different</label></div></div>`).join('');
function csv(rows,fields){return [fields.join(','),...rows.map(r=>fields.map(f=>`"${String(r[f]??'').replaceAll('"','""')}"`).join(','))].join('\\n');}
function save(name,text){const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{type:'text/csv'}));a.download=name;a.click();}
function reviewRows(){const selectedRows=data.selected.map((r,i)=>({...r,verified:document.getElementById('hard-'+i).checked?'true':'false',reference:'manual_html_review'}));const pairRows=data.pairs.map((r,i)=>({...r,near_duplicate:(document.querySelector(`input[name="near-${i}"]:checked`)||{}).value||'false',reference:'manual_html_review'}));return {selected:selectedRows,pairs:pairRows};}
async function submitReview(){const status=document.getElementById('status');status.textContent=' Saving...';try{const response=await fetch('http://127.0.0.1:8765/api/submit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(reviewRows())});const result=await response.json();if(!response.ok)throw new Error(result.error||'submit failed');status.textContent=' Saved to assignment/C/evidence';}catch(error){status.textContent=' Start review_server.py first ('+error.message+')';}}
function downloadSelected(){const fields=['method','rank','sample_id','verified','reference','scene_id'];save('selected_reviewed.csv',csv(reviewRows().selected,fields));}
function downloadPairs(){const fields=['method','left_id','right_id','near_duplicate','reference'];save('pairs_reviewed.csv',csv(reviewRows().pairs,fields));}
</script></body></html>""".replace("__PAYLOAD__", payload)
    output.write_text(document, encoding="utf-8")
    print(f"wrote reviewer: {output}")


if __name__ == "__main__":
    main()
