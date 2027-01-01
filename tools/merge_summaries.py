#!/usr/bin/env python3
"""Gộp tóm tắt tiếng Việt từ data/summary_jobs/out_c*.json và data/summaries_manual.json
thành data/summaries_vi.json, kiểm tra đủ 106 mã và tiêu chuẩn văn bản.

Chạy: python3 -I tools/merge_summaries.py
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COURSE = os.path.join(ROOT, "data", "course.json")
JOBS = os.path.join(ROOT, "data", "summary_jobs")
MANUAL = os.path.join(ROOT, "data", "summaries_manual.json")
OUT = os.path.join(ROOT, "data", "summaries_vi.json")

BAD = re.compile(r"[\u3000-\u9fff\uac00-\ud7af\uff00-\uffef\u3040-\u30ff]")


def main():
    codes = [s["code"] for m in json.load(open(COURSE, encoding="utf-8"))["modules"] for s in m["sessions"]]
    auto = {}
    for f in sorted(glob.glob(os.path.join(JOBS, "out_c*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        for k, v in d.items():
            if k in auto:
                print("FAIL trùng mã %s ở %s" % (k, f))
                return 1
            auto[k] = v
    manual = json.load(open(MANUAL, encoding="utf-8"))
    dup = set(auto) & set(manual)
    if dup:
        print("FAIL trùng giữa tự động và thủ công:", sorted(dup))
        return 1
    merged = dict(auto)
    merged.update(manual)
    missing = [c for c in codes if c not in merged]
    extra = [c for c in merged if c not in set(codes)]
    bad = []
    for c in codes:
        v = merged.get(c, "")
        w = len(v.split())
        if not v.strip() or "\n" in v or BAD.search(v) or w < 15 or w > 50:
            bad.append((c, w, v[:60]))
    print("auto %d + manual %d = %d / %d mã | thiếu %s | thừa %s | lỗi chuẩn %s"
          % (len(auto), len(manual), len(merged), len(codes), missing or "0", extra or "0", bad or "0"))
    if missing or extra or bad:
        return 1
    out = {c: merged[c].strip() for c in codes}
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", OUT, len(out), "mục")
    return 0


if __name__ == "__main__":
    sys.exit(main())
