# casestudy-internationalres.jpg 更新日志（v1 → 424B4）

## 差异核对
- report.json 仅 1 个差异框 [156,1722,770,1762]，命中 block 14；无 orphan。
- 自行对新旧原图做全图像素差分（阈值 60），差异仅在 y=1728–1753、x=167–757 这一行，与差异框一致；其余 block 的 en 与最终版原图/OCR 逐一核对，无变化。
- 该行改动为排版：“etc. —and” → “etc.—and”（删去破折号前空格），中文含义不变。

## 改动
- 改：block 14「Claude also gave staff real-time data…」｜en 中 “etc. —and” → “etc.—and”；zh、bbox、样式不变。
- 新增：无
- 删除：无

## 渲染检查
- 19 个块，shrunk 0，overflow 0；改动行区域无残留英文笔画；复查 2 轮。
- 备注：当前渲染器的中文自动换行与 v1 渲染图略有差异（如右栏「Claude has cut administrative…」块多折出一行“时。”，仍在 bbox 内、未溢出）。spec 未改，属渲染环境差异，未处理。

## 未解决问题
- 无
