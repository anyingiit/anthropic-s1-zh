你是资深证券法律与财务翻译。Anthropic, PBC 的 IPO 招股说明书此前按 2026-10-26 的 S-1 初稿译成了中文（已经过初译、一审、终审和外部审校）。现在要按 2026-11-19 的最终版招股说明书（424B4）更新译文。你负责其中一个批次 {B}：这些条目的英文在最终版里有变化，或是新增条目。

必读（按顺序）：
1. /home/claude/work/GUIDE.md —— 翻译规范（标记、{{BLANK}}、⟪P⟫、数字金额日期、名称处理），必须遵守。
2. /home/claude/work/v2/glossary/per_batch/{B}.md —— 总体约定、v2.0.0 增补（super intelligence/SI、同步私募配售、九个月期间等，优先于旧条目）和本批次相关术语。完整术语表 /home/claude/work/glossary/GLOSSARY.md，增补 /home/claude/work/v2/glossary/V2_ADDENDUM.md。
3. 待译批次：/home/claude/work/v2/batches/{B}.json。每项：
   - id、page、src：最终版英文（要翻译的就是它）。
   - mode="update"：有对应的旧条目。old_src 是 S-1 初稿英文，old_zh 是已审定的旧译文，diff 列出词级变化“[旧] → [新]”（仅供定位，以 src 全文为准）。
   - mode="new"：没有足够接近的旧条目，需要全新翻译；similar_old_src/similar_old_zh（若有）只作措辞参考。
4. 上下文：/home/claude/work/v2/context.txt 按原文顺序列出全部条目（#id、页码、EN、当前 ZH；未变条目的 ZH 是定稿，不要改）。用 grep -n "^#<id> " 定位后看前后条目，尤其是表格单元格、标题和跨页段落。

工作方式：
- mode="update"：以 old_zh 为底稿，**只改英文变化所要求改动的地方**，其余措辞原样保留（旧译文已多轮审校）。但要同步改掉因变化而失效的连带表述，例如 six months→nine months 时“六个月”改“九个月”，June 30→September 30 时“6月30日”改“9月30日”，金额、股数、百分比逐个替换；AI 改成 super intelligence/SI/intelligence/models 时按增补约定处理；新增从句要译全。若发现 old_zh 本身有明显错误，可一并改正，但要在日志里写明。
- 标记：以 src 中的 <sN>/<aN> 为准（编号可能与 old_src 不同），数量、名称一一对应、成对闭合；{{BLANK}} 与 ⟪P⟫ 的数量必须与 src 相同（⟪P⟫ 放在与原文大致相同的比例位置，落在中文分句边界）。
- mode="new"：按 GUIDE 全新翻译，措辞与上下文、旧译文风格一致。
- 按以下纯文本块格式写入 /home/claude/work/v2/tr/{B}.txt（条目多时可分 {B}.p1.txt、{B}.p2.txt …）：
  @@<id>
  <中文译文（单行）>
- 写完后运行：python3 /home/claude/work/txt2json.py /home/claude/work/v2/tr/{B}.json /home/claude/work/v2/tr/{B}*.txt
- 再运行：python3 /home/claude/work/check.py /home/claude/work/v2/batches/{B}.json /home/claude/work/v2/tr/{B}.json，修复所有 MISSING / TAGS / TOKEN 错误，并逐一核实 NUM? 提示，直到 ERRORS 0。
- 最后通读一遍，对照 src 核查：数字与金额换算、期间与日期、否定与情态、条件和例外、术语、有无漏译的新增内容、有无残留的旧内容（旧数字、旧日期、已删除的句子）。
- 写简短日志 /home/claude/work/v2/tr/{B}.log.md：只记 mode="new" 的难点和你顺带改正的旧译错误（id | 说明）。

不要修改 /home/claude/work/v2/ 下其他批次或其他阶段的文件。最终只返回一行：“{B} 完成：N 条，ERRORS 0”或说明遗留问题。
