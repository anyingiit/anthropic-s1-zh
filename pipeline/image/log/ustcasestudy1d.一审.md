# ustcasestudy1d.jpg 一审日志

## 核对范围
- v2 更新图（v1: casestudy-ust1ca.jpg）。report.json 差异框 1 个 [865,1355,1544,1431]，hit_blocks [14]；自行对新旧原图做像素差（阈值 40），变化仅在 (876,1361)–(1532,1423)，即“Across each industry → In each industry”一句，无漏掉的细小数字改动。
- block 14 的 en 与新原图一致，zh 已同步改为“在每个行业中”；其余 15 个 block 的 en/zh 与 v1 渲染一致，未改部分的版式与 ref/ustcasestudy1d.v1.png 相同（仅有渲染环境造成的个别断行差异）。
- 完整性：标签胶囊、标题、成果表（含“days→天”）、引语、署名、背景/成效小标题及全部正文均已译；保留英文的仅为 UST 字标、大号数字、人名 Krishna Sudheendra 及产品/模型名，符合规则。
- 准确性：数字（2023、20,000、50–70%、4→2、Opus 4.8）无误；agent→智能体、physical AI→物理AI 与术语表及正文一致；AI 照原文译为 AI，符合约定 21。
- 版式：shrunk 0、overflow 0；遮罩未压线条/图标；字号层级与原图一致。

## 修改
- 无。

## 已查但未改
- block 14 第 2 行止于“在银行业领域，”后右侧留白｜经实测是“UST FinX”（NBSP 连接，约 125px）放不进该行剩余约 118px 的宽度所致，属正常换行；改成普通空格会把产品名拆成“UST / FinX”分在两行，效果更差，故保留原样｜非实质性，未改。
- 引语 block 7 右缘（x≈1595）比英文原文右缘（x≈1560）略宽｜仍在灰色底板内，v1 起即如此｜未改。

## 结论
修改 0 处（实质性 0 处）。spec 未改动，重新渲染结果与原 out/ustcasestudy1d.png 逐字节相同。
