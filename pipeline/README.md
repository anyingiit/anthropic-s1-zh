# 流水线

`build.sh` 用仓库内的原文与译文数据重建 `translation/`。2026-10-27 验证：重建出的 HTML、MD 与 v1.0.0 发布版逐字节一致（图片路径调整后）。

依赖：Python 3、`lxml`、`Pillow`；重新测量版面和重叠检查另需 Node.js，Playwright 版本锁定在仓库根目录的 `package.json`（`npm ci`）。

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
| 校验 | `check.py batches/bNNN.json tr/bNNN.json` | 检查标记、`{{BLANK}}`、`⟪P⟫` 是否完整 |
| 重叠检查 | `npm ci` 后 `node pipeline/text/check_overlap.js 译文.html` | v1.1.1 起：在 Chromium（≈Chrome）和 WebKit（≈Safari）里渲染译文，找文字块互相压住的地方；默认同时查原字距和加宽 0.02em（模拟比测量时略宽的字体，如 Mac 的 Georgia），发版前应为 0 处。字体固定用 `text/check-fonts/`（见那里的 README），结果不随机器变；`--system-fonts` 改用本机字体。CI（`.github/workflows/check.yml`）在每次改动译文时运行 `npm test`，并反向验证在 v1.1.0 上查得出已知的 3 处 |

`glossary/` 下 `GLOSSARY.md` 为定稿术语表（与 `translation/术语表.md` 相同），其余为三方草稿与冲突裁决记录。
`next.py`、`sync.py`、`queue.json` 是当初调度并行代理用的队列工具。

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
