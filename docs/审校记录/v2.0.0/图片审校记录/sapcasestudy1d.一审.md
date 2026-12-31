# sapcasestudy1d.jpg 一审日志（v1: casestudy-sap1c.jpg → 424B4）

## 修改
无。（修改 0 处，实质性 0 处）

## 核对要点
1. **4 处英文改动逐一核对，中文均无需改**
   - 块8 “SAP is a global leader…”：“Enterprise - a new” → “Enterprise—a new”，只换标点。中文“（Autonomous Enterprise），即一种新的运营模式：”不受影响。
   - 块10 “SAP is advancing its vision…”：“model - such as Claude - to” → “model—such as Claude—to”，只换标点。中文“（例如Claude）”不受影响。
   - 块11 “Joule for Consultants is an agentic…”：“That time-savings” → “Those time-savings”，只是单复数，语义不变。中文“节省下来的时间”不受影响；同块数字“up to 1.5 hours per day”未变（中文“每天……节省最多1.5小时”）。
   - 块14 “SAP Joule for Consultants is built…”：“base - spanning … data - delivering” → 破折号；“SAP  Joule”删去多余空格。数字 25 million、12 terabytes、14% 都没变，中文“2,500万份”“12TB”“14%”正确。
2. **差异是否都在遮罩内**：自己独立做了 v1 原图与最终版原图的像素差异（阈值 40），共得 6 个区域，与 diff 的 6 个框一致，分别落在块8、块14（3 处）、块10、块11 的 bbox 内，都已被遮罩覆盖。框外的残差最大只有 30，分布零散，属于 JPEG 噪声，没有漏掉的细小数字改动。约定 21（AI 改写）在本图不涉及，原图中的 AI 没有改动。
3. **与 v1 渲染图对比**：spec 中 zh/bbox/样式与 v1 spec 完全相同。逐块对照 v1 渲染图和本次渲染图：17 个块的换行位置、行数完全一致。像素差异只是字形抗锯齿或字宽的亚像素差别（如块13 逗号处约 3px 的位移），没有新出现的孤字成行，也没有标点落在行首。重新渲染的结果与原 out 一致：shrunk 0，overflow 0。
4. 其余块文字与 v1 一致，v1 终审已核对过译文、术语和保留英文项，本次没有发现新问题。
