#!/usr/bin/env python3
"""按记录把某套造型的转盘视频原子下载到 videos/ 并校验。

用法: python3 download_outfit_video.py <id_slug>
"""
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path("/Users/minimax/project/show360")
TMP = ROOT / ".tmp" / "h3"


def main():
    slug = sys.argv[1]
    rec_path = TMP / f"{slug}.record.json"
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    node = rec.get("node_id")
    if not node:
        raise SystemExit("record has no node_id")
    out = ROOT / rec["output_file_path"]
    out.parent.mkdir(parents=True, exist_ok=True)
    part = pathlib.Path(str(out) + ".part")

    proc = subprocess.run(["mcode-tools", "get_asset_url", node], capture_output=True, text=True, check=True)
    text = proc.stdout.strip()
    url = json.loads(text[text.index("{"):])["download_url"]
    subprocess.run(["curl", "-sSL", "--fail", "--max-time", "900", "-o", str(part), url], check=True)

    size = part.stat().st_size
    kind = subprocess.run(["file", "-b", str(part)], capture_output=True, text=True).stdout.strip()
    if size <= 0 or ("MP4" not in kind and "ISO Media" not in kind):
        part.unlink(missing_ok=True)
        raise SystemExit(f"download validation failed: {size} bytes, {kind}")
    part.replace(out)

    rec["downloaded_at_ms"] = int(time.time() * 1000)
    rec_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(slug, "saved", out.relative_to(ROOT), size, "bytes")


if __name__ == "__main__":
    main()
