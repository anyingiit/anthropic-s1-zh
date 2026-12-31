#!/usr/bin/env python3
"""PR 页面上的译文预览：由 release.yml 在 PR 上调用，发版时不用。

    python3 pipeline/release/preview.py markdown DIST OUT   # 把译文 Markdown 排成一个能直接打开的网页，配图内嵌
    node pipeline/release/preview.cjs DIST OUT              # 截 HTML 和 Markdown 的第一屏（PDF 的封面由 pdftoppm 出图）
    python3 pipeline/release/preview.py comment SIZES.json  # 打印 PR 评论的正文，用到的环境变量见 comment()

Markdown 由 GitHub 的接口转成网页，和在 GitHub 上打开看到的一样。仓库里的 Markdown 有 1.3MB，直接在 GitHub 上打开不一定显示得全。
"""
import html, json, os, re, sys, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from download import PAGE_MARK, ROOT, data_uri, read  # noqa: E402

MARK = "<!-- s1-preview -->"  # 找回同一条评论用
LIMIT = 150_000  # GitHub 接口一次最多收 400KB，汉字按转义后的长度算，是原来的两倍
STYLE = """body{max-width:900px;margin:0 auto;padding:24px 16px;font:16px/1.6 -apple-system,"Segoe UI","PingFang SC","Noto Sans CJK SC","Microsoft YaHei",sans-serif;color:#1f2328;background:#fff;overflow-wrap:break-word}
h1,h2{border-bottom:1px solid #d1d9e0;padding-bottom:.3em}h1,h2,h3,h4{line-height:1.25;margin:24px 0 16px}a{color:#0969da}
img{max-width:100%}blockquote{margin:0 0 16px;padding:0 1em;color:#59636e;border-left:.25em solid #d1d9e0}
table{display:block;width:max-content;max-width:100%;overflow:auto;border-collapse:collapse;margin-bottom:16px}
th,td{border:1px solid #d1d9e0;padding:6px 13px}tr:nth-child(2n){background:#f6f8fa}hr{border:0;border-top:4px solid #d1d9e0;margin:24px 0}"""


def split(md, limit=LIMIT):
    """在“原文第 N 页”的标记处切开，每段不超过 limit 字节；接起来和原文相同"""
    cuts = [0] + [m.end() for m in PAGE_MARK.finditer(md)] + [len(md)]
    parts, start = [], 0
    for a, b in zip(cuts, cuts[1:]):
        if a > start and len(md[start:b].encode()) > limit:
            parts.append(md[start:a])
            start = a
    return parts + [md[start:]]


def render(text):
    """GitHub 的 Markdown 转网页接口"""
    req = urllib.request.Request(
        "https://api.github.com/markdown", json.dumps({"text": text, "mode": "markdown"}).encode(),
        {"Authorization": "Bearer " + os.environ["GH_TOKEN"], "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode()
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub 的 Markdown 接口返回 {e.code}：{e.read(500).decode(errors='replace')}")


def embed(page, base):
    """网页里的本地图片换成内嵌图片；缺图时在 data_uri 里报错"""
    def sub(m):
        src = urllib.parse.unquote(html.unescape(m.group(2)))
        return m.group(0) if re.match(r"https?:|data:", src) else m.group(1) + data_uri(os.path.join(base, src)) + m.group(3)
    # GitHub 会给图片包一层指向图片文件的链接，单个网页里点了会打不开，去掉
    page = re.sub(r'<a\b[^>]*>(<img\b[^>]*>)</a>', r"\1", page)
    return re.sub(r'(<img\b[^>]*?\bsrc=")([^"]*)(")', sub, page)


def build_markdown_page(out, root=ROOT, render=render):
    tr = json.loads(read(root, "metadata.json"))["translation"]
    path = tr["files"]["markdown"]["path"]
    body = embed("\n".join(map(render, split(read(root, path)))), os.path.join(root, os.path.dirname(path)))
    title = f"Markdown 预览 · 招股说明书非官方中文译本 v{tr['version']}"
    with open(out, "w", encoding="utf-8") as f:
        f.write(f'<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                f"<title>{title}</title><style>{STYLE}</style></head><body>\n{body}\n</body></html>\n")


def comment(sizes, env):
    """评论正文。sizes 是 {"html": 字节数, "pdf": …, "markdown": …}；
    env 里要有 VERSION、SHA、DAYS（保留天数）、IMAGES（图片网址的前缀），以及 HTML_URL、PDF_URL、MARKDOWN_URL"""
    kinds = [("html", "HTML", "打开第一屏"), ("pdf", "PDF", "封面"), ("markdown", "Markdown", "打开第一屏")]
    row = lambda cells: "| " + " | ".join(cells) + " |"
    url = lambda k: env[k.upper() + "_URL"]
    return "\n".join([
        MARK, f"### 译文预览 {env['VERSION']}", "",
        "点图片或链接，在浏览器里打开完整文件，不用解压。", "",
        row(f"[**打开 {name}**]({url(k)})<br>{sizes[k] / 1048576:.1f} MB" for k, name, _ in kinds),
        row(["---"] * 3),
        row(f'<a href="{url(k)}"><img src="{env["IMAGES"]}/{k}.jpg" width="270" alt="{name} {alt}"></a>' for k, name, alt in kinds), "",
        f"由提交 {env['SHA']} 生成，推送新改动后自动更新。打开文件要先登录 GitHub，链接保留 {env['DAYS']} 天；过期后在 Checks 里重新运行 Release 就有新的。", "",
    ])


def main():
    if sys.argv[1:2] == ["markdown"] and len(sys.argv) == 4:
        dist, out = sys.argv[2:]
        os.makedirs(out, exist_ok=True)
        version = json.loads(read(ROOT, "metadata.json"))["translation"]["version"]
        path = os.path.join(out, f"anthropic-s1-zh-unofficial-v{version}-markdown.html")
        build_markdown_page(path)
        files = {"html": os.path.join(dist, f"anthropic-s1-zh-unofficial-v{version}.html"),
                 "pdf": os.path.join(dist, f"anthropic-s1-zh-unofficial-v{version}.pdf"), "markdown": path}
        with open(os.path.join(out, "sizes.json"), "w") as f:
            json.dump({k: os.path.getsize(p) for k, p in files.items()}, f)
    elif sys.argv[1:2] == ["comment"] and len(sys.argv) == 3:
        print(comment(json.loads(read(sys.argv[2])), os.environ), end="")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
