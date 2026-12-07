#!/usr/bin/env python3
"""按帧号把录制的截图重排成最终序列：每套固定 36 个内容帧 × 重复次数，开场/结尾各一段静止。

用法: python3 build_final_frames.py <录制目录> <输出目录> [每帧重复=2] [静止帧数=60]
"""
import json
import os
import pathlib
import sys

src = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])
rep = int(sys.argv[3]) if len(sys.argv) > 3 else 2
hold = int(sys.argv[4]) if len(sys.argv) > 4 else 60

meta = json.loads((src.parent / "badges.json").read_text(encoding="utf-8"))
badges = meta["badges"]
segments = meta["segments"]

out.mkdir(parents=True, exist_ok=True)
for f in out.glob("g*.jpg"):
    f.unlink()

n = 0


def emit(capture_index, repeat):
    global n
    p = src / f"f{capture_index:05d}.jpg"
    for _ in range(repeat):
        os.link(p, out / f"g{n:05d}.jpg")
        n += 1


emit(meta["holdStart"][0], hold)
missing = 0
for seg in segments:
    idxs = badges[seg["start"]:seg["end"]]
    first = {}
    for i, b in enumerate(idxs):
        first.setdefault((b - 1) % 36, i)  # 页面显示的帧号是 1–36，这里转成 0–35
    for k in range(36):
        if k in first:
            i = first[k]
        else:
            missing += 1
            cands = sorted(first, key=lambda b: min((b - k) % 36, (k - b) % 36))
            i = first[cands[0]]
        emit(seg["start"] + i, rep)
emit(meta["holdEnd"][0], hold)

print("final frames", n, "| 补帧（该帧号没截到）", missing, "| 每套", 36 * rep, "帧")
