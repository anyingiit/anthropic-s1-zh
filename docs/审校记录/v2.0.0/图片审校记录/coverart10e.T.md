# coverart10e.jpg 初译日志

- 文本块：12（标题、收入走势、170亿美元/收入/2026年第三季度、商业化发布、模型上下文/协议、Enterprise方案、Claude Code正式发布、2023年3月、底部注释）。
- 保留英文未遮罩：Anthropic logo；曲线旁全部模型/产品名（Mythos/Fable/Opus/Sonnet/Haiku 各版本、Claude Duet、OSS Scanner、Claude for X 系列、Claude Marketplace、Model Hardware Standard、Claude Science、Claude Design、Claude Managed Agents、Claude Security、Claude Cowork、Claude 2/3/3.5 Sonnet/4、Claude.ai）；“Claude Enterprise plan”中的“Claude”一行。
- 译法：Model Context Protocol 按术语表译“模型上下文协议”；plan 按术语表译“方案”（Enterprise方案）；GA（general availability）译“正式发布”；$17.0B→170亿美元；Q3'26→2026年第三季度；注释日期按 GUIDE（截至2026年9月30日止三个月）。
- 难点：“协议”紧邻收入曲线，遮罩右下角曾切断曲线，已收紧 bbox 并将 pad 降为 2；“Model Context Protocol”拆两块以免矩形遮罩碰到曲线；“Claude Code正式发布”比原文长，bbox 向左扩展至 x=900（只覆盖网格背景）。
- 标签处于网格背景上，auto 遮罩为纯底色，会盖掉少量浅色网格线（原图标签本身也带底色块，影响很小）。
- 未解决问题：0。
