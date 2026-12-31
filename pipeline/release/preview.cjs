// PR 评论里的预览图：node preview.cjs <DIST> <OUT>，截下载版 HTML 和 Markdown 网页的第一屏，存成 OUT/images/html.jpg、markdown.jpg
const fs = require("fs");
const path = require("path");
const { pathToFileURL } = require("url");
const { chromium } = require("playwright");

(async () => {
  const [dist, out] = process.argv.slice(2);
  const find = (dir, end) => path.resolve(dir, fs.readdirSync(dir).find((f) => f.endsWith(end)));
  fs.mkdirSync(path.join(out, "images"), { recursive: true });
  const browser = await chromium.launch();
  // 和 PDF 封面一样的长宽比，评论里三张图才一样高
  const page = await browser.newPage({ viewport: { width: 860, height: 1138 } });
  for (const [name, file] of [["html", find(dist, ".html")], ["markdown", find(out, "-markdown.html")]]) {
    await page.goto(pathToFileURL(file).href, { waitUntil: "load" });
    await page.screenshot({ path: path.join(out, "images", name + ".jpg"), type: "jpeg", quality: 80 });
  }
  await browser.close();
})();
