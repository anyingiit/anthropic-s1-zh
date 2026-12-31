# lillycasestudy1e.jpg 更新日志（v1 = casestudy-lilly1ba.jpg）

## 差异核对
- 全图像素对比：差异只在 y≈1520–1920，即 hit_blocks 12、14、15；没有 orphan。
- 其余 13 个 block 的 en 已和最终版原图、OCR 逐一核对，都没有变化。

## 改动的块（3 个）
- In July 2025, Lilly rolled out…（block 12）｜en 中 “most – legal” 改为 “most—legal”（只改标点，译文和 bbox 不变）
- To support the company-wide rollout…（block 14）｜en 中 “helping Anthropic to test them” 改为 “helping Anthropic test them”，译文不变（本来就是“协助Anthropic进行测试”）；原文少了一行，bbox [872,1205,1582,1678] → [872,1205,1582,1642]
- In October 2026, Lilly began piloting…（block 15）｜文字没变，整体上移一行（约 36px），bbox [872,1704,1582,1922] → [872,1668,1582,1886]

## 新增：0 个　删除：0 个

## 复查
- 渲染结果：缩小 0、溢出 0。右栏两段放大检查过，没有残留英文笔画，遮罩也没盖到其他元素。

## 未解决问题：0
