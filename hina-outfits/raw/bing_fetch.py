#!/usr/bin/env python3
"""Bing 图片批量检索 -> 去重 -> 拉缩略图 -> 拼总览图（带编号）。

用法: python3 bing_fetch.py <批次名> <查询词1> [查询词2 ...]
输出: candidates_<批次名>.tsv, thumbs_<批次名>/, sheet_<批次名>.png
"""
import html
import json
import math
import os
import re
import subprocess
import sys
import urllib.parse

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def curl(url, out=None):
    cmd = ["curl", "-sSL", "--max-time", "30", "-A", UA]
    if out:
        cmd += ["-o", out]
    cmd.append(url)
    return subprocess.run(cmd, capture_output=True).stdout


def search(term):
    enc = urllib.parse.quote(term)
    url = f"https://www.bing.com/images/async?q={enc}&first=0&count=35&mmasync=1"
    raw = curl(url).decode("utf-8", "ignore")
    items = []
    for m in re.finditer(r'm="(\{[^"]*\})"', raw):
        try:
            d = json.loads(html.unescape(m.group(1)))
        except Exception:
            continue
        if d.get("murl") and d.get("turl"):
            items.append(d)
    return items


def main():
    batch, queries = sys.argv[1], sys.argv[2:]
    seen, rows = {}, []
    for q in queries:
        for d in search(q):
            url = d["murl"]
            if url in seen:
                continue
            seen[url] = True
            rows.append(dict(q=q, turl=d["turl"], title=(d.get("t") or "")[:70],
                             page=d.get("purl") or "", url=url))
    tsv = f"candidates_{batch}.tsv"
    with open(tsv, "w", encoding="utf-8") as f:
        for i, r in enumerate(rows, 1):
            f.write("\t".join([str(i), r["q"], r["title"], r["page"], r["turl"], r["url"]]) + "\n")
    tdir = f"thumbs_{batch}"
    os.makedirs(tdir, exist_ok=True)
    for i, r in enumerate(rows, 1):
        curl(r["turl"], f"{tdir}/t_{i}.jpg")
    from PIL import Image, ImageDraw
    COLS, ROWS, CELL, BAR = 5, 4, 260, 30
    per = COLS * ROWS
    for s in range(math.ceil(len(rows) / per)):
        sheet = Image.new("RGB", (COLS * CELL, ROWS * (CELL + BAR)), (24, 24, 28))
        d = ImageDraw.Draw(sheet)
        for k in range(s * per, min((s + 1) * per, len(rows))):
            j = k - s * per
            path = f"{tdir}/t_{k + 1}.jpg"
            try:
                im = Image.open(path).convert("RGB")
            except Exception:
                continue
            im.thumbnail((CELL - 6, CELL - 6))
            cx, cy = (j % COLS) * CELL, (j // COLS) * (CELL + BAR)
            sheet.paste(im, (cx + (CELL - im.width) // 2, cy + BAR + (CELL - im.height) // 2))
            d.text((cx + 6, cy + 8), f"#{k + 1} {rows[k]['q'][:12]}", fill=(255, 220, 90))
        out = f"sheet_{batch}_{s + 1}.png"
        sheet.save(out)
        print(out, len(rows))


if __name__ == "__main__":
    main()
