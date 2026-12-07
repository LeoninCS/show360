#!/usr/bin/env python3
"""整理阳菜造型最终交付文件 + 带标注总览图。"""
import os
from PIL import Image, ImageDraw, ImageFont

RAW = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(RAW)
MAX_SIDE = 1600

# (输出名, 源文件, 总览短标签)
ITEMS = [
    ("01_official_guide_p68", "book/068_067.jpg", "设定集P68 主造型/雨衣/大衣"),
    ("02_official_guide_p69", "book/069_068.jpg", "设定集P69 浴衣/在家/连衣裙"),
    ("03_main_casual_art", "full/art_main_fullbody.jpg", "① 主造型·官方立绘"),
    ("04_main_casual_film", "full/still_grass_pray.jpg", "① 主造型·剧照"),
    ("05_pray_rooftop_film", "full/still_rooftop_wide.jpg", "① 屋顶祈祷·剧照"),
    ("06_raincoat_film", "full/still_pink_coat.jpg", "② 雨衣·剧照"),
    ("07_pinkdress_art", "full/art_umbrella_pinkdress.jpg", "③ 粉裙+帽衫·官方立绘"),
    ("08_home_film", "full/still_job_kitchen.jpg", "④ 在家·剧照"),
    ("09_yukata_film_close", "full/yukata_close.jpg", "⑤ 浴衣·剧照特写"),
    ("10_yukata_film_full", "full/yukata_full.jpg", "⑤ 浴衣·剧照全身"),
    ("11_yukata_official", "full/yukata_pray.jpg", "⑤ 浴衣·官方图"),
    ("12_job_uniform_film", "full/still_restaurant.jpg", "⑥ 打工制服·剧照"),
    ("13_uniform_3years_film", "full/uniform_b.jpg", "⑦ 三年后制服·剧照"),
    ("14_uniform_3years_group", "full/uniform_group.jpg", "⑦ 三年后制服·群像"),
]

FONT_CANDIDATES = [
    ("/System/Library/Fonts/PingFang.ttc", 0),
    ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
]


def load_font(size):
    for path, idx in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size, index=idx)
            except Exception:
                continue
    return ImageFont.load_default()


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        if old.endswith(".jpg"):
            os.remove(os.path.join(OUT, old))
    prepared = []
    for name, src, label in ITEMS:
        src_path = os.path.join(RAW, src)
        if not os.path.exists(src_path):
            print("MISSING", src_path)
            continue
        im = Image.open(src_path).convert("RGB")
        if max(im.size) > MAX_SIDE:
            im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        dest = os.path.join(OUT, f"{name}.jpg")
        im.save(dest, "JPEG", quality=88)
        prepared.append((im, label))
        print(f"{dest}\t{im.size[0]}x{im.size[1]}\t{os.path.getsize(dest)}")

    COLS, CELL, BAR = 4, 380, 44
    rows = (len(prepared) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * CELL, rows * (CELL + BAR)), (18, 18, 22))
    draw = ImageDraw.Draw(sheet)
    font = load_font(21)
    for i, (im, label) in enumerate(prepared):
        cx, cy = (i % COLS) * CELL, (i // COLS) * (CELL + BAR)
        thumb = im.copy()
        thumb.thumbnail((CELL - 12, CELL - 12), Image.LANCZOS)
        sheet.paste(thumb, (cx + (CELL - thumb.width) // 2, cy + BAR + (CELL - thumb.height) // 2))
        draw.text((cx + 8, cy + 10), label, fill=(255, 214, 102), font=font)
    sheet_path = os.path.join(OUT, "00_hina_outfits_overview.jpg")
    sheet.save(sheet_path, "JPEG", quality=90)
    print(f"{sheet_path}\t{sheet.size[0]}x{sheet.size[1]}\t{os.path.getsize(sheet_path)}")


if __name__ == "__main__":
    main()
