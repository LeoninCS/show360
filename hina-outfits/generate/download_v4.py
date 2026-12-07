#!/usr/bin/env python3
"""下载 v4 生成结果到工作区根目录（文件名用 receipt 的 file_name）。"""
import json
import pathlib
import subprocess

ROOT = pathlib.Path("/Users/minimax/project/show360")

ITEMS = [
    ("470296758964557", "hina4_01_classic.jpg"),
    ("470296665023068", "hina4_02_mcd.jpg"),
    ("470296598122581", "hina4_03_kabukicho.jpg"),
    ("470296665023094", "hina4_04_yellow.jpg"),
    ("470296598122587", "hina4_05_apron.jpg"),
    ("470296416846452", "hina4_06_home.jpg"),
    ("470296758964583", "hina4_07_wedding.jpg"),
    ("470296894349410", "hina4_08_asakusa.jpg"),
    ("470296792580518", "hina4_09_bus.jpg"),
    ("470297071571207", "hina4_10_yukata.jpg"),
    ("470296748302643", "hina4_11_date.jpg"),
    ("470296976789720", "hina4_12_bluehoodie.jpg"),
    ("470297028997650", "hina4_13_redraincoat.jpg"),
    ("470297100697940", "hina4_14_bathrobe.jpg"),
    ("470296748302649", "hina4_15_uniform3y.jpg"),
]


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
    for node_id, file_name in ITEMS:
        url = asset_url(node_id)
        dest = ROOT / file_name
        subprocess.run(
            ["curl", "-sSL", "--max-time", "120", "-o", str(dest), url],
            check=True,
        )
        print(f"{file_name}\t{dest.stat().st_size} bytes\tnode {node_id}")


if __name__ == "__main__":
    main()
