// 找出译文 HTML 里不同文字块的行互相压住的地方（文字重叠）。
// 用法：node check_overlap.js <译文.html> [--spacing 0.02em] [--fonts fonts.css]
//   --spacing：给 div.zh 加字距，模拟比测量时略宽的字体（Mac 的 Georgia/Helvetica 等），
//              找出“恰好卡边、换台电脑就多折一行”的位置。
//   --fonts：注入的 @font-face 样式表；本机没有 Georgia 时用它提供（见 pipeline/README.md）。
// 有重叠时列出并以 1 退出。需要 playwright + Chromium。
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const args = process.argv.slice(2);
const opt = k => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : null; };
const spacing = opt('--spacing'), fonts = opt('--fonts'), file = args[0];

(async () => {
  // 关掉字体微调：Linux 默认把字宽取整，与 Mac 不同
  const b = await chromium.launch({ args: ['--font-render-hinting=none'] });
  const p = await b.newPage({ viewport: { width: 1000, height: 1000 } });
  await p.goto('file://' + path.resolve(file), { waitUntil: 'load', timeout: 300000 });
  if (spacing) await p.addStyleTag({ content: `div.zh{letter-spacing:${spacing}}` });
  if (fonts) await p.addStyleTag({ content: fs.readFileSync(fonts, 'utf8') });
  await p.evaluate(async () => { document.body.offsetHeight; await document.fonts.ready; await new Promise(r => setTimeout(r, 500)); await document.fonts.ready; });
  const hits = await p.evaluate(() => {
    // 每个文字节点的每一行；“块”= 最近的 div.zh 或绝对定位元素
    const boxes = [], owners = new Map();
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n; (n = w.nextNode());) {
      if (!n.data.trim()) continue;
      let o = n.parentElement;
      while (o && !o.classList.contains('zh') && getComputedStyle(o).position !== 'absolute') o = o.parentElement;
      o = o || n.parentElement;
      if (!owners.has(o)) owners.set(o, owners.size);
      const r = document.createRange(); r.selectNodeContents(n);
      for (const q of r.getClientRects()) {
        if (q.width < 1 || q.height < 1) continue;
        boxes.push({ o: owners.get(o), x: q.left + scrollX, y: q.top + scrollY, w: q.width, h: q.height, t: n.data.trim().slice(0, 40) });
      }
    }
    const pages = [...document.querySelectorAll('div[style*="margin:10px auto"]')].map(d => d.getBoundingClientRect().top + scrollY);
    const pageOf = y => { let k = 0; while (k < pages.length && pages[k] <= y) k++; return k; };
    boxes.sort((a, b) => a.y - b.y);
    const out = [];
    for (let i = 0; i < boxes.length; i++) {
      const a = boxes[i];
      for (let j = i + 1; j < boxes.length && boxes[j].y < a.y + a.h; j++) {
        const c = boxes[j];
        if (c.o === a.o) continue;
        const ox = Math.min(a.x + a.w, c.x + c.w) - Math.max(a.x, c.x);
        const oy = Math.min(a.y + a.h, c.y + c.h) - Math.max(a.y, c.y);
        // 相邻行的行框本来就会略有交叠；超过较矮一行的 35% 才算文字压住
        if (ox > 1 && oy / Math.min(a.h, c.h) > 0.35) out.push({ page: pageOf(a.y), a: a.t, b: c.t });
      }
    }
    return out;
  });
  await b.close();
  for (const h of hits) console.log(`第 ${h.page} 页：「${h.a}」与「${h.b}」重叠`);
  console.log(`${file}${spacing ? `（字距 +${spacing}）` : ''}：${hits.length} 处重叠`);
  process.exit(hits.length ? 1 : 0);
})();
