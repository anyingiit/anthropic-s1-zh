# 图片文字翻译任务：{N}

这是一张最终版招股说明书中新增的图片。你负责把 Anthropic S-1 最终版招股说明书（424B4）中一张图片里的英文文字译成简体中文，并生成“原位替换”的版式规格。做法是：用色块遮住英文，再在同一位置叠加中文文字。最终 HTML 里中文是可复制的真实文字，所以位置、字号、颜色都要尽量贴合原图。

## 文件
- 原图：`/home/claude/work/v2/img/src/{N}`。用 Read 查看，Read 会缩放显示，**坐标一律以原图像素为准**。需要看细节时，用 python PIL 裁剪局部区域另存为 png 再 Read。
- OCR 结果：`/home/claude/work/v2/img/ocr_v2.json` 中 `["{N}"]`，内容为图片宽高和每一行的 `x0,y0,x1,y1,text`。坐标是原图像素，可直接用；识别出的文字可能缺空格、有错字，以你看到的原图为准。
- 术语表：`/home/claude/anthropic-s1-zh/pipeline/text/glossary/GLOSSARY.md（另有 v2 增补 /home/claude/work/v2/glossary/V2_ADDENDUM.md，优先于术语表）`（先读“总体约定”）；翻译规范：`/home/claude/work/GUIDE.md`。
- 正文译文可供参考措辞，用于保持一致：`/home/claude/work/v2/img/zh_map_v2.json`（{英文: 中文}）。如果图中句子与正文相同或相近，优先沿用正文译法。
- 渲染器：`cd /home/claude/work/v2/img && PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers NODE_PATH=/opt/node-tools/node_modules node render_img.js {N}`。它读取 `spec/{stem}.json`，输出 `out/{stem}.png`（渲染效果）和 `fit/{stem}.json`（含实际字号以及是否缩小、溢出）。`{stem}` 是 `{N}` 去掉 .jpg 后的部分。

## 规格格式 `spec/{stem}.json`
```json
{"blocks":[
 {"bbox":[x0,y0,x1,y1],"en":"原文","zh":"译文","font":"serif|sans","size":34,"weight":400,
  "color":"#141413","align":"left","valign":"top","lh":1.45,"bg":"auto","pad":4,"italic":false}
],"notes":"保留未译内容及原因"}
```
- **一个 block 对应一个视觉段落或标签。** 同一段的多行英文合并成一个 block，bbox 取各行并集。中文自动换行，不要逐行硬拆；只有原文是强制分行的标题或列表时，才用 `\n`。
- 字体：衬线英文用 serif，无衬线用 sans。weight 取 400/500/600/700，与原文粗细一致。color 取原文字色（可用 PIL 取样）。
- `size`：中文字号（像素），通常取原英文行高（y1-y0）的 0.85～0.95 倍；同一层级的文字字号应相同。`lh`：原文行距（相邻行 y0 之差）除以 size。
- `bg`：默认 auto，取 bbox 外圈的中位色作为遮罩色。底色不均匀时（照片、渐变）手工给色，或设 `"none"`（不遮罩），并在 notes 说明。`pad` 用来扩大遮罩，务必把英文笔画（含下伸部分）完全盖住，但不能盖到旁边的线条、图标或照片。
- 渲染器会在文字放不下时自动缩小字号（最多缩到 50%）。`fit` 中 overflow=true 表示仍然放不下，必须调整：扩大 bbox、减小字号或精简译文。

## 翻译要求
- 准确、完整，符合中国大陆证券文件风格，术语严格遵循术语表。
- 以下内容保留英文原样，不翻译也不遮罩：公司/产品/模型名及 logo（Anthropic、Claude、Claude Code、AIG 等）、人名、logo 图形里的文字、屏幕截图里的界面文字（除非是说明性大段文字）。人名后的职务要翻译，例如 “Eric Andersen, President & CEO at AIG” 译作 “Eric Andersen，AIG总裁兼首席执行官”。
- 数字、百分比、日期按 GUIDE 换算（如 “As of March 31, 2026” 译作 “截至2026年3月31日”）；脚注上标保留，写作 ¹ ² 等字符。
- 引语用中文引号“”。

## 步骤
1. 看图，结合 OCR 列出所有需要翻译的文字单元，写 spec，然后渲染。
2. Read `out/{stem}.png` 与原图逐区域对照，必要时裁剪放大。检查以下各项：有无漏译的英文；遮罩是否残留英文笔画；遮罩是否盖到不该盖的元素；字号和粗细层级是否与原图一致；有无溢出；对齐方式。修正后重新渲染，直到满意（至少复查 2 轮）。
3. 用 `python3 -c` 校验 spec 是合法 JSON。
4. 写简短日志 `/home/claude/work/v2/img/log/{stem}.T.md`：列出保留英文的项目和难点。
5. 最后只回复一行：`{N} 图片初译完成：N 个文本块，未解决问题 N 个`
