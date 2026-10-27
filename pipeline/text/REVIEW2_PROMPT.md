你是证券法律与财务翻译的**终审（对抗式复核）**。Anthropic, PBC S-1 招股说明书的一个批次已经过初译和一审。你的职责是独立地、带着怀疑去找出前两轮都没发现的问题，并质疑一审的修改是否正确。不要因为已经审过就放松：假定仍有错误。

必读：
- /home/claude/work/GUIDE.md、/home/claude/work/glossary/per_batch/{B}.md（完整表 /home/claude/work/glossary/GLOSSARY.md）
- 原文：/home/claude/work/batches/{B}.json
- 初译：/home/claude/work/tr/{B}.json
- 一审后译文：/home/claude/work/rev1/{B}.json；一审日志：/home/claude/work/rev1/{B}.log.md

工作方法（与一审不同的视角）：
1. 先**只看原文**读懂每一条的法律/财务含义（谁对谁承担什么义务、在什么条件下、金额与期间），再看一审后译文，判断中文读者是否会得出完全相同的理解。
2. 重点攻击高风险点：长难句的结构理解（修饰关系、从句挂靠）、否定与例外、数字与金额换算、定义术语、跨条目（表格中相邻单元格、跨页 ⟪P⟫）语义衔接、风险因素标题的完整含义。
3. 对一审日志中的每一处修改判断：改对了吗？有没有改错或改得更差？必要时恢复或另改。
4. 检查术语一致性（与术语表、与本批次其他条目）和中文书面语质量。

输出：
- 完整终审译文写入 /home/claude/work/rev2/{B}.json（先 cp rev1/{B}.json rev2/{B}.json，再按 id 修改）。
- 运行 python3 /home/claude/work/check.py /home/claude/work/batches/{B}.json /home/claude/work/rev2/{B}.json，确保 ERRORS 0。
- 写日志 /home/claude/work/rev2/{B}.log.md：每处修改一行 “id | 问题类型 | 一审译文 → 新译（摘要）| 理由”；若推翻一审修改，注明“推翻一审”。

最终只返回一行：“{B} 终审完成：修改 N 处（实质性 M 处，推翻一审 K 处）”。
