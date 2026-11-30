"""Create one self-contained reviewer for pairs.csv and selected.csv."""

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
        p = root / f"{sample_id}{ext}"
        if p.exists():
            return p
    return None


def src(path: Path | None) -> str:
    if not path:
        return ""
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Review all Task C evidence in one page")
    ap.add_argument("--pairs", type=Path, default=Path("results/task_c_outputs/pairs.csv"))
    ap.add_argument("--selected", type=Path, default=Path("results/task_c_outputs/selected.csv"))
    ap.add_argument("--dataset", type=Path, default=Path(r"D:\BDD100K\subset_200_final"))
    ap.add_argument("--output", type=Path, default=Path("results/review_all/review_all.html"))
    ap.add_argument("--open", action="store_true")
    args = ap.parse_args()
    root = args.dataset / "images" / "train"
    pairs = list(csv.DictReader(args.pairs.open(encoding="utf-8-sig", newline="")))
    selected = list(csv.DictReader(args.selected.open(encoding="utf-8-sig", newline="")))

    pair_cards = []
    for i, r in enumerate(pairs):
        l, rr = find_image(root, r["left_id"]), find_image(root, r["right_id"])
        pair_cards.append(f"""<article class='card pair-card' data-index='{i}'>
<h3>#{i+1} · {html.escape(r['method'])}</h3><div class='pair'><figure><img onclick='openImage(this.src)' src='{src(l)}'><figcaption>{html.escape(r['left_id'])}</figcaption></figure><figure><img onclick='openImage(this.src)' src='{src(rr)}'><figcaption>{html.escape(r['right_id'])}</figcaption></figure></div>
<button class='yes' onclick='markPair({i},true)'>Gần trùng</button><button class='no' onclick='markPair({i},false)'>Không gần trùng</button><span id='ps-{i}'>Chưa đánh dấu</span></article>""")

    selected_cards = []
    for i, r in enumerate(selected):
        p = find_image(root, r["sample_id"])
        selected_cards.append(f"""<article class='card selected-card' data-index='{i}'>
<h3>#{i+1} · {html.escape(r['method'])} · rank {html.escape(r['rank'])}</h3><img onclick='openImage(this.src)' src='{src(p)}'><p class='id'>{html.escape(r['sample_id'])} · scene {html.escape(r['scene_id'])}</p>
<button class='yes' onclick='markHard({i},true)'>Mẫu khó — night/rainy</button><button class='no' onclick='markHard({i},false)'>Không phải mẫu khó</button><span id='hs-{i}'>Chưa đánh dấu</span></article>""")

    pair_data = repr([{k: r[k] for k in ("method", "left_id", "right_id")} for r in pairs])
    selected_data = repr([{k: r[k] for k in ("method", "rank", "sample_id", "scene_id")} for r in selected])
    output = args.output.resolve(); output.parent.mkdir(parents=True, exist_ok=True)
    document = f"""<!doctype html><html lang='vi'><meta charset='utf-8'><title>Day16 - Review all</title>
<style>body{{font-family:Arial;background:#f5f6f8;margin:24px;color:#202124}}h1{{margin-bottom:4px}}h2{{margin-top:34px}}.toolbar{{position:sticky;top:0;background:#fff;padding:14px;border:1px solid #ddd;border-radius:10px;z-index:2}}.card{{display:inline-block;vertical-align:top;background:#fff;margin:10px;padding:14px;border:1px solid #ddd;border-radius:12px;width:calc(50% - 56px)}}.pair{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}figure{{margin:0}}img{{width:100%;height:250px;object-fit:contain;background:#111;border-radius:8px;cursor:zoom-in}}figcaption,.id{{font-size:12px;word-break:break-all}}button{{padding:9px 12px;margin:8px 8px 0 0;border:0;border-radius:7px;cursor:pointer}}.yes{{background:#ffd6d6}}.no{{background:#d9f5dc}}.selected{{outline:3px solid #2563eb}}span{{margin-left:4px;font-weight:bold}}.jump{{margin-right:12px}}#lightbox{{display:none;position:fixed;z-index:10;inset:0;background:rgba(0,0,0,.88);align-items:center;justify-content:center;cursor:zoom-out}}#lightbox img{{width:auto;height:auto;max-width:94vw;max-height:92vh;object-fit:contain;background:transparent;cursor:zoom-out}}#close{{position:fixed;right:24px;top:14px;color:white;font-size:36px;cursor:pointer}}</style>
<body><div id='lightbox' onclick='closeImage()'><span id='close'>×</span><img id='largeImage'></div><h1>Day16 Đề C — Review toàn bộ</h1><div class='toolbar'><a class='jump' href='#pairs'>20 cặp</a><a class='jump' href='#selected'>40 ảnh</a><span id='progress'>Cặp: 0/{len(pairs)} · Ảnh: 0/{len(selected)}</span><br><button onclick='downloadPairs()'>Tải pairs_reviewed.csv</button><button onclick='downloadSelected()'>Tải selected_reviewed.csv</button></div>
<h2 id='pairs'>Phần 1 — Kiểm tra cặp gần trùng</h2><p>Chọn <b>Gần trùng</b> nếu hai ảnh gần như cùng khung cảnh/góc nhìn.</p>{''.join(pair_cards)}
<h2 id='selected'>Phần 2 — Xác minh mẫu khó</h2><p>Chọn <b>Mẫu khó</b> nếu ảnh ban đêm hoặc trời mưa.</p>{''.join(selected_cards)}
<script>const pairs={pair_data},selected={selected_data};const pd=Array(pairs.length).fill(null),sd=Array(selected.length).fill(null);function openImage(s){{document.getElementById('largeImage').src=s;document.getElementById('lightbox').style.display='flex'}}function closeImage(){{document.getElementById('lightbox').style.display='none';document.getElementById('largeImage').src=''}}function progress(){{document.getElementById('progress').textContent='Cặp: '+pd.filter(x=>x!==null).length+'/'+pd.length+' · Ảnh: '+sd.filter(x=>x!==null).length+'/'+sd.length}}function markPair(i,v){{pd[i]=v;document.getElementById('ps-'+i).textContent=v?'Gần trùng':'Không gần trùng';document.querySelectorAll('.pair-card[data-index="'+i+'"] button').forEach(x=>x.classList.remove('selected'));event.target.classList.add('selected');progress()}}function markHard(i,v){{sd[i]=v;document.getElementById('hs-'+i).textContent=v?'Mẫu khó — TRUE':'Không phải mẫu khó — FALSE';document.querySelectorAll('.selected-card[data-index="'+i+'"] button').forEach(x=>x.classList.remove('selected'));event.target.classList.add('selected');progress()}}function save(name,text){{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([text],{{type:'text/csv;charset=utf-8'}}));a.download=name;a.click()}}function downloadPairs(){{if(pd.some(x=>x===null))return alert('Hãy đánh dấu đủ '+pd.length+' cặp.');let o='method,left_id,right_id,near_duplicate,reference\\n';pairs.forEach((r,i)=>o+=[r.method,r.left_id,r.right_id,pd[i],'manual_visual_check'].join(',')+'\\n');save('pairs_reviewed.csv',o)}}function downloadSelected(){{if(sd.some(x=>x===null))return alert('Hãy đánh dấu đủ '+sd.length+' ảnh.');let o='method,rank,sample_id,verified,reference,scene_id\\n';selected.forEach((r,i)=>o+=[r.method,r.rank,r.sample_id,sd[i],'manual_visual_check',r.scene_id].join(',')+'\\n');save('selected_reviewed.csv',o)}}</script></body></html>"""
    output.write_text(document, encoding="utf-8")
    print(f"Created: {output} ({len(pairs)} pairs, {len(selected)} selected images)")
    if args.open:
        webbrowser.open(output.as_uri())


if __name__ == "__main__":
    main()
