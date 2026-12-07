#!/usr/bin/env python3
"""按 批次:序号:输出名 下载候选原图到 full/。

用法: python3 fetch_full.py a:1:umbrella_art b:37:yukata_full ...
批次 a 对应 candidates.tsv，b/c 对应 candidates_<批次>.tsv。
"""
import os
import subprocess
import sys

UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def rows_for(batch):
    path = "candidates.tsv" if batch == "a" else f"candidates_{batch}.tsv"
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            out[int(parts[0])] = parts
    return out


def main():
    os.makedirs("full", exist_ok=True)
    for spec in sys.argv[1:]:
        batch, idx, name = spec.split(":")
        row = rows_for(batch)[int(idx)]
        url = row[-1]
        dest = f"full/{name}.jpg"
        subprocess.run(["curl", "-sSL", "--max-time", "40", "-A", UA, "-o", dest, url])
        try:
            size = os.path.getsize(dest)
        except OSError:
            size = 0
        print(f"{dest}\t{size}\t{url[:80]}")


if __name__ == "__main__":
    main()
