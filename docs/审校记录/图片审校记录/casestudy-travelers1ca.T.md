# casestudy-travelers1ca.jpg 初译日志

13 个文本块，无溢出、无缩小。

## 保留英文（不译不遮罩/或在译文中保留）
- TRAVELERS logo（含红伞图形），不遮罩。
- 成果表数字 -50% 为纯数字，保留原图像素，不遮罩；“Nearly 25k”含文字，译为“近2.5万”并遮罩重排（参照 janestreet “~1 week”→“约1周” 做法）。
- 人名 Mojgan Lefebvre、Matt Gorman 保留，职务译出（执行副总裁、首席技术及运营官；首席AI官）。
- 公司/产品名：Travelers、Anthropic、Claude、Claude Code。

## 难点
- OCR 漏识别背景段一行（“empowered nearly 10,000 engineers, data scientists,”，约 y1870–1900），已按原图补全并纳入段落 bbox。
- 人数统一为“万”式写法：nearly 10,000 → 近1万名，nearly 25,000 → 近2.5万名，与成果表“近2.5万”一致。
- assistants 译“助手”；Among other things 译“除其他举措外”；discovery 在软件开发生命周期语境译“需求探索”。
- 标题两行原排，中文用 \n 分为“借助AI深化 / 风险专业能力”。
- 中文较英文短，引语框内及右栏两段间留有空白，未移动段落位置以保持原版式。
- “Customer since 2024” 黑色胶囊手工给 bg #1a1a1a、白字；引语框底色 #e9e6dd 由 auto 取样。
