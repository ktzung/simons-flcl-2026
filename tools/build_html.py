#!/usr/bin/env python3
"""Sinh index.html (trang mục lục chuỗi khóa học) từ data/course.json.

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
:root{--paper:#f8f6f0;--ink:#1d2421;--muted:#68706c;--rule:#d9d2c1;--accent:#0f5c4d;--accent-ink:#0d4a3e;--soft:#efede4;--warn:#8a5320}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:15.5px/1.52 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
a{color:var(--accent-ink)}
.wrap{max-width:1180px;margin:0 auto;padding:0 26px}
header.mast{padding:24px 0 16px;border-top:6px solid var(--accent)}
.kicker{font-size:.72rem;letter-spacing:.16em;text-transform:uppercase;color:var(--muted);font-weight:600}
header.mast h1{font:700 clamp(1.5rem,2.9vw,2.1rem)/1.16 Georgia,"Times New Roman",serif;margin:.3em 0 .12em;letter-spacing:.004em}
.sub{margin:0;color:var(--muted);font-size:.98rem}
.statline{margin:11px 0 0;font-size:.86rem;color:var(--muted)}
.statline b{color:var(--ink);font-weight:600}
.overview{margin:11px 0 0;max-width:1000px;font-size:.97rem}
.how{margin:5px 0 0;max-width:1000px;font-size:.9rem;color:var(--muted)}
.tools{margin-top:12px;display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;font-size:.86rem}.tools a{font-weight:600;text-decoration:none;border-bottom:1px solid rgba(15,92,77,.35)}
.tools a:hover{border-bottom-color:currentColor}
#btn-batch{border:1px solid var(--rule);background:#fff;color:var(--accent-ink);border-radius:999px;padding:4px 12px;font:600 .8rem inherit;cursor:pointer;font-family:inherit}
#btn-batch:hover{border-color:var(--accent)}
nav.tocbar{position:sticky;top:0;z-index:20;background:rgba(248,246,240,.96);backdrop-filter:blur(6px);border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.tocbar .row{display:flex;flex-wrap:wrap;gap:2px 20px;align-items:center;padding:8px 0}
.tocbar .lab{font-size:.7rem;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);font-weight:600}
.tocbar a{font:600 .88rem Georgia,"Times New Roman",serif;color:var(--ink);text-decoration:none;padding:3px 0;border-bottom:2px solid transparent}
.tocbar a:hover{border-color:var(--accent);color:var(--accent-ink)}
.search{margin-left:auto;display:flex;gap:8px;align-items:center}
.search input{width:230px;max-width:46vw;padding:6px 12px;border:1px solid var(--rule);border-radius:999px;background:#fff;font-size:.84rem}
.qbadge{font-size:.76rem;border-radius:999px;padding:2px 9px;border:1px solid var(--rule);color:var(--muted);background:#fff}
#qcount:empty{display:none}
section.mod{padding:28px 0 4px}
.mod-kicker{font-size:.74rem;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);font-weight:700}
.mod-head h2{font:700 1.55rem/1.2 Georgia,"Times New Roman",serif;margin:4px 0 2px}
.mod-en{color:var(--muted);font-size:.88rem;margin:0}
.mod-facts{font-size:.83rem;color:var(--muted);margin:5px 0 0}
.mod-facts a{font-weight:600;text-decoration:none;border-bottom:1px solid rgba(15,92,77,.35)}
.mod-desc{margin:8px 0 0;max-width:1040px;font-size:.95rem}
.mod-goals{margin:4px 0 0;font-size:.87rem;color:var(--muted);max-width:1040px}
.mod-goals b{color:var(--ink);font-weight:600}
.day{margin-top:18px}
.day-row{display:flex;align-items:baseline;gap:10px;font-size:.8rem;font-weight:700;letter-spacing:.04em;color:var(--accent);border-bottom:1.5px solid var(--accent);padding-bottom:4px}
.day-row span{color:var(--muted);font-weight:400;letter-spacing:0}
.sess{padding:11px 2px 10px;border-bottom:1px solid var(--rule)}
.sess:last-child{border-bottom:0}
.sess .tline{display:flex;align-items:baseline;gap:10px}
.sess .code{flex:none;width:36px;font:700 .74rem/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--accent);letter-spacing:.02em}
.sess h3{flex:0 1 auto;margin:0;font:600 1.07rem/1.35 Georgia,"Times New Roman",serif}
.sess .lead{flex:1 1 20px;min-width:16px;border-bottom:1px dotted #b6ae98;transform:translateY(-4px)}
.sess .dur{flex:none;white-space:nowrap;font-size:.84rem;color:var(--muted);font-variant-numeric:tabular-nums}
.sess .dur.warn{color:var(--warn);font-style:italic}
.sess .body{margin-left:46px}
.sess .by{margin:2px 0 0;font-size:.87rem}
.sess .by .aff{color:var(--muted)}
.sess .by .time{color:var(--muted);font-size:.8rem;margin-left:10px}
.sess .sum{margin:4px 0 0;font-size:.93rem;color:#2f3834}
.sess .links{margin:5px 0 0;display:flex;flex-wrap:wrap;gap:3px 18px;align-items:center;font-size:.82rem}
.sess .links a,.sess .links button.lnk{color:var(--accent-ink);font-weight:600;text-decoration:none;background:none;border:0;padding:0;cursor:pointer;font-family:inherit;font-size:.82rem;border-bottom:1px solid rgba(15,92,77,.35)}
.sess .links a:hover,.sess .links button.lnk:hover{border-bottom-color:currentColor}
.sess details.en{margin:5px 0 0;font-size:.86rem;color:var(--muted)}
.sess details.en summary{cursor:pointer;font-size:.8rem;font-weight:600;outline:none}
.sess details.en p{margin:6px 0 2px;color:#3b433f}
.sess.is-hidden,.day.is-hidden,section.mod.is-hidden{display:none}
footer{margin-top:30px;padding:18px 0 34px;border-top:1px solid var(--rule);color:var(--muted);font-size:.82rem}
dialog#dlg{width:min(700px,94vw);max-width:94vw;padding:0;border:0;border-radius:10px;background:#fff;color:var(--ink);box-shadow:0 20px 60px rgba(0,0,0,.35)}
dialog#dlg::backdrop{background:rgba(10,14,13,.55)}
dialog#dlg [hidden]{display:none}
dialog#dlg .dl-head{display:flex;gap:12px;align-items:center;padding:12px 18px;border-bottom:1px solid var(--rule);background:var(--soft);border-radius:10px 10px 0 0}
dialog#dlg .dl-head b{flex:1;font:600 .98rem/1.35 Georgia,"Times New Roman",serif}
dialog#dlg .dl-head button{border:1px solid var(--rule);background:#fff;border-radius:8px;padding:5px 11px;cursor:pointer;font:inherit;font-size:.82rem}
dialog#dlg .dl-body{padding:14px 18px 18px;font-size:.9rem}
dialog#dlg .dl-desc{margin:0 0 12px}
dialog#dlg .dl-row{display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center;margin:0 0 12px}
dialog#dlg label{font-weight:600;margin-right:6px}
dialog#dlg select{padding:6px 10px;border:1px solid var(--rule);border-radius:8px;font:inherit;background:#fff}
dialog#dlg pre{margin:0 0 12px;background:#0f1614;color:#d7eadf;padding:11px 14px;border-radius:8px;font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;word-break:break-all}
dialog#dlg .dl-actions{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
dialog#dlg .dl-hint{color:var(--muted);font-size:.82rem;margin:10px 0 0}
.btn{display:inline-block;border:1px solid var(--accent);background:var(--accent);color:#fff;border-radius:8px;padding:6px 12px;font-size:.82rem;font-weight:600;text-decoration:none;cursor:pointer;font-family:inherit}
.btn.yt{background:#fff;color:var(--ink);border-color:var(--rule)}
.btn:hover{filter:brightness(1.05)}
@media (max-width:700px){
 header.mast{padding-top:18px}
 .tocbar{position:static}
 .sess .body{margin-left:0}
 .sess .lead{display:none}
 .sess h3{flex:1 1 auto}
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
    function fallback(){
      var ta = document.createElement('textarea');
      ta.value = txt; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      try { document.execCommand('copy'); done(); } catch (e) {}
      document.body.removeChild(ta);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt).then(done, function(){ fallback(); });
    } else { fallback(); }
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


def dur_html(s):
    if s["status"] == "ok":
        return '<span class="dur">%s</span>' % fmt_dur(s["duration"])
    if s["status"] == "unavailable":
        return '<span class="dur warn" title="%s">Video không công khai</span>' % esc(s.get("fail_reason") or "")
    return '<span class="dur warn">Không có video</span>'


def session_html(s):
    if s["speaker"]:
        by = "<b>%s</b>" % esc(s["speaker"])
        if s["affiliation"]:
            by += ' <span class="aff">— %s</span>' % esc(s["affiliation"])
    else:
        by = "<b>Nhiều diễn giả</b>"
    by += '<span class="time">%s–%s</span>' % (esc(s["start"]), esc(s["end"]))
    links = []
    if s["status"] == "ok":
        links.append('<a href="%s" target="_blank" rel="noopener">Xem video gốc</a>' % esc(s["youtube_url"]))
        links.append('<button class="lnk" type="button" data-dl="1" data-code="%s" data-title="%s" data-url="%s">Tải video</button>'
                     % (esc(s["code"]), esc(s["title"]), esc(s["youtube_url"])))
    links.append('<a href="%s" target="_blank" rel="noopener">Trang talk</a>' % esc(s["talk_url"]))
    summary = s.get("summary_vi") or ""
    sum_html = '<p class="sum">%s</p>' % esc(summary) if summary else ""
    en_html = ""
    if s["abstract"]:
        en_html = '<details class="en"><summary>Tóm tắt gốc (tiếng Anh)</summary><p>%s</p></details>' % esc(s["abstract"])
    search_txt = " ".join([s["code"], s["title"], s["speaker"], s["affiliation"], s["date"], summary])
    return """
    <article class="sess" id="s-%s" data-search="%s">
      <div class="tline">
        <span class="code">%s</span>
        <h3>%s</h3>
        <span class="lead"></span>
        %s
      </div>
      <div class="body">
        <p class="by">%s</p>
        %s
        <div class="links">%s</div>
        %s
      </div>
    </article>""" % (
        esc(s["code"]), esc(search_txt), esc(s["code"]), esc(s["title"]), dur_html(s),
        by, sum_html, "".join(links), en_html)


def build():
    c = json.load(open(COURSE, encoding="utf-8"))
    st = c["stats"]
    no_video = st["unavailable"] + st["no_video"]
    parts = []
    parts.append('<!doctype html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1">\n')
    parts.append("<title>%s — Simons Institute 2026</title>\n" % esc(c["title_vi"]))
    parts.append('<meta name="description" content="Mục lục chuỗi khóa học Simons FL/CL 2026: %d phiên, %d video gốc trên YouTube, %s giờ giảng, kèm tóm tắt tiếng Việt.">\n'
                 % (st["sessions"], st["sessions_with_video"], ("%.1f" % st["video_hours"]).replace(".", ",")))
    parts.append("<style>%s</style>\n</head>\n<body>\n" % CSS)
    parts.append('<header class="mast" id="top"><div class="wrap">')
    parts.append('<div class="kicker">Simons Institute for the Theory of Computing · UC Berkeley · Chương trình 2026</div>')
    parts.append("<h1>%s</h1>" % esc(c["title_vi"]))
    parts.append('<p class="sub">%s — %s</p>' % (esc(c["title_en"]), esc(c["program_window"])))
    parts.append('<p class="statline"><b>%d</b> chặng · <b>%d</b> phiên · <b>%d</b> video trên YouTube · <b>%s giờ</b> giảng · <b>%d</b> phiên không có video</p>'
                 % (st["modules"], st["sessions"], st["sessions_with_video"], ("%.1f" % st["video_hours"]).replace(".", ","), no_video))
    parts.append('<p class="overview">%s</p>' % esc(c["overview_vi"]))
    parts.append('<p class="how">%s</p>' % esc(c["how_to_use_vi"]))
    parts.append('<div class="tools"><a href="%s" target="_blank" rel="noopener">Trang chương trình (Simons)</a>'
                 '<a href="%s" target="_blank" rel="noopener">Danh sách workshop</a>'
                 '<button type="button" id="btn-batch">Tải video cả chuỗi (thủ công)</button>'
                 '<span class="search"><input id="q" type="search" placeholder="Lọc theo tiêu đề, diễn giả…"><span id="qcount" class="qbadge"></span></span></div>'
                 % (esc(c["program_url"]), esc(c["source_url"])))
    parts.append("</div></header>\n")
    parts.append('<nav class="tocbar" aria-label="Mục lục"><div class="wrap row"><span class="lab">Mục lục</span>')
    for m in c["modules"]:
        short = m["name_vi"].split("—", 1)[1].split(":", 1)[0].strip()
        parts.append('<a href="#%s">%s · %s</a>' % (esc(m["key"]), esc(m["key"]), esc(short)))
    parts.append("</div></nav>\n")
    parts.append('<div class="wrap">')
    for m in c["modules"]:
        n_ok = sum(1 for s in m["sessions"] if s["status"] == "ok")
        num, _, rest = m["name_vi"].partition("— ")
        parts.append('<section class="mod" id="%s">' % esc(m["key"]))
        parts.append('<div class="mod-head">')
        parts.append('<div class="mod-kicker">%s · %s · %d ngày</div>' % (esc(num), esc(m["dates_vi"]), m["day_count"]))
        parts.append("<h2>%s</h2>" % esc(rest or m["name_vi"]))
        parts.append('<p class="mod-en">%s</p>' % esc(m["name_en"]))
        facts = ['%d phiên, %d video' % (len(m["sessions"]), n_ok),
                 '<a href="%s" target="_blank" rel="noopener">Trang workshop</a>' % esc(m["page"])]
        if m["chairs"]:
            facts.insert(1, "Chairs: %s" % "; ".join(m["chairs"]))
        parts.append('<p class="mod-facts">%s</p>' % " · ".join(facts))
        parts.append("</div>")
        parts.append('<p class="mod-desc">%s</p>' % esc(m["desc_vi"]))
        parts.append('<p class="mod-goals"><b>Mục tiêu chặng:</b> %s.</p>' % esc("; ".join(o.rstrip(".") for o in m["objectives_vi"])))
        for d in m["days"]:
            ss = [s for s in m["sessions"] if s["day"] == d["n"]]
            if not ss:
                continue
            parts.append('<div class="day"><div class="day-row">Ngày %d · %s <span>· %s</span></div>'
                         % (d["n"], esc(vi_date(d["date"])), esc(d["label_en"])))
            for s in ss:
                parts.append(session_html(s))
            parts.append("</div>")
        parts.append("</section>")
    parts.append("</div>")
    parts.append("<footer><div class=\"wrap\">")
    parts.append("<p>Nguồn: các trang <code>/workshops/&lt;slug&gt;/schedule</code> và <code>/talks/...</code> của simons.berkeley.edu (truy cập 01/01/2027). "
                 "Tiêu đề, diễn giả, thời gian do Simons công bố; tóm tắt tiếng Việt biên soạn theo abstract của diễn giả, bản tiếng Anh nguyên văn mở rộng ngay dưới mỗi phiên. Video liên kết nguyên bản tới YouTube, trang không lưu bản sao.</p>")
    parts.append("<p>Trong 106 phiên có 96 phiên có video công khai trên YouTube; 5 phiên không có video trên lịch (Karp Lecture, panel, Estimathon) và 5 phiên có mục Video nhưng YouTube để riêng tư/không tồn tại. Các phiên này vẫn giữ trong khung chương trình kèm liên kết trang talk.</p>")
    parts.append("<p>Muốn lưu video xem ngoại tuyến, dùng nút <b>Tải video</b> ở từng phiên hoặc <b>Tải video cả chuỗi</b> ở đầu trang. "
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
