#!/usr/bin/env python3
"""生成 README 顶部的版型对照主图：英文原版与中文译版的每一页，一左一右配成一组，平铺成一张大图。

用法（在仓库根目录）：
  python3 pipeline/compare/make_poster.py
输出：
  docs/版型对照/版型对照-高清.jpg   高清原图，放大后看单页
  docs/版型对照/版型对照.jpg        README 用的缩小版

排法：把画面分成 COLS 列的格子，一组页面占一格，从左到右、从上到下按页码排；
FEATURES 里的页占 4×4 或 5×5 格，好让缩小后也看得出版型。每一页只出现一次，组下面的数字是页码
（从封面数起的第几页，不是页脚上印的页码）。

依赖：weasyprint、lxml、Pillow、fonttools、brotli（pip）；poppler-utils、Noto CJK 与 Liberation 字体（系统）。
  Debian/Ubuntu：apt-get install poppler-utils fonts-noto-cjk fonts-liberation
"""
import argparse, math, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from render_pages import ROOT, render

OUT = ROOT / "docs/版型对照"
COLS = 26                       # 每行多少格
WIDTH, README_WIDTH = 16000, 2400
FEATURES = {2: 5, 10: 4, 24: 5, 45: 4, 153: 5, 177: 4, 219: 5, 271: 4, 330: 4, 366: 5}   # 页码 → 占几格见方

BACK, CARD = "#22262d", "#343a44"                    # 底色、一组页面的衬底
EN_COLOR, ZH_COLOR, INK, DIM = "#8fb4e8", "#f0917a", "#f4f5f7", "#a4acb8"


def font(size, bold=False):
    """按像素高度取思源黑体。"""
    name = f"Noto Sans CJK SC:style={'Bold' if bold else 'Regular'}"
    path, index = subprocess.run(["fc-match", "-f", "%{file}|%{index}", name],
                                 capture_output=True, text=True, check=True).stdout.split("|")
    if "NotoSansCJK" not in path:
        sys.exit("缺少 Noto Sans CJK 字体（apt-get install fonts-noto-cjk）")
    return ImageFont.truetype(path, round(size), index=int(index))


def place(total, features, cols):
    """给每一页分配格子：{页码: (列, 行, 边长)}，以及总行数。

    大图先放：随机试很多种摆法（种子固定，结果可重复），取彼此离得最开、又离原来页码位置不太远的一种。
    小图再按页码依次填进剩下的格子。
    """
    rows = math.ceil((total + sum(s * s - 1 for s in features.values())) / cols)
    rng, best = random.Random(7), None
    for _ in range(40000):
        spots, score = {}, 1e9
        for page, size in features.items():
            row = min(max(round(page / total * rows - size / 2 + rng.uniform(-6, 6)), 0), rows - size)
            col = rng.randint(0, cols - size)
            x, y = col + size / 2, row + size / 2
            for c, r, s in spots.values():
                gap = max(abs(x - c - s / 2), abs(y - r - s / 2)) - (size + s) / 2
                score = min(score, gap)
                if gap < 1:
                    break
            else:
                drift = abs(y - page / total * rows)
                score = min(score, 8 - drift * .8)
                spots[page] = (col, row, size)
                continue
            break
        if len(spots) == len(features) and (best is None or score > best[0]):
            best = (score, spots)
    if best is None:
        sys.exit("大图放不下，请减少 FEATURES 或调整 COLS")
    spots = {}
    for size in set(features.values()):                   # 同样大小的，页码小的排在前面
        places = sorted((r, c) for c, r, s in best[1].values() if s == size)
        for page, (r, c) in zip(sorted(p for p, s in features.items() if s == size), places):
            spots[page] = (c, r, size)
    taken = {(c + i, r + j) for c, r, s in spots.values() for i in range(s) for j in range(s)}
    free = ((c, r) for r in range(rows) for c in range(cols) if (c, r) not in taken)
    for page in range(1, total + 1):
        if page not in spots:
            spots[page] = (*next(free), 1)
    return spots, rows


def draw_pair(canvas, folder, page, x, y, w, h, big):
    """在 (x, y) 处 w×h 的范围里画一组：左原版、右译版，上缘用颜色区分，下面写页码。"""
    draw = ImageDraw.Draw(canvas)
    pad, seam, bar = w * .035, w * .018, max(2, h * .012)
    draw.rounded_rectangle((x + pad * .4, y + pad * .4, x + w - pad * .4, y + h - pad * .4), pad * .6, CARD)
    page_w = (w - 2 * pad - seam) / 2
    page_h = page_w * 792 / 612
    top = y + pad + bar
    for i, (lang, color) in enumerate((("en", EN_COLOR), ("zh", ZH_COLOR))):
        left = x + pad + i * (page_w + seam)
        with Image.open(folder / lang / f"{page:03d}.png") as im:
            tile = ImageOps.contain(im.convert("RGB"), (round(page_w), round(page_h)), Image.LANCZOS)
        dx, dy = (page_w - tile.width) / 2, (page_h - tile.height) / 2     # 横向的页缩小后居中
        canvas.paste(tile, (round(left + dx), round(top + dy)))
        draw.rectangle((round(left + dx), round(top + dy - bar), round(left + dx) + tile.width - 1, round(top + dy) - 1), color)
    room = y + h - pad * .4 - top - page_h
    draw.text((x + w / 2, top + page_h + room / 2), f"第 {page} 页" if big else str(page), INK if big else DIM,
              font(room * (.5 if big else .72)), anchor="mm")


def draw_header(canvas, total, height):
    """顶部说明：左边标题，右边图例。"""
    draw, margin = ImageDraw.Draw(canvas), canvas.width * .008
    middle = height * .52
    draw.text((margin, middle), f"{total} 页逐页对照", INK, font(height * .5, True), anchor="lm")
    x, small = canvas.width - margin, font(height * .4)
    for text, color in (("右 中文译版（非官方）", ZH_COLOR), ("左 英文原版", EN_COLOR)):
        x -= draw.textlength(text, small)
        draw.text((x, middle), text, INK, small, anchor="lm")
        x -= height * .42
        draw.rounded_rectangle((x, middle - height * .13, x + height * .26, middle + height * .13), height * .05, color)
        x -= height * .5


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--pages-dir", type=Path, help="逐页截图放在这里，已有的话直接使用（默认用临时目录）")
    ap.add_argument("--width", type=int, default=WIDTH, help="高清图宽度（像素）")
    args = ap.parse_args()

    work = args.pages_dir or Path(tempfile.mkdtemp())
    if not (work / "zh").exists():
        # 小图按 2 倍过采样；大图按实际尺寸
        cell = args.width / COLS
        render(work, dpi=round(cell * .46 / 612 * 72 * 2 / 5) * 5)
        for size in sorted(set(FEATURES.values())):
            render(work, dpi=round(size * cell * .46 / 612 * 72), wanted=[p for p, s in FEATURES.items() if s == size])
    total = len(list((work / "zh").glob("*.png")))

    spots, rows = place(total, FEATURES, COLS)
    cell_w = args.width / COLS
    cell_h = cell_w * .752                                # 一组 = 两张 612×792 的页，加边距和页码
    header = round(args.width * .036)
    canvas = Image.new("RGB", (args.width, header + math.ceil(rows * cell_h + cell_w * .02)), BACK)
    draw_header(canvas, total, header)
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda item: draw_pair(canvas, work, item[0], item[1][0] * cell_w, header + item[1][1] * cell_h,
                                             item[1][2] * cell_w, item[1][2] * cell_h, item[1][2] > 1), spots.items()))

    args.out.mkdir(parents=True, exist_ok=True)
    canvas.save(args.out / "版型对照-高清.jpg", quality=80, optimize=True)
    small = canvas.resize((README_WIDTH, round(canvas.height * README_WIDTH / canvas.width)), Image.LANCZOS)
    small.save(args.out / "版型对照.jpg", quality=86, optimize=True, progressive=True)
    for name, im in (("版型对照-高清.jpg", canvas), ("版型对照.jpg", small)):
        print(f"{name}  {im.width}×{im.height}  {(args.out / name).stat().st_size / 1e6:.1f} MB")
    if not args.pages_dir:
        shutil.rmtree(work)


if __name__ == "__main__":
    main()
