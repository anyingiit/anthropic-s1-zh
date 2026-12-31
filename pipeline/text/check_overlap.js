// 找出译文 HTML 里不同文字块的行互相压住的地方（文字重叠）。
// 用法：node check_overlap.js <译文.html> [--browsers chromium,webkit] [--spacing 0,0.02em] [--system-fonts]
//   --browsers：在哪些浏览器内核里查，默认 Chromium（≈Chrome）和 WebKit（≈Safari）都查。
//   --spacing：给 div.zh 加的字距，逗号分隔，默认 0 和 0.02em。加字距模拟比测量时略宽的字体
//              （Mac 的 Georgia 等），找出“恰好卡边、换台电脑就多折一行”的位置。
//   --system-fonts：用本机装的字体，不换成 check-fonts/ 里的固定字体（排查某台电脑上的问题时用）。
// 默认把页面用到的每个字体名都换成 check-fonts/ 里的文件（见那里的 README），关掉字体微调，
// 所以结果不取决于运行的机器：本机、CI、别人的电脑上查出来都一样。
// 有重叠时列出并以 1 退出。需要 package.json 锁定的 playwright（npm ci）。
const { chromium, webkit } = require('playwright');
const fs = require('fs'), path = require('path');

const FONTS = path.join(__dirname, 'check-fonts');
const W = [[400, 'normal'], [700, 'normal'], [400, 'italic'], [700, 'italic']];
const face = (family, file, w, s) => `@font-face{font-family:'${family}';font-weight:${w};font-style:${s};src:url(/fonts/${file})}`;
const LIB = { '400normal': 'Regular', '700normal': 'Bold', '400italic': 'Italic', '700italic': 'BoldItalic' };
const FACES = [
  ...W.map(([w, s]) => face('Georgia', `gelasio/gelasio-latin-${w}-${s}.woff2`, w, s)),
  ...W.map(([w, s]) => face('Times New Roman', `liberation/LiberationSerif-${LIB[w + s]}.woff2`, w, s)),
  ...[400, 700].map(w => face('Helvetica', `liberation/LiberationSans-${w === 700 ? 'Bold' : 'Regular'}.woff2`, w, 'normal')),
  ...['Songti SC', 'STSong', 'Noto Serif SC', 'Noto Serif CJK SC', 'Source Han Serif SC', 'SimSun'].flatMap(f =>
    [400, 700].map(w => face(f, `noto-cjk/NotoSerifCJK-${w === 700 ? 'Bold' : 'Regular'}-s1.woff2`, w, 'normal'))),
  ...['PingFang SC', 'Hiragino Sans GB', 'Noto Sans SC', 'Noto Sans CJK SC', 'Microsoft YaHei'].flatMap(f =>
    [400, 700].map(w => face(f, `noto-cjk/NotoSansCJK-${w === 700 ? 'Bold' : 'Regular'}-s1.woff2`, w, 'normal'))),
].join('');

// 译文里有、固定字体子集里没有的汉字：这些字会退回系统字体，结果就又取决于机器了
function missingChars(html) {
  const have = new Set(fs.readFileSync(path.join(FONTS, 'noto-cjk/chars.txt'), 'utf8'));
  // 数字字符引用（&#20159; 等）先换回字符，否则用引用写出的新字查不到
  const text = html.replace(/data:[^"') ]+/g, '').replace(/<[^>]+>/g, '')
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d)).replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&[a-z]+;/gi, '');
  return [...new Set(text)].filter(c => /[⺀-鿿＀-￯　-〿]/.test(c) && !have.has(c));
}

// Linux 上 Chromium 默认的字体微调（hinting）会把字宽取整，和 Mac（不取整）量出的行宽不同，要关掉；
// WebKit 本来就按不取整的字宽排版（实测关不关微调结果相同），不用设置
const launchers = {
  chromium: () => chromium.launch({ args: ['--font-render-hinting=none'] }),
  webkit: () => webkit.launch(),
};

// 打开译文 HTML（只留前 maxPages 页），按 spacings 逐个加字距，返回 { 字距: [重叠描述…] }
async function findOverlaps(file, { browser = 'chromium', spacings = ['0', '0.02em'], maxPages = Infinity, systemFonts = false } = {}) {
  const html = fs.readFileSync(file);
  const b = await launchers[browser]();
  try {
    const page = await b.newPage({ viewport: { width: 1000, height: 1000 } });
    // 页面放在一个虚拟地址下，只提供 HTML 和字体，其余请求（图片等）一律不取，不受网络影响
    await page.route('**/*', r => {
      const u = new URL(r.request().url());
      if (u.pathname === '/s1.html') return r.fulfill({ contentType: 'text/html; charset=utf-8', body: html });
      if (u.pathname.startsWith('/fonts/')) return r.fulfill({ contentType: 'font/woff2', body: fs.readFileSync(path.join(FONTS, decodeURIComponent(u.pathname.slice(7)))) });
      return r.abort();
    });
    await page.goto('http://s1.test/s1.html', { waitUntil: 'load', timeout: 300000 });
    await page.evaluate(max => {
      [...document.querySelectorAll('div[style*="margin:10px auto"]')].slice(max).forEach(p => p.remove());
    }, Number.isFinite(maxPages) ? maxPages : 1e9);
    await page.addStyleTag({ content: (systemFonts ? '' : FACES) + 'div.zh{letter-spacing:var(--check-spacing,0)}' +
      // 每页设了 content-visibility:auto，屏幕外的页不排版、量不到，检查时全部排出来
      "[style*='content-visibility']{content-visibility:visible!important}" });
    // 有些文字块的字体只写了 Georgia, serif，里面却有汉字（如“150亿”）：这些汉字会退回机器上的宋体类字体。
    // 检查时给这类字体列表末尾补上固定的中文字体（serif 补宋体类，其余补黑体类），和 Mac 上的退回方式一致
    if (!systemFonts) {
      const left = await page.evaluate(() => {
        const CJK = /songti|stsong|noto|source han|simsun|pingfang|hiragino|yahei/i, HAN = /[\u2e80-\u9fff\uff00-\uffef\u3000-\u303f]/;
        const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        const els = new Set();
        for (let n; (n = w.nextNode());) if (HAN.test(n.data)) els.add(n.parentElement);
        for (const el of els) {
          const f = getComputedStyle(el).fontFamily;
          if (!CJK.test(f)) el.style.fontFamily = f + (/\bserif\s*$/.test(f) && !/sans-serif\s*$/.test(f) ? ", 'Noto Serif CJK SC'" : ", 'Noto Sans CJK SC'");
        }
        return [...els].filter((el) => !CJK.test(getComputedStyle(el).fontFamily)).length;
      });
      if (left) throw new Error(`${left} 处汉字没有固定的中文字体`);
    }
    // 先把所有替换字体都加载完，避免量到系统字体的字宽
    const failed = await page.evaluate(async () => {
      await Promise.allSettled([...document.fonts].map(f => f.load()));
      return [...document.fonts].filter(f => f.status !== 'loaded').map(f => f.family);
    });
    if (failed.length) throw new Error(`固定字体没有加载成功：${failed.join('、')}`);
    const out = {};
    for (const sp of spacings) {
      out[sp] = await page.evaluate(async sp => {
        document.documentElement.style.setProperty('--check-spacing', sp);
        document.body.offsetHeight;
        await document.fonts.ready;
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
          for (const q of r.getClientRects())
            if (q.width >= 1 && q.height >= 1) boxes.push({ o: owners.get(o), x: q.left + scrollX, y: q.top + scrollY, w: q.width, h: q.height, t: n.data.trim().slice(0, 30) });
        }
        const pages = [...document.querySelectorAll('div[style*="margin:10px auto"]')].map(d => d.getBoundingClientRect().top + scrollY);
        const pageOf = y => pages.filter(t => t <= y).length;
        boxes.sort((a, b) => a.y - b.y);
        const hits = [];
        for (let i = 0; i < boxes.length; i++) {
          const a = boxes[i];
          for (let j = i + 1; j < boxes.length && boxes[j].y < a.y + a.h; j++) {
            const c = boxes[j];
            if (c.o === a.o) continue;
            const ox = Math.min(a.x + a.w, c.x + c.w) - Math.max(a.x, c.x);
            const oy = Math.min(a.y + a.h, c.y + c.h) - Math.max(a.y, c.y);
            // 相邻行的行框本来就会略有交叠；超过较矮一行的 35% 才算文字压住
            if (ox > 1 && oy / Math.min(a.h, c.h) > 0.35) hits.push(`第 ${pageOf(a.y)} 页「${a.t}」×「${c.t}」`);
          }
        }
        return hits;
      }, sp);
    }
    return out;
  } finally {
    await b.close();
  }
}

module.exports = { findOverlaps, missingChars };

if (require.main === module) {
  const args = process.argv.slice(2);
  const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args.splice(i, 2)[1] : d; };
  const flag = k => { const i = args.indexOf(k); return i >= 0 && !!args.splice(i, 1); };
  const browsers = opt('--browsers', 'chromium,webkit').split(',');
  const spacings = opt('--spacing', '0,0.02em').split(',');
  const systemFonts = flag('--system-fonts'), file = args[0];
  (async () => {
    let total = 0;
    if (!systemFonts) {
      const miss = missingChars(fs.readFileSync(file, 'utf8'));
      if (miss.length) { console.log(`固定字体子集缺 ${miss.length} 个字：${miss.join('')}（按 check-fonts/README.md 重新生成）`); total++; }
    }
    for (const br of browsers) {
      const r = await findOverlaps(file, { browser: br, spacings, systemFonts });
      for (const sp of spacings) {
        for (const h of r[sp]) console.log(`[${br} 字距 ${sp}] ${h}`);
        console.log(`${br}，字距 ${sp}：${r[sp].length} 处重叠`);
        total += r[sp].length;
      }
    }
    process.exit(total ? 1 : 0);
  })().catch(e => { console.error(e); process.exit(2); });
}
