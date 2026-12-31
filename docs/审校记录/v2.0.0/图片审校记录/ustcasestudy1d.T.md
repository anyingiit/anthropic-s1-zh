# ustcasestudy1d.jpg 更新日志（v1: casestudy-ust1ca.jpg）

## 核对
- report.json：差异框 1 个 [865,1355,1544,1431]，hit_blocks [14]，无 orphan。
- 全图像素差（阈值 60）仅集中在 y≈1355–1431 右栏，其余区域新旧原图一致；各 block 的 en 已与 OCR 逐条核对，无其他变化。

## 改动（改 1、新增 0、删除 0）
- block 14 “recommendation. In telecom, …”｜en：Across each industry, UST pairs Claude… → In each industry, UST pairs Claude…；zh：在各个行业中，UST均将… → 在每个行业中，UST均将…。bbox/样式不变（新原图该句仍止于 y≈1425，原遮罩范围足够）。

## 复查
- 渲染 16 个 block，shrunk 0、overflow 0；放大对照改动区域，无英文残留，版式与 v1 一致。
- 备注：当前渲染与 ref/ustcasestudy1d.v1.png 在未改动的正文段落有个别换行位置差异（如“硬件”断行处），属渲染环境差异，spec 未改动，不影响结果。

## 未解决问题
- 无
