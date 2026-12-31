"""渲染前的排字：把浏览器会做、WeasyPrint 不做的三件事先算好，写进 HTML。

1. 英文原版：每段文字都标了宽度，浏览器用两端对齐把字撑到这个宽度。WeasyPrint 对 white-space:pre
   的文字不撑，会在段与段之间留下缺口。这里把差额平均加到空格上（word-spacing）。
2. 中文译版：WeasyPrint 的两端对齐只拉大空格，遇到中英混排会出现大缺口，折行位置也和浏览器略有出入。
   这里用译文流水线自己的折行规则（pipeline/text/line_spacing.py）先断好行，再把差额平均加到每个字上。
3. 行距：浏览器按第一个字体（Georgia / Helvetica）定每行的基线，WeasyPrint 会被中文字体更高的上缘撑大行距、
   压低基线。这里固定每行的高度，再把含汉字的行上移相应的距离（CJK_DROP）。

字宽取自 pipeline/data/char_widths.json（译文流水线量好的 Georgia / Helvetica 字宽）。
"""
import re, sys
from pathlib import Path

import lxml.html

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "text"))
from fix_layout import is_zh, pt, sget, sset          # noqa: E402
from line_spacing import WIDTHS, can_break, chars_of  # noqa: E402

# 含汉字的一行，基线被压低多少（字号的倍数）= 中文字体与西文字体「(上缘+下缘)/2」之差。
# Noto Serif CJK 0.4325 − Gelasio 0.2930；Noto Sans CJK 0.4360 − Liberation Sans 0.3467。
CJK_DROP = {"serif": 0.1395, "sans": 0.0893}
CJK = re.compile("[\u2e80-\u9fff\uf900-\ufaff\uff00-\uffef]")


def stretch_source_run(font):
    """英文原版的一段文字 <font>：不足标注宽度时，把差额平均加到空格上。"""
    width, text = pt(sget(font, "width")), font.text_content()
    spaces = text.count(" ")
    if not width or not spaces or not text.strip():
        return
    family = "sans" if "Helvetica" in sget(font, "font-family") else "serif"
    weight = 700 if sget(font, "font-weight") == "bold" else 400
    slant = "italic" if sget(font, "font-style") == "italic" else "normal"
    table = WIDTHS[f"{family} {weight} {slant}"]
    size = pt(sget(font, "font-size"))
    natural = sum(table.get(ch, 500) for ch in text) / 1000 * size
    if natural < width:
        sset(font, word_spacing=f"{(width - natural) / spaces:.3f}pt")


def break_lines(chars, width, indent):
    """[(字符, 宽度), …] → [(行首, 行尾, 行宽, 是否强制换行), …]，规则与 line_spacing.count_lines 相同。"""
    lines, start, used, i = [], 0, indent, 0
    while i < len(chars):
        end = i + 1                                       # [i, end) 是一个不能从中间断开的词
        while end < len(chars) and chars[end - 1][0] != "\n" and not can_break(chars[end - 1][0], chars[end][0]):
            end += 1
        word = chars[i:end]
        if word[-1][0] == "\n":
            lines.append((start, end, used + sum(w for _, w in word), True))
            start, used, i = end, 0, end
            continue
        ink = sum(w for _, w in word[:len("".join(c for c, _ in word).rstrip(" "))])
        if used + ink > width + 0.01 and i > start:
            lines.append((start, i, used, False))
            start, used = i, 0
        while used + ink > width + 0.01 and end - i > 1:  # 一个词比整行还长，只能从中间断开
            k, part = i, 0
            while k < end - 1 and (k == i or used + part + chars[k][1] <= width):
                part += chars[k][1]
                k += 1
            lines.append((start, k, used + part, False))
            start, used, i = k, 0, k
            ink -= part
        used += sum(w for _, w in chars[i:end])
        i = end
    if start < len(chars):
        lines.append((start, len(chars), used, True))
    return lines


def clip(element, first, last):
    """复制 element，只留下它文字中第 first 到 last-1 个字符（<br> 算一个字符，复制时去掉）。"""
    position = 0

    def cut(text):
        nonlocal position
        text = text or ""
        kept = text[max(0, first - position):max(0, last - position)]
        position += len(text)
        return kept

    def walk(e):
        nonlocal position
        new = lxml.html.Element(e.tag, dict(e.attrib))
        new.text = cut(e.text)
        previous = None
        for child in e:
            if child.tag == "br":
                position += 1
                piece = None
            else:
                piece = walk(child)
                if piece.text or len(piece):
                    new.append(piece)
                    previous = piece
            tail = cut(child.tail)
            if previous is None:
                new.text = (new.text or "") + tail
            else:
                previous.tail = (previous.tail or "") + tail
        return new

    return walk(element)


def typeset_block(block):
    """中文译版的一段 div.zh：断好行，每行变成一个高度固定、不再折行的 <div>。"""
    for e in block.iter():                                # HTML 里的换行符等同空格
        e.text = re.sub(r"[\n\t]", " ", e.text or "")
        if e is not block:
            e.tail = re.sub(r"[\n\t]", " ", e.tail or "")
    size, height, width = (pt(sget(block, k)) for k in ("font-size", "line-height", "width"))
    drop = CJK_DROP["sans" if "Helvetica" in sget(block, "font-family") else "serif"] * size
    justify = sget(block, "text-align") == "justify"
    wrap = sget(block, "white-space") != "nowrap"
    chars = chars_of(block, 0)
    lines = break_lines(chars, width if wrap else 1e6, pt(sget(block, "text-indent")) or 0)
    rows = []
    for number, (first, last, used, forced) in enumerate(lines):
        while last > first and chars[last - 1][0] in " \n":     # 行尾空格不占宽度
            last -= 1
            used -= chars[last][1]
        row = clip(block, first, last)
        row.attrib.clear()
        style = f"white-space:pre;height:{height}pt"
        if CJK.search(row.text_content()):
            style += f";position:relative;top:{-drop:.3f}pt"
        if number:
            style += ";text-indent:0"
        if justify:
            style += ";text-align:left;text-align-last:left"
            if not forced and last - first > 1:
                style += f";letter-spacing:{(width - used) / (last - first - 1):.4f}pt"
        row.set("style", style)
        rows.append(row)
    for child in list(block):
        block.remove(child)
    block.text = None
    block.extend(rows)


def typeset_page(page_html):
    """一页的 HTML → 排好字的 HTML。"""
    page = lxml.html.fragment_fromstring(page_html)
    for font in page.iter("font"):
        stretch_source_run(font)
    for block in [e for e in page.iter("div") if is_zh(e)]:
        typeset_block(block)
    return lxml.html.tostring(page, encoding="unicode")
