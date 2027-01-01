#!/usr/bin/env python3
"""Dựng data/course.json và index.html cho chuỗi khóa học Simons FL/CL 2026.

Nguồn: data/schedule_raw.json (đã gom từ 4 trang /schedule và /talks của
simons.berkeley.edu, kèm thời lượng video lấy từ yt-dlp).
Chạy: python3 -I tools/build_course.py
"""
import json
import os
import re
import unicodedata
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "schedule_raw.json")
OUT_JSON = os.path.join(ROOT, "data", "course.json")
OUT_HTML = os.path.join(ROOT, "index.html")
VIDEOS = os.path.join(ROOT, "videos")

SERIES_URL = "https://simons.berkeley.edu/programs/federated-collaborative-learning/workshops"

MODULES = [
    {
        "key": "M0",
        "bootcamp": "bootcamp",
        "folder": "M0_Bootcamp",
        "code": "B",
        "name_vi": "Chặng 0 — Boot Camp: nền tảng học liên kết và cộng tác",
        "name_en": "Federated and Collaborative Learning Boot Camp",
        "dates_vi": "26–30/01/2026",
        "page": "https://simons.berkeley.edu/workshops/federated-collaborative-learning-boot-camp",
        "chairs": [],
        "desc_vi": (
            "Năm ngày tutorial nhập môn của chương trình, đi từ bài toán tối ưu hóa liên kết "
            "(FedAvg, FedOpt, tối ưu cục bộ và tối ưu ngoài) đến quyền riêng tư (differential privacy, "
            "bảo mật kênh truyền), an ninh và động cơ tham gia của các bên (incentives, data sharing). "
            "Đây là chặng bắt buộc để theo được ba workshop chuyên đề phía sau."
        ),
        "objectives_vi": [
            "Nắm bài toán học liên kết: dữ liệu phân mảnh, huấn luyện phân tán, chi phí giao tiếp.",
            "Hiểu các họ thuật toán FedAvg/FedOpt và giao thức bảo mật, riêng tư cơ bản.",
            "Nhận diện vai trò của động cơ tham gia (incentive) và thị trường dữ liệu.",
        ],
    },
    {
        "key": "M1",
        "bootcamp": "ws1",
        "folder": "M1_Heterogeneous_Sources",
        "code": "H",
        "name_vi": "Chặng 1 — Learning from Heterogeneous Sources: học từ nguồn dữ liệu không đồng nhất",
        "name_en": "Learning from Heterogeneous Sources",
        "dates_vi": "23–27/02/2026",
        "page": "https://simons.berkeley.edu/workshops/learning-heterogeneous-sources",
        "chairs": [
            "John Duchi (Stanford University)",
            "Kumar Kshitij Patel (Yale University)",
            "Virginia Smith (Carnegie Mellon University)",
            "Nati Srebro (TTIC)",
        ],
        "desc_vi": (
            "Workshop đầu tiên tập trung vào tính không đồng nhất (heterogeneity): các cách mô hình hóa "
            "dữ liệu và mục tiêu khác nhau giữa các client, tối ưu cục bộ/SGD và các giả định về ngẫu nhiên, "
            "cá nhân hóa mô hình, học liên tục, học từ nhiều nguồn và nhiều phương thức. "
            "Mục tiêu là nối thực nghiệm federated learning với lý thuyết tối ưu và học thống kê."
        ),
        "objectives_vi": [
            "Phân loại các dạng heterogeneity và giả định đi kèm.",
            "Đọc các kết quả lý thuyết cho tối ưu cục bộ và cá nhân hóa mô hình.",
            "Biết các phương pháp kết hợp nhiều nguồn dữ liệu, mô hình và phương thức khác nhau.",
        ],
    },
    {
        "key": "M2",
        "bootcamp": "ws2",
        "folder": "M2_Trust_Decentralized",
        "code": "T",
        "name_vi": "Chặng 2 — Trust in Decentralized Systems: tin cậy trong hệ phân tán",
        "name_en": "Trust in Decentralized Systems",
        "dates_vi": "16–20/03/2026",
        "page": "https://simons.berkeley.edu/workshops/trust-decentralized-systems",
        "chairs": [
            "Henry Corrigan-Gibbs (MIT)",
            "Mahdi Haghifam (TTIC)",
            "Peter Kairouz (Google AI)",
            "Kunal Talwar (Apple)",
        ],
        "desc_vi": (
            "Chặng về quyền riêng tư, an ninh và tin cậy trong học máy phân tán: tính toán bảo mật, "
            "differential privacy (lý thuyết và thực hành), các tấn công vào hệ AI, an ninh cho AI tác tử, "
            "tổng hợp riêng tư (secure aggregation) và bài học triển khai thực tế từ Google, Apple, Meta."
        ),
        "objectives_vi": [
            "Hiểu các định nghĩa và cơ chế differential privacy trong bối cảnh liên kết.",
            "Biết công cụ secure computation và secure aggregation cho huấn luyện phân tán.",
            "Nắm các điểm yếu thực tế (tấn công, rò rỉ, memorization) và cách kiểm toán quyền riêng tư.",
        ],
    },
    {
        "key": "M3",
        "bootcamp": "ws3",
        "folder": "M3_Agency_Collaborative",
        "code": "A",
        "name_vi": "Chặng 3 — Agency in Collaborative Learning: quyền tự quyết trong học cộng tác",
        "name_en": "Agency in Collaborative Learning",
        "dates_vi": "13–17/04/2026",
        "page": "https://simons.berkeley.edu/workshops/agency-collaborative-learning",
        "chairs": [
            "Kate Donahue (MIT/UIUC)",
            "John Duchi (Stanford University)",
            "Nika Haghtalab (UC Berkeley)",
        ],
        "desc_vi": (
            "Workshop cuối đặt câu hỏi về mặt kinh tế – xã hội: người tham gia nên có quyền tự quyết "
            "(agency) ra sao đối với dữ liệu và mô hình của mình. Các phiên bàn về cơ chế thúc đẩy trung thực, "
            "cấu trúc hệ sinh thái AI, liên kết/chương trình độc quyền, hệ đa tác tử, và tiến bộ trong "
            "căn chỉnh (alignment) cùng đánh giá LLM."
        ),
        "objectives_vi": [
            "Hiểu thiết kế cơ chế (mechanism design) cho dữ liệu và đóng góp.",
            "Phân tích quan hệ sức mạnh giữa nền tảng, người dùng và mô hình.",
            "Đọc các phân tích về hệ sinh thái AI, đa tác tử và căn chỉnh LLM.",
        ],
    },
]


def slugify(s, maxlen=44):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[’']", "", s)
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    if len(s) > maxlen:
        s = s[:maxlen].rsplit("-", 1)[0].strip("-")
    return s or "session"


def parse_speaker(raw):
    raw = (raw or "").strip().rstrip(",").strip()
    if not raw:
        return "", ""
    m = re.match(r"^(.*?)\s*\(([^()]*)\)\s*,?\s*$", raw)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    return raw, ""


def clean_html_abstract(a):
    if not a:
        return ""
    a = a.strip()
    if a.lower().startswith("no abstract"):
        return ""
    return a


def build():
    raw = json.load(open(RAW, encoding="utf-8"))
    modules = []
    total_sessions = total_video = total_unavailable = total_novideo = 0
    total_dur = 0
    for M in MODULES:
        src = raw[M["bootcamp"]]
        rows = [r for r in src["rows"] if r.get("talk")]
        # Một phiên đôi khi bị lặp trên lịch: nếu các bản trùng (cùng talk, cùng giờ)
        # thì bỏ bản không có video miễn là còn bản có video; nếu cả hai đều có video
        # (hai phần của cùng tutorial) thì giữ cả hai.
        groups = {}
        for r in rows:
            groups.setdefault((r["talk"], r["start"]), []).append(r)
        deduped = []
        for grp in groups.values():
            if len(grp) == 1:
                deduped.append(grp[0])
                continue
            ok_rows = [r for r in grp if r.get("avail") == "ok"]
            if ok_rows:
                seen_ids = set()
                for r in ok_rows:
                    if r.get("yt") not in seen_ids:
                        seen_ids.add(r.get("yt"))
                        deduped.append(r)
            else:
                deduped.append(grp[0])
        # đếm số phiên dùng chung talk page để đánh dấu phần Ib
        talk_count = {}
        for r in deduped:
            talk_count[r["talk"]] = talk_count.get(r["talk"], 0) + 1
        rows = sorted(deduped, key=lambda r: r["start"])

        day_order = []
        for r in rows:
            if r["day"] not in day_order:
                day_order.append(r["day"])
        day_index = {d: i + 1 for i, d in enumerate(day_order)}

        sessions = []
        idx = 0
        for r in rows:
            idx += 1
            start_dt = datetime.fromisoformat(r["start"].replace("Z", ""))
            end_dt = datetime.fromisoformat(r["end"].replace("Z", ""))
            title = r["title"].strip()
            yt_title = (r.get("yt_title") or "").strip()
            page_title = (r.get("page_title") or "").strip()
            generic = title.lower().startswith("talk by")
            if generic and yt_title and not yt_title.lower().startswith("talk by"):
                title = yt_title
            elif title == "Richard M. Karp Distinguished Lecture" and page_title:
                title = page_title
            elif (talk_count.get(r["talk"], 0) > 1 and yt_title and yt_title != title
                  and yt_title.startswith(title.split(",")[0][:40])):
                title = yt_title
            speaker_name, affiliation = parse_speaker(r.get("speaker"))
            if not speaker_name and r.get("speaker"):
                speaker_name = r["speaker"].strip().rstrip(",")
            multi = title.lower().startswith(("short talks", "panel", "spotlight talks"))
            if multi:
                speaker_name, affiliation = "Nhiều diễn giả", ""
            abstract = clean_html_abstract(r.get("abstract"))
            if "estimathon" in title.lower():
                abstract = ""
            status = "no_video"
            if r.get("yt"):
                status = "ok" if r.get("avail") == "ok" else "unavailable"
            dur = r.get("dur") if status == "ok" else None
            code = "%s%02d" % (M["code"], idx)
            if status == "ok":
                fname = "%s_%s_%s.mp4" % (M["code"] + "%02d" % idx, slugify(speaker_name, 22) if speaker_name else "simons", slugify(title, 46))
                rel = "videos/%s/%s" % (M["folder"], fname)
            else:
                rel = None
            sess = {
                "code": code,
                "index": idx,
                "module": M["key"],
                "day": day_index[r["day"]],
                "day_label_en": r["day"],
                "date": r["start"][:10],
                "start": start_dt.strftime("%H:%M"),
                "end": end_dt.strftime("%H:%M"),
                "title": title,
                "speaker": speaker_name,
                "affiliation": affiliation,
                "talk_url": "https://simons.berkeley.edu" + r["talk"],
                "abstract": abstract,
                "links": r.get("links") or [],
                "youtube_id": r.get("yt") or "",
                "youtube_url": ("https://www.youtube.com/watch?v=" + r["yt"]) if r.get("yt") else "",
                "duration": dur,
                "status": status,
                "fail_reason": r.get("fail_reason") if status == "unavailable" else None,
                "file": rel if status == "ok" else None,
            }
            sessions.append(sess)

        for s in sessions:
            total_sessions += 1
            if s["status"] == "ok":
                total_video += 1
                total_dur += s["duration"] or 0
            elif s["status"] == "unavailable":
                total_unavailable += 1
            else:
                total_novideo += 1
        m_out = {k: v for k, v in M.items() if k != "bootcamp"}
        m_out["id"] = M["key"]
        m_out["slug"] = src["slug"]
        m_out["sessions"] = sessions
        m_out["day_count"] = len(day_order)
        m_out["days"] = [
            {"n": day_index[d], "label_en": d,
             "date": next(s["date"] for s in sessions if s["day_label_en"] == d)}
            for d in day_order
        ]
        modules.append(m_out)

    series = {
        "id": "simons-flcl-2026",
        "title_vi": "Chuỗi khóa học Simons: Học liên kết và Học cộng tác",
        "title_en": "Federated and Collaborative Learning — Simons Institute Program (2026)",
        "source_url": SERIES_URL,
        "program_url": "https://simons.berkeley.edu/programs/federated-collaborative-learning",
        "program_window": "12/01/2026 – 08/05/2026",
        "overview_vi": (
            "Chương trình Federated and Collaborative Learning của Simons Institute for the Theory of Computing "
            "(UC Berkeley) diễn ra từ 12/01 đến 08/05/2026. Chuỗi khóa học này gom toàn bộ hoạt động học thuật "
            "của chương trình thành 4 chặng nối tiếp: một Boot Camp nền tảng (5 ngày tutorial) và ba workshop "
            "chuyên đề kéo dài 5 ngày mỗi đợt. Mỗi phiên là một bài giảng có video kèm tóm tắt do diễn giả gửi; "
            "thứ tự phiên giữ nguyên theo lịch gốc (ngày, giờ), trong mỗi chặng đánh số lại từ 01. Trang không "
            "lưu sẵn tệp video: mỗi phiên dẫn thẳng tới video gốc trên YouTube, kèm nút tải thủ công nếu cần "
            "bản xem ngoại tuyến."
        ),
        "how_to_use_vi": (
            "Học tuần tự theo chặng. Trong mỗi chặng, xem phiên theo đúng thứ tự số (trùng thứ tự thời gian của "
            "chương trình gốc). Mỗi phiên có tab tóm tắt (tiếng Anh, nguyên văn), thời lượng và nút Xem video gốc "
            "mở video trên YouTube. Nút Tải video là tuỳ chọn thủ công: hộp thoại hiện lệnh tải (360p, 720p hoặc "
            "1080p) để sao chép và chạy khi cần. Các phiên không có video (2 bài Karp Distinguished Lecture, "
            "Estimathon, panel) được ghi rõ để không bỏ sót khỏi khung chương trình."
        ),
        "stats": {
            "modules": len(modules),
            "sessions": total_sessions,
            "sessions_with_video": total_video,
            "unavailable": total_unavailable,
            "no_video": total_novideo,
            "video_hours": round(total_dur / 3600, 1),
        },
        "modules": modules,
    }
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    json.dump(series, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("sessions", total_sessions, "with video", total_video, "unavailable", total_unavailable,
          "no_video", total_novideo, "hours", round(total_dur / 3600, 1))
    return series


if __name__ == "__main__":
    build()
