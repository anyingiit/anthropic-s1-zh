# sapcasestudy1d.jpg 更新日志（v1: casestudy-sap1c.jpg → 424B4）

最终版对比 v1 原图只改了标点和一处措辞，版式和坐标都没动。中文译文、bbox、样式全部沿用 v1，只同步更新了 4 个块的 `en`。

## 改动（仅 en）
1. 块8 “SAP is a global leader…”｜“Autonomous Enterprise - a new” → “Autonomous Enterprise—a new”（连字符改为破折号；中文本来就用“即”衔接，不改）
2. 块10 “SAP is advancing its vision…”｜“model - such as Claude - to plan” → “model—such as Claude—to plan”（中文用括号，不改）
3. 块11 “Joule for Consultants is an agentic…”｜“That time-savings” → “Those time-savings”（中文“节省下来的时间”不受影响，不改）
4. 块14 “SAP Joule for Consultants is built…”｜“knowledge base - spanning … data - delivering” → “knowledge base—spanning … data—delivering”（中文不改）

另外，“Chief Architect of SAP  Joule”中多余的空格在最终版里删了，差异框 [1130,1444,1490,1478] 就是这里。这不影响 en 和 zh。

## 新增 / 删除
无。差异摘要中 orphan 为空。

## 核对
- 逐块对照了最终版原图和 OCR，其余 13 个块的文字没有变化。
- 全图逐像素差异只出现在上述 5 个差异框内。
- 渲染结果：shrunk 0，overflow 0。放大检查了改动区域，没有残留英文，遮罩也正常。

## 未解决问题
无。
