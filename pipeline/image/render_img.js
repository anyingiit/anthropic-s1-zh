// node render_img.js <name.jpg> [...]  -- reads img/spec/<name>.json, writes img/out/<name>.png + img/fit/<name>.json
// spec: {"blocks":[{"bbox":[x0,y0,x1,y1],"en":"..","zh":"..","font":"serif|sans","size":px,"weight":400,
//        "color":"#111","align":"left|center|right","valign":"top|middle|bottom","lh":1.3,"bg":"auto|#hex|none","pad":4,"italic":false}]}
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const D = __dirname;
const FAM = { serif: `'Noto Serif SC','Songti SC','STSong',serif`, sans: `'Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif` };
(async () => {
  const names = process.argv.slice(2);
  const b = await chromium.launch({args:['--allow-file-access-from-files','--disable-web-security']});
  // 当初渲染用的 Noto CJK 子集字体未存档；没有 fonts/cjk/local.css 时回退到系统字体（字形会略有差异）
  const cssPath = path.join(D, '../fonts/cjk/local.css');
  const css = fs.existsSync(cssPath) ? fs.readFileSync(cssPath, 'utf8')
    .replace(/url\(w\//g, `url(file://${path.join(D, '../fonts/cjk/w')}/`) : '';
  for (const n of names) {
    const spec = JSON.parse(fs.readFileSync(`${D}/spec/${n.replace(/\.jpg$/, '')}.json`, 'utf8'));
    const p = await b.newPage();
    const html = `<!doctype html><html><head><meta charset="utf-8"><style>${css}
      body{margin:0} #c{position:relative;display:inline-block} #c img{display:block}
      .m{position:absolute} .t{position:absolute;overflow:hidden;display:flex;flex-direction:column;white-space:pre-wrap;word-break:break-word}
      </style></head><body><div id="c"><img id="im" src="file://${D}/src/${n}"></div></body></html>`;
    fs.writeFileSync(`${D}/tmp/render_${n}.html`, html);
    await p.goto(`file://${D}/tmp/render_${n}.html`);
    await p.waitForFunction(() => document.getElementById('im').complete);
    const fit = await p.evaluate(async ({ spec, FAM }) => {
      const im = document.getElementById('im'), c = document.getElementById('c');
      const cv = document.createElement('canvas'); cv.width = im.naturalWidth; cv.height = im.naturalHeight;
      const ctx = cv.getContext('2d'); ctx.drawImage(im, 0, 0);
      const med = a => a.sort((x, y) => x - y)[a.length >> 1];
      const sample = (x0, y0, x1, y1) => {
        const r = [], g = [], bl = [], W = cv.width, H = cv.height;
        const push = (x, y) => { if (x < 0 || y < 0 || x >= W || y >= H) return; const d = ctx.getImageData(x, y, 1, 1).data; r.push(d[0]); g.push(d[1]); bl.push(d[2]); };
        for (let x = x0; x <= x1; x += 3) { push(x, y0); push(x, y1); }
        for (let y = y0; y <= y1; y += 3) { push(x0, y); push(x1, y); }
        const h = v => v.toString(16).padStart(2, '0');
        return '#' + h(med(r)) + h(med(g)) + h(med(bl));
      };
      await document.fonts.ready;
      const out = [];
      for (const bk of spec.blocks) {
        const [x0, y0, x1, y1] = bk.bbox, pad = bk.pad ?? 4;
        let bg = bk.bg || 'auto';
        if (bg === 'auto') bg = sample(x0 - pad - 2, y0 - pad - 2, x1 + pad + 2, y1 + pad + 2);
        if (bg !== 'none') {
          const m = document.createElement('div'); m.className = 'm';
          Object.assign(m.style, { left: (x0 - pad) + 'px', top: (y0 - pad) + 'px', width: (x1 - x0 + 2 * pad) + 'px', height: (y1 - y0 + 2 * pad) + 'px', background: bg });
          c.appendChild(m);
        }
        const t = document.createElement('div'); t.className = 't';
        const size0 = bk.size || 20;
        Object.assign(t.style, {
          left: x0 + 'px', top: y0 + 'px', width: (x1 - x0) + 'px', height: (y1 - y0) + 'px',
          fontFamily: FAM[bk.font || 'sans'], fontWeight: bk.weight || 400, color: bk.color || '#111',
          textAlign: bk.align || 'left', lineHeight: bk.lh || 1.35, fontStyle: bk.italic ? 'italic' : 'normal',
          justifyContent: { top: 'flex-start', middle: 'center', bottom: 'flex-end' }[bk.valign || 'top']
        });
        const s = document.createElement('span'); s.textContent = bk.zh; t.appendChild(s);
        c.appendChild(t);
        let size = size0;
        t.style.fontSize = size + 'px';
        while ((t.scrollHeight > t.clientHeight + 1 || t.scrollWidth > t.clientWidth + 1) && size > size0 * 0.5) { size *= 0.95; t.style.fontSize = size + 'px'; }
        out.push({ ...bk, bg, size_fit: Math.round(size * 10) / 10, shrunk: size < size0 * 0.999, overflow: t.scrollHeight > t.clientHeight + 1 });
      }
      return { w: im.naturalWidth, h: im.naturalHeight, blocks: out };
    }, { spec, FAM });
    fs.mkdirSync(`${D}/out`, { recursive: true }); fs.mkdirSync(`${D}/fit`, { recursive: true });
    await (await p.$('#c')).screenshot({ path: `${D}/out/${n.replace(/\.jpg$/, '')}.png` });
    fs.writeFileSync(`${D}/fit/${n.replace(/\.jpg$/, '')}.json`, JSON.stringify(fit, null, 1));
    const bad = fit.blocks.filter(x => x.overflow).length, sh = fit.blocks.filter(x => x.shrunk).length;
    console.log(n, 'blocks', fit.blocks.length, 'shrunk', sh, 'overflow', bad);
    await p.close();
  }
  await b.close();
})();
