# 流水线

`build.sh` 用仓库内的原文与译文数据重建 `translation/`。2026-10-27 验证：重建出的 HTML、MD 与 v1.0.0 发布版逐字节一致（图片路径调整后）。

依赖：Python 3、`lxml`、`Pillow`；重新测量版面时另需 Node.js + Playwright。

## 文本（`text/`）

| 步骤 | 脚本 | 输入 → 输出 |
|---|---|---|
| 清洗 | `clean.py <原文.html>` | 去掉沉浸式翻译注入内容 → `clean.html` |
| 版面测量 | `measure.js clean.html measure.json` | 每段文字的位置尺寸（结果已存于 `data/measure.json`） |
| 切分 | `segment.py`、`build_src.py` | → `tagged2.html`、`strings.json`、`units*.json`（存档于 `data/`） |
| 分批 | `batches/bNNN.json` | 52 批待译原文，行内格式用 `<s1>`/`<a1>` 等标记 |
| 翻译与审校 | `tr/` → `rev1/` → `rev2/` | 初译、一审、终审；提示词见 `TRANSLATE_PROMPT.md`、`REVIEW1_PROMPT.md`、`REVIEW2_PROMPT.md`，规范见 `GUIDE.md` |
| 一致性 | `term_check.py`、`make_consist.py`、`consist/` | 术语偏差检查与修正（`cNN.fix.json`） |
| 合并 | `merge.py` | 每批取最高阶段（rev2 > rev1 > tr），再叠加 consist 修正 → `zh_map.json` |
| 排版 | `rebuild.py`、`build_md.py` | → 译文 HTML / MD |
| 校验 | `check.py batches/bNNN.json tr/bNNN.json` | 检查标记、`{{BLANK}}`、`⟪P⟫` 是否完整 |

`glossary/` 下 `GLOSSARY.md` 为定稿术语表（与 `translation/术语表.md` 相同），其余为三方草稿与冲突裁决记录。
`next.py`、`sync.py`、`queue.json` 是当初调度并行代理用的队列工具。

## 图片（`image/`）

`ocr.py`/`ocr.json` 提取原图文字，`spec/` 为每图文本块规格，`fit/` 为终审后的中文文本块与字号，`render_img.js` 渲染出 `out/*.png`，`integrate_img.py` 把中文层叠加到译文 HTML 并为 MD 导出 JPG。`log/` 为逐图审校日志。

`src/` 是渲染底图（原图缩放版）。

修改图片译文：改 `spec/<图名>.json` 中对应块的 `zh` → `node image/render_img.js <图名>.jpg`（重新生成 `out/<图名>.png` 与 `fit/<图名>.json`）→ `pipeline/build.sh --images`。
注意：v1.0.0 渲染时用的 Noto CJK 子集字体（`pipeline/fonts/cjk/`）没有存档，缺失时脚本回退到系统中文字体，字形会与已发布图片略有差异；可自行放入 `fonts/cjk/local.css` 与字体文件恢复。
