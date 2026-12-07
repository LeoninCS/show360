#!/usr/bin/env python3
"""按"相邻两帧的画面变化量相等"给转盘视频选帧。

视频里人物转得并不匀速（开头慢、结尾快等），所以不能按等时间取帧。
这里用动态规划在全部源帧里选出 count 帧，使相邻两帧（含末尾回到首帧）的
画面平均绝对差尽量相等——也就是看起来转速均匀。

用法: python3 select_turntable_frames.py <帧目录> <输出 json> [帧数=36]
"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

THUMB = (96, 168)
MAX_GAP = 90


def load_thumbs(files):
    return np.stack(
        [
            np.asarray(Image.open(f).convert("L").resize(THUMB, Image.BILINEAR)).astype(np.float32)
            for f in files
        ]
    )


def pair_costs(thumbs):
    """D[i][j] = 帧 i 与帧 j 的平均绝对差（只算 j-i <= MAX_GAP）；DW[f] = 末段回到首帧的差。"""
    n = len(thumbs)
    D = np.full((n, n), np.inf, dtype=np.float32)
    for i in range(n):
        for j in range(i + 1, min(n, i + MAX_GAP + 1)):
            D[i, j] = float(np.abs(thumbs[j] - thumbs[i]).mean())
    DW = np.array(
        [float(np.abs(thumbs[f] - thumbs[0]).mean()) if f > n - 130 else np.inf for f in range(n)],
        dtype=np.float32,
    )
    return D, DW


def solve(D, DW, target, count):
    n = D.shape[0]
    INF = 1e18
    dp = np.full((count, n), INF)
    prev = np.full((count, n), -1, dtype=np.int32)
    for f in range(1, min(n, MAX_GAP + 1)):
        dp[1][f] = (D[0][f] - target) ** 2
    for k in range(2, count):
        for f in range(k, n):
            lo = max(k - 1, f - MAX_GAP)
            gs = np.arange(lo, f)
            c = dp[k - 1][gs] + (D[gs, f] - target) ** 2
            i = int(np.argmin(c))
            if c[i] < INF:
                dp[k][f] = c[i]
                prev[k][f] = gs[i]
    best, bf = INF, -1
    for f in range(count - 1, n):
        if dp[count - 1][f] >= INF:
            continue
        c = dp[count - 1][f] + (DW[f] - target) ** 2
        if c < best:
            best, bf = c, f
    if bf < 0:
        raise SystemExit("找不到可行解")
    picks = [bf]
    for k in range(count - 1, 1, -1):
        picks.append(int(prev[k][picks[-1]]))
    picks.append(0)
    return picks[::-1]


def segment_costs(thumbs, picks):
    return np.array(
        [
            float(np.abs(thumbs[picks[i + 1]] - thumbs[picks[i]]).mean())
            for i in range(len(picks) - 1)
        ]
        + [float(np.abs(thumbs[picks[0]] - thumbs[picks[-1]]).mean())]
    )


def main():
    frame_dir = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 36
    files = sorted(frame_dir.glob("f*.png"))
    if len(files) < count + 2:
        raise SystemExit("源帧太少")
    thumbs = load_thumbs(files)
    D, DW = pair_costs(thumbs)

    first = [D[0][f] for f in range(1, min(len(files), MAX_GAP + 1)) if np.isfinite(D[0][f])]
    target = float(np.mean(first))
    picks = None
    for _ in range(8):
        picks = solve(D, DW, target, count)
        costs = segment_costs(thumbs, picks)
        new_target = float(costs.mean())
        if abs(new_target - target) < 1e-4:
            break
        target = new_target
    costs = segment_costs(thumbs, picks)

    result = {
        "frames": len(files),
        "method": "dp-uniform-motion",
        "segment_cost": {
            "mean": round(float(costs.mean()), 3),
            "min": round(float(costs.min()), 3),
            "max": round(float(costs.max()), 3),
            "cv": round(float(costs.std() / costs.mean()), 4),
        },
        "picks": [
            {
                "index": int(p),
                "frame": files[p].stem,
                "target_deg": round(360.0 * i / count, 2),
                "theta_deg": round(360.0 * i / count, 2),
            }
            for i, p in enumerate(picks)
        ],
    }
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "picks"}, ensure_ascii=False, indent=1))
    print("picks:", [p["frame"] for p in result["picks"]])


if __name__ == "__main__":
    main()
