#!/usr/bin/env bash
# 从原文 + 译文数据重建 translation/ 下的 HTML、MD 与图片中文版。
# 用法：pipeline/build.sh [--images]
#   --images：同时用 image/out/*.png 重新导出 translation/图片中文版/*.jpg（JPEG 重编码会让文件字节变化，故默认不导出）。
#   v2.0.0 起原文为 424B4 最终版（source/Anthropic, PBC - 424B4.html，由 text/prep_edgar.py 从 EDGAR 原件生成）。
#   清洗 source/ 原文 → 切分 → 合并 tr/rev1/rev2/consist 译文 → 排版 → 叠加图片中文层 → 版式与定点修正。
#   measure.json（原文每段文字的版面测量）使用存档；如需重新测量：
#   node text/measure.js clean.html data/measure.json（需 playwright + Chromium）。
# 依赖：python3, lxml, Pillow
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
P="$ROOT/pipeline"; OUT="$ROOT/translation"
W="$(mktemp -d)"; trap 'rm -rf "$W"' EXIT
cp -r "$P"/text/. "$W"/; cp "$P"/data/*.json "$W"/
mkdir -p "$W/img"; cp -r "$P/image/spec" "$P/image/fit" "$P/image/out" "$W/img/"
cp "$P/image/integrate_img.py" "$W/"
SRC="$ROOT/source/Anthropic, PBC - 424B4.html"
cd "$W"
python3 clean.py "$SRC"
python3 segment.py >/dev/null
python3 build_src.py >/dev/null
for f in strings units units_raw; do cmp -s "$f.json" "$P/data/$f.json" || echo "注意：$f.json 与 pipeline/data 存档不同（原文或切分逻辑有变，需检查批次与译文的对应）"; done
python3 merge.py zh_map.json
python3 rebuild.py zh_map.json text.html
python3 build_md.py zh_map.json text.md
mkdir -p final
python3 integrate_img.py text.html img.html text.md "final/Anthropic S-1 中文译文.md"
# 版式修正（L1–L10 等，见 text/fix_layout.py）与定点修正（见 text/postfix.py）
mv "final/Anthropic S-1 中文译文.md" img.md
python3 fix_layout.py img.html layout.html --src "$SRC" --no-g2-text --md img.md layout.md --log layout_changes.tsv
python3 postfix.py layout.html postfix.html layout.md postfix.md
# 放宽行距（见 text/line_spacing.py）：放在版式修正之后，因为要按定稿的文字算行数
python3 line_spacing.py postfix.html spacing.html --log line_spacing.tsv
# 开头加译者声明（见 text/notice.py）：不在任何一页里面，不影响版式
python3 notice.py "$ROOT/metadata.json" spacing.html "final/Anthropic S-1 中文译文.html" postfix.md "final/Anthropic S-1 中文译文.md"
cp "final/Anthropic S-1 中文译文.html" "final/Anthropic S-1 中文译文.md" "$OUT"/
if [[ "${1:-}" == "--images" ]]; then
  mkdir -p "$OUT/图片中文版"; cp final/图片中文版/*.jpg "$OUT/图片中文版/"
fi
cp glossary/GLOSSARY.md "$OUT/术语表.md"
echo "已重建到 $OUT（用 git diff 查看变化）"
