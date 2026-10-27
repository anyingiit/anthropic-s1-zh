# 更新日志

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

## [未发布]

### 新增
- 建立仓库：原文 HTML 与图片存档（含 SHA256 校验；PDF 因超过 100MB 未入库）、`metadata.json` 元信息、`pipeline/build.sh` 一键重建脚本。
- 译文 HTML/MD 的图片路径改为引用 `../source/` 下的原图（译文内容不变）。

## [1.0.0] - 2026-10-26

基于原文 EDGAR 提交号 0001628280-26-067168（2026-10-26 递交的 S-1）。

### 新增
- 全文中文译文：4,036 个文本单元，分 52 批，每批经初译、一审、终审，另做全文术语一致性检查（17 处修正）。
- 41 张含文字的图片完成中文化（初译、一审、终审），HTML 版为可复制的叠加文字层，MD 版为渲染图。
- 术语表 v1.0.0（约 2,300 条）。

[未发布]: https://github.com/anyingiit/anthropic-s1-zh/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/anyingiit/anthropic-s1-zh/releases/tag/v1.0.0
