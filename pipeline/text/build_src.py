import lxml.html, json, re, collections
doc=lxml.html.parse('tagged.html').getroot()
units=json.load(open('units_raw.json'))
# page index
pages=[d for d in doc.iter('div') if 'height:792pt' in (d.get('style') or '') and 'margin:10px auto' in (d.get('style') or '')]
for n,p in enumerate(pages): p.set('data-p',str(n))
RUN={f.get('data-r'):f for f in doc.xpath('//font[@data-r]')}
def sty(s):
    d={}
    for part in (s or '').split(';'):
        if ':' in part:
            k,v=part.split(':',1); d[k.strip()]=v.strip()
    return d
KEY=('font-family','font-size','font-style','font-weight','text-decoration','color','top')
def rkey(f):
    d=sty(f.get('style')); a=f.find('.//a[@href]')
    return (tuple(d.get(k,'') for k in KEY), a.get('href') if a is not None else None)
def pageof(f):
    for a in f.iterancestors():
        if a.get('data-p') is not None: return int(a.get('data-p'))
    return -1
BL=re.compile(r'[  ]{3,}')
out=[]
for n,u in enumerate(units):
    segs=[]  # (key,text)
    for li,lr in enumerate(u['lruns']):
        for ri,r in enumerate(lr):
            f=RUN[r]; t=f.text_content(); k=rkey(f)
            if li>0 and ri==0 and segs:
                pk,pt_=segs[-1]
                if not re.search(r'[\s ]$',pt_) and not pt_.endswith('-') and not pt_.endswith('—'):
                    segs[-1]=(pk,pt_+' ')
            if segs and segs[-1][0]==k: segs[-1]=(k,segs[-1][1]+t)
            else: segs.append((k,t))
    cnt=collections.Counter()
    for k,t in segs: cnt[k[0]]+=len(t.strip())
    base=cnt.most_common(1)[0][0]
    tags={}; src=''
    for k,t in segs:
        t=BL.sub('{{BLANK}}',t)
        if k[0]==base and k[1] is None: src+=t; continue
        name=None
        for nm,v in tags.items():
            if v==list(k): name=nm
        if name is None:
            name=('a' if k[1] else 's')+str(len(tags)+1); tags[name]=list(k)
        # leading/trailing spaces outside tag
        lead=t[:len(t)-len(t.lstrip())]; trail=t[len(t.rstrip()):]
        core=t.strip()
        if core: src+=f'{lead}<{name}>{core}</{name}>{trail}'
        else: src+=t
    src=re.sub(r'\s+',' ',src.replace(' ',' ')).strip()
    out.append(dict(i=n,page=pageof(RUN[u['lruns'][0][0]]),src=src,base=list(base),tags=tags))

# ---- cross-page continuation linking
LINE={d.get('data-l'):d for d in doc.xpath('//div[@data-l]')}
def pagelevel(u):
    L=LINE[u['lines'][0]]
    return not any(a.tag=='table' for a in L.iterancestors())
from collections import defaultdict
bypage=defaultdict(list)
for o,u in zip(out,units):
    if pagelevel(u): bypage[o['page']].append(o['i'])
TERM=re.compile(r'[.:;!?”)\]]$')
links=0
for p in sorted(bypage):
    if p+1 not in bypage: continue
    cands=bypage[p]
    nxt=[i for i in bypage[p+1] if re.sub(r'</?[sa]\d+>','',out[i]['src']) not in ('Table of Contents',) and not re.fullmatch(r'[\dA-Za-z\-]{1,6}',out[i]['src'])]
    if not nxt: continue
    j=nxt[0]
    size=out[j]['base'][1]
    # last candidate on page p with same size and not terminal
    prev=[i for i in cands if out[i]['base'][1]==size and not re.fullmatch(r'[\divxlcF\-]{1,6}',out[i]['src'])]
    if not prev: continue
    i=prev[-1]
    # must be the last same-size para (footnotes are smaller); text must not end with terminal punct
    t=re.sub(r'</?[sa]\d+>','',out[i]['src']).rstrip()
    if TERM.search(t): continue
    # the previous unit must have a full last line: approximate by >=2 lines or long text
    if len(units[i]['lines'])<2 and len(t)<60: continue
    if j<=i: continue
    out[i]['next']=j; out[j]['prev']=i; links+=1
print('cross-page links',links)
json.dump(out,open('units.json','w'),ensure_ascii=False)
open('tagged2.html','w',encoding='utf-8').write('<!DOCTYPE html>\n'+lxml.html.tostring(doc,encoding='unicode'))
# unique strings
uniq=collections.OrderedDict()
def chain_src(o):
    parts=[o['src']]; k=o
    while 'next' in k:
        k=out[k['next']]; parts.append(k['src'])
    return ' ⟪P⟫ '.join(parts)
for o in out:
    if 'prev' in o: continue
    uniq.setdefault(chain_src(o),[]).append(o['i'])
print('units',len(out),'unique',len(uniq),'pages',len(pages))
print('words total',sum(len(o['src'].split()) for o in out),'unique words',sum(len(s.split()) for s in uniq))
strings=[dict(id=k,src=s,n=len(v),first=v[0],page=out[v[0]]['page']) for k,(s,v) in enumerate(uniq.items())]
json.dump(strings,open('strings.json','w'),ensure_ascii=False)
for s in strings[:5]+strings[300:310]: print(s)
