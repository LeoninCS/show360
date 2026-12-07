#!/usr/bin/env python3
"""把选中的转盘帧处理成网页用的序列帧。

处理：只把与画面边缘连通的背景（min 通道 ≥ 236）填成纯白，人物像素完全不动。
不做几何对齐：视频里人物高度与头顶位置本身就很稳定。

用法: python3 build_turntable_frames.py <帧目录> <picks json> <输出目录> [ext=webp]
"""
import json
import pathlib
import sys
from collections import deque

import numpy as np
from PIL import Image

BG_MIN = 236
BORDER = 24  # 距左/右/上边缘的像素数
BORDER_MIN = 200  # 该区域内 min 通道 ≥ 此值一律视为背景（人物不会出现在这些位置）


def runs_of(row):
    """返回一行的连续 True 段 [(start, end), ...]，区间为半开。"""
    diff = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
    starts = np.nonzero(diff == 1)[0]
    ends = np.nonzero(diff == -1)[0]
    return list(zip(starts.tolist(), ends.tolist()))


def connected_to_border(mask):
    """与画面四边连通的 True 区域（按行连通段做 BFS）。"""
    h, w = mask.shape
    runs = [runs_of(mask[y]) for y in range(h)]
    visited = [[False] * len(r) for r in runs]
    queue = deque()
    for y in range(h):
        for i, (s, e) in enumerate(runs[y]):
            if y in (0, h - 1) or s == 0 or e == w:
                visited[y][i] = True
                queue.append((y, i))
    while queue:
        y, i = queue.popleft()
        s, e = runs[y][i]
        for ny in (y - 1, y + 1):
            if 0 <= ny < h:
                for j, (s2, e2) in enumerate(runs[ny]):
                    if not visited[ny][j] and s < e2 and s2 < e:
                        visited[ny][j] = True
                        queue.append((ny, j))
    region = np.zeros(mask.shape, dtype=bool)
    for y in range(h):
        for i, (s, e) in enumerate(runs[y]):
            if visited[y][i]:
                region[y, s:e] = True
    return region


def whiten(a):
    mn = a.min(axis=2)
    bg = connected_to_border(mn >= BG_MIN)
    border = np.zeros_like(mn, dtype=bool)
    border[:, :BORDER] = True
    border[:, -BORDER:] = True
    border[:BORDER, :] = True
    if (border & (mn < BORDER_MIN)).any():
        print("warn: 人物像素进入了边缘区域，边缘提纯可能影响人物")
    # 边缘区域里更浅的压缩痕迹也归入背景
    bg |= border & (mn >= BORDER_MIN)
    out = a.copy()
    out[bg] = 255
    return out, float(bg.mean())


def main():
    frame_dir = pathlib.Path(sys.argv[1])
    picks = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))["picks"]
    out_dir = pathlib.Path(sys.argv[3])
    ext = sys.argv[4] if len(sys.argv) > 4 else "webp"
    out_dir.mkdir(parents=True, exist_ok=True)

    report = []
    for i, p in enumerate(picks):
        a = np.asarray(Image.open(frame_dir / f"{p['frame']}.png").convert("RGB"))
        out, bg_frac = whiten(a)
        if not 0.35 <= bg_frac <= 0.9:
            print(f"warn: frame {p['frame']} bg_frac={bg_frac:.3f}")
        im = Image.fromarray(out)
        name = f"{i:02d}.{ext}"
        if ext == "webp":
            im.save(out_dir / name, "WEBP", quality=90, method=6)
        else:
            im.save(out_dir / name, quality=92)
        report.append(
            {
                "index": i,
                "file": name,
                "source": p["frame"],
                "theta_deg": p["theta_deg"],
                "bg_frac": round(bg_frac, 4),
            }
        )
    (out_dir / "frames.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print("wrote", len(report), "frames to", out_dir)
    print("bg_frac range:", min(r["bg_frac"] for r in report), max(r["bg_frac"] for r in report))


if __name__ == "__main__":
    main()
