import json,os,shutil
import numpy as np, cv2
from PIL import Image
R='/home/claude/anthropic-s1-zh/pipeline/image'
V1='/home/claude/anthropic-s1-zh/source/Anthropic, PBC - S-1 (Q2)_files'
V2='/home/claude/dl/424b4'
O='/home/claude/work/v2/img'
m=json.load(open(f'{O}/map.json'))
NEW={'coverart9h.jpg','coverart10e.jpg','mda1i.jpg'}
report=[]
for r in m:
    n2,n1=r['v2'],r['v1']
    if n2 in NEW: n1=None
    if r['identical']:
        shutil.copy(f'{R}/src/{n1}',f'{O}/src/{n2}'); report.append({'v2':n2,'v1':n1,'kind':'same'}); continue
    if n1:
        size=Image.open(f'{R}/src/{n1}').size
    else:
        w,h=Image.open(f'{V2}/{n2}').size; size=(1700,2200) if w==5100 else (w,h)
    im=Image.open(f'{V2}/{n2}').convert('RGB')
    if im.size!=size: im=im.resize(size,Image.LANCZOS)
    im.save(f'{O}/src/{n2}',quality=92)
    if not n1: report.append({'v2':n2,'v1':None,'kind':'new','size':size}); continue
    a=np.asarray(im.convert('L'),dtype=np.int16); b=np.asarray(Image.open(f'{R}/src/{n1}').convert('L'),dtype=np.int16)
    d=(np.abs(a-b)>48).astype(np.uint8)
    d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    d=cv2.dilate(d,np.ones((15,25),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(d)
    boxes=[[int(x),int(y),int(x+w),int(y+h)] for x,y,w,h,area in st[1:] if area>200]
    spec=json.load(open(f'{R}/spec/{n1.replace(".jpg",".json")}'))['blocks']
    hit=[]
    for i,bk in enumerate(spec):
        x0,y0,x1,y1=bk['bbox']
        if any(not(bx1<x0-4 or bx0>x1+4 or by1<y0-4 or by0>y1+4) for bx0,by0,bx1,by1 in boxes): hit.append(i)
    # boxes not covered by any block
    orphan=[bb for bb in boxes if not any(not(bb[2]<bk['bbox'][0] or bb[0]>bk['bbox'][2] or bb[3]<bk['bbox'][1] or bb[1]>bk['bbox'][3]) for bk in spec)]
    vis=np.asarray(im).copy()
    for bx0,by0,bx1,by1 in boxes: cv2.rectangle(vis,(bx0,by0),(bx1,by1),(255,0,0),3)
    Image.fromarray(vis).save(f'{O}/diff/{n2}',quality=70)
    report.append({'v2':n2,'v1':n1,'kind':'changed' if boxes else 'pixel-only','boxes':boxes,'hit_blocks':hit,'n_blocks':len(spec),'orphan':orphan})
json.dump(report,open(f'{O}/report.json','w'),indent=1)
for x in report: print(x['v2'],x['kind'],len(x.get('boxes',[])),'hit',x.get('hit_blocks'),'orphan',len(x.get('orphan',[])))
