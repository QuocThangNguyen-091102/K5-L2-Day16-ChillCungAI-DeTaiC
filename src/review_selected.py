"""Create a visual reviewer for Task C selected.csv.

The reviewer marks whether each selected image is a hard sample: night or
rainy. The browser downloads a new selected_reviewed.csv when finished.
"""

from __future__ import annotations

import argparse
import base64
import csv
import html
import mimetypes
import webbrowser
from pathlib import Path


def find_image(root: Path, sample_id: str) -> Path | None:
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        path = root / f"{sample_id}{ext}"
        if path.exists():
            return path
    return None


def data_url(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Review hard-sample status in selected.csv")
    parser.add_argument("--selected", type=Path, default=Path("results/task_c_outputs/selected.csv"))
    parser.add_argument("--dataset", type=Path, default=Path(r"D:\BDD100K\subset_200_final"))
    parser.add_argument("--output", type=Path, default=Path("results/selected_review/review_selected.html"))
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args()

    rows = list(csv.DictReader(args.selected.open(encoding="utf-8-sig", newline="")))
    image_root = args.dataset / "images" / "train"
    cards = []
    export_rows = []
    for i, row in enumerate(rows):
        path = find_image(image_root, row["sample_id"])
        src = data_url(path) if path else ""
        missing = "" if path else f"<p class='missing'>Không tìm thấy ảnh {html.escape(row['sample_id'])}</p>"
        cards.append(f"""<article class='card' data-index='{i}'>
<h2>#{i + 1} · {html.escape(row['method'])} · rank {html.escape(row['rank'])}</h2>
<img src='{src}'><p class='id'>{html.escape(row['sample_id'])} · scene {html.escape(row['scene_id'])}</p>{missing}
<button class='yes' onclick='setValue({i}, true)'>Mẫu khó — night/rainy</button><button class='no' onclick='setValue({i}, false)'>Không phải mẫu khó</button><span id='status-{i}'>Chưa đánh dấu</span>
</article>""")
        export_rows.append({k: row[k] for k in ("method", "rank", "sample_id", "reference", "scene_id")})

    payload = repr(export_rows)
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    document = f"""<!doctype html><html lang='vi'><meta charset='utf-8'><title>Day16 - Review selected</title>
<style>body{{font-family:Arial;background:#f5f6f8;margin:24px;color:#202124}}h1{{margin-bottom:6px}}.toolbar{{position:sticky;top:0;background:white;padding:14px;border:1px solid #ddd;border-radius:10px;z-index:2}}.card{{display:inline-block;vertical-align:top;background:white;margin:12px;padding:14px;width:calc(50% - 56px);border:1px solid #ddd;border-radius:12px}}img{{width:100%;height:260px;object-fit:contain;background:#111;border-radius:8px}}.id{{font-size:12px;word-break:break-all}}button{{padding:9px 12px;margin:8px 8px 0 0;border:0;border-radius:7px;cursor:pointer}}.yes{{background:#ffd6d6}}.no{{background:#d9f5dc}}.selected{{outline:3px solid #2563eb}}.missing{{color:#b00020}}#count{{font-weight:bold}}</style>
<body><h1>Day16 Đề C — Xác minh mẫu khó</h1><p>Chọn <b>Mẫu khó</b> nếu ảnh ban đêm hoặc trời mưa. Nếu không, chọn <b>Không phải mẫu khó</b>.</p><div class='toolbar'><span id='count'>0/{len(rows)} đã đánh dấu</span><button onclick='downloadCsv()'>Tải selected_reviewed.csv</button></div>{''.join(cards)}
<script>const rows={payload};const decisions=Array(rows.length).fill(null);function setValue(i,v){{decisions[i]=v;document.getElementById('status-'+i).textContent=v?'Mẫu khó — TRUE':'Không phải mẫu khó — FALSE';document.querySelectorAll(`[data-index="${{i}}"] button`).forEach(b=>b.classList.remove('selected'));event.target.classList.add('selected');document.getElementById('count').textContent=decisions.filter(x=>x!==null).length+'/'+rows.length+' đã đánh dấu'}}function downloadCsv(){{if(decisions.some(x=>x===null)){{alert('Hãy đánh dấu đủ '+rows.length+' ảnh trước khi tải CSV.');return}}let out='method,rank,sample_id,verified,reference,scene_id\\n';rows.forEach((r,i)=>out+=[r.method,r.rank,r.sample_id,decisions[i],'manual_visual_check',r.scene_id].join(',')+'\\n');let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([out],{{type:'text/csv;charset=utf-8'}}));a.download='selected_reviewed.csv';a.click()}}</script></body></html>"""
    output.write_text(document, encoding="utf-8")
    print(f"Created: {output}")
    print(f"Embedded {len(rows)} selected images. Mark all, then download selected_reviewed.csv.")
    if args.open:
        webbrowser.open(output.as_uri())


if __name__ == "__main__":
    main()
