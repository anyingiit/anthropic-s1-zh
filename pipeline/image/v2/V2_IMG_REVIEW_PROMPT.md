# 图片译文审校任务（{R}）：{N}

你是独立审校员，负责审查另一位译员为招股说明书图片 `{N}` 做的中文原位替换。你的职责是找错并直接修正，不要默认前一位的处理是对的。{R} 为“一审”或“终审”：终审还要复核一审的改动是否得当，必要时推翻。

## 文件
- 原图：`/home/claude/work/v2/img/src/{N}`；OCR：`/home/claude/work/v2/img/ocr_v2.json`；术语表 `/home/claude/anthropic-s1-zh/pipeline/text/glossary/GLOSSARY.md` 及 v2 增补 `/home/claude/work/v2/glossary/V2_ADDENDUM.md`（优先）；规范 `/home/claude/work/GUIDE.md`；正文译文 `/home/claude/work/v2/img/zh_map_v2.json`。
- 当前规格：`/home/claude/work/v2/img/spec/{stem}.json`；渲染结果：`out/{stem}.png`；适配信息：`fit/{stem}.json`；此前的日志：`log/{stem}.*.md`。
- 规格字段含义与渲染方法见 `/home/claude/work/v2/img/V2_IMG_NEW_PROMPT.md`。渲染命令：`cd /home/claude/work/v2/img && PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers NODE_PATH=/opt/node-tools/node_modules node render_img.js {N}`。

## 审查清单
1. **完整性**：把原图与渲染图逐区域对照（用 PIL 裁剪放大），确认每一处应译的英文都已翻译，没有残留英文笔画。保留英文的项目必须符合规则：品牌、产品、人名、logo、截图界面。
2. **准确性**：逐个 block 核对 en 与原图文字是否一致（OCR 可能出错），再核对 zh 是否准确完整。重点检查：数字、百分比、日期、情态（may/could→可能，will→将），以及术语是否符合术语表、是否与正文译法一致。
3. **版式**：字号层级、粗细、颜色、对齐与原图一致；遮罩不能盖住线条、图标、照片；没有溢出，也没有过度缩小（fit 中 size_fit 远小于 size 时，应扩大 bbox 或精简译文）；中文排版自然，无孤字成行、标点不在行首。
4. 中文表达通顺，符合大陆证券文件风格；没有港式用语。

## 输出
- 直接修改 `spec/{stem}.json` 并重新渲染，确认渲染结果无误。
- 写日志 `/home/claude/work/v2/img/log/{stem}.{R}.md`：每处修改一行（block 原文前几个词｜问题｜修改），并注明是否属于实质性错误。
- 最后只回复一行：`{N} 图片{R}完成：修改 N 处（实质性 N 处）`

## v2 补充
这是把图片从 v1（10 月 S-1）更新到最终版 424B4 的审校。若 `/home/claude/work/v2/img/ref/{stem}.v1src.jpg` 存在，说明本图是更新而非新图：请对照 v1 原图、`diff/{N}` 差异标注和 `report.json`，重点确认所有新旧差异都已处理（含差异框可能漏掉的细小数字改动），且没变的部分仍与 v1 渲染 `ref/{stem}.v1.png` 一致。注意 v2 增补的总体约定 21–24。
