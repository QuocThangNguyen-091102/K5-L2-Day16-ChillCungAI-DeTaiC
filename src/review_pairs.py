"""Create a visual browser-based reviewer for Task C pairs.csv.

The generated HTML is self-contained: click True/False for each pair, then
download the completed CSV. No image or dataset is uploaded anywhere.
"""

from __future__ import annotations

import argparse
import base64
import csv
import html
import mimetypes
import webbrowser
from pathlib import Path


def image_data(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def find_image(image_root: Path, sample_id: str) -> Path | None:
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        candidate = image_root / f"{sample_id}{ext}"
        if candidate.exists():
            return candidate
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Review Task C image pairs visually")
    parser.add_argument("--pairs", type=Path, default=Path("results/task_c_outputs/pairs.csv"))
    parser.add_argument("--dataset", type=Path, default=Path(r"D:\BDD100K\subset_200_final"))
    parser.add_argument("--output", type=Path, default=Path("results/pair_review/review_pairs.html"))
    parser.add_argument("--open", action="store_true", help="open the generated reviewer in the default browser")
    args = parser.parse_args()

    image_root = args.dataset / "images" / "train"
    rows = list(csv.DictReader(args.pairs.open(encoding="utf-8-sig", newline="")))
    if not rows:
        raise SystemExit(f"Không có cặp ảnh trong {args.pairs}")

    cards = []
    for index, row in enumerate(rows):
        left = find_image(image_root, row["left_id"])
        right = find_image(image_root, row["right_id"])
        left_src = image_data(left) if left else ""
        right_src = image_data(right) if right else ""
        missing = []
        if left is None:
            missing.append(row["left_id"])
        if right is None:
            missing.append(row["right_id"])
        missing_text = f"<p class='missing'>Không tìm thấy: {html.escape(', '.join(missing))}</p>" if missing else ""
        cards.append(
            f"""<article class='card' data-index='{index}'>
<h2>#{index + 1} · {html.escape(row['method'])}</h2>
<div class='pair'>
  <figure><img src='{left_src}'><figcaption>Left: {html.escape(row['left_id'])}</figcaption></figure>
  <figure><img src='{right_src}'><figcaption>Right: {html.escape(row['right_id'])}</figcaption></figure>
</div>
{missing_text}
<div class='buttons'><button class='yes' onclick='setValue({index}, true)'>Gần trùng</button><button class='no' onclick='setValue({index}, false)'>Không gần trùng</button><span id='status-{index}'>Chưa đánh dấu</span></div>
</article>"""
        )

    payload = repr([{k: r[k] for k in ("method", "left_id", "right_id", "reference")} for r in rows])
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    document = f"""<!doctype html>
<html lang='vi'><meta charset='utf-8'><title>Day16 - Review pairs</title>
<style>
body{{font-family:Arial,sans-serif;background:#f5f6f8;margin:24px;color:#202124}} h1{{margin-bottom:6px}}
.toolbar{{position:sticky;top:0;background:white;padding:14px;border:1px solid #ddd;border-radius:10px;z-index:2}}
.card{{background:white;margin:18px 0;padding:16px;border-radius:12px;border:1px solid #ddd}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} figure{{margin:0}} img{{width:100%;max-height:360px;object-fit:contain;background:#111;border-radius:8px}} figcaption{{font-size:13px;margin-top:5px;word-break:break-all}}
button{{padding:9px 12px;margin:8px 8px 0 0;border:0;border-radius:7px;cursor:pointer}} .yes{{background:#ffd6d6}} .no{{background:#d9f5dc}} .selected{{outline:3px solid #2563eb}} .missing{{color:#b00020}} #count{{font-weight:bold}}
</style>
<body><h1>Day16 Đề C — Kiểm tra cặp gần trùng</h1><p>Chọn <b>Gần trùng</b> nếu hai ảnh gần như cùng khung cảnh/góc nhìn. Chọn <b>Không gần trùng</b> nếu khác cảnh hoặc khác góc nhìn.</p>
<div class='toolbar'><span id='count'>0/{len(rows)} đã đánh dấu</span><button onclick='downloadCsv()'>Tải pairs_reviewed.csv</button></div>
{''.join(cards)}
<script>
const rows = {payload}; const decisions = Array(rows.length).fill(null);
function setValue(i, value) {{ decisions[i]=value; document.getElementById('status-'+i).textContent=value?'Gần trùng':'Không gần trùng'; document.querySelectorAll(`[data-index="${{i}}"] button`).forEach(b=>b.classList.remove('selected')); event.target.classList.add('selected'); document.getElementById('count').textContent=decisions.filter(x=>x!==null).length+'/'+rows.length+' đã đánh dấu'; }}
function downloadCsv() {{ if(decisions.some(x=>x===null)){{ alert('Hãy đánh dấu đủ '+rows.length+' cặp trước khi tải CSV.'); return; }} let out='method,left_id,right_id,near_duplicate,reference\\n'; rows.forEach((r,i)=>out += [r.method,r.left_id,r.right_id,decisions[i], 'manual_visual_check'].join(',')+'\\n'); const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([out],{{type:'text/csv;charset=utf-8'}})); a.download='pairs_reviewed.csv'; a.click(); }}
</script></body></html>"""
    output.write_text(document, encoding="utf-8")
    print(f"Created: {output}")
    print(f"Embedded {len(rows)} image pairs. Mark all pairs in the HTML, then download pairs_reviewed.csv.")
    if args.open:
        webbrowser.open(output.as_uri())


if __name__ == "__main__":
    main()
