#!/usr/bin/env python3
"""为某套造型准备转盘视频的提交参数与提交前记录（只写本地文件，不提交）。

用法: python3 prepare_outfit_video.py <id_slug> <temp_url> <确认清单中的序号>
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path("/Users/minimax/project/show360")
TMP = ROOT / ".tmp" / "h3"

NAMES = {
    "02_mcd": "麦当劳制服",
    "03_kabukicho": "歌舞伎町涩谷",
    "04_yellow": "第一次去女生家",
    "05_apron": "做饭",
    "06_home": "居家服",
    "07_wedding": "婚礼放晴",
    "08_asakusa": "浅草寺门前",
    "09_bus": "公交车",
    "10_yukata": "花火大会",
    "11_date": "约会",
    "12_bluehoodie": "逃跑",
    "13_redraincoat": "首都危机",
    "14_bathrobe": "酒店",
    "15_uniform3y": "三年后",
}

PROMPT = (
    "FL2VA:\n"
    "How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with "
    "the 0.00-second mark of the target video; Picture 2 (from Shot 1) aligns with the 15.00-second "
    "mark of the target video.\n\n"
    "integrated_multimodal_description: [Shot 1] Clean 2D anime character illustration with thin "
    "line art and flat coloring on a plain pure white background. A full-body static shot of the "
    "girl from Picture 1, framed from head to feet with a small margin on all sides and centered. "
    "She stands still in the same relaxed pose with her hands empty at her sides, wearing the same "
    "outfit, hair and colors as in Picture 1. The camera performs one continuous, slow, steady "
    "360-degree Arc Shot around her at a constant speed, keeping her centered and exactly the same "
    "size in the frame, in one uninterrupted shot. The orbit starts from the front view in Picture "
    "1, passes her right side profile, continues to her back view, then to her left side profile, "
    "and returns to the front view of Picture 2 at the end. Her body, hair and clothing stay rigid "
    "and consistent from every viewpoint, and the white background stays plain and unchanged.\n\n"
    "overall_soundscape: A quiet, empty room with only a faint steady air tone.\n\n"
    "non_diegetic_music: N/A"
)


def main():
    slug = sys.argv[1]
    url = sys.argv[2]
    position = int(sys.argv[3])
    if slug not in NAMES:
        raise SystemExit(f"unknown outfit {slug}")
    TMP.mkdir(parents=True, exist_ok=True)

    args = {
        "model": "MiniMax-H3-Max",
        "prompt": PROMPT,
        "duration": 15,
        "resolution": "768P",
        "input_image": {"url": url, "mime_type": "image/jpeg"},
        "reference_type": "first_frame",
        "last_frame_image": {"url": url, "mime_type": "image/jpeg"},
    }
    args_path = TMP / f"{slug}.args.json"
    args_path.write_text(json.dumps(args, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    out_name = f"天野阳菜{NAMES[slug]}转盘"
    record = {
        "outfit": slug,
        "position_in_confirmed_list": position,
        "submitted_model": "MiniMax-H3-Max",
        "request_fingerprint": hashlib.sha256(args_path.read_bytes()).hexdigest(),
        "submission_attempted": True,
        "provider_task_id": "",
        "output_file_path": f"videos/{out_name}.mp4",
        "submitted_at_ms": int(time.time() * 1000),
        "last_query_at_ms": None,
        "poller_task_id": "",
        "terminal_status": "",
    }
    rec_path = TMP / f"{slug}.record.json"
    rec_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(slug, "args+record ready ->", record["output_file_path"])


if __name__ == "__main__":
    main()
