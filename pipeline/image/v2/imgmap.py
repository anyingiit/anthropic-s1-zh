import os,re,json,hashlib
from PIL import Image
import numpy as np
V1='/home/claude/anthropic-s1-zh/source/Anthropic, PBC - S-1 (Q2)_files'
V2='/home/claude/dl/424b4'
def order(html,pfx):
    return list(dict.fromkeys(re.findall(r'src="[^"]*?([^"/]+\.jpg)"',open(html,errors='ignore').read())))
o1=order('/home/claude/anthropic-s1-zh/source/Anthropic, PBC - S-1 (Q2).html','')
o2=order('/home/claude/work/src424.html','')
print(len(o1),len(o2))
def sig(p):
    im=Image.open(p).convert('L'); w,h=im.size
    return np.asarray(im.resize((64,int(64*h/w)+1)),dtype=float),(w,h)
def md5(p): return hashlib.md5(open(p,'rb').read()).hexdigest()
s1={f:sig(f'{V1}/{f}') for f in o1}
res=[]
for f in o2:
    a,sz=sig(f'{V2}/{f}')
    best=None
    for g,(b,sz1) in s1.items():
        if abs(a.shape[0]-b.shape[0])>3: continue
        h=min(a.shape[0],b.shape[0]); d=np.abs(a[:h]-b[:h]).mean()
        if best is None or d<best[0]: best=(d,g,sz1)
    same = best and os.path.exists(f'{V1}/{best[1]}') and md5(f'{V2}/{f}')==md5(f'{V1}/{best[1]}')
    res.append({'v2':f,'v1':best[1] if best else None,'diff':round(best[0],2) if best else None,'size':sz,'size1':best[2] if best else None,'identical':bool(same)})
for r in res: print(r)
json.dump(res,open('/home/claude/work/v2/img/map.json','w'),indent=1)
