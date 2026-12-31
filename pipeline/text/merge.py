import json,glob,os,sys,collections
# v2.0.0：合并 424B4 译文 → {原文: 译文}
#   1. v2/carry.json：原文与 v1.1.1 完全相同的条目，直接沿用 v1 译文（v1 数据见 v1/，合并脚本 v1/merge.py）；
#   2. v2/batches/dNNN.json：有变化或新增的条目，每批取最高阶段（rev2 > rev1 > tr）；
#   3. v2/consist/v*.fix.json：一致性修正（v01–v05 为分组复核，v90 为人工定点修正），按文件名顺序叠加。
S=json.load(open('strings.json')); byid={s['id']:s['src'] for s in S}
out={byid[int(k)]:v for k,v in json.load(open('v2/carry.json')).items()}
ncarry=len(out); stage={}
for b in sorted(glob.glob('v2/batches/d*.json')):
    n=os.path.basename(b)
    for d in ('rev2','rev1','tr'):
        if os.path.exists(f'v2/{d}/{n}'):
            for k,v in json.load(open(f'v2/{d}/{n}')).items(): out[byid[int(k)]]=v
            stage[n]=d; break
nfix=0
for f in sorted(glob.glob('v2/consist/v*.fix.json')):
    for k,v in json.load(open(f)).items(): out[byid[int(k)]]=v; nfix+=1
print('carried',ncarry,'consist fixes',nfix)
json.dump(out,open(sys.argv[1] if len(sys.argv)>1 else 'zh_map.json','w'),ensure_ascii=False)
print(len(out),'of',len(S)); print(collections.Counter(stage.values()))
