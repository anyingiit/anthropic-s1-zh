# mercadolibrecasestudy1d.jpg 更新日志（v1 casestudy-mercadolibrex21da.jpg → 424B4）

## 核对
- 自行做新旧原图像素差分（阈值60）：差异仅在 y 1564–1769、x 125–823，即 Impact 第一段（block 10）后半，原因是 "in January 2025" 删去 "January" 导致后续行重排。其余区域无差异。
- report.json：hit_blocks=[10]，orphan 无。逐块核对其余 13 个 block 的 en 与最终版原图一致，未改。

## 改动（改 1、新增 0、删除 0）
- block 10 “Mercado Libre evaluated multiple AI providers…”｜en: "earliest adopters in January 2025" → "earliest adopters in 2025"；zh: "于2025年1月成为最早的采用者之一" → "于2025年成为最早的采用者之一"。bbox 不变（段落末行位置同 v1，渲染无溢出、无残留）。

## 复查
- 第1轮：放大 Impact 段，无残留英文笔画、无溢出（fit：shrunk 0、overflow 0）。
- 第2轮：全图对照，其他块与 v1 渲染文字一致（像素差仅为字体抗锯齿差异）。spec JSON 校验通过。

## 未解决问题
- 无。
