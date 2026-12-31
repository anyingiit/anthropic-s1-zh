import lxml.html, lxml.etree as ET, json, re, sys, html as H
SRCURL='https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm'
IMGPREFIX=sys.argv[3] if len(sys.argv)>3 else '../source/Anthropic, PBC - 424B4_files/'
tr=json.load(open(sys.argv[1]))          # {src: zh}
OUT=sys.argv[2]
doc=lxml.html.parse('tagged2.html').getroot()
units=json.load(open('units.json')); raw=json.load(open('units_raw.json'))
M={k:[v*0.75 for v in vals] for k,vals in json.load(open('measure.json')).items()}
RUN={f.get('data-r'):f for f in doc.xpath('//font[@data-r]')}
LINE={d.get('data-l'):d for d in doc.xpath('//div[@data-l]')}
def sty(s):
    d={}
    for part in (s or '').split(';'):
        if ':' in part:
            k,v=part.split(':',1); d[k.strip()]=v.strip()
    return d
def pt(v,dflt=0.0):
    try: return float(str(v).replace('pt',''))
    except: return dflt
SERIF="'Georgia','Songti SC','STSong','Noto Serif CJK SC','Source Han Serif SC','SimSun',serif"
SANS="'Helvetica','PingFang SC','Hiragino Sans GB','Noto Sans CJK SC','Microsoft YaHei',sans-serif"
def fam(f):
    if 'Helvetica' in f or 'Arial' in f: return SANS
    if 'Wingdings' in f: return f
    return SERIF
KEY=('font-family','font-size','font-style','font-weight','text-decoration','color','top')
def css_of(key, base=False):
    d=dict(zip(KEY,key)); out=[]
    if d['font-family']: out.append('font-family:'+fam(d['font-family']))
    for k in ('font-size','font-style','font-weight','text-decoration','color'):
        if d[k]: out.append(f'{k}:{d[k]}')
    if d['top'] and not base: out.append(f"position:relative;top:{d['top']}")
    return ';'.join(out)
TAG=re.compile(r'<(/?)([sa]\d+)>')
def render(zh, u):
    tags=u['tags']; out=[]; pos=0; stack=[]
    s=zh
    parts=[]
    for m in TAG.finditer(s):
        parts.append(('t',s[pos:m.start()])); parts.append(('c' if m.group(1) else 'o',m.group(2))); pos=m.end()
    parts.append(('t',s[pos:]))
    res=''
    for kind,v in parts:
        if kind=='t':
            res+=H.escape(v).replace('{{BLANK}}',' '*10)
        elif kind=='o':
            if v not in tags: continue
            key,href=tags[v]
            c=css_of(key)
            if href:
                if href.startswith(SRCURL): href=href[len(SRCURL):]
                res+=f'<span style="{c}"><a href="{H.escape(href)}" style="color:inherit;text-decoration:inherit">'
            else: res+=f'<span style="{c}">'
        else:
            if v not in tags: continue
            res+='</a></span>' if tags[v][1] else '</span>'
    return res
missing=0
UZH={}
for u in units:
    if 'prev' in u: continue
    chain=[u]
    while 'next' in chain[-1]: chain.append(units[chain[-1]['next']])
    key=' ⟪P⟫ '.join(c['src'] for c in chain)
    zh=tr.get(key)
    if zh is None: continue
    parts=[p.strip() for p in zh.split('⟪P⟫')]
    if len(parts)!=len(chain):
        print('chain mismatch',u['i'],len(parts),len(chain),file=sys.stderr)
        parts=[' '.join(parts)]+['']*(len(chain)-1)
    # rebalance unclosed tags across split
    for c,p in zip(chain,parts): UZH[c['i']]=p
for u,r in zip(units,raw):
    zh=UZH.get(u['i'])
    if zh is None: missing+=1; continue
    Ls=[LINE[l] for l in r['lines']]
    L0=Ls[0]; L0d=sty(L0.get('style'))
    body=[[RUN[x] for x in lr] for lr in r['lruns']]
    def left(f): return pt(sty(f.get('style')).get('left'))
    def right(f): return left(f)+M[f.get('data-r')][2]
    l0=left(body[0][0])
    tops=[pt(sty(L.get('style')).get('top')) for L in Ls]
    if len(Ls)>1:
        bl=min(left(lr[0]) for lr in body[1:]); pitch=tops[1]-tops[0]
    else:
        bl=l0; pitch=None
    R=max(right(f) for lr in body for f in lr)
    bd=dict(zip(KEY,u['base'])); size=pt(bd['font-size'],10)
    if not pitch or pitch<=0: pitch=round(size*1.25,2)
    cw=pt(L0d.get('width'),612)
    lh0=pt(L0d.get('line-height'),size)
    align='left'; width=None; leftpos=bl
    if len(Ls)>1:
        width=R-bl
        align='justify' if 'justify' in L0d.get('text-align','') else 'left'
    else:
        c=(l0+R)/2
        if abs(c-cw/2)<2.5 and l0>3: align='center'; leftpos=0; width=cw
        elif l0>cw*0.5 and abs(R-(cw-3))<6: align='right'; leftpos=0; width=R
        else:
            maxr = cw-72 if cw>=600 else cw-1
            width=max(R,maxr)-l0
    indent=l0-bl
    ids=[e.get('id') for lr in body for f in lr for e in f.iter() if e.get('id')]
    # remove body runs
    for lr in body:
        for f in lr:
            f.getparent().remove(f)
    for L in Ls[1:]:
        if len(L)==0 and not (L.text or '').strip(): L.getparent().remove(L)
    st=(f"position:absolute;top:{(lh0-pitch)/2:.2f}pt;left:{leftpos:.2f}pt;width:{width:.2f}pt;"
        f"line-height:{pitch:.2f}pt;{css_of(u['base'],base=True)};text-indent:{indent:.2f}pt;text-align:{align};"
        f"text-align-last:{'center' if align=='center' else ('right' if align=='right' else 'left')};white-space:normal;word-break:break-word;line-break:strict")
    anchors=''.join(f'<a id="{H.escape(i)}"></a>' for i in ids)
    # 原文这一段的行数与首末行间距，供 line_spacing.py 放宽行距时用（用完即删，不进最终 HTML）
    box=f' data-box="{len(Ls)} {tops[-1]-tops[0]:.2f}"' if len(Ls)>1 else ''
    frag=lxml.html.fragment_fromstring(f'<div class="zh"{box} style="{st}">{anchors}{render(zh,u)}</div>')
    L0.append(frag)
print('missing',missing,file=sys.stderr)
# fix links & images
for a in doc.xpath('//a[@href]'):
    h=a.get('href')
    if h.startswith(SRCURL+'#'): a.set('href',h[len(SRCURL):])
for img in doc.xpath('//img[@src]'):
    s=img.get('src')
    if '_files/' in s: img.set('src',IMGPREFIX.replace(' ','%20')+s.split('_files/',1)[1])
for el in doc.iter():
    if not isinstance(el.tag,str): continue
    for a in ('data-r','data-l','data-c','data-p'):
        if a in el.attrib: del el.attrib[a]
for s in doc.xpath('//script'): s.drop_tree()
open(OUT,'w',encoding='utf-8').write('<!DOCTYPE html>\n'+lxml.html.tostring(doc,encoding='unicode'))
