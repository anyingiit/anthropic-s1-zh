import json,sys
from rapidocr_onnxruntime import RapidOCR
from PIL import Image
eng=RapidOCR(); out={}
for n in sys.argv[1:]:
    f='/home/claude/work/v2/img/src/'+n; w,h=Image.open(f).size
    res,_=eng(f); lines=[]
    for box,txt,sc in (res or []):
        xs=[p[0] for p in box]; ys=[p[1] for p in box]
        lines.append({'x0':round(min(xs)),'y0':round(min(ys)),'x1':round(max(xs)),'y1':round(max(ys)),'text':txt,'score':round(float(sc),3)})
    out[n]={'w':w,'h':h,'lines':lines}; print(n,len(lines),flush=True)
json.dump(out,open('/home/claude/work/v2/img/ocr_v2.json','w'),ensure_ascii=False,indent=0)
