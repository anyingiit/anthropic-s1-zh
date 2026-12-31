// 用 Chromium 把 download.py 生成的完整 HTML 打印成 PDF：node pdf.cjs <下载版.html> <输出.pdf>
const path = require("path");
const fs = require("fs");
const { pathToFileURL } = require("url");

const { chromium } = require("playwright");

(async () => {
  const [src, out] = process.argv.slice(2);
  if (!src || !out) { console.error("用法：node pdf.cjs <下载版.html> <输出.pdf>"); process.exit(2); }
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.resolve(src)).href, { waitUntil: "load" });
  await page.emulateMedia({ media: "print" });
  // 整页分隔图上的锚点是 top:0 的空 div，Chromium 打印时会把它们的页码算错（PDF 里的链接跳到别的页或丢失），挪下 1pt 就对了
  await page.addStyleTag({ content: '[id][style$="position:absolute;top:0pt"]:empty { top: 1pt !important; }' });
  // 各章的隐藏标题（只给书签用）紧贴页顶，字形会越过页边、在上一页也画一次，书签文字就重复成两遍；同样挪下 1pt
  await page.addStyleTag({ content: ".dl-ch { margin-top: 1pt !important; }" });
  // 标题页和译者声明的西文固定用 Inter，和以往版本一致；不指定的话会随打印环境的系统字体变
  await page.addStyleTag({ content: 'body { font-family: Inter, "Noto Sans CJK SC", sans-serif !important; }' });
  // 页面大小、页边和每页底部的「非官方」标记都由 download.html 的 @page 规则决定（读者自己打印也一样）
  await page.pdf({ path: out, preferCSSPageSize: true, printBackground: true, outline: true, tagged: true });
  await browser.close();
  console.log(`${out}  ${(fs.statSync(out).size / 1048576).toFixed(1)} MB`);
})();
