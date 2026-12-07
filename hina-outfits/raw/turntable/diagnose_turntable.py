#!/usr/bin/env python3
"""转盘帧诊断：背景纯度、上下边界、躯干中线、宽度极小值位置（验证匀速）。

用法: python3 diagnose_turntable.py <帧目录>
"""
import pathlib
import sys

import numpy as np
from PIL import Image

THRESH = 232


def main():
    frame_dir = pathlib.Path(sys.argv[1])
    files = sorted(frame_dir.glob("f*.png"))
    rows = []
    for f in files:
        a = np.asarray(Image.open(f).convert("RGB")).astype(np.int16)
        mask = a.min(axis=2) < THRESH
        cols = np.nonzero(mask.sum(axis=0) >= 2)[0]
        rws = np.nonzero(mask.sum(axis=1) >= 2)[0]
        y0, y1 = int(rws[0]), int(rws[-1])
        h = y1 - y0 + 1
        # 躯干中线：身高 40%~60% 区间的非白像素 x 中位数
        band = mask[int(y0 + 0.40 * h): int(y0 + 0.60 * h)]
        xs = np.nonzero(band)[1]
        torso_x = float(np.median(xs)) if len(xs) else float("nan")
        corners = [a[2, 2], a[2, -3], a[-3, 2], a[-3, -3]]
        rows.append(
            {
                "frame": f.stem,
                "y0": y0,
                "y1": y1,
                "h": h,
                "w": int(cols[-1] - cols[0] + 1),
                "torso_x": torso_x,
                "bg_min": int(min(int(c.min()) for c in corners)),
                "white_frac": float((a.min(axis=2) >= 250).mean()),
            }
        )

    arr = lambda k: np.array([r[k] for r in rows], dtype=float)
    w = arr("w")
    # 平滑后找极小值（侧面）
    kernel = np.ones(9) / 9
    ws = np.convolve(w, kernel, mode="same")
    minima = [i for i in range(5, len(ws) - 5) if ws[i] == ws[i - 5: i + 6].min() and ws[i] < ws.mean() - 0.25 * (ws.max() - ws.min())]
    print("frames:", len(rows))
    for key in ("y0", "y1", "h", "torso_x", "white_frac", "bg_min"):
        v = arr(key)
        print(f"{key}: min={v.min():.2f} max={v.max():.2f} mean={v.mean():.2f} std={v.std():.2f}")
    print("width: min=%.0f max=%.0f" % (w.min(), w.max()))
    print("width minima frames:", minima)
    if len(minima) >= 2:
        print("implied deg/frame between minima:", 180.0 / (minima[1] - minima[0]))
    print("implied deg/frame if uniform over all frames:", 360.0 / len(rows))
    # 每 12 帧打印一次躯干中线与高度，观察是否有漂移
    print("sample (frame, torso_x, y0, y1, h, w):")
    for r in rows[::12]:
        print(" ", r["frame"], f"{r['torso_x']:.1f}", r["y0"], r["y1"], r["h"], r["w"])


if __name__ == "__main__":
    main()
