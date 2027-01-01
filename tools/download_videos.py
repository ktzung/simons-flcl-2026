#!/usr/bin/env python3
"""Tải MP4 các phiên của chuỗi khóa Simons FL/CL 2026 theo data/course.json.

- Đọc data/course.json; mỗi phiên status 'ok' có trường 'file' (đường dẫn tương đối).
- Tải bằng yt-dlp (h264 + aac, gốc tiếng Anh) ở độ phân giải chọn qua --quality;
  360p nhẹ (~10 GB cho cả chuỗi), 720p (~26 GB), 1080p (~50 GB).
- Bỏ qua tệp đã có đủ thời lượng; ghi log ở data/download.log.
- Chạy: python3 -I tools/download_videos.py [--jobs 2] [--quality 360|720|1080] [--only M0,B01,...]
"""
import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COURSE = os.path.join(ROOT, "data", "course.json")
LOG = os.path.join(ROOT, "data", "download.log")
YTDLP = "/opt/homebrew/bin/yt-dlp"
FFPROBE = "/opt/homebrew/bin/ffprobe"

_lock = threading.Lock()


def format_candidates(quality):
    h = int(quality)
    return [
        # bản gốc (language_preference>0) để không lấy nhầm track lồng tiếng tự động
        "bv*[height<=%d][vcodec^=avc1][protocol^=https]+ba[ext=m4a][language_preference>0][protocol^=https]" % h,
        "bv*[height<=%d][vcodec^=avc1][protocol^=https]+ba[ext=webm][language_preference>0][protocol^=https]" % h,
        "bv*[height<=%d][vcodec^=avc1][protocol^=https]+ba[ext=m4a][protocol^=https]" % h,
        "bv*[height<=%d][protocol^=https]+ba[protocol^=https]" % h,
        "b[protocol^=https][height<=%d]" % h,
    ]


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    with _lock:
        print(line, flush=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def check_duration(path):
    try:
        out = subprocess.check_output(
            [FFPROBE, "-v", "error", "-show_entries",
             "format=duration", "-of", "default=nw=1:nk=1", path],
            stderr=subprocess.DEVNULL, timeout=30)
        return float(out.strip())
    except Exception:
        return None


def download_one(sess, quality):
    url = sess["youtube_url"]
    out = os.path.join(ROOT, sess["file"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out) and os.path.getsize(out) > 100000:
        dur = check_duration(out)
        want = sess.get("duration") or 0
        if dur and abs(dur - want) <= max(5, want * 0.02):
            return "skip", out
        os.remove(out)
    t0 = time.time()
    last = ""
    d = os.path.dirname(out)
    for i, fmt in enumerate(format_candidates(quality)):
        # dọn phần dở dang của lần thử trước
        for f in os.listdir(d):
            if f.startswith(os.path.basename(out) + ".tmp"):
                try:
                    os.remove(os.path.join(d, f))
                except OSError:
                    pass
        cmd = [
            YTDLP, "--no-warnings", "--no-playlist", "--continue",
            "--retries", "8", "--fragment-retries", "8", "--socket-timeout", "30",
            "-f", fmt, "--merge-output-format", "mp4",
            "-o", out + ".tmp.%(ext)s", url,
        ]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        except subprocess.TimeoutExpired:
            return "timeout", out
        if p.returncode != 0:
            lines = (p.stderr or p.stdout or "").strip().splitlines()
            last = " | ".join([ln for ln in lines if "ERROR" in ln][-2:] or lines[-2:])
            if i + 1 < len(format_candidates(quality)):
                continue
            return "fail: " + last, out
        break
    tmp = out + ".tmp.mp4"
    if not os.path.exists(tmp):
        cands = [f for f in os.listdir(d) if f.startswith(os.path.basename(out) + ".tmp") and f.endswith(".mp4")]
        if not cands:
            return "fail: no output", out
        tmp = os.path.join(d, cands[0])
    os.replace(tmp, out)
    for f in os.listdir(d):
        if f.startswith(os.path.basename(out) + ".tmp"):
            try:
                os.remove(os.path.join(d, f))
            except OSError:
                pass
    dur = check_duration(out)
    want = sess.get("duration") or 0
    if dur is None or abs(dur - want) > max(10, want * 0.03):
        return "fail: duration %s != %s" % (dur, want), out
    dt = time.time() - t0
    mb = os.path.getsize(out) / 1e6
    return "ok %.0fMB %.0fs" % (mb, dt), out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--quality", choices=["360", "720", "1080"], default="720")
    ap.add_argument("--only", default="", help="danh sách mã phiên hoặc prefix module key, vd M0 hoặc H01,H02")
    a = ap.parse_args()
    course = json.load(open(COURSE, encoding="utf-8"))
    todo = []
    for m in course["modules"]:
        for s in m["sessions"]:
            if s["status"] != "ok" or not s.get("file"):
                continue
            if a.only:
                wanted = [x.strip() for x in a.only.split(",") if x.strip()]
                if not any(s["code"].startswith(w) or s["module"] == w for w in wanted):
                    continue
            todo.append(s)
    log("Bắt đầu tải %d phiên, jobs=%d, %sp" % (len(todo), a.jobs, a.quality))
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = {ex.submit(download_one, s, a.quality): s for s in todo}
        for fut in concurrent.futures.as_completed(futs):
            s = futs[fut]
            try:
                status, out = fut.result()
            except Exception as e:
                status, out = "fail: %r" % (e,), s["file"]
            results.append((s["code"], status))
            log("%s %s -> %s" % (s["code"], status, os.path.relpath(out, ROOT)))
    bad = [r for r in results if not (r[1].startswith("ok") or r[1] == "skip")]
    log("Xong: %d/%d thành công, %d lỗi %s" % (len(results) - len(bad), len(results), len(bad),
                                              ", ".join(r[0] for r in bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
