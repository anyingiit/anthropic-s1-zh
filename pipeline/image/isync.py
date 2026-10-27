#!/usr/bin/env python3
import json,os,sys
FIN=sys.argv[1:]; q=json.load(open('queue.json'))
NEXT={'T':'review1','R1':'review2','R2':'done'}
st=lambda n:n[:-4]
for n in FIN:
    s=q['running'].pop(n,None)
    if s: q[NEXT[s]].append(n); print('done',n,s)
FREE=int(os.environ.get('FREE',len(FIN)))
jobs=[]
while len(jobs)<FREE:
    if q['review2']: n=q['review2'].pop(0); s='R2'
    elif q['review1']: n=q['review1'].pop(0); s='R1'
    elif q['translate']: n=q['translate'].pop(0); s='T'
    else: break
    q['running'][n]=s; jobs.append((n,s))
json.dump(q,open('queue.json','w'),indent=0)
for n,s in jobs: print('LAUNCH',n,s)
print('running',len(q['running']),'done',len(q['done']))
