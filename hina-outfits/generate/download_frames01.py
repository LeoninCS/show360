#!/usr/bin/env python3
"""下载经典日常序列帧到工作区根目录（文件名用 receipt 的 file_name，已存在的跳过）。"""
import json
import pathlib
import subprocess

ROOT = pathlib.Path("/Users/minimax/project/show360")
NODES = ROOT / "hina-outfits" / "generate" / "frames01_nodes.json"


def asset_url(node_id):
    proc = subprocess.run(
        ["mcode-tools", "get_asset_url", node_id],
        capture_output=True,
        text=True,
        check=True,
    )
    text = proc.stdout.strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = json.loads(text[text.index("{"):])
    return data["download_url"]


def main():
    items = json.loads(NODES.read_text(encoding="utf-8"))
    for node_id, file_name in items:
        dest = ROOT / file_name
        if dest.exists() and dest.stat().st_size > 0:
            continue
        url = asset_url(node_id)
        subprocess.run(
            ["curl", "-sSL", "--max-time", "120", "-o", str(dest), url],
            check=True,
        )
        print(f"{file_name}\t{dest.stat().st_size} bytes\tnode {node_id}")


if __name__ == "__main__":
    main()
