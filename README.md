# Anthropic, PBC S-1 招股说明书 · 中文译文（非官方）

Anthropic, PBC 于 2026-10-26 向美国证券交易委员会（SEC）递交的 Form S-1 注册声明（初步招股说明书）的简体中文译文，保留原版排版。

> **非官方译文**，仅供参考。如有出入，以 SEC EDGAR 上的英文原文为准。本译文由 AI 多代理流水线完成翻译与审校，未经人工逐句校对，不构成任何投资建议。

## 版本信息

| 项目 | 值 |
|---|---|
| 译文版本 | **v1.1.1**（2026-10-30；修正封面等处字体稍宽时的文字重叠，见 [CHANGELOG](CHANGELOG.md)） |
| 术语表版本 | v1.1.0（约 2,300 条） |
| 原文 | Form S-1，首次递交，SEC 申报日 2026-10-26 |
| EDGAR 提交号 | 0001628280-26-067168（CIK 2130357） |
| 原文地址 | <https://www.sec.gov/Archives/edgar/data/2130357/000162828026067168/anthropicpbc-sx1.htm> |
| 原文采集时间 | 2026-10-26 16:16 UTC（推断，见下） |

机器可读的元信息见 [`metadata.json`](metadata.json)，版本变化见 [`CHANGELOG.md`](CHANGELOG.md)。

**关于采集时间**：原文是在维护者的 Mac 上用浏览器整页另存的，各文件修改时间为 2026-10-26 16:11:47–16:16:16 UTC（图片先落盘，HTML 最后），据此记为采集时间。保存时“沉浸式翻译”浏览器扩展处于激活状态，原文 HTML 中带有其注入的样式与属性，流水线会先清除。

## 目录结构

```
source/        原文存档（只读）：HTML、图片资源 _files/、SHA256SUMS（PDF 太大未入库，压缩版见下）
translation/   发布版译文
  Anthropic S-1 中文译文.html   与原文版式一致的译文（文字可复制，图片上叠加中文文字层）
  Anthropic S-1 中文译文.md     Markdown 版
  图片中文版/                    41 张含文字图片的中文渲染图（MD 版引用）
  术语表.md                      全项目统一术语
docs/审校记录/  文本 rev1/rev2/一致性检查记录与逐图审校记录
docs/v1.1.0/    v1.1.0 外部审校问题清单及逐条处理结果
pipeline/      重建译文所需的全部脚本、提示词与中间数据（见 pipeline/README.md）
```

## 阅读

- 版式版：用浏览器打开 `translation/Anthropic S-1 中文译文.html`。它引用 `../source/` 下的原图，请保持仓库目录结构不变。
- 纯文本版：`translation/Anthropic S-1 中文译文.md`。

## 获取

原文版面参考 PDF 的压缩版（13.7MB，289 页）作为 [v1.0.0 Release](https://github.com/anyingiit/anthropic-s1-zh/releases/tag/v1.0.0) 附件提供：[下载](https://github.com/anyingiit/anthropic-s1-zh/releases/download/v1.0.0/anthropic-s1-source-0001628280-26-067168.pdf)。169MB 原件超过 GitHub 上限，留在维护者本机，校验和见 `metadata.json`。

```bash
git clone https://github.com/anyingiit/anthropic-s1-zh.git
```

仓库约 300MB，全部为普通 Git 文件，没有使用 Git LFS（本项目的云端环境访问不到 LFS 的存储地址，用 LFS 会导致后续维护时取不到文件）。

## 维护与发版

1. 修改译文：编辑 `pipeline/text/rev2/bNNN.json`（终审稿，优先级最高）或在 `pipeline/text/consist/` 增加 `cNN.fix.json`（批量替换可仿照 `pipeline/text/fixes/` 写规则生成）；不属于翻译单元的文字与版式问题在 `pipeline/text/postfix.py`、`pipeline/text/fix_layout.py` 中处理；术语改 `pipeline/text/glossary/GLOSSARY.md`。
2. 运行 `pipeline/build.sh` 重建 `translation/`，用 `git diff`（看 MD 的变化）检查。
3. 按语义化版本递增版本号，同时更新 `metadata.json`（版本、日期、sha256）与 `CHANGELOG.md`，打 tag `vX.Y.Z`。
   - 修订：错译、措辞、格式修正 → PATCH（1.0.1）
   - 术语表的系统性调整、新增章节译文 → MINOR（1.1.0）
   - 原文更新（S-1/A 修订稿等，提交号变化）→ MAJOR（2.0.0），并在 `source/` 存入新原文、记录其采集时间
