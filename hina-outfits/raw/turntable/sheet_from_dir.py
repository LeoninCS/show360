#!/usr/bin/env python3
"""把一个目录里的序列帧拼成带序号的总览图。

用法: python3 sheet_from_dir.py <帧目录> <输出 jpg> [列数=12] [缩略宽度=160]
"""
import pathlib
import sys

from PIL import Image, ImageDraw


def main():
    frame_dir = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    cols = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    thumb_w = int(sys.argv[4]) if len(sys.argv) > 4 else 160

    files = sorted(
        [p for p in frame_dir.iterdir() if p.suffix.lower() in (".webp", ".jpg", ".png")]
    )
    if not files:
        raise SystemExit("no frames")
    first = Image.open(files[0])
    thumb_h = round(first.height * thumb_w / first.width)
    rows = (len(files) + cols - 1) // cols
    pad = 4
    label_h = 14
    sheet = Image.new(
        "RGB",
        (cols * (thumb_w + pad) + pad, rows * (thumb_h + label_h + pad) + pad),
        (40, 40, 40),
    )
    draw = ImageDraw.Draw(sheet)
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((thumb_w, thumb_h), Image.LANCZOS)
        x = pad + (i % cols) * (thumb_w + pad)
        y = pad + (i // cols) * (thumb_h + label_h + pad)
        sheet.paste(im, (x, y))
        draw.text((x + 2, y + thumb_h + 1), f.stem, fill=(230, 230, 230))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=90)
    print("wrote", out, len(files), "frames")


if __name__ == "__main__":
    main()
