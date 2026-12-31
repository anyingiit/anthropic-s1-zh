# walmartcasestudy1f.jpg 更新日志（v1 casestudy-walmart1ca.jpg → 424B4）

## 改动
1. block 9「2x」｜en "2x"→"2x+"；zh "2倍"→"2倍+"（“+”写法沿用 casestudy-internationalres 的“2,050万+”）
2. block 12「Walmart is the world’s largest retailer…」｜en "best-positioned"→"best positioned"；zh 不变（仅连字符差异）
3. block 14「Walmart’s engineers work with Claude too…」｜en "that powers WIBEY"→"that power WIBEY"；zh 不变（仅语法一致性差异）
4. notes 更新：保留像素的数字由“110%、+35%”改为“110%+、~35%”

## 差异框核对
- orphan [229,1184,273,1219]：110% → 110%+，数字指标保留原图像素，无需 block
- orphan [120,1301,160,1336]：+35% → ~35%，同上
- [174,1418,218,1452]：2x → 2x+，见改动 1
- [1125,1503,1552,1542]：powers → power，见改动 3
- [164,1819,736,1859]：best-positioned → best positioned，见改动 2
- 其余 block 的 en 与最终版原图/OCR 逐一核对，无变化；无新增、无删除、无挪位

## 复查
- 渲染 15 块，shrunk 0、overflow 0；“2倍+”处无残留英文笔画，“110%+”“~35%”原图像素显示正常
- 背景、成效段落与 v1 渲染相比换行位置略有不同（spec 未改，系渲染环境差异），均无溢出

## 未解决问题
无
