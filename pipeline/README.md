# 流水线

`build.sh` 用仓库内的原文与译文数据重建 `translation/`。2026-10-27 验证：重建出的 HTML、MD 与 v1.0.0 发布版逐字节一致（图片路径调整后）；2026-12-30 验证 v2.0.0、2026-12-31 验证 v2.0.1、v2.0.2 同样逐字节一致。

依赖：Python 3、`lxml`、`Pillow`；重新测量版面和重叠检查另需 Node.js，Playwright 版本锁定在仓库根目录的 `package.json`（`npm ci`）。

## v2.0.0 的目录变化

v2.0.0 的原文换成 424B4 最终版。下面各表描述的是 v1 的做法；v2.0.0 沿用同一套步骤，只是数据换了位置：

| 位置 | 内容 |
|---|---|
| `text/prep_edgar.py` | 新增：把 EDGAR 下载的 `anthropicpbc-424b4.htm` 整理成 `source/` 里的本地副本（去 SGML 外壳与统计脚本、改图片路径），然后照常 `clean.py` |
| `text/v1/` | v1 的 `batches/ tr/ rev1/ rev2/ consist/ fixes/ queue.json` 和 v1 的 `merge.py`，只作存档，不再参与构建 |
| `text/v2/batches/dNNN.json` | 与 v1 原文逐条比对后，新增或改动的 1,205 条，分 36 批 |
| `text/v2/carry.json` | 原文未变、直接沿用 v1 译文的 2,738 条（单元 id → 译文） |
| `text/v2/tr/ rev1/ rev2/` | 初译、一审、二审；提示词为 `V2_TRANSLATE_PROMPT.md`、`V2_REVIEW1_PROMPT.md`、`V2_REVIEW2_PROMPT.md` |
| `text/v2/consist/` | 一致性检查（`vNN.json` 任务、`vNN.log.md` 记录、`vNN.fix.json` 修正；`v90.fix.json` 为人工补充），提示词 `V2_CONSIST_PROMPT.md`，说明见 `consist_notes.md` |
| `text/v2/glossary/` | `V2_ADDENDUM.md`（新增约定 21–24 与新术语，已并入 `glossary/GLOSSARY.md`）和每批的术语摘录 |
| `text/v2/tools/` | 生成批次、比对、一致性任务和术语检查的脚本。写的是当时工作目录的绝对路径，重跑前需改路径 |
| `text/merge.py` | v2 版：carry → 每批 rev2 > rev1 > tr → `v2/consist/v*.fix.json`（按文件名顺序覆盖）→ `zh_map.json` |
| `text/segment.py` | 修正：字距小于 6pt 的相邻字段合并为一个字段（424B4 里有这类排版） |
| `text/fix_layout.py` | 页码判断改为按内容定位（v2 有 429 页）；新增 N6：表格中未翻译、与原文单行相同的英文（如封面承销商名单）不折行 |
| `text/postfix.py` | 去掉 424B4 中已不存在的 Item 13–17 处理（G3） |
| `image/v1/` | v1 的 OCR、队列与提示词 |
| `image/v2/` | 新旧图片对应表 `map.json`、差异报告 `report.json`、OCR 结果与脚本、提示词 `V2_IMG_*`；`image/spec fit out src log` 已换成 v2 的 45 张图 |

重叠检查用 `text/check-fonts/` 里的固定字体，不需要本机装 Georgia。

## 文本（`text/`）

| 步骤 | 脚本 | 输入 → 输出 |
|---|---|---|
| 清洗 | `clean.py <原文.html>` | 去掉沉浸式翻译注入内容 → `clean.html` |
| 版面测量 | `measure.js clean.html measure.json` | 每段文字的位置尺寸（结果已存于 `data/measure.json`） |
| 切分 | `segment.py`、`build_src.py` | → `tagged2.html`、`strings.json`、`units*.json`（存档于 `data/`） |
| 分批 | `batches/bNNN.json` | 52 批待译原文，行内格式用 `<s1>`/`<a1>` 等标记 |
| 翻译与审校 | `tr/` → `rev1/` → `rev2/` | 初译、一审、终审；提示词见 `TRANSLATE_PROMPT.md`、`REVIEW1_PROMPT.md`、`REVIEW2_PROMPT.md`，规范见 `GUIDE.md` |
| 一致性 | `term_check.py`、`make_consist.py`、`consist/` | 术语偏差检查与修正（`cNN.fix.json`） |
| 批量修正 | `fixes/apply_rules.py` | `fixes/v1.1.0.rules.json`（审校替换规则，标注清单编号）作用于合并结果 → `consist/c90.fix.json`；改规则后需重新生成该文件 |
| 合并 | `merge.py` | 每批取最高阶段（rev2 > rev1 > tr），再叠加 consist 修正 → `zh_map.json` |
| 排版 | `rebuild.py`、`build_md.py` | → 译文 HTML / MD |
| 版式修正 | `fix_layout.py` | v1.1.0 起：修复正文误上移、段落拆块、对齐、宽度、页眉居中等（审校清单 L1–L10 及同类），MD 去除伪上标；逐项日志写入 `layout_changes.tsv` |
| 定点修正 | `postfix.py` | v1.1.0 起：处理不属于翻译单元的原文残留（Item 13–17 标题、表头“($)”“$15.0”）及 MD 缺失标题，每条校验命中次数 |
| 放宽行距 | `line_spacing.py` | v2.0.1 起。按 `data/char_widths.json` 的字宽估算每段译文的行数，把比英文少出的高度分给行距（正文最多 1.6 倍、表格 1.45 倍），段落位置不变；规则见脚本开头，逐段日志写入 `line_spacing.tsv` |
| 译者声明 | `notice.py` | v2.0.2 起：最后一步，在 HTML 和 MD 开头加译者声明和最新版的在线阅读、下载链接，版本号、网址等取自 `metadata.json`。声明不在任何一页里面，不影响版式；去掉后与没加声明的文件逐字节相同 |
| 校验 | `check.py batches/bNNN.json tr/bNNN.json` | 检查标记、`{{BLANK}}`、`⟪P⟫` 是否完整 |
| 重叠检查 | `npm ci` 后 `node pipeline/text/check_overlap.js 译文.html` | v1.1.1 起：在 Chromium（≈Chrome）和 WebKit（≈Safari）里渲染译文，找文字块互相压住的地方；默认同时查原字距和加宽 0.02em（模拟比测量时略宽的字体，如 Mac 的 Georgia），发版前应为 0 处。字体固定用 `text/check-fonts/`（见那里的 README），结果不随机器变；`--system-fonts` 改用本机字体。CI（`.github/workflows/check.yml`）在每次改动译文时运行 `npm test`，并反向验证在 v1.1.0 上查得出已知的 3 处 |

`glossary/` 下 `GLOSSARY.md` 为定稿术语表（与 `translation/术语表.md` 相同），其余为三方草稿与冲突裁决记录。
`next.py`、`sync.py`、`queue.json` 是当初调度并行代理用的队列工具。

## 版型对照图（`compare/`）

README 顶部的对照图由一条命令生成。版式变了就重跑一次（4 核约 4 分钟），换新版原文也不用改脚本：

```bash
python3 pipeline/compare/make_poster.py
```

- 输入 `source/` 的原文 HTML 和 `translation/` 的译文 HTML，输出 `docs/版型对照/` 下的高清图和缩小版。两边页数、页面方向或尺寸不一致时，脚本会报错并列出页码。
- `render_pages.py` 逐页截图：WeasyPrint 把 HTML 转成 PDF，poppler 的 `pdftoppm` 再转成图片，不需要浏览器。`typeset.py` 补上 WeasyPrint 不支持的两端对齐，中文按 `line_spacing.py` 的规则断行，因此断行位置可能与浏览器差几个字，段落、表格和图片的位置相同。
- 哪些页放大显示，由 `make_poster.py` 开头的 `FEATURES` 决定。图上的页码是从封面数起的页序，不是页脚印的页码。
- 依赖：`pip install weasyprint lxml Pillow fonttools brotli`；`apt-get install poppler-utils fonts-noto-cjk fonts-liberation`。
- 高清图约 26MB，每次重新提交都会让仓库变大这么多，只改文字时不必重跑。

## 图片（`image/`）

`ocr.py`/`ocr.json` 提取原图文字，`spec/` 为每图文本块规格，`fit/` 为终审后的中文文本块与字号，`render_img.js` 渲染出 `out/*.png`，`integrate_img.py` 把中文层叠加到译文 HTML 并为 MD 导出 JPG。`log/` 为逐图审校日志。

`src/` 是渲染底图（原图缩放版）。

修改图片译文：改 `spec/<图名>.json` 中对应块的 `zh` → `node image/render_img.js <图名>.jpg`（重新生成 `out/<图名>.png` 与 `fit/<图名>.json`）→ `pipeline/build.sh --images`。
字体：渲染需 `pipeline/fonts/cjk/local.css` 与字体文件（未入库，已在 .gitignore 中）。v1.1.0 用 Fontsource 的 Noto Serif SC / Noto Sans SC 5.3.1 重建，与 v1.0.0 已发布图片逐像素比对仅有极少差异：
```bash
cd pipeline && mkdir -p fonts/cjk/w && cd fonts/cjk
for p in serif sans; do npm pack @fontsource/noto-$p-sc@5.3.1 && tar xzf fontsource-noto-$p-sc-5.3.1.tgz && \
  for w in 400 500 700; do sed 's#url(./files/#url(w/#g' package/$w.css >> local.css; done && \
  cp package/files/*-{400,500,700}-normal.woff2 w/ && rm -rf package fontsource-noto-$p-sc-5.3.1.tgz; done
```
`build.sh --images` 会重编码全部 JPG（字节变化），只需提交实际改动的图片。

## 发版（`release/`）

由 `.github/workflows/release.yml` 调用，步骤见[维护与发版](../docs/维护与发版.md)。

| 文件 | 作用 |
|---|---|
| `check.py` | 版本号、CHANGELOG、日期、sha256 是否一致，这个版本发过没有，取出 Release 说明 |
| `download.py`、`download.html`、`pdf.cjs` | 用 `translation/` 生成 Release 附件：单文件 HTML、PDF、Markdown 连同配图的 zip（PDF 用 Playwright 的 Chromium 打印，再修正文字层和元数据） |
| `preview.py`、`preview.cjs`、`preview.sh` | 只在 PR 上用：在 PR 页面发一条预览评论，有三张预览图和三个链接，点开就能看到生成的 HTML、PDF 和排好版的 Markdown |
| `publish.sh` | 建草稿、传附件、公开，自动打 tag |
| `blog.py` | 核对博客记录的来源和本仓库的 tag 是否一致、有没有落后 |
| `test_release.py` | 上面脚本的测试 |
