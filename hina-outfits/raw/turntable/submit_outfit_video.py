#!/usr/bin/env python3
"""提交某套造型的转盘视频（一次付费提交），并把任务号写回记录。

用法: python3 submit_outfit_video.py <id_slug> <确认清单中的序号>
退出码：0 成功；3 提交被拒（非计费原因）；4 计费/余额拒绝；5 已有提交记录（走恢复路径）
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/Users/minimax/project/show360")
RAW = ROOT / "hina-outfits" / "raw" / "turntable"
TMP = ROOT / ".tmp" / "h3"


def main():
    slug = sys.argv[1]
    position = int(sys.argv[2])
    TMP.mkdir(parents=True, exist_ok=True)
    rec_path = TMP / f"{slug}.record.json"
    if rec_path.exists():
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        if rec.get("provider_task_id") or rec.get("submission_attempted"):
            print(slug, "已有提交记录，按流程走恢复路径，不重复提交")
            raise SystemExit(5)

    up = subprocess.run(
        ["mcode-tools", "upload_temp_url", str(ROOT / f"hina5_{slug}.jpg")],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    text = up.stdout.strip()
    url = json.loads(text[text.index("{"):])["temp_url"]

    subprocess.run(
        ["python3", str(RAW / "prepare_outfit_video.py"), slug, url, str(position)],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    out_path = TMP / f"{slug}.submit.out"
    err_path = TMP / f"{slug}.submit.err"
    with open(out_path, "w", encoding="utf-8") as fo, open(err_path, "w", encoding="utf-8") as fe:
        code = subprocess.run(
            [
                "mcode-tools",
                "connector",
                "call",
                "connector__matrix__submit_video_generation",
                "--args-file",
                str(TMP / f"{slug}.args.json"),
            ],
            cwd=ROOT,
            stdout=fo,
            stderr=fe,
        ).returncode

    out = out_path.read_text(encoding="utf-8").strip()
    try:
        receipt = json.loads(out[out.index("{"):])
    except Exception:
        print(slug, "RECEIPT_PARSE_FAILED exit", code, "| out:", out[:200], "| err:", err_path.read_text(encoding="utf-8")[:200])
        raise SystemExit(3)

    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    if receipt.get("code") == 0 and receipt.get("task_id"):
        rec["provider_task_id"] = receipt["task_id"]
        rec["submit_exit_code"] = code
        rec_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(slug, "submitted task_id", receipt["task_id"], "deadline", rec["submitted_at_ms"] // 1000 + 7200)
        return

    print(slug, "SUBMIT_FAILED", json.dumps(receipt, ensure_ascii=False)[:400])
    blob = json.dumps(receipt, ensure_ascii=False)
    if '"402"' in blob or '"2056"' in blob or "insufficient" in blob.lower():
        raise SystemExit(4)
    raise SystemExit(3)


if __name__ == "__main__":
    main()
