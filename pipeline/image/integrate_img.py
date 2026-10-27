#!/usr/bin/env python3
# integrate_img.py <in.html> <out.html> <in.md> <out.md>
# Overlays reviewed Chinese image text (img/fit/*.json) onto <img> tags as live text; MD links to rendered JPGs.
import json, re, sys, os, html, glob
from PIL import Image
fin, fout, mdin, mdout = sys.argv[1:5]
FAM = {'serif': "'Songti SC','STSong','Noto Serif SC','Noto Serif CJK SC',serif",
       'sans': "'PingFang SC','Noto Sans SC','Noto Sans CJK SC','Microsoft YaHei',sans-serif"}
fits = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob('img/fit/*.json')}
VA = {'top': 'flex-start', 'middle': 'center', 'bottom': 'flex-end'}

def overlay(stem, W, H):
    f = fits[stem]; k = W / f['w']; out = []
    for b in f['blocks']:
        x0, y0, x1, y1 = b['bbox']; pad = b.get('pad', 4)
        if b.get('bg', 'auto') != 'none':
            out.append(f'<div style="position:absolute;left:{(x0-pad)*k:.2f}pt;top:{(y0-pad)*k:.2f}pt;'
                       f'width:{(x1-x0+2*pad)*k:.2f}pt;height:{(y1-y0+2*pad)*k:.2f}pt;background:{b["bg"]}"></div>')
        st = (f'position:absolute;left:{x0*k:.2f}pt;top:{y0*k:.2f}pt;width:{(x1-x0)*k:.2f}pt;height:{(y1-y0)*k:.2f}pt;'
              f'display:flex;flex-direction:column;justify-content:{VA.get(b.get("valign","top"),"flex-start")};white-space:pre-wrap;word-break:break-word;'
              f'font-family:{FAM[b.get("font","sans")]};font-size:{b["size_fit"]*k:.2f}pt;font-weight:{b.get("weight",400)};'
              f'color:{b.get("color","#111")};text-align:{b.get("align","left")};text-align-last:auto;text-indent:0;letter-spacing:normal;word-spacing:normal;line-height:{b.get("lh",1.35)};'
              f'font-style:{"italic" if b.get("italic") else "normal"}')
        out.append(f'<div class="zhimg" style="{st}"><span>{html.escape(b["zh"])}</span></div>')
    return ''.join(out)

h = open(fin, encoding='utf8').read(); n = 0
def rep(m):
    global n
    tag = m.group(0); name = re.search(r'_files/([^"]+?)\.jpg"', tag)
    if not name or name.group(1) not in fits or not fits[name.group(1)]['blocks']: return tag
    W = float(re.search(r'width:([\d.]+)pt', tag).group(1)); H = float(re.search(r'height:([\d.]+)pt', tag).group(1))
    n += 1
    return (f'<div style="position:relative;width:{W}pt;height:{H}pt;overflow:hidden">'
            + tag.replace('style="', 'style="display:block;', 1) + overlay(name.group(1), W, H) + '</div>')
h = re.sub(r'<img [^>]*>', rep, h)
open(fout, 'w', encoding='utf8').write(h)
print('html overlays', n)

os.makedirs(os.path.join(os.path.dirname(mdout) or '.', '图片中文版'), exist_ok=True)
md = open(mdin, encoding='utf8').read(); m2 = 0
def repmd(m):
    global m2
    stem = m.group(2)
    if stem in fits and fits[stem]['blocks'] and os.path.exists(f'img/out/{stem}.png'):
        dst = os.path.join(os.path.dirname(mdout) or '.', '图片中文版', stem + '.jpg')
        if not os.path.exists(dst): Image.open(f'img/out/{stem}.png').convert('RGB').save(dst, quality=85)
        m2 += 1
        return f'![{m.group(1)}](<图片中文版/{stem}.jpg>)'
    return m.group(0)
md = re.sub(r'!\[([^\]]*)\]\(<[^>]*_files/([^>]+?)\.jpg>\)', repmd, md)
open(mdout, 'w', encoding='utf8').write(md)
print('md images', m2)
