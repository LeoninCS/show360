#!/usr/bin/env python3
"""经典日常 36 帧序列帧：以 hina5_01_classic.jpg 为唯一参考，每帧转 10°，9:16 / 1K。

帧 i 对应角度 i*10°：0° 为正面，角度增大时人物正面转向画面右侧（与网页里向右拖拽一致）。
"""
import json
import pathlib
import subprocess

ROOT = pathlib.Path("/Users/minimax/project/show360")
REFS = ROOT / "hina-outfits" / "generate" / "refs"
OUT = ROOT / "hina-outfits" / "generate"

BASE = ROOT / "hina5_01_classic.jpg"
COUNT = 36
STEP = 360 / COUNT
BATCHES = [(0, 10), (10, 20), (20, 30), (30, 36)]
SUFFIXES = ["a", "b", "c", "d"]

PROMPT = (
    "Full-body character illustration of the girl from Picture 1, drawn in the same clean anime "
    "line art and flat coloring style as Picture 1. She wears the same outfit and has the same "
    "hair, face and body proportions as in Picture 1. She is seen from {view}. She stands "
    "naturally with her hands empty and relaxed at her sides, on a plain white background, with "
    "her whole figure visible from head to feet, at the same size and position in the frame as "
    "in Picture 1."
)


def view_phrase(deg):
    d = int(deg) % 360
    if d == 0:
        return "a straight front view, facing the viewer"
    if d == 180:
        return "a straight back view, seen from directly behind, her face not visible"
    side = "right" if d < 180 else "left"
    a = d if d < 180 else 360 - d
    if a <= 20:
        name = "a front view"
    elif a <= 40:
        name = "a front three-quarter view"
    elif a <= 70:
        name = "a three-quarter view"
    elif a <= 80:
        name = "a nearly side view"
    elif a == 90:
        name = "a side profile view"
    elif a <= 110:
        name = "a side view turned slightly away"
    elif a <= 150:
        name = "a three-quarter back view"
    else:
        name = "an almost back view"
    if a <= 90:
        return f"{name}, her body and face turned {a}° toward the {side} side of the image"
    return (
        f"{name}, her body turned {a}° toward the {side} side of the image, "
        "her face turned away from the viewer"
    )


def upload(path):
    proc = subprocess.run(
        ["mcode-tools", "upload_temp_url", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    text = proc.stdout.strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = json.loads(text[text.index("{"):])
    return data


def main():
    url = upload(BASE)["temp_url"]
    (REFS / "temp_urls_frames01.json").write_text(
        json.dumps({"hina5_01_classic.jpg": url}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("uploaded hina5_01_classic.jpg")

    requests = []
    for i in range(COUNT):
        deg = int(i * STEP)
        requests.append(
            {
                "prompt": PROMPT.format(view=view_phrase(deg)),
                "reference_images": [{"url": url, "mime_type": "image/jpeg"}],
                "aspect_ratio": "9:16",
                "area": "1K",
                "output_file": f"hina_01_classic_f{i:02d}",
            }
        )

    for suffix, (start, end) in zip(SUFFIXES, BATCHES):
        (OUT / f"image-request-frames01-{suffix}.json").write_text(
            json.dumps({"requests": requests[start:end]}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"wrote image-request-frames01-{suffix}.json ({end - start} 帧, {start}–{end - 1})")


if __name__ == "__main__":
    main()
