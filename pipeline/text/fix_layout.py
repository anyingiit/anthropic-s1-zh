#!/usr/bin/env python3
"""
fix_layout.py -- 修复译文 HTML 的版式问题 L1-L10（及 G2 版式部分、若干新增同类问题）。

用法:
  python3 fix_layout.py IN_zh.html OUT_zh.html [--src src.html] [--no-g2-text]
                              [--extra-centered-headers] [--md IN_zh.md OUT_zh.md] [--log changes.tsv]

- 不修改输入文件；只输出新文件。
- 按页用 lxml 解析并修改，只把"有改动的页"重新序列化后拼回原始文本；
  已验证 lxml 对本文件（v1 421 页、v2.0.0 429 页）逐页往返序列化与原文逐字节一致，所以未改动的页、以及页外的所有字节保持原样。
- 每处改动都写入 --log（页码、问题编号、元素、改动前后），供核对。

修复项（默认全部执行，括号内为清单编号）:
  L1   正文字号 span 上的 position:relative;top:-x（原文是"整行基线补偿"，不是上标）→ 删除这两个声明
  L4   318-319 锁定期表左列：div.zh 的 color:#b4b4b4 → #000000；引导点单独包进灰色 span
  L10  上述引导点 font-family → 'Times New Roman', serif（与原文一致）
  G2   318 第 7 行、319 第 3 行左列：三个逐行 div 合并为一个自动换行的 div；
       319 同时删去重复的"紧随我们公开发布"（--no-g2-text 可关闭这一文字改动，只合并）
  L2   段落被切成多块（149/181/286/303 共 22 处接缝）→ 合并为一个两端对齐段落，几何参数取全书标准
  L3   单行正文被误判为居中（32/77/94/126/177/317/334）→ 回到原文左边距、左对齐
  L5   段落宽度 492-495pt → 标准宽度（右缘 542.29pt，与全书正文一致）
  L6   第 33 页章标题居中 → 左对齐 72pt
  L8   第 180 页"合计(4)(5)"：div 基础字号改回 9.5pt，(4)(5) 包成上标 span
  L9   第 1 页封面三处小注 → 单元格内居中
  N1   (新增) 第 301 页脚注号"(10)"被并入正文 → 还原为 72pt 的脚注号 + 90pt 起的正文
  N2   (新增) 第 361-411 页"合并财务报表附注（续）"页眉偏左约 54pt → 整页居中
  N4   (v1.1.1) 第 1 页"抄送"三栏：未翻译的人名地址被合并成一段自动折行（如"Scott Booth Anthropic, PBC"），
       段宽恰好等于原文字宽，Mac 上 Georgia 稍宽就多折一行压住下一行 → 按原文逐行拆回，与同栏其他行一样居中
  N5   (v1.1.1) 第 2 页标题"Anthropic, PBC"框宽恰好等于原文字宽，字体稍宽时"PBC"折到下一行 → nowrap（原文为单行 pre）
  N6   (v2.0.0) 表格中未翻译、与原文单行完全相同的英文（如 424B4 封面承销商名单）→ nowrap，避免字体稍宽时折行压住下一行
  N3   (新增, 需 --extra-centered-headers) 表头两行居中单元格译成单行后偏离居中 → 单元格内居中
  MD   (新增, 需 --md) zh.md 中由同一根因产生的 <sup>正文</sup>、空 <sup></sup>、G2 的 <br> 拆行
"""
import re, sys, argparse, collections
import lxml.html

# ----------------------------------------------------------------------------- helpers
def parse_style(s):
    out = []
    for d in (s or '').split(';'):
        if ':' in d:
            k, v = d.split(':', 1)
            out.append([k.strip(), v.strip()])
    return out

def style_str(decls):
    return ';'.join(f'{k}:{v}' for k, v in decls)

def sget(e, k):
    for kk, v in parse_style(e.get('style')):
        if kk == k:
            return v
    return None

def sset(e, **kw):
    """set/replace declarations, keeping original order; new ones appended."""
    decls = parse_style(e.get('style'))
    for k, v in kw.items():
        k = k.replace('_', '-')
        for d in decls:
            if d[0] == k:
                d[1] = v
                break
        else:
            decls.append([k, v])
    e.set('style', style_str(decls))

def sdel(e, *keys):
    decls = [d for d in parse_style(e.get('style')) if d[0] not in keys]
    e.set('style', style_str(decls))

def pt(v):
    m = re.match(r'\s*(-?[\d.]+)pt', v or '')
    return float(m.group(1)) if m else None

def is_zh(e):
    return e.tag == 'div' and e.get('class') == 'zh'

def in_td(e):
    return any(a.tag == 'td' for a in e.iterancestors())

def sig(e, root):
    out = []
    while e is not root and e is not None:
        out.append((e.tag, sget(e, 'top'), sget(e, 'left')))
        e = e.getparent()
    return tuple(out)

def src_index(page):
    idx = {}
    for d in page.iter('div'):
        if any(c.tag == 'font' for c in d):
            idx.setdefault(sig(d, page), []).append(d)
    return idx

def text_fonts(line):
    return [f for f in line if f.tag == 'font' and f.text_content().strip()]

def load(path):
    raw = open(path, 'rb').read()
    try:
        s = raw.decode('utf8')
    except UnicodeDecodeError:
        s = raw.decode('cp1252', errors='replace')
    return s

PAGE_RE = re.compile(r'<div style="[^"]*margin:10px auto[^"]*">')

def pages_of(doc):
    return [d for d in doc.iter('div') if 'margin:10px auto' in (d.get('style') or '')]

LOG = []
def log(pg, code, el, what):
    t = el.text_content().strip().replace('\n', ' ') if el is not None else ''
    LOG.append((pg, code, t[:40], what))

def zh_child(line):
    for c in line:
        if is_zh(c):
            return c
    return None

def move_content(src_div, dst_div):
    """append children/text of src_div to the end of dst_div (inline)."""
    kids = list(dst_div)
    t = src_div.text or ''
    if kids:
        kids[-1].tail = (kids[-1].tail or '') + t
    else:
        dst_div.text = (dst_div.text or '') + t
    for c in list(src_div):
        dst_div.append(c)

# standard geometry measured over the whole book (multi-line justified body paragraphs)
STD = {  # font-size -> (line-height, top, right edge of box)
    '9.5pt': ('11.40pt', '-2.11pt', 542.29),
    '8pt':   ('9.60pt', '-1.77pt', 541.92),
}

# ----------------------------------------------------------------------------- fixes
def fix_L1(pg, page):
    """remove line-baseline compensation (position:relative;top:-x) from spans whose font-size
    is >= the enclosing div.zh font-size (i.e. not genuine superscripts)."""
    n = 0
    for sp in page.iter('span'):
        if sget(sp, 'position') != 'relative':
            continue
        top = pt(sget(sp, 'top'))
        if top is None or top >= 0:
            continue
        z = sp.getparent()
        while z is not None and not is_zh(z):
            z = z.getparent()
        if z is None:
            continue
        fs, base = pt(sget(sp, 'font-size')), pt(sget(z, 'font-size'))
        if fs is None or base is None or fs < base - 0.01:
            continue          # genuine superscript (smaller font) -> keep
        before = sp.get('style')
        sdel(sp, 'position', 'top')
        log(pg, 'L1', sp, f'span: removed position:relative;top:{top}pt (font {fs}pt in {base}pt div)')
        n += 1
    return n

DOTS = re.compile(r'(\.{2,})(\s*)$')
GREY_DOT_STYLE = "font-family:'Times New Roman', serif;color:#b4b4b4"

def fix_L4_L10(pg, page):
    """lock-up table (pp.318-319): text black, only leader dots grey + Times New Roman."""
    # v2.0.0：不再按页码（v1 为 318–319），改为只处理含浅灰译文单元格的页
    if not any(is_zh(e) and in_td(e) and sget(e, 'color') == '#b4b4b4' for e in page.iter('div')):
        return
    for z in [e for e in page.iter('div') if is_zh(e) and in_td(e)]:
        if sget(z, 'color') == '#b4b4b4':
            sset(z, color='#000000')
            log(pg, 'L4', z, 'div.zh color #b4b4b4 -> #000000')
        # dots that are bare text (div.text or a child's tail) -> wrap in grey TNR span
        segs = [(None, z.text)] + [(c, c.tail) for c in z]
        for owner, t in segs:
            if not t:
                continue
            m = DOTS.search(t)
            if not m:
                continue
            pre, dots, post = t[:m.start()], m.group(1), m.group(2)
            span = lxml.html.Element('span')
            span.set('style', GREY_DOT_STYLE)
            span.text = dots
            span.tail = post
            if owner is None:
                z.text = pre
                z.insert(0, span)
            else:
                owner.tail = pre
                owner.addnext(span)
            log(pg, 'L4/L10', z, f'wrapped {len(dots)} leader dots in grey TNR span')
        # dots already in a grey span -> TNR
        for sp in z.iter('span'):
            if sget(sp, 'color') == '#b4b4b4' and set(sp.text_content().strip()) <= {'.'} and sp.text_content().strip():
                if sget(sp, 'font-family') != "'Times New Roman', serif":
                    sset(sp, font_family="'Times New Roman', serif")
                    log(pg, 'L10', sp, 'leader dots font-family -> Times New Roman')

def fix_G2(pg, page, g2_text=True):
    """merge the 3 per-line divs of the FY26 (p318) / Q2 (p319) earnings-release cell into one.
    v2.0.0: no page gate (424B4 cells are already single divs, so this is a no-op there)."""
    for td in page.iter('td'):
        zs = [e for e in td.iter('div') if is_zh(e)]
        if len(zs) != 3 or not zs[0].text_content().startswith('紧随我们公开发布'):
            continue
        if '财务业绩' not in zs[1].text_content():
            continue
        first, second, third = zs
        if pg == 319 and g2_text and first.text_content() == '紧随我们公开发布' \
                and second.text_content().startswith('紧随我们公开发布'):
            first.text = ''          # drop duplicated phrase (G2 text fix)
            log(pg, 'G2-text', first, 'removed duplicated 紧随我们公开发布')
        for z in (second, third):
            move_content(z, first)
            line = z.getparent()
            line.getparent().remove(line)
        log(pg, 'G2', first, 'merged 3 line divs of the cell into one wrapping div')

def paragraph_runs(pg, page, srcpage, RM):
    """find runs of consecutive zh chunks that belong to one source paragraph (L2)."""
    idx = src_index(srcpage)
    runs = []
    for cont in page.iter('div'):
        kids = [k for k in cont if k.tag == 'div' and zh_child(k) is not None]
        if len(kids) < 2 or in_td(cont):
            continue
        cur = [kids[0]]
        for A, B in zip(kids, kids[1:]):
            ok = False
            sA, sB = idx[sig(A, page)][0], idx[sig(B, page)][0]
            if sA.getparent() is sB.getparent():
                sibs = [x for x in sA.getparent() if x.tag == 'div' and text_fonts(x)]
                iA, iB = sibs.index(sA), sibs.index(sB)
                if iB > iA:
                    prev = sibs[iB - 1]
                    def ext(l):
                        fs = text_fonts(l)
                        return (min(pt(sget(f, 'left')) or 0 for f in fs),
                                max((pt(sget(f, 'left')) or 0) + (pt(sget(f, 'width')) or 0) for f in fs))
                    eP, eB = ext(prev), ext(sB)
                    fsz = lambda l: max(pt(sget(f, 'font-size')) or 0 for f in text_fonts(l))
                    tP, tB = pt(sget(prev, 'top')), pt(sget(sB, 'top'))
                    pitch = tB - tP
                    pp = sibs[iB - 2] if iB - 2 >= iA else None
                    ppitch = (tP - pt(sget(pp, 'top'))) if pp is not None and pt(sget(pp, 'top')) is not None else None
                    bullet = any(f.text_content().strip() in ('•', '●', '◦', '–') for f in text_fonts(sB))
                    ok = (eP[1] >= RM - 4 and abs(eB[0] - eP[0]) < 1 and not bullet
                          and abs(fsz(prev) - fsz(sB)) < 0.6 and pitch < fsz(sB) * 1.45
                          and (ppitch is None or abs(ppitch - pitch) <= 0.5))
            if ok:
                cur.append(B)
            else:
                if len(cur) > 1:
                    runs.append(cur)
                cur = [B]
        if len(cur) > 1:
            runs.append(cur)
    return runs

def body_left(line, srcline):
    """left of the paragraph text = left of first src text font that is not kept as a <font> in zh line."""
    kept = {sget(f, 'left') for f in line if f.tag == 'font'}
    fs = [f for f in text_fonts(srcline) if sget(f, 'left') not in kept]
    return min(pt(sget(f, 'left')) for f in fs) if fs else None

def normalise_para(pg, z, left, code):
    fs = sget(z, 'font-size')
    lh, top, right = STD.get(fs, (sget(z, 'line-height'), sget(z, 'top'), None))
    before = (sget(z, 'left'), sget(z, 'width'), sget(z, 'text-align'), sget(z, 'text-align-last'))
    kw = dict(top=top, line_height=lh, text_align='justify', text_align_last='left',
              left=f'{left:.2f}pt')
    if right:
        kw['width'] = f'{right - left:.2f}pt'
    sset(z, **kw)
    log(pg, code, z, f'{before} -> left {left:.2f} width {kw.get("width")} justify/left')

def fix_L2_L3_L5(pg, page, srcpage):
    PW = pt(sget(page, 'width'))
    RM = PW - 72
    idx = src_index(srcpage)
    merged = set()
    for run in paragraph_runs(pg, page, srcpage, RM):
        A = run[0]
        zA = zh_child(A)
        left = body_left(A, idx[sig(A, page)][0])
        for B in run[1:]:
            zB = zh_child(B)
            a_txt, b_txt = zA.text_content(), zB.text_content()
            if a_txt and b_txt and re.match(r'[A-Za-z0-9]', a_txt[-1]) and re.match(r'[A-Za-z0-9]', b_txt[0]):
                zB.text = ' ' + (zB.text or '')
            move_content(zB, zA)
            B.getparent().remove(B)
        normalise_para(pg, zA, left, 'L2/L5')
        merged.add(zA)
    # L3: remaining single chunks centred although the source line is left-aligned at a margin;
    # L5: remaining over-wide paragraphs
    for z in [e for e in page.iter('div') if is_zh(e) and not in_td(e) and e not in merged]:
        line = z.getparent()
        k = sig(line, page)
        if k not in idx:
            continue
        s = idx[k][0]
        fs = text_fonts(s)
        if not fs:
            continue
        left = body_left(line, s)
        if left is None:
            continue
        if sget(z, 'text-align') == 'center' and pt(sget(z, 'left')) == 0 and any(abs(left - m) < 0.05 for m in (72, 90, 108, 126, 144)):
            R = max((pt(sget(f, 'left')) or 0) + (pt(sget(f, 'width')) or 0) for f in fs)
            if pt(sget(z, 'font-size')) >= 16:      # chapter heading -> handled by L6
                continue
            before = (sget(z, 'left'), sget(z, 'width'), sget(z, 'text-align'))
            fsz = sget(z, 'font-size')
            right = STD.get(fsz, (None, None, RM + 2.29))[2]
            sset(z, left=f'{left:.2f}pt', width=f'{right - left:.2f}pt', text_align='left', text_align_last='left')
            log(pg, 'L3', z, f'{before} -> left {left:.2f} left-aligned')
        elif sget(z, 'text-align') == 'justify' and (pt(sget(z, 'left')) or 0) + (pt(sget(z, 'width')) or 0) > RM + 5 \
                and max((pt(sget(f, 'left')) or 0) + (pt(sget(f, 'width')) or 0) for f in s if f.tag == 'font') <= RM + 3:
            fsz = sget(z, 'font-size')
            if fsz in STD:
                l = pt(sget(z, 'left'))
                before = sget(z, 'width')
                sset(z, width=f'{STD[fsz][2] - l:.2f}pt')
                log(pg, 'L5', z, f'width {before} -> {STD[fsz][2] - l:.2f}pt')

def fix_L6(pg, page):
    for z in page.iter('div'):   # v1: p.33; v2.0.0: located by text
        if is_zh(z) and z.text_content() == '合并财务及其他数据概要' and sget(z, 'text-align') == 'center':
            sset(z, left='72.00pt', width='468.00pt', text_align='left', text_align_last='left')
            log(pg, 'L6', z, 'chapter heading centre -> left 72pt')

def fix_L8(pg, page):
    for z in page.iter('div'):   # v1: p.180; v2.0.0: located by text
        if is_zh(z) and z.text_content() == '合计(4)(5)' and sget(z, 'font-size') == '6.175pt':
            sp = z[0]
            tail = sp.tail
            sp.tail = None
            sup = lxml.html.Element('span')
            sup.set('style', 'font-size:6.175pt;position:relative;top:-2.513pt')
            sup.text = tail
            sp.addnext(sup)
            sset(z, font_size='9.5pt', line_height='9.50pt', top='-1.16pt')
            log(pg, 'L8', z, 'base font 6.175 -> 9.5pt; (4)(5) wrapped as superscript span')

def fix_L9(pg, page):
    for z in page.iter('div'):   # v1: p.1 (S-1 cover; absent from the 424B4)
        if is_zh(z) and in_td(z) and z.text_content() in ('（注册成立或组织所在州或其他司法管辖区）', '（主要标准行业分类代码）', '（美国国税局雇主识别号）'):
            W = sget(z.getparent(), 'width')
            sset(z, left='0.00pt', width=W, text_indent='0.00pt', text_align='center', text_align_last='center')
            log(pg, 'L9', z, f'cover note -> centred in {W} cell')

def fix_N1(pg, page):
    for z in page.iter('div'):   # v1: p.301; v2.0.0: located by text
        if is_zh(z) and (z.text or '').startswith('(10)') and sget(z, 'left') == '72.00pt':
            line = z.getparent()
            ref = None
            for f in page.iter('font'):
                if f.text == '(11)':
                    ref = f
                    break
            f = lxml.html.Element('font')
            st = ref.get('style').replace(sget(ref, 'width'), '14.34pt')   # width of "(10)" in src
            f.set('style', st)
            f.text = '(10)'
            line.insert(list(line).index(z), f)
            z.text = z.text[len('(10)'):]
            sset(z, left='90.00pt', width='630.00pt')
            log(pg, 'N1', z, 'footnote marker (10) restored as separate font at 72pt; text at 90pt')

def fix_N2(pg, page):
    for z in page.iter('div'):
        if is_zh(z) and not in_td(z) and z.text_content() == '合并财务报表附注（续）' and (pt(sget(z, 'text-indent')) or 0) != 0:
            W = sget(z.getparent(), 'width')
            sset(z, left='0.00pt', width=W, text_indent='0.00pt', text_align='center', text_align_last='center')
            log(pg, 'N2', z, 'running header centred')

def _norm(t):
    return re.sub(r'\s+', ' ', t.replace('\xa0', ' ')).strip()

def fix_N4(pg, page, srcpage):
    """cover page "cc" table (p.1): untranslated names/addresses that were merged into one wrapping
    paragraph (e.g. "Scott Booth Anthropic, PBC") -> one line per source line again, centred like the
    other lines of the column.  The merged paragraph is sized to the source text width, so a font only a
    hair wider (Georgia on macOS) wraps one more line and runs into the next row."""
    # v1: p.1 (S-1 cover "cc" table); v2.0.0: only on a page that has that table (none in the 424B4)
    if not any(is_zh(e) and in_td(e) and e.text_content().strip() == '抄送：' for e in page.iter('div')):
        return
    idx = src_index(srcpage)
    for z in [e for e in page.iter('div') if is_zh(e) and in_td(e)]:
        line = z.getparent()
        c = idx.get(sig(line, page))
        if not c:
            continue
        t = _norm(z.text_content())
        src_lines, e = [], c[0]
        while e is not None and len(' '.join(_norm(x.text_content()) for x in src_lines)) < len(t):
            src_lines.append(e)
            e = e.getnext()
        texts = [_norm(''.join(f.text_content() for f in text_fonts(l))) for l in src_lines]
        if len(src_lines) < 2 or ' '.join(texts) != t:
            continue
        cell = line.getparent()
        ref = next(x for x in cell.iter('div') if is_zh(x) and sget(x, 'text-indent') == '0.00pt'
                   and sget(x, 'text-align') == 'center')
        prev = line
        for i, (sl, txt) in enumerate(zip(src_lines, texts)):
            nl = line if i == 0 else lxml.html.Element('div')
            if i:
                nl.set('style', line.get('style'))
                sset(nl, top=sget(sl, 'top'))
                prev.addnext(nl)
                nz = lxml.html.Element('div'); nz.set('class', 'zh'); nl.append(nz)
            else:
                nz = z
                for k in list(nz):
                    nz.remove(k)
            nz.set('style', ref.get('style'))
            nz.text = txt
            prev = nl
        log(pg, 'N4', z, f'merged paragraph "{t}" -> {len(texts)} centred lines as in source')

def fix_N5(pg, page):
    """p.2 prospectus title "Anthropic, PBC": the box is exactly the measured source width, so a slightly
    wider Helvetica wraps "PBC" onto the first body line.  The source line is white-space:pre -> nowrap."""
    for z in page.iter('div'):   # v1: p.2; v2.0.0: p.1, located by text
        if is_zh(z) and z.text_content() == 'Anthropic, PBC' and sget(z, 'font-size') == '16pt' and in_td(z):
            sset(z, white_space='nowrap')
            log(pg, 'N5', z, 'title white-space:normal -> nowrap (source is a single pre line)')

def fix_N6(pg, page, srcpage):
    """v2.0.0: untranslated single-line table text (e.g. the underwriter names on the 424B4 cover) is set in
    a box exactly as wide as the source text, so a slightly wider font (Georgia on macOS) wraps it into the
    row below.  When the text equals its one source line and is plain ASCII -> nowrap, as in the source (pre)."""
    idx = None
    for z in [e for e in page.iter('div') if is_zh(e) and in_td(e)]:
        t = _norm(z.text_content())
        if not t or not t.isascii() or sget(z, 'white-space') == 'nowrap' or not re.search(r'[A-Za-z]{2}', t):
            continue
        if idx is None:
            idx = src_index(srcpage)
        c = idx.get(sig(z.getparent(), page))
        if not c or _norm(''.join(f.text_content() for f in text_fonts(c[0]))) != t:
            continue
        sset(z, white_space='nowrap')
        log(pg, 'N6', z, 'untranslated single source line: white-space normal -> nowrap')

# N3 targets: (page, exact text of div.zh, occurrence on page) -- table header cells whose source is a
# two-line centred header and whose single-line translation is now off-centre by >=3pt (measured by rendering).
N3_TARGETS = [
    (1, 'Scott Booth Anthropic, PBC', None), (1, 'Calise Y. Cheng', None),
    (26, '权利类别', None), (26, 'N类普通股', None), (138, '备考(1)', None), (176, '提款期截止', None),
    (176, '利率', None), (277, '保证型与风险型', None), (281, '期权奖励（美元）(1)', None),
    (281, '所有其他薪酬（美元）', None), (284, '行权时取得的证券数量（股）', None),
    (284, '归属时取得的证券数量（股）', None), (285, '加速归属股权奖励的价值（美元）', None),
    (286, '加速归属股权奖励的价值（美元）', None),
    (303, 'A类普通股', None), (303, 'N类普通股', None), (303, 'T类普通股', None), (303, 'F类普通股', None), (303, 'E类普通股', None),
    (304, 'A类普通股', None), (304, 'N类普通股', None), (304, 'T类普通股', None), (304, 'F类普通股', None), (304, 'E类普通股', None),
    (355, '可赎回可转换优先股', None), (355, '累计亏损', None), (356, '可赎回可转换优先股', None), (356, 'A类普通股', None),
    (356, 'T类普通股', None), (356, '累计亏损', None), (357, '可赎回可转换优先股', None), (357, 'A类普通股', None),
    (357, 'T类普通股', None), (357, '累计亏损', None), (358, '截至6月30日止六个月', None), (359, '截至6月30日止六个月', None),
    (373, '摊余成本', None), (374, '摊余成本', None), (378, '暂扣负债', None), (378, '衍生负债', None),
    (379, '账面总额', None), (379, '账面净额', None), (381, '经营租赁', None), (391, '清算优先权', None),
    (392, '清算优先权', None), (398, '股份数目（千股）', None),
]

def fix_N3(pg, page):
    want = [t for p, t, _ in N3_TARGETS if p == pg]
    if not want:
        return
    for z in page.iter('div'):
        if is_zh(z) and in_td(z) and (pt(sget(z, 'text-indent')) or 0) != 0:
            t = z.text_content()
            if any(t.startswith(w) for w in want):
                W = sget(z.getparent(), 'width')
                sset(z, left='0.00pt', width=W, text_indent='0.00pt', text_align='center', text_align_last='center')
                log(pg, 'N3', z, f'table header -> centred in {W}')

# ----------------------------------------------------------------------------- markdown
MD_MARKER = re.compile(r'\s*(\(\d+\)|\([a-z]\)|\*+|†+|st|nd|rd|th)(\s*(\(\d+\)|†+))*\s*')

def fix_md(inp, out, g2_text=True):
    """<sup> in zh.md comes from the same top:-x offsets.  A line is a 'compensation line' when one of its
    <sup> holds real text (CJK, '.' leaders, or long text); in such a line every <sup> that is not a
    footnote marker like (1)/(a)/†/st/th is unwrapped.  Empty <sup></sup> (dropped English ordinals) go too."""
    L = open(inp, encoding='utf8').read().split('\n')
    n = 0
    for i, l in enumerate(L):
        if '<sup>' not in l:
            continue
        bodies = re.findall(r'<sup>(.*?)</sup>', l)
        comp = any(re.search(r'[\u4e00-\u9fff]|\.\.|\\_', b) or len(b) > 12 for b in bodies)
        def rep(m):
            nonlocal n
            body = m.group(1)
            if body.strip() == '':
                n += 1
                return body
            if comp and not MD_MARKER.fullmatch(body):
                n += 1
                return body
            return m.group(0)
        L[i] = re.sub(r'<sup>(.*?)</sup>', rep, l)
    # G2 cells
    for i, l in enumerate(L):
        if l.startswith('| 紧随我们公开发布<br>'):
            new = l.replace('紧随我们公开发布<br>年度财务业绩<br>', '紧随我们公开发布年度财务业绩')
            if g2_text:
                new = new.replace('紧随我们公开发布<br>紧随我们公开发布季度财务业绩<br>', '紧随我们公开发布季度财务业绩')
            else:
                new = new.replace('紧随我们公开发布<br>紧随我们公开发布季度财务业绩<br>', '紧随我们公开发布紧随我们公开发布季度财务业绩')
            if new != l:
                L[i] = new
                n += 1
    open(out, 'w', encoding='utf8').write('\n'.join(L))
    return n

# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--src', required=True)
    ap.add_argument('--no-g2-text', action='store_true')
    ap.add_argument('--extra-centered-headers', action='store_true')
    ap.add_argument('--md', nargs=2, metavar=('IN_MD', 'OUT_MD'))
    ap.add_argument('--log')
    a = ap.parse_args()
    if a.out == a.inp:
        sys.exit('refusing to overwrite input')

    raw = load(a.inp)
    starts = [m.start() for m in PAGE_RE.finditer(raw)]
    doc = lxml.html.document_fromstring(raw)
    pages = pages_of(doc)
    assert len(pages) == len(starts), (len(pages), len(starts))   # v1: 421 pages; v2.0.0 (424B4): 429
    orig = [lxml.html.tostring(p, encoding='unicode', with_tail=False) for p in pages]
    for i, s in enumerate(orig):          # round-trip guarantee
        assert raw[starts[i]:starts[i] + len(s)] == s, f'page {i+1} does not round-trip'
    srcpages = pages_of(lxml.html.document_fromstring(load(a.src)))

    for n, p in enumerate(pages, 1):
        fix_L1(n, p)
        fix_L4_L10(n, p)
        fix_G2(n, p, not a.no_g2_text)
        fix_L2_L3_L5(n, p, srcpages[n - 1])
        fix_L6(n, p); fix_L8(n, p); fix_L9(n, p); fix_N1(n, p); fix_N2(n, p)
        fix_N4(n, p, srcpages[n - 1]); fix_N5(n, p); fix_N6(n, p, srcpages[n - 1])
        if a.extra_centered_headers:
            fix_N3(n, p)

    # splice changed pages back (from the end so offsets stay valid)
    out = raw
    changed = []
    for i in range(len(pages) - 1, -1, -1):
        new = lxml.html.tostring(pages[i], encoding='unicode', with_tail=False)
        if new != orig[i]:
            out = out[:starts[i]] + new + out[starts[i] + len(orig[i]):]
            changed.append(i + 1)
    open(a.out, 'w', encoding='utf8').write(out)
    c = collections.Counter(x[1] for x in LOG)
    print('changed pages:', sorted(changed))
    print('changes by code:', dict(c))
    if a.log:
        with open(a.log, 'w', encoding='utf8') as f:
            for r in LOG:
                f.write('\t'.join(map(str, r)) + '\n')
    if a.md:
        print('md edits:', fix_md(a.md[0], a.md[1], not a.no_g2_text))

if __name__ == '__main__':
    main()
