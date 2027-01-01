#!/usr/bin/env python3
"""Sinh index.html (trang chuỗi khóa học) từ data/course.json.

Chạy: python3 -I tools/build_html.py
"""
import html
import json
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COURSE = os.path.join(ROOT, "data", "course.json")
OUT = os.path.join(ROOT, "index.html")

WEEKDAY_VI = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]

CSS = """
:root{--bg:#f6f4ef;--panel:#ffffff;--ink:#17211f;--muted:#5b6663;--line:#ded8cb;--accent:#0f5c4d;--accent-2:#b4532a;--soft:#eef3ef}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
a{color:var(--accent)}
.wrap{max-width:1280px;margin:0 auto;padding:0 22px}
header.hero{background:linear-gradient(135deg,#0f5c4d 0%,#123d35 60%,#1c2a28 100%);color:#f4f1e8;padding:38px 0 30px}
header.hero .kicker{letter-spacing:.14em;text-transform:uppercase;font-size:.74rem;opacity:.85;font-weight:600}
header.hero h1{font-size:clamp(1.55rem,3.2vw,2.35rem);line-height:1.18;margin:.35em 0 .25em;font-weight:700}
header.hero p.sub{margin:0;font-size:1.02rem;opacity:.92;max-width:900px}
header.hero .meta{margin-top:16px;display:flex;flex-wrap:wrap;gap:10px 22px;font-size:.88rem;opacity:.9;align-items:center}
header.hero a{color:#bfe6d8}
header.hero .btn{background:#f4f1e8;color:#123d35;border-color:#f4f1e8}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:22px 0 8px}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.stat b{display:block;font-size:1.5rem;line-height:1.1;color:var(--accent)}
.stat span{font-size:.8rem;color:var(--muted)}
.intro{display:grid;grid-template-columns:1.25fr .85fr;gap:22px;margin:18px 0 6px}
.intro p{margin:0 0 .7em}
.intro .box{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px 18px;font-size:.94rem}
.intro .box h3{margin:0 0 6px;font-size:.95rem}
nav.modnav{position:sticky;top:0;z-index:20;background:rgba(246,244,239,.95);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)}
nav.modnav .row{display:flex;gap:8px;flex-wrap:wrap;padding:10px 0;align-items:center}
nav.modnav a.pill{display:inline-block;padding:7px 12px;border:1px solid var(--line);border-radius:999px;background:#fff;font-size:.84rem;font-weight:600;text-decoration:none;color:var(--ink)}
nav.modnav a.pill:hover{border-color:var(--accent);color:var(--accent)}
.search{margin-left:auto;display:flex;align-items:center;gap:8px}
.search input{width:280px;max-width:52vw;padding:8px 12px;border:1px solid var(--line);border-radius:999px;font-size:.9rem}
#qcount:empty{display:none}
section.mod{padding:26px 0 6px;border-top:1px solid var(--line);margin-top:10px}
section.mod:first-of-type{border-top:0}
.mod-head h2{font-size:1.3rem;margin:0 0 2px}
.mod-head .en{color:var(--muted);font-size:.92rem}
.mod-facts{display:flex;flex-wrap:wrap;gap:6px 18px;margin:10px 0;font-size:.86rem;color:var(--muted)}
.mod-desc{margin:8px 0 12px;max-width:1050px}
.mod-goals{background:var(--soft);border-left:3px solid var(--accent);padding:10px 14px;border-radius:0 10px 10px 0;margin:0 0 18px;font-size:.9rem}
.mod-goals ul{margin:4px 0 0;padding-left:20px}
.mod-goals li{margin:2px 0}
.day{margin:20px 0 6px}
.day-title{display:flex;align-items:baseline;gap:10px;border-bottom:2px solid var(--accent);padding-bottom:4px;margin-bottom:10px}
.day-title b{font-size:1rem}
.day-title span{color:var(--muted);font-size:.84rem}
.sess{display:grid;grid-template-columns:62px 1fr;gap:12px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:8px 0}
.sess .code{font:700 .82rem/1 ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--accent);color:#fff;border-radius:8px;padding:8px 0;text-align:center;align-self:start;letter-spacing:.03em}
.sess h4{margin:0 0 2px;font-size:1.02rem;line-height:1.35;font-weight:650}
.sess .who{color:var(--muted);font-size:.86rem;margin:0 0 4px}
.sess .who b{color:var(--ink);font-weight:600}
.sess .when{font-size:.8rem;color:var(--muted);margin:0}
.sess .acts{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:9px}
.btn{display:inline-block;border:1px solid var(--accent);background:var(--accent);color:#fff;border-radius:8px;padding:6px 12px;font-size:.82rem;font-weight:600;text-decoration:none;cursor:pointer;font-family:inherit}
.btn.ghost{background:#fff;color:var(--accent)}
.btn.yt{background:#fff;color:var(--ink);border-color:var(--line)}
.btn:hover{filter:brightness(1.05)}
.badge{font-size:.76rem;border-radius:999px;padding:3px 9px;border:1px solid var(--line);color:var(--muted);background:#faf8f3}
.badge.warn{border-color:#e3c9a8;color:#8a5320;background:#fdf5e8}
.sess details{margin-top:8px;font-size:.9rem;color:#28332f}
.sess details summary{cursor:pointer;color:var(--accent);font-size:.84rem;font-weight:600;outline:none}
.sess details p{margin:8px 0 2px}
.sess details .lnks{font-size:.82rem;margin-top:4px}
.sess.is-hidden,.day.is-hidden,section.mod.is-hidden{display:none}
footer{margin-top:36px;padding:24px 0 40px;border-top:1px solid var(--line);color:var(--muted);font-size:.84rem}
dialog#dlg{width:min(700px,94vw);max-width:94vw;padding:0;border:0;border-radius:12px;background:#fff;color:var(--ink);box-shadow:0 20px 60px rgba(0,0,0,.35)}
dialog#dlg::backdrop{background:rgba(8,12,11,.55)}
dialog#dlg [hidden]{display:none}
dialog#dlg .dl-head{display:flex;gap:12px;align-items:center;padding:13px 18px;border-bottom:1px solid var(--line);background:#f3f0e8;border-radius:12px 12px 0 0}
dialog#dlg .dl-head b{flex:1;font-size:.98rem;line-height:1.35}
dialog#dlg .dl-head button{border:1px solid var(--line);background:#fff;border-radius:8px;padding:5px 11px;cursor:pointer;font:inherit;font-size:.82rem}
dialog#dlg .dl-body{padding:14px 18px 18px;font-size:.9rem}
dialog#dlg .dl-desc{margin:0 0 12px}
dialog#dlg .dl-row{display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center;margin:0 0 12px}
dialog#dlg label{font-weight:600;margin-right:6px}
dialog#dlg select{padding:6px 10px;border:1px solid var(--line);border-radius:8px;font:inherit;background:#fff}
dialog#dlg pre{margin:0 0 12px;background:#0f1614;color:#d7eadf;padding:12px 14px;border-radius:10px;font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;word-break:break-all}
dialog#dlg .dl-actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
dialog#dlg .dl-hint{color:var(--muted);font-size:.82rem;margin:10px 0 0}
@media (max-width:860px){
 .intro{grid-template-columns:1fr}
 .sess{grid-template-columns:50px 1fr;padding:10px}
 .search{margin-left:0;width:100%}
 .search input{width:100%;max-width:none}
}
"""

JS = """
(function(){
  var q = document.getElementById('q');
  var cards = Array.prototype.slice.call(document.querySelectorAll('.sess'));
  var days = Array.prototype.slice.call(document.querySelectorAll('.day'));
  var mods = Array.prototype.slice.call(document.querySelectorAll('section.mod'));
  var count = document.getElementById('qcount');
  function apply(){
    var s = (q.value || '').trim().toLowerCase();
    cards.forEach(function(c){
      var hay = (c.getAttribute('data-search') || '').toLowerCase();
      c.classList.toggle('is-hidden', s !== '' && hay.indexOf(s) === -1);
    });
    days.forEach(function(d){
      var has = d.querySelector('.sess:not(.is-hidden)');
      d.classList.toggle('is-hidden', !has);
    });
    mods.forEach(function(m){
      var has = m.querySelector('.sess:not(.is-hidden)');
      m.classList.toggle('is-hidden', !has);
    });
    if (count) { count.textContent = s ? ('Đang lọc: ' + cards.filter(function(c){return !c.classList.contains('is-hidden');}).length + ' phiên') : ''; }
  }
  if (q) { q.addEventListener('input', apply); }

  var dlg = document.getElementById('dlg');
  var ttl = document.getElementById('dl-title');
  var desc = document.getElementById('dl-desc');
  var qEl = document.getElementById('dl-q');
  var modEl = document.getElementById('dl-mod');
  var modWrap = document.getElementById('dl-modwrap');
  var cmdEl = document.getElementById('dl-cmd');
  var ytEl = document.getElementById('dl-yt');
  var copyBtn = document.getElementById('dl-copy');
  var closeBtn = document.getElementById('dl-close');
  var cur = { mode: 'batch', code: '', url: '' };

  function buildCmd(){
    var parts = ['python3 -I tools/download_videos.py', '--quality ' + qEl.value, '--jobs 1'];
    if (cur.mode === 'single') parts.push('--only ' + cur.code);
    else if (modEl.value) parts.push('--only ' + modEl.value);
    cmdEl.textContent = parts.join(' ');
  }
  function openDlg(mode, btn){
    if (!dlg || !dlg.showModal) return;
    cur.mode = mode;
    if (mode === 'single') {
      cur.code = btn.getAttribute('data-code');
      cur.url = btn.getAttribute('data-url');
      ttl.textContent = cur.code + ' · ' + btn.getAttribute('data-title');
      desc.textContent = 'Tải video là tuỳ chọn thủ công. Chọn độ phân giải, sao chép lệnh rồi chạy trong Terminal (thư mục Simons_FLCL_2026); không có video nào được tải sẵn trong thư mục này. Muốn xem ngay thì dùng nút Xem video gốc.';
      modWrap.hidden = true;
      ytEl.hidden = false;
      ytEl.href = cur.url;
    } else {
      ttl.textContent = 'Tải video cả chuỗi (thủ công)';
      desc.textContent = 'Sinh lệnh tải 96 video của cả chuỗi hoặc một chặng ở độ phân giải đã chọn. Lệnh chạy tuần tự, bỏ qua tệp đã tải và lưu vào videos/<chặng>/.';
      modWrap.hidden = false;
      ytEl.hidden = true;
    }
    buildCmd();
    copyBtn.textContent = 'Sao chép lệnh';
    dlg.showModal();
  }
  document.querySelectorAll('[data-dl]').forEach(function(btn){
    btn.addEventListener('click', function(){ openDlg('single', btn); });
  });
  var batchBtn = document.getElementById('btn-batch');
  if (batchBtn) batchBtn.addEventListener('click', function(){ openDlg('batch'); });
  if (qEl) qEl.addEventListener('change', buildCmd);
  if (modEl) modEl.addEventListener('change', buildCmd);
  if (copyBtn) copyBtn.addEventListener('click', function(){
    var txt = cmdEl.textContent;
    function done(){ copyBtn.textContent = 'Đã sao chép'; setTimeout(function(){ copyBtn.textContent = 'Sao chép lệnh'; }, 1600); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(done, function(){ fallback(); });
    } else { fallback(); }
    function fallback(){
      var ta = document.createElement('textarea');
      ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); done(); } catch (e) {}
      document.body.removeChild(ta);
    }
  });
  if (closeBtn) closeBtn.addEventListener('click', function(){ dlg.close(); });
})();
"""


def esc(s):
    return html.escape(s or "", quote=True)


def fmt_dur(sec):
    if not sec:
        return ""
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    return ("%d:%02d:%02d" % (h, m, s)) if h else ("%d:%02d" % (m, s))


def vi_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return "%s, %02d/%02d/%d" % (WEEKDAY_VI[d.weekday()], d.day, d.month, d.year)


def status_badge(s):
    if s["status"] == "ok":
        return '<span class="badge">%s</span>' % fmt_dur(s["duration"])
    if s["status"] == "unavailable":
        return '<span class="badge warn" title="%s">Video không công khai</span>' % esc(s.get("fail_reason") or "")
    return '<span class="badge">Không có video</span>'


def session_html(s):
    if s["speaker"]:
        who = "<b>%s</b>" % esc(s["speaker"])
        if s["affiliation"]:
            who += " — " + esc(s["affiliation"])
    else:
        who = "<b>Nhiều diễn giả</b>"
    acts = []
    if s["status"] == "ok":
        acts.append('<a class="btn" href="%s" target="_blank" rel="noopener">Xem video gốc</a>' % esc(s["youtube_url"]))
        acts.append('<button class="btn ghost" type="button" data-dl="1" data-code="%s" data-title="%s" data-url="%s">Tải video</button>'
                    % (esc(s["code"]), esc(s["title"]), esc(s["youtube_url"])))
    acts.append('<a class="btn yt" href="%s" target="_blank" rel="noopener">Trang talk</a>' % esc(s["talk_url"]))
    abs_html = ""
    if s["abstract"]:
        abs_html = "<details><summary>Tóm tắt (nguyên văn tiếng Anh)</summary><p>%s</p></details>" % esc(s["abstract"])
    search_txt = " ".join([s["code"], s["title"], s["speaker"], s["affiliation"], s["date"]])
    return """
    <article class="sess" id="s-%s" data-search="%s">
      <div class="code">%s</div>
      <div>
        <h4>%s</h4>
        <p class="who">%s</p>
        <p class="when">%s · %s–%s · %s</p>
        <div class="acts">%s</div>
        %s
      </div>
    </article>""" % (
        esc(s["code"]), esc(search_txt), esc(s["code"]), esc(s["title"]), who,
        vi_date(s["date"]), esc(s["start"]), esc(s["end"]), status_badge(s),
        "".join(acts), abs_html)


def build():
    c = json.load(open(COURSE, encoding="utf-8"))
    st = c["stats"]
    no_video = st["unavailable"] + st["no_video"]
    parts = []
    parts.append('<!doctype html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n')
    parts.append("<title>%s — Simons Institute 2026</title>\n" % esc(c["title_vi"]))
    parts.append('<meta name="description" content="Chuỗi khóa học Simons FL/CL 2026: %d phiên, %d video gốc trên YouTube, %.1f giờ giảng.">\n'
                 % (st["sessions"], st["sessions_with_video"], st["video_hours"]))
    parts.append("<style>%s</style>\n</head>\n<body>\n" % CSS)
    parts.append('<header class="hero"><div class="wrap">')
    parts.append('<div class="kicker">Simons Institute for the Theory of Computing · UC Berkeley · Chương trình 2026</div>')
    parts.append("<h1>%s</h1>" % esc(c["title_vi"]))
    parts.append('<p class="sub">%s — tái dựng thành chuỗi 4 chặng theo đúng trình tự thời gian của chương trình gốc.</p>' % esc(c["title_en"]))
    parts.append('<div class="meta"><span>Thời gian chương trình: %s</span><span><a href="%s" target="_blank" rel="noopener">Trang chương trình (Simons)</a></span><span><a href="%s" target="_blank" rel="noopener">Danh sách workshop</a></span>'
                 '<button type="button" class="btn" id="btn-batch">Tải video cả chuỗi (thủ công)</button></div>'
                 % (esc(c["program_window"]), esc(c["program_url"]), esc(c["source_url"])))
    parts.append("</div></header>\n")
    parts.append('<div class="wrap">')
    parts.append('<div class="stats">')
    for b, lab in [(str(st["modules"]), "chặng học"), (str(st["sessions"]), "phiên / bài giảng"),
                   (str(st["sessions_with_video"]), "video gốc trên YouTube"), ("%.1f h" % st["video_hours"], "tổng thời lượng video"),
                   (str(no_video), "phiên không có video")]:
        parts.append('<div class="stat"><b>%s</b><span>%s</span></div>' % (esc(b), esc(lab)))
    parts.append("</div>")
    parts.append('<div class="intro"><div><p>%s</p></div><div class="box"><h3>Cách học</h3><p>%s</p></div></div>'
                 % (esc(c["overview_vi"]), esc(c["how_to_use_vi"])))
    parts.append('<nav class="modnav" aria-label="Chặng học"><div class="row">')
    parts.append('<a class="pill" href="#top">Mở đầu</a>')
    for m in c["modules"]:
        parts.append('<a class="pill" href="#%s">%s · %s</a>' % (esc(m["key"]), esc(m["key"]), esc(m["name_vi"].split("—", 1)[1].split(":", 1)[0].strip())))
    parts.append('<span class="search"><input id="q" type="search" placeholder="Lọc phiên theo tiêu đề, diễn giả, mã…"><span id="qcount" class="badge"></span></span>')
    parts.append("</div></nav>\n")
    for m in c["modules"]:
        n_ok = sum(1 for s in m["sessions"] if s["status"] == "ok")
        parts.append('<section class="mod" id="%s">' % esc(m["key"]))
        parts.append('<div class="mod-head"><h2>%s</h2><div class="en">%s</div></div>' % (esc(m["name_vi"]), esc(m["name_en"])))
        facts = ['<span>Thời gian: %s (%d ngày)</span>' % (esc(m["dates_vi"]), m["day_count"]),
                 '<span>%d phiên · %d video</span>' % (len(m["sessions"]), n_ok),
                 '<span><a href="%s" target="_blank" rel="noopener">Trang workshop</a></span>' % esc(m["page"])]
        if m["chairs"]:
            facts.append("<span>Chairs: %s</span>" % esc("; ".join(m["chairs"])))
        parts.append('<div class="mod-facts">%s</div>' % "".join(facts))
        parts.append('<p class="mod-desc">%s</p>' % esc(m["desc_vi"]))
        parts.append('<div class="mod-goals"><strong>Mục tiêu chặng</strong><ul>%s</ul></div>'
                     % "".join("<li>%s</li>" % esc(x) for x in m["objectives_vi"]))
        for d in m["days"]:
            ss = [s for s in m["sessions"] if s["day"] == d["n"]]
            if not ss:
                continue
            parts.append('<div class="day"><div class="day-title"><b>Ngày %d của chặng</b><span>%s · %s</span></div>'
                         % (d["n"], esc(vi_date(d["date"])), esc(d["label_en"])))
            for s in ss:
                parts.append(session_html(s))
            parts.append("</div>")
        parts.append("</section>")
    parts.append("</div>")
    parts.append("<footer><div class=\"wrap\">")
    parts.append("<p>Nguồn: các trang <code>/workshops/&lt;slug&gt;/schedule</code> và <code>/talks/...</code> của simons.berkeley.edu (truy cập 01/01/2027). "
                 "Tiêu đề, diễn giả, thời gian, tóm tắt do Simons công bố; video liên kết nguyên bản tới YouTube, trang không lưu bản sao video trong thư mục này.</p>")
    parts.append("<p>Trong 106 phiên có 96 phiên có video công khai trên YouTube; 5 phiên không có video trên lịch (Karp Lecture, panel, Estimathon) và 5 phiên có mục Video nhưng YouTube để riêng tư/không tồn tại "
                 "(Panel I; Privacy in Practice; Seamless auditing privacy; Verifiable Data Science; LLM Alignment...). Các phiên này vẫn giữ trong khung chương trình kèm liên kết trang talk.</p>")
    parts.append("<p>Muốn lưu video xem ngoại tuyến: dùng nút <b>Tải video</b> ở từng phiên hoặc <b>Tải video cả chuỗi</b> ở đầu trang để lấy lệnh "
                 "<code>tools/download_videos.py --quality 360|720|1080</code> rồi chạy trong thư mục Simons_FLCL_2026 (cần yt-dlp và ffmpeg). "
                 "Dựng lại dữ liệu và trang: <code>python3 -I tools/build_course.py</code> rồi <code>python3 -I tools/build_html.py</code>.</p>")
    parts.append("</div></footer>")
    parts.append('<dialog id="dlg"><div class="dl-head"><b id="dl-title"></b><button type="button" id="dl-close">Đóng</button></div>'
                 '<div class="dl-body"><p id="dl-desc" class="dl-desc"></p>'
                 '<div class="dl-row"><span><label for="dl-q">Độ phân giải</label>'
                 '<select id="dl-q"><option value="360">360p — nhẹ (~10 GB cả chuỗi)</option>'
                 '<option value="720" selected>720p — chữ slide rõ (~26 GB)</option>'
                 '<option value="1080">1080p — nét nhất (~50 GB)</option></select></span>'
                 '<span id="dl-modwrap" hidden><label for="dl-mod">Phạm vi</label>'
                 '<select id="dl-mod"><option value="">Cả chuỗi (96 video)</option>'
                 '<option value="M0">M0 — Boot Camp</option>'
                 '<option value="M1">M1 — Heterogeneous Sources</option>'
                 '<option value="M2">M2 — Trust in Decentralized Systems</option>'
                 '<option value="M3">M3 — Agency in Collaborative Learning</option></select></span></div>'
                 '<pre id="dl-cmd"></pre>'
                 '<div class="dl-actions"><button type="button" class="btn" id="dl-copy">Sao chép lệnh</button>'
                 '<a class="btn yt" id="dl-yt" href="#" target="_blank" rel="noopener">Mở video gốc trên YouTube</a></div>'
                 '<p class="dl-hint">Chạy lệnh trong thư mục Simons_FLCL_2026. Tệp được lưu vào videos/&lt;chặng&gt;/; lệnh bỏ qua video đã có đủ thời lượng.</p>'
                 '</div></dialog>')
    parts.append("<script>%s</script></body></html>" % JS)
    html_out = "".join(parts)
    open(OUT, "w", encoding="utf-8").write(html_out)
    print("wrote", OUT, len(html_out), "chars")


if __name__ == "__main__":
    build()
