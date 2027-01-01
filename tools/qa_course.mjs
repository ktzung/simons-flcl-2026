// Kiểm định trang mục lục chuỗi khóa Simons FLCL 2026 bằng trình duyệt thật (Playwright + Chrome).
// Chạy: node tools/qa_course.mjs
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const require = createRequire('/Users/ktdung/08_CODE_DATA_EXPERIMENTS/01_Active_Projects/KTZ_SmartPDF/node_modules/');
const { chromium } = require('playwright-core');

const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const URL = process.env.QA_URL || ('file://' + path.join(ROOT, 'index.html'));
const SHOTS = path.join(ROOT, 'qa_shots');
fs.mkdirSync(SHOTS, { recursive: true });

let pass = 0, fail = 0;
function check(name, ok, extra = '') {
  if (ok) { pass++; console.log('PASS', name, extra); }
  else { fail++; console.log('FAIL', name, extra); }
}

const browser = await chromium.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true,
  args: ['--hide-scrollbars', '--force-device-scale-factor=1'],
});

async function run(width, height, label) {
  const ctx = await browser.newContext({ viewport: { width, height } });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForTimeout(300);

  const stats = await page.evaluate(() => ({
    cards: document.querySelectorAll('.sess').length,
    mods: document.querySelectorAll('section.mod').length,
    days: document.querySelectorAll('.day').length,
    navs: document.querySelectorAll('nav.tocbar a[href^="#M"]').length,
    leaders: document.querySelectorAll('.sess .lead').length,
    sums: [...document.querySelectorAll('.sess .sum')].filter(e => e.textContent.trim().length >= 20).length,
    ens: document.querySelectorAll('.sess details.en').length,
    h1: document.querySelector('h1')?.textContent || '',
    statline: document.querySelector('.statline')?.textContent || '',
    noCjk: !/[\u3000-\u9fff\uac00-\ud7af]/.test(document.body.textContent),
  }));
  if (label === 'desktop') {
    check('desktop: 106 phiên', stats.cards === 106, 'cards=' + stats.cards);
    check('desktop: 4 chặng + 4 mục lục', stats.mods === 4 && stats.navs === 4, `mods=${stats.mods} navs=${stats.navs}`);
    check('desktop: tiêu đề tiếng Việt', stats.h1.includes('Simons') && stats.h1.includes('Học liên kết'), stats.h1);
    check('desktop: dòng thống kê tóm gọn', /106/.test(stats.statline) && /96/.test(stats.statline) && /73,7/.test(stats.statline), stats.statline.trim());
    check('desktop: không lỗi JS', errors.length === 0, errors.slice(0, 2).join(' | '));
  }
  check(label + ': không tràn ngang', await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1),
        'sw=' + await page.evaluate(() => document.documentElement.scrollWidth) + ' iw=' + width);
  check(label + ': không còn nút MP4 cục bộ', await page.$$eval('[data-play], a[download]', els => els.length) === 0);

  if (label === 'desktop') {
    check('desktop: dấu chấm dẫn mục lục ở cả 106 phiên', stats.leaders === 106, 'leaders=' + stats.leaders);
    check('desktop: 106 tóm tắt tiếng Việt hiển thị', stats.sums === 106, 'sums=' + stats.sums);
    check('desktop: 80 abstract gốc thu gọn', stats.ens === 80, 'ens=' + stats.ens);
    check('desktop: không lẫn chữ Hán/Nhật/Hàn', stats.noCjk);
    const sumB01 = await page.evaluate(() => (document.querySelector('#s-B01 .sum') || {}).textContent || '');
    check('desktop: tóm tắt B01 là tiếng Việt có nội dung', sumB01.length > 40 && /học liên kết/.test(sumB01), sumB01.slice(0, 60));

    // liên kết video gốc + nút tải thủ công cho 96 phiên có video
    const links = await page.$$eval('article.sess .links a', els => els
      .filter(e => e.textContent.trim() === 'Xem video gốc')
      .map(e => ({ href: e.getAttribute('href'), target: e.getAttribute('target') })));
    check('desktop: 96 liên kết video gốc YouTube', links.length === 96 &&
          links.every(l => /^https:\/\/www\.youtube\.com\/watch\?v=/.test(l.href) && l.target === '_blank'),
          'links=' + links.length + ' bad=' + links.filter(l => !/^https:\/\/www\.youtube\.com\/watch\?v=/.test(l.href)).length);
    check('desktop: 96 nút Tải video thủ công', await page.$$eval('[data-dl]', els => els.length) === 96);
    check('desktop: không còn nhãn MP4 tải sẵn', await page.evaluate(() =>
      !document.body.textContent.includes('Chưa tải MP4') && !document.body.textContent.includes('Tải MP4')));

    // hộp thoại tải thủ công một phiên
    await page.click('[data-dl]');
    await page.waitForTimeout(150);
    let st = await page.evaluate(() => ({
      open: document.getElementById('dlg').open,
      cmd: document.getElementById('dl-cmd').textContent,
      title: document.getElementById('dl-title').textContent,
      modHidden: document.getElementById('dl-modwrap').hidden,
      ytHidden: document.getElementById('dl-yt').hidden,
      yt: document.getElementById('dl-yt').getAttribute('href'),
    }));
    check('desktop: hộp tải mở cho phiên đầu (B01)', st.open && st.title.startsWith('B01') &&
          st.cmd === 'python3 -I tools/download_videos.py --quality 720 --jobs 1 --only B01' &&
          st.modHidden === true && st.ytHidden === false && /youtube\.com\/watch\?v=/.test(st.yt),
          JSON.stringify(st));
    await page.selectOption('#dl-q', '1080');
    await page.waitForTimeout(80);
    st = await page.evaluate(() => document.getElementById('dl-cmd').textContent);
    check('desktop: đổi 1080p cập nhật lệnh', st.includes('--quality 1080') && st.includes('--only B01'), st);
    await page.keyboard.press('Escape');
    await page.waitForTimeout(150);
    check('desktop: Escape đóng hộp tải', await page.evaluate(() => document.getElementById('dlg').open === false));

    // hộp tải cả chuỗi
    await page.click('#btn-batch');
    await page.waitForTimeout(150);
    st = await page.evaluate(() => ({
      open: document.getElementById('dlg').open,
      cmd: document.getElementById('dl-cmd').textContent,
      modHidden: document.getElementById('dl-modwrap').hidden,
      ytHidden: document.getElementById('dl-yt').hidden,
    }));
    check('desktop: hộp tải cả chuỗi (mặc định 1080p, không --only)', st.open && st.modHidden === false &&
          st.ytHidden === true && st.cmd === 'python3 -I tools/download_videos.py --quality 1080 --jobs 1', JSON.stringify(st));
    await page.selectOption('#dl-q', '720');
    await page.selectOption('#dl-mod', 'M2');
    await page.waitForTimeout(80);
    st = await page.evaluate(() => document.getElementById('dl-cmd').textContent);
    check('desktop: chọn chặng M2 + 720p', st === 'python3 -I tools/download_videos.py --quality 720 --jobs 1 --only M2', st);
    await page.click('#dl-close');
    await page.waitForTimeout(120);
    check('desktop: nút Đóng đóng hộp', await page.evaluate(() => document.getElementById('dlg').open === false));
  }

  // lọc theo từ khóa
  await page.fill('#q', 'privacy');
  await page.waitForTimeout(120);
  const filtered = await page.evaluate(() => ({
    visible: [...document.querySelectorAll('.sess')].filter(e => !e.classList.contains('is-hidden')).length,
    visibleMods: [...document.querySelectorAll('section.mod')].filter(e => !e.classList.contains('is-hidden')).length,
    qcount: document.getElementById('qcount').textContent,
  }));
  check(label + ': lọc "privacy" có kết quả', filtered.visible > 0 && filtered.visible < 106, JSON.stringify(filtered));
  await page.fill('#q', 'tổng hợp riêng tư');
  await page.waitForTimeout(120);
  const viHit = await page.evaluate(() => [...document.querySelectorAll('.sess:not(.is-hidden)')].map(e => e.id));
  check(label + ': lọc theo chữ tiếng Việt trong tóm tắt', viHit.includes('s-T19'), JSON.stringify(viHit));
  await page.fill('#q', 'zzzzzz');
  await page.waitForTimeout(120);
  check(label + ': lọc vô nghĩa ẩn hết', await page.evaluate(() => document.querySelectorAll('.sess:not(.is-hidden)').length) === 0);
  await page.fill('#q', '');
  await page.waitForTimeout(120);
  check(label + ': xóa lọc trả lại 106', await page.evaluate(() => document.querySelectorAll('.sess:not(.is-hidden)').length) === 106);

  if (label === 'desktop') {
    await page.screenshot({ path: path.join(SHOTS, 'desktop-top.png') });
    await page.evaluate(() => { const el = document.querySelector('section.mod:nth-of-type(1) .day'); el && el.scrollIntoView(); });
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(SHOTS, 'desktop-module.png') });
    await page.click('[data-dl]');
    await page.waitForTimeout(200);
    await page.screenshot({ path: path.join(SHOTS, 'desktop-dialog.png') });
    await page.keyboard.press('Escape');
  } else {
    await page.screenshot({ path: path.join(SHOTS, 'mobile-top.png') });
    const dims = await page.evaluate(() => {
      const s = document.querySelector('.sess');
      const r = s ? s.getBoundingClientRect() : null;
      return r ? { w: Math.round(r.width), h: Math.round(r.height) } : null;
    });
    check(label + ': thẻ phiên hiển thị đủ rộng', dims && dims.w > 300 && dims.h > 100, JSON.stringify(dims));
  }
  await ctx.close();
}

await run(1440, 900, 'desktop');
await run(390, 844, 'mobile');
await browser.close();
console.log('\nTỔNG:', pass, 'đạt /', fail, 'lỗi /', pass + fail, 'kiểm tra');
process.exit(fail ? 1 : 0);
