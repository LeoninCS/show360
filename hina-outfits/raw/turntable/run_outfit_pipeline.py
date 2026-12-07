#!/usr/bin/env python3
"""某套造型的本地流程：抽帧 → 估计角度取 36 帧 → 背景提纯 → 接入模板。

用法: python3 run_outfit_pipeline.py <id_slug> <视频路径>
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/Users/minimax/project/show360")
RAW = ROOT / "hina-outfits" / "raw" / "turntable"


def run(cmd, allow_fail=False):
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0 and not allow_fail:
        print(proc.stdout[-1500:])
        print(proc.stderr[-1500:])
        raise SystemExit(f"failed: {' '.join(str(c) for c in cmd)}")
    return proc


def main():
    slug = sys.argv[1]
    video = pathlib.Path(sys.argv[2])
    frames_dir = RAW / slug
    out_dir = ROOT / "web" / "assets" / "frames" / f"{slug}_turntable"
    picks = RAW / f"{slug}_picks.json"
    sheet = RAW / f"{slug}_sheet.jpg"

    extract = run(["swift", str(RAW / "extract_all_frames.swift"), str(video), str(frames_dir)])
    tail = [ln for ln in extract.stdout.splitlines() if ln.startswith(("fps=", "written="))]
    print("extract:", " | ".join(tail))

    select = run(
        ["python3", str(RAW / "select_turntable_frames.py"), str(frames_dir), str(picks), "36"],
        allow_fail=True,
    )
    fallback = select.returncode != 0
    if fallback:
        files = sorted(frames_dir.glob("f*.png"))
        n = len(files)
        items = []
        for i in range(36):
            idx = int(round(i * n / 36))
            items.append(
                {
                    "index": idx,
                    "frame": files[idx].stem,
                    "target_deg": i * 10.0,
                    "theta_deg": i * 10.0,
                }
            )
        picks.write_text(
            json.dumps({"frames": n, "fallback": "uniform", "picks": items}, ensure_ascii=False, indent=1)
            + "\n",
            encoding="utf-8",
        )
        print("select: 角度估计失败，回退到等时间取帧")

    run(["python3", str(RAW / "build_turntable_frames.py"), str(frames_dir), str(picks), str(out_dir), "webp"])
    run(["python3", str(RAW / "sheet_from_dir.py"), str(out_dir), str(sheet), "12", "160"])
    run(["python3", str(RAW / "integrate_turntable.py"), slug])

    info = json.loads(picks.read_text(encoding="utf-8"))
    frames = json.loads((out_dir / "frames.json").read_text(encoding="utf-8"))
    size = sum(p.stat().st_size for p in out_dir.glob("*.webp"))
    cost = info.get("segment_cost") or {}
    idx = [p["index"] for p in info.get("picks", [])]
    steps = [idx[i + 1] - idx[i] for i in range(len(idx) - 1)] or [0]
    quality_ok = (
        not fallback
        and cost.get("cv", 1.0) <= 0.12
        and min(steps) >= 1
        and max(steps) <= 90
    )
    summary = {
        "outfit": slug,
        "video_frames": info.get("frames"),
        "fallback": info.get("fallback"),
        "quality_ok": quality_ok,
        "segment_cost": info.get("segment_cost"),
        "picks_step": {"min": min(steps), "max": max(steps)},
        "web_frames": len(frames),
        "bg_frac": [min(f["bg_frac"] for f in frames), max(f["bg_frac"] for f in frames)],
        "web_bytes": size,
        "sheet": str(sheet.relative_to(ROOT)),
    }
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
