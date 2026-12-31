#!/usr/bin/env python3
"""
notice.py -- 给译文 HTML 和 MD 的开头加译者声明（v2.0.2 起，build.sh 的最后一步）。

用法:
  python3 notice.py METADATA.json IN.html OUT.html IN.md OUT.md

文件单独传出去时，读者也能看到这是非官方的 AI 译文，并找得到最新版：在线阅读指向博客的阅读器，下载指向本仓库的 Release，
两个网址都不带版本号，发新版后也不会失效。版本号、日期和网址取自 metadata.json。

不影响版式：HTML 的声明放在全部原文页之前，不在任何一页里面；MD 的声明放在标题下面。去掉两行标记之间的内容，
就和没加声明的文件逐字节相同（test_release.py 核对）。download.py 按原文页切分 HTML，不会带上这段，它有自己的完整声明。
别处怎么用这些文件、要不要另加声明，由使用的一方决定，这里不为它们做特殊处理。
"""
import html, json, re, sys

BEGIN, END = "<!-- 译者声明 -->", "<!-- 译者声明结束 -->"
BLOCK = re.compile(re.escape(BEGIN) + ".*?" + re.escape(END) + r"\n*", re.S)


def sentences(meta, strong, link):
    """声明的三段文字；strong、link 是给文字加粗、加链接的函数"""
    src, tr = meta["source"], meta["translation"]
    return [
        f"本文是 Anthropic, PBC 招股说明书（Form {src['form_type']}，{src['filed_date']} 提交）的{strong('非官方中文译本')}，"
        f"版本 v{tr['version']}（{tr['released']}），与 Anthropic 没有关联。"
        f"译文由 AI 翻译，{strong('未经人工逐句校对')}，一切以 {link('SEC 网站上的英文原文', src['url'])}为准。",
        "仅供参考，不构成投资建议。原文及其中文字、图表、商标的权利归 Anthropic, PBC 及相应权利人所有。",
        f"最新版：{link('在线阅读', tr['online_url'])} · {link('下载 PDF、HTML 或 Markdown', tr['download_url'])}",
    ]


def html_block(meta):
    text = sentences(meta, lambda t: f"<strong>{t}</strong>",
                     lambda t, url: f'<a href="{html.escape(url)}" style="color:#0b57d0">{t}</a>')
    # 宽度和原文页一样是 612pt。break-after：打印时声明单独占一页，后面各页的分页和不加声明时一样
    style = ("box-sizing:border-box;width:612pt;margin:10px auto;padding:10pt 14pt;border:1px solid #d0d7de;border-left:4px solid #9a6700;"
             "background-color:#fff;color:#1f2328;font-family:'Helvetica','PingFang SC','Hiragino Sans GB','Noto Sans CJK SC','Microsoft YaHei',sans-serif;"
             "font-size:10.5pt;line-height:1.7;break-after:page")
    body = "".join(f'<p style="margin:4pt 0 0">{t}</p>' for t in text)
    return f'{BEGIN}<div role="note" style="{style}"><strong>译者声明</strong>{body}</div>{END}\n'


def md_block(meta):
    text = sentences(meta, lambda t: f"**{t}**", lambda t, url: f"[{t}]({url})")
    return f"{BEGIN}\n\n" + "\n>\n".join(f"> {t}" for t in ["**译者声明**", *text]) + f"\n\n{END}\n\n"


def insert(text, anchor, block):
    """把声明插在 anchor 后面；anchor 必须只出现一次，也不能已经有声明"""
    if text.count(anchor) != 1 or BEGIN in text:
        sys.exit(f"notice.py: {anchor.strip()!r} 应当只出现一次，且文件里还没有译者声明")
    return text.replace(anchor, anchor + block)


def strip(text):
    return BLOCK.sub("", text, count=1)


def main():
    meta_path, html_in, html_out, md_in, md_out = sys.argv[1:]
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    for path, out, anchor, block in ((html_in, html_out, "<body>", html_block(meta)),
                                     (md_in, md_out, "# Anthropic, PBC — 招股说明书（中文译本）\n\n", md_block(meta))):
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        with open(out, "w", encoding="utf-8", newline="") as f:
            f.write(insert(text, anchor, block))
    print("notice ok")


if __name__ == "__main__":
    main()
