import json,re,difflib
C=json.load(open('/home/claude/work/changed.json'))
def norm(t): return re.sub(r'\s+',' ',t).strip()
def wdiff(a,b):
    a=norm(a).split(); b=norm(b).split(); out=[]
    for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op!='equal': out.append(f"[{' '.join(a[i1:i2])}] → [{' '.join(b[j1:j2])}]")
    return out
items=[]
for o in C:
    it=dict(id=o['id'],page=o['page'],src=o['src'])
    if o.get('ratio',0)>=0.6:
        it['mode']='update'; it['old_src']=o['old_src']; it['old_zh']=o['old_zh']; it['ratio']=o['ratio']
        it['diff']=wdiff(o['old_src'],o['src'])
    else:
        it['mode']='new'
        if o.get('old_src') and o.get('ratio',0)>=0.3: it['similar_old_src']=o['old_src']; it['similar_old_zh']=o['old_zh']
    items.append(it)
items.sort(key=lambda x:x['id'])
B=[];cur=[];sz=0
for it in items:
    c=len(it['src'])+len(it.get('old_src',''))+len(it.get('similar_old_src',''))
    if cur and (sz+c>50000 or len(cur)>=80): B.append(cur);cur=[];sz=0
    cur.append(it); sz+=c
B.append(cur)
for n,b in enumerate(B,1):
    json.dump(b,open(f'/home/claude/work/v2/batches/d{n:03d}.json','w'),ensure_ascii=False,indent=1)
print(len(B),[len(b) for b in B])
