#!/usr/bin/env python3
"""下载 v5 生成结果到工作区根目录（文件名用 receipt 的 file_name）。"""
import json
import pathlib
import subprocess

ROOT = pathlib.Path("/Users/minimax/project/show360")

ITEMS = [
    ("470299995390290", "hina5_01_classic.jpg"),
    ("470299760591345", "hina5_02_mcd.jpg"),
    ("470299815469674", "hina5_03_kabukicho.jpg"),
    ("470300471514069", "hina5_04_yellow.jpg"),
    ("470300286124545", "hina5_05_apron.jpg"),
    ("470299901400058", "hina5_06_home.jpg"),
    ("470300162323408", "hina5_07_wedding.jpg"),
    ("470300306895565", "hina5_08_asakusa.jpg"),
    ("470300081279985", "hina5_09_bus.jpg"),
    ("470300050219316", "hina5_10_yukata.jpg"),
    ("470300644630743", "hina5_11_date.jpg"),
    ("470300682338382", "hina5_12_bluehoodie.jpg"),
    ("470300596466151", "hina5_13_redraincoat.jpg"),
    ("470300792488137", "hina5_14_bathrobe.jpg"),
    ("470300817215944", "hina5_15_uniform3y.jpg"),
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
