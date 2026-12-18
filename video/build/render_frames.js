// Bước 2: vẽ khung hình 4K cho từng shot từ storyboard/index.html.
// - Thay mọi cảnh MC bằng thẻ chữ (video không có người dẫn, chỉ giọng AI).
// - Tắt phụ đề vẽ sẵn của storyboard (phụ đề thật được ghép ở bước 3, khớp giọng đọc).
// - Thanh tiến trình trên cùng chạy theo thời gian thật của bản dựng.
// - Shot thuộc phân đoạn chưa có giọng: thêm nhãn nhỏ "CHỜ LỒNG TIẾNG".
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const OUT = path.join(ROOT, 'out', 'frames');
const timing = JSON.parse(fs.readFileSync(path.join(ROOT, 'out', 'timing.json'), 'utf8'));
const only = process.argv.slice(2);

const OVERRIDE = {
  '1.5': { v: 'card', big: 'Chỉ cần gõ tiếng Việt', small: 'Viết email · Tóm tắt tài liệu · Tạo ứng dụng · Tự làm việc trên máy tính' },
  '1.6': { v: 'card', big: 'Claude từ cơ bản đến nâng cao', small: '15 phút · Không cần biết lập trình' },
  '2.2': { v: 'card', big: 'Trợ lý rất giỏi nhưng mới vào làm', small: 'Bạn giải thích càng rõ, Claude làm càng tốt', num: '!' },
  '2.6': { v: 'ladder', n: 1 },
  '6.1': { v: 'card', ch: '5 · Artifacts', big: 'Artifacts', small: 'Mô tả bằng lời, nhận về sản phẩm chạy được thật' },
  '11.2': { v: 'card', big: 'Dạy một lần, làm đúng mãi', small: 'Skill giống như đào tạo một bạn thực tập sinh' },
  '12.1': { v: 'card', ch: '11 · Mẹo vàng', big: 'Kết quả chưa như ý?', small: 'Thường do hướng dẫn chưa rõ, không phải vì Claude kém', num: '1' },
  '12.2': { v: 'card', big: 'Nói rõ từ đầu', cards: ['Mô tả đủ cài đặt bạn muốn', 'Tìm ra cách hướng dẫn tốt hơn', 'Bảo Claude lưu lại vào Skill'] },
  '12.6': { v: 'card', big: 'Bạn là người quyết định', small: 'Theo dõi khi Claude điều khiển máy · Tự bấm nút quan trọng · Đọc lại sản phẩm', num: '4', warn: 1 },
  '13.2': { v: 'card', quote: 1, big: '“Dựa trên công việc của tôi là…, gợi ý 10 cách bạn giúp tôi tiết kiệm thời gian”', small: 'Câu hỏi để dùng mỗi khi bí ý tưởng' },
  '14.1': { v: 'ladder', n: 3 },
  '14.2': { v: 'card', big: 'Giải thích càng rõ, Claude làm càng tốt', small: 'Claude là trợ lý giỏi nhưng mới vào làm' },
};

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  // Mã storyboard nằm trong một khối { }, nên chèn một dòng để lộ các hàm vẽ ra window.
  let html = fs.readFileSync(path.join(ROOT, '..', 'storyboard', 'index.html'), 'utf8');
  html = html.replace(/show\(0\);\n\}\n<\/script>/, 'show(0);\nwindow.__sb={V,S,frame,R,C,tx,lines,mark,W,H,CO};\n}\n</script>');
  if (!html.includes('window.__sb')) throw new Error('Không chèn được móc vào storyboard');
  const tmp = path.join(ROOT, 'out', '_storyboard.html');
  fs.writeFileSync(tmp, html);
  await page.goto('file://' + tmp);
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(({ OVERRIDE, timing }) => {
    const { V, S, frame, R, C, tx, lines, mark, W, H, CO } = window.__sb;
    // Thẻ chữ thay cho cảnh MC
    V.card = o => {
      let b = `<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1f2026"/><stop offset="1" stop-color="#2b2420"/></linearGradient></defs>`;
      b += R(0, 0, W, H, 'url(#cg)') + C(1420, 120, 240, 'rgba(232,85,47,.10)') + C(160, 860, 260, 'rgba(19,138,149,.10)');
      const acc = o.warn ? '#d93025' : CO;
      let y = o.cards ? 250 : 360;
      if (o.num) { b += C(800, y - 120, 56, acc) + tx(800, y - 100, o.num, { s: 58, w: 800, a: 'middle', f: '#fff' }); y += 20; }
      else b += mark(800, y - 120, 2.2, acc);
      const L = lines(o.big, o.quote ? 34 : 24);
      const s = o.quote ? 56 : (L.length > 1 ? 72 : 88);
      L.forEach((l, i) => b += tx(800, y + 40 + i * s * 1.22, l, { s, w: 800, a: 'middle', f: '#fff' }));
      y += 40 + (L.length - 1) * s * 1.22;
      if (o.small) {
        b += R(700, y + 46, 200, 6, acc, 3);
        lines(o.small, 72).forEach((l, i) => b += tx(800, y + 120 + i * 50, l, { s: 38, a: 'middle', f: '#e9e2da' }));
      }
      if (o.cards) o.cards.forEach((c, i) => {
        const cy = y + 110 + i * 120;
        b += R(420, cy, 760, 92, 'rgba(255,255,255,.08)', 18, `stroke="${acc}" stroke-width="3"`) + C(480, cy + 46, 26, acc)
          + tx(480, cy + 57, String(i + 1), { s: 30, w: 800, a: 'middle', f: '#fff' }) + tx(530, cy + 58, c, { s: 36, w: 600, f: '#fff' });
      });
      return b;
    };
    S.forEach(sh => { if (OVERRIDE[sh.id]) sh.o = { ...OVERRIDE[sh.id], ch: OVERRIDE[sh.id].ch || sh.o.ch }; sh.sub = ''; });
    const T = timing.total;
    const byId = Object.fromEntries(timing.shots.map(s => [s.id, s]));
    S.forEach(sh => { sh.t = byId[sh.id].start / T * 900; });   // thanh tiến trình theo thời lượng thật
    // giữ lại <defs> ẩn của trang (gradient, bóng đổ), chỉ phủ một sân khấu lên trên
    const st = document.createElement('div');
    st.id = 'stage';
    st.style.cssText = 'position:fixed;inset:0;z-index:99999;background:#000;overflow:hidden';
    document.body.appendChild(st);
    window.renderShot = (i, waiting) => {
      let svg = frame(i).replace('<svg ', '<svg width="1920" height="1080" ');
      if (waiting) svg = svg.replace(/<\/svg>$/, `<g><rect x="1236" y="34" width="324" height="52" rx="26" fill="rgba(0,0,0,.55)"/><circle cx="1266" cy="60" r="9" fill="#ffb74d"/><text x="1286" y="70" font-size="26" font-weight="700" fill="#ffe0b2">CHỜ LỒNG TIẾNG</text></g></svg>`);
      document.getElementById('stage').innerHTML = svg;
    };
  }, { OVERRIDE, timing });
  const ids = await page.evaluate(() => window.__sb.S.map(s => s.id));
  for (let i = 0; i < ids.length; i++) {
    if (only.length && !only.includes(ids[i])) continue;
    const t = timing.shots.find(s => s.id === ids[i]);
    await page.evaluate(([i, w]) => window.renderShot(i, w), [i, !t.voiced]);
    await page.waitForTimeout(30);
    await page.screenshot({ path: path.join(OUT, `${ids[i]}.png`) });
  }
  await browser.close();
  console.log('Đã vẽ', only.length || ids.length, 'khung hình vào', OUT);
})();
