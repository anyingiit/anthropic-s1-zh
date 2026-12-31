#!/usr/bin/env python3
"""生成一个译文版本的全文下载文件，作为 GitHub Release 的附件：单文件 HTML、PDF 和 Markdown（连同配图打成 zip）。

    python3 pipeline/release/download.py html OUT     # 生成 OUT/anthropic-s1-zh-unofficial-vX.Y.Z.html 和 …-markdown.zip
    node pipeline/release/pdf.cjs OUT/….html OUT/….pdf # 打印成 PDF（需要 Playwright）
    python3 pipeline/release/download.py pdf OUT      # 修 PDF 的文字层和元数据、逐页检查，写 OUT/SHA256SUMS

HTML 是译文 HTML 加上封面页、译者声明、目录和「非官方」横幅（模板 download.html），图片缩到 1224px 宽后内嵌，离线也能打开。
版本号、日期、原文信息、联系方式都取自 metadata.json。依赖见 requirements.txt。
"""
import base64, datetime, hashlib, html, io, json, os, re, sys, unicodedata, urllib.parse, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = "Anthropic 招股说明书非官方中文译本"
MAX_BYTES = 20 * 1024 * 1024  # 博客所在的 Cloudflare Pages 单文件上限 25 MiB，留余量
MAX_WIDTH = 1224  # 图片最宽 612pt 的 1.5 倍


def read(*path):
    with open(os.path.join(*path), encoding="utf-8") as f:
        return f.read()


# ---- 分章：和博客的 tools/s1-import/import.py 用同样的规则，博客导入时会核对两边目录一致 ----

SLUGS = {
    "部分术语释义": "selected-definitions", "招股说明书概要": "prospectus-summary", "本次发行": "the-offering",
    "合并财务及其他数据概要": "summary-financial-data", "风险因素": "risk-factors",
    "关于前瞻性陈述的特别说明": "forward-looking-statements", "行业、市场及其他数据": "industry-data",
    "所得款项用途": "use-of-proceeds", "股息政策": "dividend-policy", "资本总额": "capitalization", "摊薄": "dilution",
    "管理层对财务状况及经营业绩的讨论与分析": "mdna", "业务": "business",
    "我们的治理结构及其目标": "governance", "管理层": "management", "高管薪酬": "executive-compensation",
    "若干关系及关联人交易": "related-party-transactions", "主要股东及出售股东": "principal-stockholders",
    "股本说明": "description-of-capital-stock", "未来可供出售的股份": "shares-eligible-for-future-sale",
    "对我们A类普通股非美国持有人的重大美国联邦所得税后果": "tax-considerations", "承销": "underwriting",
    "法律事项": "legal-matters", "在何处可以找到更多信息": "additional-information",
    "独立注册会计师事务所报告": "financial-statements", "第二部分": "part-ii", "附件索引": "exhibit-index",
    "签名": "signatures", "授权书": "power-of-attorney", "同步私募配售": "concurrent-private-placement",
}
PAGE_MARK = re.compile(r"<!-- 原文第 (\d+) 页[^>]*-->")
PAGE_START = '<div style="--justify:justify;'
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")


def chapters(md, titles):
    """按 MD 的一级标题分章，返回 [{slug, title, pages: [首页, 末页]}]。同一页开始的几个标题合成一章。"""
    marks = [(int(m.group(1)), m.start(), m.end()) for m in PAGE_MARK.finditer(md)]
    merged = []
    for m in re.finditer(r"^# (.+)$", md, re.M):
        page = sum(1 for _, start, _ in marks if start < m.start()) + 1
        if merged and merged[-1]["page"] == page:
            merged[-1]["titles"].append(m.group(1).strip())
        else:
            merged.append({"titles": [m.group(1).strip()], "page": page})
    # 章首前一页只有图片的，是这一章的整页分隔图（原文目录的锚点在图上），归入这一章
    ends = {n: end for n, _, end in marks}
    for c in merged[1:]:
        p = c["page"] - 1
        if p - 1 in ends and p in ends:
            page = md[ends[p - 1]:ends[p]]
            if "![" in page and not IMAGE.sub("", PAGE_MARK.sub("", page)).strip():
                c["page"] = p
    out, used = [], set()
    for i, c in enumerate(merged):
        slug = next((SLUGS[t] for t in c["titles"] if t in SLUGS), None)
        if i == 0:
            slug = "cover"
        elif c["titles"] == ["Anthropic, PBC"]:  # 财务报表部分的扉页
            slug = "financial-statements-cover"
        base = slug = slug or f"part-{i + 1:02d}"
        n = 2
        while slug in used:  # 例如两份会计师报告
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        default = "封面与目录" if i == 0 else "合并财务报表索引" if slug == "financial-statements-cover" else " · ".join(c["titles"])
        last = merged[i + 1]["page"] - 1 if i + 1 < len(merged) else marks[-1][0]
        out.append({"slug": slug, "title": titles.get(slug, default), "pages": [c["page"], last]})
    return out


def split_pages(doc):
    """译文 HTML → 每页一段"""
    starts = [m.start() for m in re.finditer(re.escape(PAGE_START), doc)]
    end = doc.rfind("</div>", 0, doc.find("\n</text>"))  # 最外层灰底容器的结束标签
    return [doc[s:(starts[i + 1] if i + 1 < len(starts) else end)] for i, s in enumerate(starts)]


# ---- HTML ----

def data_uri(path):
    """图片 → 内嵌的 JPEG。用 JPEG 是因为 Chrome 打印 PDF 会原样保留它，WebP 会被解码成无损位图，PDF 大十倍"""
    from PIL import Image
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        white = Image.new("RGBA", im.size, "white")
        im = Image.alpha_composite(white, im)
    im = im.convert("RGB")
    if im.width > MAX_WIDTH:
        im = im.resize((MAX_WIDTH, round(im.height * MAX_WIDTH / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def notice(m):
    src, tr, e = m["source"], m["translation"], html.escape
    final = src["form_type"] == "424B4"
    filed = datetime.date.fromisoformat(src["filed_date"])
    cap = datetime.datetime.fromisoformat(src["captured_at"].replace("Z", "+00:00"))
    form = "最终招股说明书（Form 424B4）" if final else f" {e(src['form_type'])} 注册声明"
    which = ("这是 Anthropic 首次公开发行的最终招股说明书。一切以 SEC 网站上的英文原文为准。" if final else
             "这是一份初步招股说明书，信息不完整，且可能已被后续修订。一切以 SEC 网站上最新的英文原文为准。")
    return f"""<aside class="s1-notice" role="note">
  <p class="s1-notice-title">译者声明（请先阅读）</p>
  <ul>
    <li>本文是 Anthropic, PBC 于 {filed.year} 年 {filed.month} 月 {filed.day} 日 向美国证券交易委员会（SEC）提交的{form}的<strong>非官方中文译本</strong>。译者与 Anthropic 没有任何关联，本译本未经 Anthropic 审阅或授权。</li>
    <li><strong>翻译方式：</strong>从 SEC EDGAR 下载 HTM 原文后，交由 Claude 以多代理并行方式翻译，再经过多轮 AI 审校，最后由人工检查排版后定稿。<strong>人工没有检查、也没有能力检查译文与原文的一致性</strong>，译文可能存在错译、漏译、数字或术语错误。</li>
    <li><strong>原文采集时间：</strong>{cap:%Y-%m-%d %H:%M} UTC（北京时间 {cap + datetime.timedelta(hours=8):%Y-%m-%d %H:%M}）。<strong>原文：</strong><a href="{e(src['url'])}" rel="noopener">SEC EDGAR</a>。<strong>译本版本：</strong>v{tr['version']}（{tr['released']} 定稿）。</li>
    <li>{which}</li>
    <li>本文仅供学习参考，不构成任何投资建议、要约或要约邀请。译者不对译文的准确性、完整性及任何使用后果承担任何责任，读者据此作出的一切决定及其后果均由读者自行承担。</li>
    <li>原文及其中文字、图表、商标的全部权利归 Anthropic, PBC 及相应权利人所有。如权利人认为本文不宜公开，请发邮件到 <a href="mailto:{e(tr['contact'])}">{e(tr['contact'])}</a>，我会立即删除。</li>
  </ul>
</aside>"""


def build_html(root=ROOT):
    """返回完整 HTML 文本"""
    m = json.loads(read(root, "metadata.json"))
    src, tr, e = m["source"], m["translation"], html.escape
    md = read(root, tr["files"]["markdown"]["path"])
    pages = split_pages(read(root, tr["files"]["html"]["path"]))
    toc = chapters(md, tr.get("chapter_titles", {}))
    if len(PAGE_MARK.findall(md)) != len(pages) or toc[-1]["pages"][1] != len(pages):
        raise ValueError(f"页数对不上：MD {len(PAGE_MARK.findall(md))} 页，HTML {len(pages)} 页，目录到第 {toc[-1]['pages'][1]} 页")

    # 中文版配图优先，没有中文版的用原图
    dirs = [os.path.join(root, tr["files"]["translated_images_dir"]), os.path.join(root, src["files"]["assets_dir"])]
    cache = {}

    def embed(match):
        name = os.path.basename(urllib.parse.unquote(match.group(1)))
        if name not in cache:
            path = next((p for p in (os.path.join(d, name) for d in dirs) if os.path.exists(p)), None)
            if not path:
                raise ValueError(f"找不到配图 {name}")
            cache[name] = data_uri(path)
        return f'src="{cache[name]}"'

    sections, items = [], []
    for c in toc:
        lo, hi = c["pages"]
        body = "".join(pages[lo - 1:hi]).replace(PAGE_START, PAGE_START.replace("<div", '<div class="s1-sheet"'))
        body = re.sub(r'src="(?!data:)([^"]+)"', embed, body)
        sections.append(f'<section id="ch-{c["slug"]}">\n<h2 class="dl-ch">{e(c["title"])}</h2>\n'
                        f'<div class="s1-sheets" data-first-page="{lo}"><div class="s1-sheets-inner">{body}</div></div>\n</section>')
        items.append(f'      <li><a href="#ch-{c["slug"]}">{e(c["title"])}</a><small>第 {lo if lo == hi else f"{lo}–{hi}"} 页</small></li>')

    v = "v" + tr["version"]
    cap = datetime.datetime.fromisoformat(src["captured_at"].replace("Z", "+00:00"))
    contact = e(tr["contact"])
    values = {
        "BOOK": BOOK, "VERSION": v, "DATE": tr["released"], "FORM": e(src["form_type"]), "FILED": src["filed_date"],
        "DESCRIPTION": f"Anthropic, PBC {e(src['form_type'])}（{src['filed_date']} 提交）的非官方中文译本 {v}，AI 翻译，译文一致性未经人工核对",
        "CAPTURED": f"{cap:%Y-%m-%d %H:%M}", "SOURCE": e(src["url"]), "URL": e(tr["online_url"]), "DOWNLOAD": e(tr["download_url"]),
        "NOTICE": notice(m), "TOC": "\n".join(items), "SECTIONS": "\n".join(sections),
        "RIGHTS": f'<p class="s1-rights">原文及其中文字、图表、商标的全部权利归 Anthropic, PBC 及相应权利人所有，本站仅提供非官方 AI 译本，仅供参考，不构成投资建议，后果自负。下架请求：<a href="mailto:{contact}">{contact}</a>。</p>',
    }
    template = read(HERE, "download.html")
    return re.sub(r"@@([A-Z]+)@@", lambda x: values[x.group(1)], template)


# ---- Markdown ----

MD_IMAGE = re.compile(r"!\[[^\]]*\]\(<?([^)>]+)>?\)")


def build_markdown(path, root=ROOT):
    """译文 MD 加上它引用的配图，打成 zip，解压后离线也能看。文字不变；没有中文版的几张原图在 source/ 里，
    改放到 原图/ 下、改写链接。文件时间固定为定稿日期，同一版本每次生成的内容相同"""
    tr = json.loads(read(root, "metadata.json"))["translation"]
    path_md = tr["files"]["markdown"]["path"]
    md, images = read(root, path_md), {}
    for link in sorted(set(MD_IMAGE.findall(md))):
        name = f"原图/{os.path.basename(link)}" if link.startswith("../") else link
        md = md.replace(f"(<{link}>)", f"(<{name}>)")
        images[name] = os.path.normpath(os.path.join(root, os.path.dirname(path_md), link))
    stem = f"anthropic-s1-zh-unofficial-v{tr['version']}"
    date = (*map(int, tr["released"].split("-")), 0, 0, 0)
    with zipfile.ZipFile(path, "w") as z:
        def add(name, data, compress):
            info = zipfile.ZipInfo(f"{stem}/{name}", date)
            info.external_attr = 0o644 << 16
            z.writestr(info, data, compress)

        add(stem + ".md", md, zipfile.ZIP_DEFLATED)
        for name, src in images.items():
            with open(src, "rb") as f:  # 缺图时在这里报错
                add(name, f.read(), zipfile.ZIP_STORED)


# ---- PDF ----

# CJK 部首补充（U+2E80–2EFF）没有 NFKC 映射，按 Unicode EquivalentUnifiedIdeograph.txt 对应到常用汉字
SUPPLEMENT = dict(zip(
    "⺁⺅⺆⺇⺉⺊⺋⺌⺍⺎⺏⺐⺒⺓⺔⺕⺖⺗⺘⺙⺛⺜⺝⺞⺟⺠⺡⺢⺣⺤⺥⺦⺧⺨⺩⺪⺫⺬⺭⺮⺯⺰⺱⺲⺳⺹⺺⺻⺼⺽⺾⺿⻀⻁⻂⻃⻄⻅⻆⻈⻉⻊⻋⻌⻍⻎⻏⻐⻑⻒⻓⻔⻖⻗⻘⻙⻚⻛⻜⻝⻟⻠⻢⻣⻤⻥⻦⻧⻨⻩⻪⻫⻬⻭⻮⻯⻰⻱⻲⻳",
    "厂亻冂几刂卜㔾小小兀尣尢巳幺彑彐忄㣺扌攵旡日月歺母民氵氺灬爫爫丬牛犭王疋罒示礻竹糹纟罓罒㓁耂肀聿月臼艹艹艹虎衤覀西见角讠贝足车辶辶辶阝钅長镸长门阝雨青韦页风飞食飠饣马骨鬼鱼鸟卤麦黄黾斉齐歯齿竜龙龜亀龟"))
RADICAL = re.compile(rb"<([0-9A-Fa-f]{4})>")


def fix_tounicode(data):
    """Chrome 内嵌中文字体时把部分汉字的文字层写成形近的部首字符，复制和搜索会出错；改回对应的汉字"""
    def sub(m):
        cp = int(m.group(1), 16)
        if 0x2E80 <= cp <= 0x2FDF:  # CJK 部首补充（查表）、康熙部首（NFKC）
            n = SUPPLEMENT.get(chr(cp)) or unicodedata.normalize("NFKC", chr(cp))
            if len(n) == 1 and ord(n) <= 0xFFFF and not 0x2E80 <= ord(n) <= 0x2FDF:
                return b"<%04X>" % ord(n)
        return m.group(0)
    return RADICAL.sub(sub, data)


def fix_pdf(path, title, meta):
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    import pikepdf

    w = PdfWriter(clone_from=path)
    for obj in list(w._objects):  # 所有字体，包括表单 XObject、Type 3 字形里用到的
        if isinstance(obj, DictionaryObject) and "/ToUnicode" in obj:
            data = obj["/ToUnicode"].get_object().get_data()
            new = fix_tounicode(data)
            if new != data:
                s = DecodedStreamObject()
                s.set_data(new)
                obj[NameObject("/ToUnicode")] = w._add_object(s)
    form, version = meta["source"]["form_type"], "v" + meta["translation"]["version"]
    w.add_metadata({
        "/Title": title,
        "/Author": "非官方译本（译者与 Anthropic, PBC 无关）",
        "/Subject": f"Anthropic, PBC Form {form} 的非官方中文译本 {version}。AI 翻译，译文一致性未经人工核对，以 SEC 英文原文为准；仅供参考，不构成投资建议，后果自负。原文权利归 Anthropic, PBC 及相应权利人所有。",
        "/Keywords": f"非官方译本, AI 翻译, Anthropic, {form}",
    })
    w._root_object[NameObject("/PageMode")] = NameObject("/UseOutlines")  # 打开时显示书签栏
    w.write(path)
    # 带标签的 PDF 有几万个未压缩的结构对象（约 10 MB），收进对象流里压缩，内容不变
    with pikepdf.open(path, allow_overwriting_input=True) as pdf:
        pdf.save(path, object_stream_mode=pikepdf.ObjectStreamMode.generate, compress_streams=True)


# 内嵌字体只应是这些；多出别的（如 Medium、SemiBold 字重）说明打印环境的字体变了，标题会和以往版本不同
FONTS = {"Inter-Regular", "Inter-Bold", "NotoSansCJKsc-Regular", "NotoSansCJKsc-Bold", "NotoSansCJKjp-Regular",
         "NotoSerifCJKsc-Regular", "NotoSerifCJKsc-Bold", "LiberationSans-Bold", "LiberationSerif",
         "LiberationSerif-Bold", "LiberationSerif-Italic", "DejaVuSans"}


def embedded_fonts(reader):
    names = set()
    for i in range(1, len(reader.xref_objStm) + sum(map(len, reader.xref.values())) + 1):
        obj = reader.get_object(i)
        if isinstance(obj, dict) and obj.get("/Type") == "/FontDescriptor":
            names.add(str(obj["/FontName"]).lstrip("/").split("+")[-1])
    return names


def check_pdf(path, pages, titles):
    """页数、页面尺寸、每页的「非官方」标记、文字层、书签、字体、页内链接、元数据、标签结构"""
    from pypdf import PdfReader

    def need(ok, msg):
        if not ok:
            raise ValueError("PDF " + msg)

    r = PdfReader(path)
    need(len(r.pages) == pages, f"有 {len(r.pages)} 页，应为 {pages} 页（声明页 + 原文页 + 末页声明）")
    for i, p in enumerate(r.pages, 1):
        text = p.extract_text() or ""
        need("非官方" in text, f"第 {i} 页找不到「非官方」标记")
        need(not re.search("[\u2e80-\u2fdf]", text), f"第 {i} 页的文字层还有部首字符")
        size = (round(float(p.mediabox.width)), round(float(p.mediabox.height)))
        need(size in ((612, 810), (792, 630)), f"第 {i} 页尺寸 {size}，应为 612×810pt（原文横版页 792×630pt）")
    marks = [x.title for part in r.outline if isinstance(part, list) for x in part]
    need(marks == titles, f"的章节书签和目录不同：{[m for m in marks if m not in titles][:3] or len(marks)}")
    fonts = embedded_fonts(r)
    need("Inter-Regular" in fonts and fonts <= FONTS, f"内嵌的字体和以往版本不同：{', '.join(sorted(fonts - FONTS)) or '缺少 Inter'}")
    dests = r.named_destinations
    lost = {str(a["/Dest"]) for p in r.pages for a in (x.get_object() for x in p.get("/Annots", []))
            if a.get("/Subtype") == "/Link" and "/Dest" in a and dests.get(str(a["/Dest"])) is None}
    need(not lost, f"里 {len(lost)} 个链接目标没有落到任何页：{', '.join(sorted(lost)[:5])}")
    need("非官方" in (r.metadata.title or "") and "非官方" in (r.metadata.author or ""), "元数据缺少「非官方」标题或作者")
    need("/StructTreeRoot" in r.trailer["/Root"], "没有标签结构（屏幕阅读器读不了）")


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("html", "pdf"):
        sys.exit(__doc__)
    step, out = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    meta = json.loads(read(ROOT, "metadata.json"))
    base = os.path.join(out, f"anthropic-s1-zh-unofficial-v{meta['translation']['version']}")
    if step == "html":
        doc = build_html()
        with open(base + ".html", "w", encoding="utf-8") as f:
            f.write(doc)
        build_markdown(base + "-markdown.zip")
        done = [base + ".html", base + "-markdown.zip"]
    else:
        doc = read(base + ".html")
        titles = [html.unescape(t) for t in re.findall(r'<h2 class="dl-ch">([^<]+)</h2>', doc)]
        fix_pdf(base + ".pdf", re.search(r"<title>([^<]+)</title>", doc).group(1), meta)
        try:
            check_pdf(base + ".pdf", doc.count('<div class="s1-sheet"') + 2, titles)
        except ValueError as e:
            sys.exit(f"::error::{e}")  # 在 Actions 页面顶部直接显示原因
        done = [base + ".html", base + ".pdf", base + "-markdown.zip"]
        with open(os.path.join(out, "SHA256SUMS"), "w") as f:
            for p in done:
                with open(p, "rb") as b:
                    f.write(f"{hashlib.sha256(b.read()).hexdigest()}  {os.path.basename(p)}\n")
    for p in done:
        size = os.path.getsize(p)
        if size > MAX_BYTES:
            sys.exit(f"{p} 有 {size / 1048576:.1f} MiB，超过 {MAX_BYTES // 1048576} MiB")
        print(f"{os.path.basename(p)}  {size / 1048576:.1f} MiB")


if __name__ == "__main__":
    main()
