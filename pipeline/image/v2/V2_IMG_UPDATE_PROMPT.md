# 图片译文更新任务：{N}

招股说明书从 10 月的 S-1 更新到最终版 424B4。图片 `{N}` 在 v1 中已有经过三道审校的中文原位替换，但最终版的原图有改动（数字、措辞、新增数据列等）。你的任务是把这张图的中文替换更新到最终版：**只改有变化的地方，其余照搬 v1。**

替换方法：用色块遮住英文，再在原位叠加中文。规格字段、渲染器、翻译要求的完整说明见 `/home/claude/work/v2/img/V2_IMG_NEW_PROMPT.md`（先读它，其中“规格格式”“翻译要求”两节同样适用）。

## 文件
- 最终版原图：`/home/claude/work/v2/img/src/{N}`（坐标一律以这张图的像素为准）
- v1 原图：`/home/claude/work/v2/img/ref/{stem}.v1src.jpg`；v1 渲染结果：`ref/{stem}.v1.png`
- 差异标注：`/home/claude/work/v2/img/diff/{N}`（红框为新旧原图像素差异较大的区域，供定位，不一定完整）
- 差异摘要：`/home/claude/work/v2/img/report.json` 中 `v2 == "{N}"` 的条目：`boxes` 为差异框，`hit_blocks` 为与差异框重叠的 v1 block 下标，`orphan` 为没被任何 block 覆盖的差异框（可能是新增文字）
- 最终版 OCR：`/home/claude/work/v2/img/ocr_v2.json` 中 `["{N}"]`
- 当前规格（已从 v1 复制过来）：`/home/claude/work/v2/img/spec/{stem}.json`
- 术语表、v2 增补、正文译文、GUIDE 同 V2_IMG_NEW_PROMPT.md。尤其注意 v2 增补的总体约定 21–24（super intelligence/SI、systems integrators、同步私募配售、九个月/9月30日）。

## 步骤
1. 对照新旧原图和差异标注，逐个确认 `hit_blocks` 与 `orphan`：哪些英文变了、哪些是新增、哪些被删除、哪些只是位置挪动。注意差异框可能漏掉细小改动（如一个数字），所以要把每个 block 的 `en` 与最终版原图（结合 OCR）逐一核对一遍。
2. 修改 spec：更新变了的 block 的 `en`/`zh`/`bbox`/样式；为新增文字加 block；删除已不存在的文字对应的 block；位置挪动的更新 bbox。没变的 block 一字不改。图表类图片如果版式整体重排（例如新增一列数据），按最终版原图重新定位所有 block，译法沿用 v1。
3. 渲染：`cd /home/claude/work/v2/img && PLAYWRIGHT_BROWSERS_PATH=/home/claude/pw-browsers NODE_PATH=/opt/node-tools/node_modules node render_img.js {N}`。Read `out/{stem}.png`，与最终版原图逐区域对照（必要时用 PIL 裁剪放大）：无漏译、无残留英文笔画、遮罩不盖住线条图标、字号层级与 v1 一致、无溢出。至少复查 2 轮。
4. 校验 spec 是合法 JSON。
5. 写日志 `/home/claude/work/v2/img/log/{stem}.T.md`：逐条列出改动（block 英文前几个词｜旧→新），以及未解决问题。
6. 最后只回复一行：`{N} 图片更新完成：改 N 个块、新增 N 个、删除 N 个，未解决问题 N 个`
