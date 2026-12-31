# Anthropic, PBC 招股说明书 · 中文译文（非官方）

[![英文原版与中文译版 429 页逐页对照：每组左边是原版，右边是译版，版型一致](docs/版型对照/版型对照.jpg)](docs/版型对照/版型对照-高清.jpg?raw=true)

全书 429 页，逐页保持原版版型。左为英文原版，右为中文译版；点图看高清大图（16000×11695，约 26MB）。

Anthropic, PBC 首次公开发行最终版招股说明书（Form 424B4，2026-11-19 向美国证券交易委员会（SEC）提交）的简体中文译文，保留原版排版。

> **非官方译文**，仅供参考。如有出入，以 SEC EDGAR 上的英文原文为准。本译文由 AI 多代理流水线完成翻译与审校，未经人工逐句校对，不构成任何投资建议。

## 版本信息

| 项目 | 值 |
|---|---|
| 译文版本 | **v2.0.1**（2026-12-31；只改版式，放宽正文行距，译文文字与 v2.0.0 相同，见 [CHANGELOG](CHANGELOG.md)） |
| 术语表版本 | v2.0.0（约 2,330 条） |
| 原文 | Form 424B4（依据第 424(b)(4) 条规则提交的最终招股说明书），招股说明书日期 2026-11-18，SEC 申报日 2026-11-19 |
| EDGAR 提交号 | 0001628280-26-074944（CIK 2130357） |
| 原文地址 | <https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm> |
| 原文采集时间 | 2026-12-30 18:09 UTC（从 EDGAR 直接下载） |
| 以前的版本 | v2.0.0（2026-12-30，同一原文）；v1.1.1，基于 2026-10-26 的 S-1 初稿（提交号 0001628280-26-067168），原文存档在 `source/archive/` |

机器可读的元信息见 [`metadata.json`](metadata.json)，版本变化见 [`CHANGELOG.md`](CHANGELOG.md)。

**关于原文副本**：EDGAR 上的 `anthropicpbc-424b4.htm` 外面包着一层 SGML 提交格式，图片与网页放在同一目录。`pipeline/text/prep_edgar.py` 去掉这层外壳和 EDGAR 的统计脚本，把图片地址改成同名 `_files/` 目录，得到 `source/` 里能直接用浏览器打开的副本；文字一字未改，图片与 EDGAR 逐字节相同。下载文件的校验和记在 `source/SHA256SUMS` 末行。

## 目录结构

```
source/        原文存档（只读）：424B4 的 HTML、图片资源 _files/、SHA256SUMS
  archive/S-1 2026-10-26/        v1 所据 S-1 初稿的原文存档（PDF 太大未入库，压缩版见下）
translation/   发布版译文（文件名沿用 v1，以免已有链接失效）
  Anthropic S-1 中文译文.html   与原文版式一致的译文（文字可复制，图片上叠加中文文字层）
  Anthropic S-1 中文译文.md     Markdown 版
  图片中文版/                    43 张含文字图片的中文渲染图（MD 版引用）
  术语表.md                      全项目统一术语
docs/审校记录/  文本 rev1/rev2/一致性检查记录与逐图审校记录（v1 在 审校记录/、图片审校记录/，v2.0.0 在 v2.0.0/）
docs/v1.1.0/    v1.1.0 外部审校问题清单及逐条处理结果
docs/版型对照/  上面的逐页对照图：缩小版与高清版，由 pipeline/compare/ 生成
pipeline/      重建译文所需的全部脚本、提示词与中间数据（v1 数据在各 v1/ 子目录，见 pipeline/README.md）
```

## 在线阅读与下载（v2.0.1）

不想克隆仓库的话，直接用下面的链接：

| 形式 | 链接 | 说明 |
|---|---|---|
| 在线阅读 | <https://douseful.eu.org/translations/anthropic-s1/> | 分章阅读，可在重排版和原版版式之间切换；页面顶部的版本条可切换到历史版本 |
| 完整 HTML（19.0 MB） | [anthropic-s1-zh-unofficial-v2.0.1.html](https://douseful.eu.org/translations/anthropic-s1/v2.0.1/files/anthropic-s1-zh-unofficial-v2.0.1.html) | 原版版式，单个文件，图片内嵌，下载后可离线打开 |
| PDF（15.1 MB，431 页） | [anthropic-s1-zh-unofficial-v2.0.1.pdf](https://douseful.eu.org/translations/anthropic-s1/v2.0.1/files/anthropic-s1-zh-unofficial-v2.0.1.pdf) | 与原文 429 页逐页对应，首尾各加 1 页标题页和译者声明，带章节书签 |

SHA-256：HTML `35ccbb107ec11dee4fab2e870874c76b4caecc60d4f236c7b0400a88679d78ad`，PDF `50603b1196a6fe995bc801375a4d9302fbd3bae58f244f38d3d87bd1fa7f9b44`。

## 在仓库里阅读

- 版式版：克隆仓库后用浏览器打开 `translation/Anthropic S-1 中文译文.html`。它引用 `../source/` 下的原图，请保持仓库目录结构不变（在 GitHub 网页上点开只会看到源代码）。
- 纯文本版：`translation/Anthropic S-1 中文译文.md`，可在 GitHub 网页上直接阅读。

> 文件名里的“S-1”是 v1 留下的，为了不让已有链接失效没有改名；文件内容是 **v2.0.1，依据 424B4 最终版**（封面写明 Form 424B4、每股发行价 83.00 美元，共 429 页）。

## 获取

```bash
git clone https://github.com/anyingiit/anthropic-s1-zh.git
```

424B4 原文没有另存 PDF。[v1.0.0 Release](https://github.com/anyingiit/anthropic-s1-zh/releases/tag/v1.0.0) 的附件 `anthropic-s1-source-0001628280-26-067168.pdf` 是 **v1 所据 S-1 初稿的英文原文**版面参考（压缩版 13.7MB，289 页），不是译文，也不是最新原文；169MB 原件超过 GitHub 上限，留在维护者本机，校验和见 `metadata.json`。

仓库约 300MB，全部为普通 Git 文件，没有使用 Git LFS（本项目的云端环境访问不到 LFS 的存储地址，用 LFS 会导致后续维护时取不到文件）。

## 维护与发版

1. 修改译文：编辑 `pipeline/text/v2/rev2/dNNN.json`（终审稿，优先级最高）或在 `pipeline/text/v2/consist/` 增加 `vNN.fix.json`（覆盖前面所有来源；批量替换可仿照 `pipeline/text/v1/fixes/` 写规则生成）；不属于翻译单元的文字与版式问题在 `pipeline/text/postfix.py`、`pipeline/text/fix_layout.py` 中处理；术语改 `pipeline/text/glossary/GLOSSARY.md`。
2. 运行 `pipeline/build.sh` 重建 `translation/`，用 `git diff`（看 MD 的变化）检查。
3. 按语义化版本递增版本号，同时更新 `metadata.json`（版本、日期、sha256）与 `CHANGELOG.md`，打 tag `vX.Y.Z`。
   - 修订：错译、措辞、格式修正 → PATCH（1.0.1）
   - 术语表的系统性调整、新增章节译文 → MINOR（1.1.0）
   - 原文更新（提交号变化）→ MAJOR（如 2.0.0），旧原文移入 `source/archive/`，在 `source/` 存入新原文、记录其采集时间
