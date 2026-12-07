#!/usr/bin/env python3
"""把某套造型的转盘序列帧目录写进 web/outfits.js。

用法: python3 integrate_turntable.py <id_slug> [outfits.js 路径，默认 web/outfits.js]
"""
import pathlib
import sys

ROOT = pathlib.Path("/Users/minimax/project/show360")


def main():
    slug = sys.argv[1]
    target = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "web" / "outfits.js"
    text = target.read_text(encoding="utf-8")
    marker = f"cover: 'assets/cover/{slug}.jpg'"
    if marker not in text:
        raise SystemExit(f"cover not found for {slug}")
    start = text.index(marker)
    line_start = text.index("    frames: {", start)
    line_end = text.index("\n", line_start)
    new_line = (
        f"    frames: {{ dir: 'assets/frames/{slug}_turntable', "
        f"dirSmall: 'assets/frames/{slug}_turntable', count: 36, "
        "pattern: '{index:02}', ext: 'webp' },"
    )
    target.write_text(text[:line_start] + new_line + text[line_end:], encoding="utf-8")
    print("outfits.js updated for", slug)


if __name__ == "__main__":
    main()
