# coverart2c.jpg 更新日志（S-1 v1 → 424B4）

对应 v1 图：a2026-10x25pg2a.jpg。report.json 中 hit_blocks = [3, 4]，没有 orphan。

## 核对
- 新旧原图逐像素比对（阈值 30）：左栏（block 0–2）和右栏第三项（block 5）完全没变。
- 差异只出现在 block 3、4，都是英文拼写调整，以及由此引起的换行变化。中文意思不受影响，所以 zh、bbox、样式都不用改。

## 改动（只改了 en，zh 不变）
1. block 3「discovery challenges to cutting…」｜first-hand → firsthand（中文仍是“第一手经验”）
2. block 4「Second, AI can be a powerful lever…」｜general purpose → general-purpose（“通用技术”）；wellbeing → well-being（“人类福祉”）。原文“trend.”从下一行移回上一行，属于换行变化，文字没变。

新增 0 个，删除 0 个，位置挪动 0 个。

## 渲染复查
- fit：6 个块都没有缩小字号，也没有溢出。
- 新原图中 block 3、4 的英文笔画范围都在 bbox 加 pad 之内（block 4 最右到 x=1574，bbox 右边界是 1578），遮罩没有残留英文。
- 与 v1 渲染结果对照，版式和字号层级一致。少量像素差异来自西文字形的亚像素渲染，肉眼看不出。

## 未解决问题
无。
