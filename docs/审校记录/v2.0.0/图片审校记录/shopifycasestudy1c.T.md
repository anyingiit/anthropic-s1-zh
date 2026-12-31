# shopifycasestudy1c.jpg 更新日志（v1: casestudy-shopify1ca.jpg）

## 差异核对
- 新旧原图逐像素比对（阈值40）：唯一差异区域 x1226–1514, y1292–1317，即右栏首段 “said Andrew McNamara, Vice-President of Applied ML” → “Vice President”（去掉连字符）。与 report.json 的差异框及 hit_blocks [15] 一致，无 orphan。
- 其余 16 个 block 的原图像素无变化，en/zh/bbox 照搬 v1。

## 改动
- block 15 “build sophisticated internal tools…”｜en：Vice-President → Vice President；zh 不变（“应用机器学习副总裁”已对应），bbox/样式不变。

## 统计
改 1 个块（仅 en），新增 0，删除 0。

## 复查
- 渲染 17 块，shrunk 0、overflow 0。
- 与 v1 渲染逐区域比较：版式一致，像素差异仅为抗锯齿/亚像素渲染差别。
- 改动区域放大核对：无残留英文笔画。

## 未解决问题
无。
