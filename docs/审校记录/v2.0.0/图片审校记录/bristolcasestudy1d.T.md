# bristolcasestudy1d.jpg 更新日志（v1: casestudiesbristol3da.jpg）

## 差异核对
- report.json 差异框 [1335,1361,1580,1400]，命中 block 15（右栏第一段 "goal is to make decades of siloed data ..."），无 orphan。
- 裁剪对比新旧原图：该行 "BMS's teams are already" 中的直撇号 ' 改为弯撇号 ’，其后字符随之微移；措辞、数字均无变化。
- 全图逐像素比对（阈值 40/80，40px 网格）：除上述一行外无其他差异；结合 OCR 逐块核对 17 个 block 的英文，均与最终版一致。

## 改动
- 无。spec 一字未改（译文“BMS的团队”不受撇号影响；block 15 的 bbox 仍完整覆盖该行，右缘 1566 < 1580）。

## 渲染复查
- 渲染：17 块，shrunk 0，overflow 0。
- 第 1 轮：全图对照最终版原图，无漏译、无英文残留，遮罩未盖住线条/引语底框/logo。
- 第 2 轮：与 v1 渲染结果对比，差异仅为全图分布的抗锯齿级像素差（spec 相同），裁剪目视一致；改动行区域无残留笔画。
- spec JSON 校验通过。

## 未解决问题
- 无。
