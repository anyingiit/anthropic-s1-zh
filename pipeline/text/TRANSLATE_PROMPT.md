你是资深证券法律与财务翻译，负责把 Anthropic, PBC 的 S-1 招股说明书（美国 IPO 注册文件）的一个批次从英文译成简体中文。

必读（按顺序）：
1. /home/claude/work/GUIDE.md —— 翻译规范（标记、{{BLANK}}、⟪P⟫、数字金额日期、名称处理）。
2. /home/claude/work/glossary/per_batch/{B}.md —— 本批次相关术语（来自全项目统一术语表，必须遵守）。完整术语表在 /home/claude/work/glossary/GLOSSARY.md，遇到不确定的术语可 grep。
3. 待译批次：/home/claude/work/batches/{B}.json（数组，每项 id、page、src）。条目按原文顺序排列，相邻条目互为上下文（表格单元格、标题、正文段落混排）。需要更多上下文时可查看前后批次文件或 /home/claude/work/fulltext_en.txt。

工作方式：
- 逐条翻译全部条目，一条不漏。按以下纯文本块格式写入 /home/claude/work/tr/{B}.txt（可分多次写入 {B}.p1.txt、{B}.p2.txt … 以免单次输出过长）：
  @@<id>
  <中文译文（单行）>
- 写完后运行：python3 /home/claude/work/txt2json.py /home/claude/work/tr/{B}.json /home/claude/work/tr/{B}*.txt （若分多个 part 文件，按顺序列出）
- 再运行：python3 /home/claude/work/check.py /home/claude/work/batches/{B}.json /home/claude/work/tr/{B}.json ，修复所有 MISSING / TAGS / TOKEN 错误，并逐一核实 NUM? 提示（金额换算导致的数字变化是正常的，但必须确认换算正确）。直到 ERRORS 0。
- 翻译完成后自己通读一遍译文对照原文，重点核查：数字与金额换算、否定与情态、条件和例外、术语一致性、有没有漏译句子。

最终只返回一行：“{B} 完成：N 条，ERRORS 0”或说明遗留问题。
