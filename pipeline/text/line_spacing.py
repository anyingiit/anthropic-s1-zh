#!/usr/bin/env python3
"""
line_spacing.py -- 放宽译文段落的行距（v2.0.1）。

用法:
  python3 line_spacing.py IN.html OUT.html [--log changes.tsv]

为什么会挤：rebuild.py 让中文沿用英文原版的行距（正文 9.5pt 字配 11.40pt，即字号的 1.2 倍；封面和部分表格只有 1.0 倍）。
英文小写字母矮，1.0–1.2 倍够用；汉字个个占满字框，就挤成一片。同一段译文的行数又只有英文的六成左右，
省下的高度全空在段落下面。

怎么改：只把这段空白分给行距，段落位置不变（例外见第 4 条）。
  1. 每段第一行留在原位（top 随行距反算），下一段也留在原位，所以分页、标题、表格、图片与原版的对应关系不变。
  2. 目标行距：正文为字号的 TARGET 倍，表格里的文字为 TARGET_TD 倍。
  3. 上限：最后一行不低于英文原段的最后一行。正文段落若译文行数与英文一样多（多为两行的短段），
     允许末行略往下借段间空白，但到下一个元素的距离至少是新行距的 MIN_GAP 倍，段与段仍分得开。表格里不借。
  4. 不够放宽的保持原行距；行距从不收紧。个别段落放宽后会和上一段连成一片（全书 5 段，在第 1、101、187、403 页），
     这时把段首下移不超过 4pt，占用的是本段自己下方的空白。
  5. 行数用 data/char_widths.json 的字宽模拟折行得到，按每字加宽 SAFE em 的保守值计算：
     读者电脑上的字体略宽、多折出一行时，也不会压住下面。

rebuild.py 给每个多行段落写了 data-box="英文行数 首末行距(pt)"，本脚本用完即删。
只处理 div.zh 的 top 和 line-height；另修 N7（第 1 页右上角两行说明，见 fix_N7）。译文文字不变。
"""
import re, sys, os, json, argparse, collections
import lxml.html
from fix_layout import sget, sset, pt, is_zh, in_td, load, pages_of, PAGE_RE

TARGET, TARGET_TD = 1.6, 1.45     # 目标行距（字号的倍数）
MIN_GAP = 1.2                     # 借用段间空白后，末行到下一元素的最小距离（新行距的倍数）
SAFE = 0.02                       # 估算行数时每个字额外加宽（em），与 check_overlap.js 的加宽检查一致
MIN_GAIN = 0.03                   # 放宽不到字号的 3% 就不动
MAX_DOWN = 4                      # 段首最多下移的距离（pt），只用于会和上一段连成一片的段落

HERE = os.path.dirname(os.path.abspath(__file__))
WIDTHS = json.load(open(next(p for p in (os.path.join(HERE, 'char_widths.json'),
                                         os.path.join(HERE, '..', 'data', 'char_widths.json')) if os.path.exists(p)), encoding='utf8'))

# ----------------------------------------------------------------------------- 模拟折行
NO_START = set('，。、；：？！）》」』】〕％”’…—,.;:?!)]}%·')      # 不能放在行首
NO_END = set('（《「『【〔“‘([{$')                                  # 不能放在行尾

def chars_of(z, extra):
    """div.zh 里的每个字符及其宽度（pt）：[(字符, 宽度), ...]；<br> 记为换行符。"""
    out = []
    def add(text, c):
        table = WIDTHS['%s %d %s' % ('sans' if 'Helvetica' in c['font-family'] else 'serif',
                                     700 if c['font-weight'] in ('bold', '700') else 400,
                                     'italic' if c['font-style'] == 'italic' else 'normal')]
        size = pt(c['font-size'])
        for ch in re.sub(r'[\n\t]', ' ', text or ''):
            out.append((ch, (table.get(ch, 1000) / 1000 + extra) * size))      # 不在表里的都是汉字和全角标点，宽 1em
    def walk(e, c):
        c = {k: (sget(e, k) or c[k]) for k in c}
        add(e.text, c)
        for k in e:
            if k.tag == 'br':
                out.append(('\n', 0))
            else:
                walk(k, c)
            add(k.tail, c)
    walk(z, {'font-family': '', 'font-weight': 'normal', 'font-style': 'normal', 'font-size': '10pt'})
    return out

def can_break(a, b):
    """字符 a 与 b 之间能否换行（line-break:strict 的简化版）。"""
    if a == ' ':
        return b != ' '
    if b in ' \xa0' or a == '\xa0' or b in NO_START or a in NO_END:
        return False
    if a == '-':
        return b.isalpha()
    wide = lambda c: ord(c) >= 0x2e80
    return a in '—…' or wide(a) or wide(b)

def count_lines(z, extra=0.0):
    """译文段落 z 会折成几行；extra 为每个字额外加宽的 em 数。"""
    width, x, n = pt(sget(z, 'width')) + 0.01, pt(sget(z, 'text-indent')) or 0, 1
    words = [[]]
    for ch, w in chars_of(z, extra):
        if words[-1] and (words[-1][-1][0] == '\n' or can_break(words[-1][-1][0], ch)):
            words.append([])
        words[-1].append((ch, w))
    empty = True                                             # 本行还没有内容
    for word in words:
        if word and word[-1][0] == '\n':
            n, x, empty = n + 1, 0, True
            continue
        full = sum(w for _, w in word)
        ink = sum(w for _, w in word[:len(''.join(c for c, _ in word).rstrip(' '))])   # 行尾空格不占宽度
        if x + ink > width and not empty:
            n, x = n + 1, 0
        while x + ink > width and len(word) > 1:             # 单词比整行还长：word-break:break-word 从中间断开
            k, used = 0, 0
            while k < len(word) - 1 and (k == 0 or x + used + word[k][1] <= width):
                used += word[k][1]; k += 1
            word, full, ink, n, x = word[k:], full - used, ink - used, n + 1, 0
        x, empty = x + full, False
    return n

# ----------------------------------------------------------------------------- 可用高度
def abs_top(e, page):
    """元素到页顶的距离（pt）；只用于表格外的元素，它们的位置都由各级 top 相加得到。"""
    y = 0
    while e is not page:
        y += pt(sget(e, 'top')) or 0
        e = e.getparent()
    return y

def obstacles(page):
    """表格外每个看得见的元素（文字行、表格、图片、线框）的顶边。"""
    out = []
    for e in page.iter('div', 'font', 'img', 'table'):
        if in_td(e):
            continue
        st = e.get('style') or ''
        if e.tag in ('img', 'table') or 'border' in st or 'background' in st:
            out.append(abs_top(e, page))
        elif (e.tag == 'font' and e.text_content().strip()) or is_zh(e):
            out.append(abs_top(e.getparent(), page))         # 文字行以所在行 div 为准（zh 自身的 top 是行距补偿）
    return sorted(out)

LOG = []
def relax(pg, page):
    """放宽一页里多行段落的行距。"""
    todo = {}
    for z in page.iter('div'):
        if is_zh(z) and z.get('data-box'):
            todo[z] = z.attrib.pop('data-box').split()       # [英文行数, 首末行距]
    if not todo:
        return
    tops = obstacles(page)
    rows = sorted(((abs_top(z.getparent(), page), z) for z in page.iter('div') if is_zh(z) and not in_td(z)), key=lambda r: r[0])

    def pitch(z, y=None, below=None, down=0):
        """段落 z 放宽后的行距；y 为首行位置，below 为下一个元素的位置，down 为首行下移量（表格外才有）。"""
        size, lh, n = pt(sget(z, 'font-size')), pt(sget(z, 'line-height')), count_lines(z, SAFE)
        if z not in todo or n < 2:
            return lh
        room = float(todo[z][1]) / (n - 1)
        if below is not None:
            borrow = (below - y - down) / (n - 1 + MIN_GAP)
            room = borrow if down else max(room, borrow)
        new = min((TARGET_TD if y is None else TARGET) * size, room)
        return new if new >= lh + MIN_GAIN * size else lh

    def next_top(y):
        return next((t for t in tops if t > y + 0.5), None)

    new, down = {}, {}
    for z in todo:
        if in_td(z):
            new[z] = pitch(z)
    for y, z in rows:
        new[z] = pitch(z, y, next_top(y))
    # 上一段的末行离本段首行比本段行距还近，两段会连成一片：本段首行最多下移 MAX_DOWN，上一段也因此能多放宽一点。
    # 同一行还有别的元素（脚注编号、项目符号）的不移，否则对不齐；一两行的标题也不移。
    for (y0, a), (y, z) in zip(rows, rows[1:]):
        if y - y0 < 1 or z not in todo or count_lines(z, SAFE) < 3 or sum(abs(t - y) < 0.5 for t in tops) > 1 or new[z] <= pt(sget(z, 'line-height')):
            continue
        dist = y - y0 - (count_lines(a, SAFE) - 1) * new[a]
        if dist >= new[z] * 1.05:
            continue
        s = min(MAX_DOWN, new[z] * 1.15 - dist)
        p = pitch(z, y, next_top(y), s)
        if p < 1.5 * pt(sget(z, 'font-size')):               # 本段自己也没有余量
            continue
        down[z], new[z] = s, p
        new[a] = max(new[a], pitch(a, y0, y + s))

    for z, (src_lines, _) in todo.items():
        size, lh, n = pt(sget(z, 'font-size')), pt(sget(z, 'line-height')), count_lines(z, SAFE)
        if n < 2:
            continue
        p, s = new[z], down.get(z, 0)
        if p == lh:
            LOG.append((pg, 'S0', z, f'{src_lines} -> {n} lines, no room, line-height {lh:.2f}pt kept ({lh / size:.2f})'))
            continue
        sset(z, top=f"{pt(sget(z, 'top')) - (p - lh) / 2 + s:.2f}pt", line_height=f'{p:.2f}pt')
        LOG.append((pg, 'S2' if in_td(z) else 'S3' if s else 'S1', z,
                    f'{src_lines} -> {n} lines, line-height {lh:.2f} -> {p:.2f}pt ({p / size:.2f})' + (f', first line {s:.2f}pt down' if s else '')))

def fix_N7(pg, page):
    """第 1 页右上角：原文是右对齐的两行（规则编号一行、注册编号一行），译文接成了一段，框宽又等于原文字宽，
    折行落在“注册编 / 号”中间 → 按原文在两句之间换行并右对齐。"""
    for z in page.iter('div'):
        t = z.text or ''
        if is_zh(z) and len(z) == 0 and re.fullmatch(r'根据第424\(b\)\(4\)条规则提交 注册编号：[\d\-及]+', t):
            a, b = t.split(' ')
            z.text = a + ' '
            br = lxml.html.Element('br'); br.tail = b
            z.append(br)
            right = pt(sget(z, 'left')) + pt(sget(z, 'width'))
            sset(z, left='0.00pt', width=f'{right:.2f}pt', text_indent='0.00pt', text_align='right', text_align_last='right', white_space='nowrap')
            LOG.append((pg, 'N7', z, 'two source lines restored with <br>, right-aligned'))

# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out'); ap.add_argument('--log')
    a = ap.parse_args()
    raw = load(a.inp)
    starts = [m.start() for m in PAGE_RE.finditer(raw)]
    pages = pages_of(lxml.html.document_fromstring(raw))
    assert len(pages) == len(starts), (len(pages), len(starts))
    ends = []
    for i, p in enumerate(pages):                            # 往返校验：没改动时必须逐字节还原
        s = lxml.html.tostring(p, encoding='unicode', with_tail=False)
        assert raw.startswith(s, starts[i]), f'page {i + 1} does not round-trip'
        ends.append(starts[i] + len(s))
    out, pos = [], 0
    for n, p in enumerate(pages, 1):
        before = p.text_content()
        fix_N7(n, p); relax(n, p)
        assert p.text_content() == before, f'page {n}: text changed'
        out += [raw[pos:starts[n - 1]], lxml.html.tostring(p, encoding='unicode', with_tail=False)]
        pos = ends[n - 1]
    out = ''.join(out) + raw[pos:]
    assert 'data-box' not in out
    open(a.out, 'w', encoding='utf8').write(out)
    print('line spacing:', dict(collections.Counter(c for _, c, _, _ in LOG)))
    if a.log:
        with open(a.log, 'w', encoding='utf8') as f:
            for pg, code, z, what in LOG:
                f.write(f"{pg}\t{code}\t{z.text_content().strip()[:40]}\t{what}\n")

if __name__ == '__main__':
    main()
