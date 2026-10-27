import json,glob,os,sys
S=json.load(open('strings.json')); byid={s['id']:s['src'] for s in S}
out={}; stage={}
for b in sorted(glob.glob('batches/b*.json')):
    n=os.path.basename(b)
    for d in ('rev2','rev1','tr'):
        if os.path.exists(f'{d}/{n}'):
            t=json.load(open(f'{d}/{n}'))
            for k,v in t.items(): out[byid[int(k)]]=v
            stage[n]=d; break
nfix=0
for f in sorted(glob.glob('consist/c*.fix.json')):
    for k,v in json.load(open(f)).items(): out[byid[int(k)]]=v; nfix+=1
print('consist fixes',nfix)
json.dump(out,open(sys.argv[1] if len(sys.argv)>1 else 'zh_map.json','w'),ensure_ascii=False)
print(len(out),'of',len(S)); import collections; print(collections.Counter(stage.values()))
