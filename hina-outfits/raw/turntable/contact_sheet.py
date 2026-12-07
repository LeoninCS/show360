#!/usr/bin/env python3
"""把转盘帧拼成带帧号的总览图，便于人工检查。

用法: python3 contact_sheet.py <帧目录> <输出 jpg> [张数=12] [列数=6] [缩略宽度=192]
"""
import pathlib
import sys

from PIL import Image, ImageDraw


def main():
    frame_dir = pathlib.Path(sys.argv[1])
    out = pathlib.Path(sys.argv[2])
    count = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    cols = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    thumb_w = int(sys.argv[5]) if len(sys.argv) > 5 else 192

    files = sorted(frame_dir.glob("f*.png"))
    if not files:
        raise SystemExit("no frames")
    step = max(1, (len(files) - 1) // (count - 1)) if count > 1 else 1
    picks = [files[min(len(files) - 1, i * step)] for i in range(count)]

    first = Image.open(picks[0])
    thumb_h = round(first.height * thumb_w / first.width)
    rows = (len(picks) + cols - 1) // cols
    pad = 6
    label_h = 18
    sheet = Image.new(
        "RGB",
        (cols * (thumb_w + pad) + pad, rows * (thumb_h + label_h + pad) + pad),
        (40, 40, 40),
    )
    draw = ImageDraw.Draw(sheet)
    for i, f in enumerate(picks):
        im = Image.open(f).convert("RGB").resize((thumb_w, thumb_h), Image.LANCZOS)
        x = pad + (i % cols) * (thumb_w + pad)
        y = pad + (i // cols) * (thumb_h + label_h + pad)
        sheet.paste(im, (x, y))
        draw.text((x + 2, y + thumb_h + 2), f.stem, fill=(230, 230, 230))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=90)
    print("wrote", out, [f.stem for f in picks])


if __name__ == "__main__":
    main()
