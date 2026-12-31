#!/usr/bin/env python3
"""把原文和译文 HTML 逐页渲染成图片。

输入：两份 HTML（页面都是固定尺寸的 <div>，纵向 612×792pt、横向 792×612pt）。
输出：<输出目录>/en/001.png … 和 <输出目录>/zh/001.png …，同号即同一页。
页数、每页的方向只要有一处对不上就报错退出，不会硬拼。

工具：WeasyPrint（HTML → PDF，不需要浏览器）、pdftoppm（PDF → PNG，来自 poppler-utils）。
"""
import argparse, logging, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from typeset import typeset_page

ROOT = Path(__file__).resolve().parents[2]
SRC_HTML = ROOT / "source/Anthropic, PBC - 424B4.html"
ZH_HTML = ROOT / "translation/Anthropic S-1 中文译文.html"
FONTS = ROOT / "pipeline/text/fonts"

# 页面容器的开头。两份 HTML 用的是同一种写法，译文只替换了容器里面的文字。
PAGE_START = re.compile(
    r'<div style="--justify:justify;--position:absolute;[^"]*?'
    r'height:(\d+)pt;[^"]*?width:(\d+)pt">')

CHUNK = 20        # 每份 PDF 放多少页；整本放一份占内存太多，一页一份又要反复裁剪中文字体


def make_fonts(folder):
    """从仓库里的 Gelasio 可变字体导出常规、粗体、斜体、粗斜体四个文件，返回引用它们的 CSS。

    Gelasio 与 Georgia 字宽相同、可自由分发（measure.js 也用它）。Helvetica 用字宽相同的 Liberation Sans。
    """
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    css = ""
    for style, file in (("normal", "gel-n.woff2"), ("italic", "gel-i.woff2")):
        for weight in (400, 700):
            font = instantiateVariableFont(TTFont(FONTS / file), {"wght": weight})
            font.flavor = None
            path = Path(folder) / f"georgia-{style}-{weight}.ttf"
            font.save(path)
            css += (f"@font-face{{font-family:'Georgia';src:url('{path.as_uri()}');"
                    f"font-weight:{weight};font-style:{style}}}")
    for style, suffix in (("normal", ""), ("italic", " Italic")):
        for weight, name in ((400, "Liberation Sans"), (700, "Liberation Sans Bold")):
            css += (f"@font-face{{font-family:'Helvetica';src:local('{name}{suffix}');"
                    f"font-weight:{weight};font-style:{style}}}")
    return css


def split_pages(html_path):
    """整份 HTML → [(宽pt, 高pt, 该页的 HTML), …]，按出现顺序排列。"""
    html = html_path.read_text(encoding="utf-8")
    html = html[:html.rindex("</div></body>")]          # 去掉最外层灰底容器的收尾
    starts = list(PAGE_START.finditer(html))
    ends = [m.start() for m in starts[1:]] + [len(html)]
    pages = []
    for m, end in zip(starts, ends):
        height, width = int(m[1]), int(m[2])
        box = (f'<div style="--justify:justify;--position:absolute;background-color:#FFFFFF;'
               f'font-size:0;height:{height}pt;overflow:hidden;position:relative;'
               f'width:{width}pt;word-wrap:break-word">')
        pages.append((width, height, box + html[m.end():end]))
    return pages


def render_chunk(job):
    """渲染连续的若干页。job 里的 pages 是 [(页号, 宽pt, 高pt, 该页的 HTML), …]；返回渲染了几页。"""
    from weasyprint import HTML
    logging.getLogger("weasyprint").setLevel(logging.CRITICAL)   # 分块后跨页链接找不到目标，属正常
    pages, base_url, folder, css, dpi = job
    body = "".join(f'<section style="page:p{w}">{typeset_page(html)}</section>' for _, w, _, html in pages)
    document = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}'
                '@page p612{size:612pt 792pt;margin:0}@page p792{size:792pt 612pt;margin:0}'
                'body{margin:0;font-family:Arial,sans-serif}section{break-after:page}'
                f'</style></head><body>{body}</body></html>')
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "chunk.pdf"
        HTML(string=document, base_url=base_url).write_pdf(pdf)
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf, Path(tmp) / "p"], check=True)
        images = sorted(Path(tmp).glob("p-*.png"))
        if len(images) != len(pages):
            raise RuntimeError(f"第 {pages[0][0]}–{pages[-1][0]} 页应得 {len(pages)} 张图，实得 {len(images)} 张")
        for (number, *_), image in zip(pages, images):
            shutil.move(image, folder / f"{number:03d}.png")
    return len(pages)


def render(out, dpi, wanted=None, src=SRC_HTML, zh=ZH_HTML, jobs=None):
    """渲染 wanted 里的页（默认全部），存到 out/en 和 out/zh；返回总页数。"""
    books = {"en": (src, split_pages(src)), "zh": (zh, split_pages(zh))}
    en, zh_pages = books["en"][1], books["zh"][1]
    if len(en) != len(zh_pages):
        sys.exit(f"页数不同：原文 {len(en)} 页，译文 {len(zh_pages)} 页")
    bad = [i for i, (a, b) in enumerate(zip(en, zh_pages), 1) if a[:2] != b[:2]]
    if bad:
        sys.exit(f"这些页的方向或尺寸不同：{bad}")
    wanted = sorted(wanted or range(1, len(en) + 1))
    with tempfile.TemporaryDirectory() as fonts:
        css, chunks = make_fonts(fonts), []
        for lang, (path, pages) in books.items():
            (out / lang).mkdir(parents=True, exist_ok=True)
            todo = [(n, *pages[n - 1]) for n in wanted]
            for i in range(0, len(todo), CHUNK):
                chunks.append((todo[i:i + CHUNK], path.resolve().parent.as_uri() + "/", out / lang, css, dpi))
        done = 0
        with ProcessPoolExecutor(jobs) as pool:
            for count in pool.map(render_chunk, chunks):
                done += count
                print(f"已渲染 {done}/{2 * len(wanted)}（{dpi} dpi）", flush=True)
    return len(en)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--pages", help="只渲染这些页，如 1,20,300-305")
    args = ap.parse_args()
    wanted = set()
    for part in filter(None, (args.pages or "").split(",")):
        first, _, last = part.partition("-")
        wanted.update(range(int(first), int(last or first) + 1))
    render(args.out, args.dpi, wanted)


if __name__ == "__main__":
    main()
