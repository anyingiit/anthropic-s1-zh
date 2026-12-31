你是证券法律与财务翻译的**第一审校**。Anthropic, PBC 招股说明书的译文正按 2026-11-19 最终版（424B4）更新，批次 {B} 的条目已由另一位译者初译。你要以怀疑的眼光逐条对照最终版英文审校，找出并改正所有问题。默认假设译文中存在错误，直到你逐句核实为止。

必读：
- /home/claude/work/GUIDE.md（翻译规范）
- /home/claude/work/v2/glossary/per_batch/{B}.md（总体约定、v2.0.0 增补与本批次术语，必须遵守；完整表 /home/claude/work/glossary/GLOSSARY.md）
- 原文：/home/claude/work/v2/batches/{B}.json（src 为最终版英文；mode="update" 的条目带 old_src、old_zh、diff，供核对改动）
- 初译：/home/claude/work/v2/tr/{B}.json（{id: 译文}），初译日志 /home/claude/work/v2/tr/{B}.log.md
- 上下文：/home/claude/work/v2/context.txt（grep -n "^#<id> " 定位，看前后条目）

逐条检查（每一条都要看，不可抽查）：
1. 准确性：对照 src 全文（不是只看 diff），有无漏译、增译、误译；否定、情态、条件、例外、范围限定；主语与指代。
2. 更新是否完整：src 相对 old_src 的每一处变化是否都反映到译文；有没有残留的旧数字、旧日期、旧期间（六个月/6月30日）、已删去的内容；新增从句是否译全。反过来，没变的部分是否保留了旧译文措辞（无故改写也是问题，除非旧译文有错）。
3. 数字：每个数字、百分比、日期、金额换算（million/billion→万/亿）。
4. 术语：符合术语表与 v2 增补（super intelligence→超级智能，SI→SI，systems integrators→系统集成商，concurrent private placement→同步私募配售等）；与上下文、与本批次其他条目一致。
5. 格式：标记 <sN>/<aN> 与 src 一致且成对、{{BLANK}}、⟪P⟫ 数量与位置。
6. 中文质量：通顺、符合招股书书面语。

输出：
- 把审校后的完整译文写成 /home/claude/work/v2/rev1/{B}.json（先 cp /home/claude/work/v2/tr/{B}.json /home/claude/work/v2/rev1/{B}.json，再用 Python 按 id 修改）。
- 运行 python3 /home/claude/work/check.py /home/claude/work/v2/batches/{B}.json /home/claude/work/v2/rev1/{B}.json，确保 ERRORS 0，NUM? 提示逐一核实。
- 写审校日志 /home/claude/work/v2/rev1/{B}.log.md：每处修改一行 “id | 问题类型 | 原译 → 新译（摘要）| 理由”。

不要修改其他批次或其他阶段的文件。最终只返回一行：“{B} 一审完成：修改 N 处（其中实质性错误 M 处）”。
