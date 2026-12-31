import lxml.html, json, re, collections, statistics
doc=lxml.html.parse('clean.html').getroot()
M={k:[v*0.75 for v in vals] for k,vals in json.load(open('measure.json')).items()}  # px->pt
def sty(s):
    d={}
    for part in (s or '').split(';'):
        if ':' in part:
            k,v=part.split(':',1); d[k.strip()]=v.strip()
    return d
def pt(v):
    try: return float(v.replace('pt',''))
    except: return None
LETTER=re.compile(r'[A-Za-z]')
MARKER=re.compile(r'^\s*(•|●|◦|▪|–|-|\(?[0-9]{1,3}[.)]|\(?[a-zA-Z][.)]|\([ivxlc]+\)|[ivxlc]+\.|\*+|†|‡)\s*$')
KEYPROPS=('font-family','font-size','font-style','font-weight','text-decoration','color','top','vertical-align')
def runkey(d, has_a):
    k=tuple((p,d.get(p,'')) for p in KEYPROPS)
    return k
lines=[]
lid=0
for f in doc.xpath('//font[@data-r]'):
    L=f.getparent()
    if L.get('data-l') is None:
        L.set('data-l',str(lid)); lid+=1; lines.append(L)
print('lines',len(lines))
def line_info(L):
    runs=[]
    for f in L:
        if f.tag!='font' or f.get('data-r') is None: continue
        d=sty(f.get('style'))
        x,y,w,h=M[f.get('data-r')]
        a=f.find('.//a[@href]')
        ids=[e.get('id') for e in f.iter() if e.get('id')]
        runs.append(dict(r=f.get('data-r'),d=d,text=f.text_content(),left=pt(d.get('left','0')) or 0.0,w=w,href=a.get('href') if a is not None else None,ids=ids))
    # fields
    fields=[]
    for r in runs:
        if fields and r['left'] <= fields[-1][-1]['left']+fields[-1][-1]['w']+4.0:
            fields[-1].append(r)
        else: fields.append([r])
    # v2.0.0：424B4 原文中个别行在同一句内留有 4–6pt 的空隙（如“as of”与“September”之间、脚注号前），
    # 若各段间距都小于 6pt 则视为同一字段（v1 原文中无此情况，切分结果不变）
    if len(fields)>1 and not MARKER.match(''.join(r['text'] for r in fields[0])) and all(b[0]['left']-(a[-1]['left']+a[-1]['w'])<6.0 for a,b in zip(fields,fields[1:])):
        fields=[[r for f in fields for r in f]]
    Ld=sty(L.get('style'))
    return dict(el=L,runs=runs,fields=fields,top=pt(Ld.get('top','0')) or 0.0,lh=pt(Ld.get('line-height','')) ,justify='justify' in Ld.get('text-align',''),cw=pt(Ld.get('width','')) )
infos={}
for L in lines: infos[L.get('data-l')]=line_info(L)
def ftext(fl): return ''.join(r['text'] for r in fl)
def fsize(fl):
    c=collections.Counter()
    for r in fl: c[pt(r['d'].get('font-size','0'))]+=len(r['text'])
    return c.most_common(1)[0][0]
units=[]
def page_of(el):
    return None
# group by container
containers=collections.OrderedDict()
pc=0
for L in lines:
    P=L.getparent()
    if P.get('data-c') is None: P.set('data-c',str(pc)); pc+=1
    containers.setdefault(P.get('data-c'),[]).append(L)
print('containers',len(containers))
def mergeable(i):
    fl=i['fields']
    if len(fl)==1: return (None,fl[0])
    if len(fl)==2 and MARKER.match(ftext(fl[0])): return (fl[0],fl[1])
    return None
uid=0
def rightedge(i,fl=None):
    fl=fl or [r for f in i['fields'] for r in f]
    return max(r['left']+r['w'] for r in fl)
for cid,Ls in containers.items():
    R=max(rightedge(infos[L.get('data-l')]) for L in Ls)
    cur=None
    def flush():
        global cur
        if cur: units.append(cur)
        cur=None
    for L in Ls:
        i=infos[L.get('data-l')]
        m=mergeable(i)
        if m is None:
            flush()
            for fi,fl in enumerate(i['fields']):
                t=ftext(fl)
                if LETTER.search(t):
                    units.append(dict(kind='field',lines=[L.get('data-l')],field=fi,runs=[r['r'] for r in fl]))
            continue
        marker,body=m
        t=ftext(body); size=fsize(body)
        cont=False
        if cur is not None and cur['_full'] and marker is None and abs(cur['_size']-size)<0.01:
            gap=i['top']-cur['_lasttop']
            if cur['_pitch'] is None: cont = 0 < gap <= size*1.6
            else: cont = 0 < gap <= min(size*1.6, cur['_pitch']*1.4)
            if cont and cur['_pitch'] is None: cur['_pitch']=gap
        if cont:
            r0=body[0]; txt0=r0['text'].lstrip()
            word=re.match(r'\S+',txt0)
            fw = r0['w']*len(word.group(0))/max(1,len(r0['text'])) if word else 0
            if cur['_right'] + fw < R - max(6.0,size): cont=False
        if cont:
            cur['lines'].append(L.get('data-l')); cur['lruns'].append([r['r'] for r in body]); cur['_lasttop']=i['top']
        else:
            flush()
            if not LETTER.search(t):
                continue
            cur=dict(kind='para',lines=[L.get('data-l')],marker=[r['r'] for r in marker] if marker else None,lruns=[[r['r'] for r in body]],_size=size,_lasttop=i['top'],_pitch=None)
        # fullness: would the next line's first word have fit?
        cur['_full']=True
        cur['_right']=rightedge(i,body)
        cur['_lastL']=i
    # second pass fullness needs next line; handled below
    flush()
for u in units:
    for k in [k for k in u if k.startswith('_')]: del u[k]
print('units',len(units), collections.Counter(u['kind'] for u in units))
print('multi-line paras',sum(1 for u in units if len(u['lines'])>1))
json.dump(units,open('units_raw.json','w'))
open('tagged.html','w',encoding='utf-8').write('<!DOCTYPE html>\n'+lxml.html.tostring(doc,encoding='unicode'))
# dump texts sample
R={}
for f in doc.xpath('//font[@data-r]'): R[f.get('data-r')]=f.text_content()
with open('units_preview.txt','w') as o:
    for n,u in enumerate(units):
        o.write(f"[{n} {u['kind']} {len(u['lines'])}] "+' | '.join(''.join(R[r] for r in lr) for lr in u.get('lruns',[u.get('runs',[])]))+'\n')

if __name__=='__main__' and False: pass
