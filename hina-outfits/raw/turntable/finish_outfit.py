#!/usr/bin/env python3
"""某套造型视频完成后的收尾：写回查询结果 → 原子下载 → 本地流程 → 清理临时帧。

用法: python3 finish_outfit.py <id_slug>
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/Users/minimax/project/show360")
RAW = ROOT / "hina-outfits" / "raw" / "turntable"
TMP = ROOT / ".tmp" / "h3"
TRASH = "/Users/minimax/.minimax/bin/mavis-trash"


def run(cmd):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)


def step(label, proc):
    text = (proc.stdout or "").strip() or (proc.stderr or "").strip()
    print(f"[{label}] {text}")
    if proc.returncode != 0:
        raise SystemExit(f"{label} failed")


def main():
    slug = sys.argv[1]
    rec_path = TMP / f"{slug}.record.json"
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    task_id = rec.get("provider_task_id")
    if not task_id:
        raise SystemExit(f"{slug}: no task_id")
    query = TMP / f"{task_id}.query.json"
    if not query.exists():
        raise SystemExit(f"{slug}: query result not found")

    step("query", run(["python3", str(RAW / "record_query_result.py"), slug, str(query)]))
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    if rec.get("terminal_status") != "succeeded":
        raise SystemExit(f"{slug}: terminal status {rec.get('terminal_status')}")

    step("download", run(["python3", str(RAW / "download_outfit_video.py"), slug]))
    step("pipeline", run(["python3", str(RAW / "run_outfit_pipeline.py"), slug, rec["output_file_path"]]))

    frames_dir = RAW / slug
    if frames_dir.exists():
        proc = run([TRASH, "--", str(frames_dir)])
        print("[cleanup]", (proc.stdout or proc.stderr).strip())


if __name__ == "__main__":
    main()
