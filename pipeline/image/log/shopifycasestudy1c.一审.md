# shopifycasestudy1c.jpg 一审日志（v1: casestudy-shopify1ca.jpg）

## 核对
- 新旧原图逐像素比对：阈值 >30 时唯一差异区域为 x1226–1514, y1292–1317；阈值 15–29 的零散单像素均为 JPEG 噪声（最大差 29，无成片分布）。差异框 [1215,1286,1528,1325] 未漏掉其他细小改动。
- 改动内容：右栏首段 “Vice-President of Applied ML” → “Vice President of Applied ML”（仅去掉连字符）。对中文“应用机器学习副总裁”无影响，zh 无需修改。
- 改动区域完全落在 block 15 的 bbox [868,1140,1580,1364] 内，渲染图放大检查无残留英文笔画。
- block 15 的 en 已同步为 “Vice President”；其余 16 块 en 与新原图一致。
- 与 v1 渲染 ref/shopifycasestudy1c.v1.png 逐区域并排对照：各块换行位置完全相同，无孤字成行、行首标点或溢出；像素差异仅为字形抗锯齿差别（位移检测最佳偏移为 0）。fit 中 shrunk 0、overflow 0。

## 修改
无。

## 统计
修改 0 处（实质性 0 处）。
