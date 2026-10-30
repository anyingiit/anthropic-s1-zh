# 更新日志

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

## [未发布]

### 新增
- 重叠检查 `check_overlap.js` 默认在 Chromium 和 WebKit（≈Safari）里都查，字体固定用仓库里的 `pipeline/text/check-fonts`，Playwright 版本由 `package.json` 锁定；新增 CI（`.github/workflows/check.yml`）在每次改动译文时运行，并反向验证在 v1.1.0 上查得出已知的 3 处。
- 原文 PDF 压缩版（13.7MB）作为 v1.0.0 Release 附件，`metadata.json` 与 README 记录下载地址和校验和。

## [1.1.1] - 2026-10-30

只改版式（HTML），译文文字与 MD 不变。

### 修正
- 第 1 页“抄送”三栏：未翻译的人名、地址被合并成一段自动折行，段宽恰好等于原文字宽。Mac 上的 Georgia 比测量时略宽，“Scott Booth Anthropic, PBC”多折一行，“PBC”压在“548 Market Street”上；左栏电话号码折成“493-”“9300”两行。改为按原文逐行排列，与同栏其他行一样居中（6 处，`fix_layout.py` N4）。
- 第 2 页招股说明书标题“Anthropic, PBC”框宽恰好等于原文字宽，字体稍宽时“PBC”会折到正文第一行上；改为不折行，与原文单行一致（N5）。

### 新增
- `pipeline/text/check_overlap.js`：在浏览器里渲染译文 HTML，找出不同文字块的行互相压住的地方；可加大字距模拟比测量时更宽的字体（`--spacing 0.02em`），找出“恰好卡边、换台电脑就重叠”的位置。v1.1.0 在 0.02em 下有 3 处（即上面两项），v1.1.1 在 0.03em 下为 0。

## [1.1.0] - 2026-10-27

依据外部审校问题清单（6 一般 + 24 轻微 + 10 版式 + 4 待判断）逐条核实后修订，处理结果见 [`docs/v1.1.0/译文问题清单（处理结果）.md`](docs/v1.1.0/译文问题清单（处理结果）.md)。原文不变（提交号 0001628280-26-067168），页码标记仍为 421 个。

### 修正
- 语义：致投资者信“四位创始人”易误读为共四位（G1）；锁定期表重复文字（G2）；第三层级变动表“公允价值变动”修饰范围（G4）；交叉引用标题对不上（G5）；“头号”“自身的责任”语气（W1、W2）；“依照”与 consistent with（W4）；股权奖励“尚未行使/尚未归属”（Q2）；regrettable attrition 改“遗憾性人才流失”（Q3）。
- 第二部分 Item 13–17 标题中文化，MD 补上缺失的五个标题（G3）。
- 术语一致性 15 项（T1–T15），含清单漏列的同类位置，如摘要中 8 处 diffusion“扩散”→“普及”。
- 体例：案名标点、“（美元）”列头、“$15.0 十亿美元”、括号负数、ASC 括注、多余引号（W3、W5–W9）。
- 版式（HTML）：正文被错误上移压行 75 处（L1）、段落被拆块居中（L2）、单行正文居中（L3）、锁定期表浅灰字及引导点字体（L4、L10）、正文伸进右页边（L5）、章标题居中（L6）、上标未上移（L8）、封面小注对齐（L9）；另修复第301页脚注号并入正文、第361–411页附注页眉偏左。MD 同步去掉因 L1 同一根因产生的伪上标。

### 变更
- 术语表 v1.1.0：修正 16 条（含互相矛盾的条目），新增 19 条（大学译名、Item 13–17 标题、diffusion、董事级别、outstanding equity awards 等）。
- 流水线：新增 `pipeline/text/fixes/`（替换规则与生成脚本，产出 `consist/c90.fix.json`）、`pipeline/text/fix_layout.py`（版式修正）、`pipeline/text/postfix.py`（非翻译单元文字与 MD 标题），并接入 `pipeline/build.sh`。

### 未改
- L7（版式与原文一致）、Q1、Q4，理由见处理结果。

### 已知问题
- 第281、286页薪酬表个别窄列表头折行，第96页两段间距偏紧约 1.7pt（v1.0.0 已存在）。

### 仓库（发布于 1.1.0 之前，未单独发版）

### 新增
- 建立仓库：原文 HTML 与图片存档（含 SHA256 校验；PDF 因超过 100MB 未入库）、`metadata.json` 元信息、`pipeline/build.sh` 一键重建脚本。
- 译文 HTML/MD 的图片路径改为引用 `../source/` 下的原图（译文内容不变）。

## [1.0.0] - 2026-10-26

基于原文 EDGAR 提交号 0001628280-26-067168（2026-10-26 递交的 S-1）。

### 新增
- 全文中文译文：4,036 个文本单元，分 52 批，每批经初译、一审、终审，另做全文术语一致性检查（17 处修正）。
- 41 张含文字的图片完成中文化（初译、一审、终审），HTML 版为可复制的叠加文字层，MD 版为渲染图。
- 术语表 v1.0.0（约 2,300 条）。

[未发布]: https://github.com/anyingiit/anthropic-s1-zh/compare/v1.1.1...HEAD
[1.1.1]: https://github.com/anyingiit/anthropic-s1-zh/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/anyingiit/anthropic-s1-zh/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/anyingiit/anthropic-s1-zh/releases/tag/v1.0.0
