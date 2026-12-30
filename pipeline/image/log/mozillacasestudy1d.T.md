# mozillacasestudy1d.jpg 更新日志（v1 → 424B4）

## 核对
- report.json：差异框 1 个 [1173,1400,1518,1440]，命中 block 10，无 orphan。
- 新旧原图全图像素差（阈值 60）只有 y 1406–1431、x 1184–1504 这一处，对应 Impact 段 “Firefox’s most critical code — 14 of them high-severity.” 这一行。
- 其余 12 个 block 的 en 与最终版原图、OCR 逐一核对，没有变化。

## 改动
- block 10 “Mozilla has long used advanced security…”｜en：“code — 14” → “code—14”（破折号两侧的空格去掉了）。zh 原本就译成“，其中14个为高危漏洞”，不受影响，未改。bbox 和样式未改。
- 新增 0 个，删除 0 个。

## 渲染复查
- fit 结果：13 个块，没有缩小字号，也没有溢出。
- 与 v1 渲染图对照，视觉上一致（像素差只是抗锯齿造成的）。放大复查 2 轮：没有残留英文笔画，遮罩没有盖到线条，字号层级与 v1 相同。
- 备注（沿用 v1，没有改）：Impact 段“在为期两周的评估中，”之后换行，是浏览器在英文词“Claude Opus 4.6”前断行造成的，v1 审校时已经是这样。

## 未解决问题
- 无
