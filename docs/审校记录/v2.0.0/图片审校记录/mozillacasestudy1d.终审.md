# mozillacasestudy1d.jpg 终审日志

## 核对
- report.json：差异框 1 个，命中 block 10（“code — 14” → “code—14”，只去掉破折号两侧空格），zh 无需因此改动。
- 13 个 block 的 en 与最终版原图逐一核对一致；数字 2025、4.6、22、14、148、150、271 及“两个月后”“数小时内”均无误；“Frontier Red Team”译“前沿红队”符合术语表。
- 全图对照原图：除 logo、大号数字 22/271、人名、产品名外无残留英文；遮罩未盖线条和 logo。
- 与 v1 渲染逐像素对照：右栏 block 10–12 以外的差异都是同一文字的亚像素抗锯齿偏移，文字、换行、位置一致。

## 一审 block 10 精简复核
- “为期两周的评估” → “两周的评估”：two-week evaluation 的时长信息仍在，未丢义。
- “识别出的另外271个漏洞发布了修复” → “识别的另外271个漏洞发布修复”：identified、additional（“又”“另外”）、271、shipped fixes 均保留；“两个月后……又……发布修复”时态由上下文表明，书面语可接受。若补“了”，末行会溢出成“复。”孤字，不宜再改。
- 其余各句（approached… to put Claude to the test on cyberdefense、uncovered 22 previously unknown、14 high-severity、began landing fixes within hours、shipped in Firefox 148）均完整。
- 结论：一审精简完整保留原意，block 11、12 的 bbox 上移使三段间距一致（均约一行），同意，不推翻。

## 修改
- 无。

## 渲染复查
- 13 块均未缩小字号、无溢出；block 10 共 7 行排满，无孤字、无行首标点；右栏段间距一致。
