import json,re,difflib,collections,sys
old=json.load(open('/home/claude/work_old/zh_old.json'))
S=json.load(open('/home/claude/work/strings.json'))
OS=json.load(open('/home/claude/work_old/strings.json'))
def norm(t): return re.sub(r'\s+',' ',re.sub(r'</?[sa]\d+>|⟪P⟫','',t)).strip()
oldk=list(old.keys())
ow=[norm(k).split() for k in oldk]
idx=collections.defaultdict(set)
def grams(w,n=3): return {' '.join(w[i:i+n]) for i in range(max(1,len(w)-n+1))}
df=collections.Counter()
og=[grams(w) for w in ow]
for i,g in enumerate(og):
    for x in g: idx[x].add(i); df[x]+=1
oldpage={s['src']:s['page'] for s in OS}
out=[]
for s in S:
    if s['src'] in old: continue
    w=norm(s['src']).split(); g=grams(w)
    sc=collections.Counter()
    for x in g:
        if df[x]<=30:
            for i in idx[x]: sc[i]+=1.0/df[x]
    cands=[i for i,_ in sc.most_common(15)]
    best=(0,None)
    a=norm(s['src'])
    for i in cands:
        r=difflib.SequenceMatcher(None,a,norm(oldk[i]),autojunk=False).ratio()
        if r>best[0]: best=(r,i)
    rec=dict(id=s['id'],page=s['page'],src=s['src'])
    if best[1] is not None:
        k=oldk[best[1]]; rec.update(old_src=k,old_zh=old[k],ratio=round(best[0],3),old_page=oldpage.get(k))
    out.append(rec)
json.dump(out,open('/home/claude/work/changed.json','w'),ensure_ascii=False,indent=0)
rs=[o.get('ratio',0) for o in out]
import statistics
print(len(out), 'no-cand',sum(1 for o in out if 'ratio' not in o))
for t in (0.99,0.95,0.9,0.8,0.6,0.4): print(t, sum(1 for r in rs if r>=t))
