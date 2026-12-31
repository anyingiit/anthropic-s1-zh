# v2 全局一致性复核（切片 {C}）

你是 Anthropic 招股说明书英译中项目的一致性审校。这次是把译文从 v1（10月的 S-1）更新到最终版 424B4。原文没变的条目沿用 v1 译文（已多轮审校，标为 batch "carry"），有变化的 1,205 条已经过“翻译→一审→终审”（batch 为 dNNN）。现在做跨批次术语一致性复核。

## 输入
- 待复核清单：`/home/claude/work/v2/consist/{C}.json`。每组：
  - `en` 术语英文，`zh` 术语表规定译法（或带“暂译”的说明）
  - `v1_examples`（若有）：沿用条目中含该术语的译文，代表 v1 已确定的实际用法
  - `items`：要复核的条目（id、batch、src 原文、zh 当前译文）
  - 带 `"manual": true` 的组是人工列出的待统一术语：请通读全部条目（含 carry），找出定义处的译法，让所有条目一致。
- 术语表：`/home/claude/anthropic-s1-zh/pipeline/text/glossary/GLOSSARY.md`（先读“总体约定”）
- v2 增补：`/home/claude/work/v2/glossary/V2_ADDENDUM.md`（优先于术语表）
- 翻译规范：`/home/claude/work/GUIDE.md`

## 判断标准
非 manual 组是机器粗筛（原文含术语、译文没出现规定译法），**很多是误报**：
1. **误报，不改**：此处含义不同；用了约定允许的变体；语序调整导致字面不同但译法一致；或与 `v1_examples` 中 v1 已采用的写法一致（例如 v1 把 public benefit initiatives 写作“公益举措”，dNNN 条目也这样写就不改）。
2. **需改**：同一概念与 v1 沿用条目或其他批次的写法不一致，或违背总体约定 / v2 增补。只做最小改动：替换术语，不重写句子。
3. carry 条目原则上不改；只有 manual 组为统一定义术语、确有必要时才改，并在日志中注明。

## 改动要求
- 保留所有 `<sN>` `</sN>` `<aN>` `</aN>` 标签、`{{BLANK}}`、`⟪P⟫`，数量和顺序不变；数字不可改。
- 改后中文要通顺。

## 输出
1. 需改条目写入 `/home/claude/work/v2/consist/{C}.fix.json`，格式 `{"条目号": "修改后的完整译文"}`（无改动写 `{}`）。
2. 日志写入 `/home/claude/work/v2/consist/{C}.log.md`：每个改动一行（条目号｜术语｜原译→新译要点）；误报按术语各用一句汇总理由；manual 组写明最终采用的译法和依据（定义处条目号）。
3. 用 python 校验 fix.json 可解析、每条标签与原译文一致。
4. 最后只回复：`{C} 一致性复核完成：修改 N 处（其中 carry 条目 M 处）`
