#!/usr/bin/env python3
"""分析转盘视频帧：逐帧测量人物外接框与宽度曲线，拟合旋转周期。

用法: python3 analyze_turntable.py <帧目录> <输出 json>
"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

THRESH = 232  # 任一通道低于此值算“非白”
MIN_PIXELS = 2  # 一列/行至少这么多非白像素才算人物


def measure(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    mask = a.min(axis=2) < THRESH
    cols = np.nonzero(mask.sum(axis=0) >= MIN_PIXELS)[0]
    rows = np.nonzero(mask.sum(axis=1) >= MIN_PIXELS)[0]
    if len(cols) == 0 or len(rows) == 0:
        return None
    ys, xs = np.nonzero(mask)
    return {
        "x0": int(cols[0]),
        "x1": int(cols[-1]),
        "y0": int(rows[0]),
        "y1": int(rows[-1]),
        "w": int(cols[-1] - cols[0] + 1),
        "h": int(rows[-1] - rows[0] + 1),
        "cx": float(xs.mean()),
        "cy": float(ys.mean()),
        "area": int(mask.sum()),
    }


def fit_period(t, w):
    best = None
    for p in np.arange(1.0, 16.01, 0.01):
        ang = 2 * np.pi * t / p
        design = np.stack([np.ones_like(t), np.cos(ang), np.sin(ang)], axis=1)
        coef, *_ = np.linalg.lstsq(design, w, rcond=None)
        resid = float(np.sqrt(np.mean((design @ coef - w) ** 2)))
        if best is None or resid < best[0]:
            best = (resid, float(p), [float(c) for c in coef])
    return best


def main():
    frame_dir = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    files = sorted(frame_dir.glob("f*.png"))
    rows = []
    for f in files:
        m = measure(f)
        rows.append({"frame": f.stem, **(m or {})})
    ok = [r for r in rows if "w" in r]
    t = np.arange(len(ok), dtype=float)
    w = np.array([r["w"] for r in ok], dtype=float)
    h = np.array([r["h"] for r in ok], dtype=float)
    cx = np.array([r["cx"] for r in ok], dtype=float)
    cy = np.array([r["cy"] for r in ok], dtype=float)
    resid, period, coef = fit_period(t, w)
    summary = {
        "frames": len(files),
        "measured": len(ok),
        "width_min": float(w.min()),
        "width_max": float(w.max()),
        "height_min": float(h.min()),
        "height_max": float(h.max()),
        "height_std": float(h.std()),
        "cx_min": float(cx.min()),
        "cx_max": float(cx.max()),
        "cx_std": float(cx.std()),
        "cy_min": float(cy.min()),
        "cy_max": float(cy.max()),
        "cy_std": float(cy.std()),
        "fit_period_frames": period,
        "fit_resid_px": resid,
        "fit_coef": coef,
        "half_cycles_in_video": len(ok) / period,
    }
    out.write_text(
        json.dumps({"summary": summary, "frames": rows}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
