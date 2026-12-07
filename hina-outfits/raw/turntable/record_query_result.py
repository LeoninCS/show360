#!/usr/bin/env python3
"""把轮询保存的查询结果写回该造型的记录（node_id / file_name / 终态）。

用法: python3 record_query_result.py <id_slug> <query.json 路径>
"""
import json
import pathlib
import sys

ROOT = pathlib.Path("/Users/minimax/project/show360")
TMP = ROOT / ".tmp" / "h3"


def main():
    slug = sys.argv[1]
    result = json.loads(pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
    rec_path = TMP / f"{slug}.record.json"
    rec = json.loads(rec_path.read_text(encoding="utf-8"))
    status = result.get("status")
    rec["terminal_status"] = status
    if status == "succeeded":
        if not result.get("node_id"):
            raise SystemExit("succeeded without node_id")
        rec["node_id"] = result["node_id"]
        rec["file_name"] = result.get("file_name")
    rec["poller_task_id"] = ""
    rec_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(slug, "status", status, "node", rec.get("node_id"))


if __name__ == "__main__":
    main()
