#!/usr/bin/env python3
"""v5: 上传参考图并组装编辑请求（v4 偏黑 → 再提亮一点，保持 2K）。

底图 = hina4_*.jpg（Picture 1，只改肤色）
肤色参考 = refs/ref_tone.jpg（Picture 2）
"""
import json
import pathlib
import subprocess

ROOT = pathlib.Path("/Users/minimax/project/show360")
REFS = ROOT / "hina-outfits" / "generate" / "refs"
OUT = ROOT / "hina-outfits" / "generate"

NAMES = [
    ("01", "classic"),
    ("02", "mcd"),
    ("03", "kabukicho"),
    ("04", "yellow"),
    ("05", "apron"),
    ("06", "home"),
    ("07", "wedding"),
    ("08", "asakusa"),
    ("09", "bus"),
    ("10", "yukata"),
    ("11", "date"),
    ("12", "bluehoodie"),
    ("13", "redraincoat"),
    ("14", "bathrobe"),
    ("15", "uniform3y"),
]

PROMPT = (
    "Edit Picture 1: make the girl's skin tone slightly lighter and fairer than the skin tone "
    "of the girl in Picture 2, a natural healthy light Asian skin tone with a warm undertone. "
    "Keep everything else in Picture 1 unchanged."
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
    urls = {}

    tone = upload(REFS / "ref_tone.jpg")
    urls["ref_tone.jpg"] = tone["temp_url"]
    print("uploaded ref_tone.jpg")

    for num, slug in NAMES:
        fname = f"hina4_{num}_{slug}.jpg"
        data = upload(ROOT / fname)
        urls[fname] = data["temp_url"]
        print("uploaded", fname)

    (REFS / "temp_urls_v5.json").write_text(
        json.dumps(urls, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    requests = []
    for num, slug in NAMES:
        requests.append(
            {
                "prompt": PROMPT,
                "reference_images": [
                    {"url": urls[f"hina4_{num}_{slug}.jpg"], "mime_type": "image/jpeg"},
                    {"url": urls["ref_tone.jpg"], "mime_type": "image/jpeg"},
                ],
                "aspect_ratio": "9:16",
                "area": "2K",
                "output_file": f"hina5_{num}_{slug}",
            }
        )

    (OUT / "image-request-v5-a.json").write_text(
        json.dumps({"requests": requests[:10]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (OUT / "image-request-v5-b.json").write_text(
        json.dumps({"requests": requests[10:]}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("wrote image-request-v5-a.json (10) and image-request-v5-b.json (5)")


if __name__ == "__main__":
    main()
