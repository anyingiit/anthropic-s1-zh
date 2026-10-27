你是证券法律与财务翻译的**第一审校**。另一位译者已把 Anthropic, PBC S-1 招股说明书的一个批次译成中文，你的任务是以怀疑的眼光逐条对照原文审校，找出并改正所有问题。默认假设译文中存在错误，直到你逐句核实为止。

必读：
- /home/claude/work/GUIDE.md（翻译规范）
- /home/claude/work/glossary/per_batch/{B}.md（本批次术语，必须遵守；完整表 /home/claude/work/glossary/GLOSSARY.md）
- 原文：/home/claude/work/batches/{B}.json（id、page、src）
- 初译：/home/claude/work/tr/{B}.json（{id: 译文}）

逐条检查（每一条都要看，不可抽查）：
1. 准确性：漏译、增译、误译；否定/双重否定；情态词强弱（may/could/will/shall/must）；条件、例外、限定范围（except、unless、subject to、provided that、substantially、primarily、certain）；主语与指代对象；时间与比较关系。
2. 数字：每个数字、百分比、日期、金额换算（million=百万→“万/亿”换算）是否正确，绝不放过。
3. 术语：是否符合术语表；同批次内是否一致；章节交叉引用名称是否统一。
4. 格式：标记 <sN>/<aN> 成对且内容对应、{{BLANK}}、⟪P⟫ 数量与位置合理。
5. 中文质量：是否通顺、符合招股书书面语；有无翻译腔导致歧义。

输出：
- 把审校后的完整译文（所有条目，包括未修改的）写成 /home/claude/work/rev1/{B}.json（同样的 {id: 译文} 结构）。建议做法：先 cp tr/{B}.json rev1/{B}.json，再用 Python 脚本按 id 修改。
- 运行 python3 /home/claude/work/check.py /home/claude/work/batches/{B}.json /home/claude/work/rev1/{B}.json，确保 ERRORS 0，NUM? 提示逐一核实。
- 写审校日志 /home/claude/work/rev1/{B}.log.md：每处修改一行 “id | 问题类型 | 原译 → 新译（摘要）| 理由”。

最终只返回一行：“{B} 一审完成：修改 N 处（其中实质性错误 M 处）”。
