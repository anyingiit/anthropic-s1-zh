# doordashcasestudy1d.jpg 更新日志（v1 → 424B4）

新旧原图逐像素比对，仅两处差异（与 report.json 三个差异框一致）：

## 改动
- 无 block（orphan 框 115,1436–278,1484）｜指标数字 “-50%+” → “50%+”：纯数字保留原图，不设遮罩，无需改 spec；notes 中同步改为“50%+”。
- block 10 “DoorDash is one of the world's…”｜en 中直撇号 world's → 弯撇号 world’s；zh 不变（排版差异，译文无需改）。
- block 12 “Claude Cowork followed, building…”｜en 中 DoorDash's → DoorDash’s；zh 不变。

其余 block 与最终版原图（结合 OCR）逐一核对，文字、位置均未变，一字未改。

## 复查
- 渲染 13 块，缩小 0、溢出 0；两轮对照：无漏译、无残留英文、“50%+”显示正常、字号层级与 v1 一致。
- spec JSON 校验通过。

## 未解决问题
无。
