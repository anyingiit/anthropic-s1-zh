#!/usr/bin/env python3
# marks running jobs whose output exists as done; fills free slots up to MAX; prints launches
import json,os,sys
FINISHED=sys.argv[1:]
FREE=len(FINISHED)
q=json.load(open('queue.json'))
OUT={'T':'tr','R1':'rev1','R2':'rev2'}
NEXT={'T':'review1','R1':'review2','R2':'done'}
for b,st in [(b,q['running'][b]) for b in FINISHED if b in q['running']]:
    f=f"{OUT[st]}/{b}.json"
    ok = os.path.exists(f) and (st=='T' or os.path.exists(f"{OUT[st]}/{b}.log.md"))
    if ok:
        del q['running'][b]; q[NEXT[st]].append(b); print('done',b,st)
jobs=[]
while len(jobs)<FREE:
    if q['review2']: b=q['review2'].pop(0); s='R2'
    elif q['review1']: b=q['review1'].pop(0); s='R1'
    elif q['translate']: b=q['translate'].pop(0); s='T'
    else: break
    q['running'][b]=s; jobs.append((b,s))
json.dump(q,open('queue.json','w'),indent=0)
for b,s in jobs: print('LAUNCH',b,s)
print('running',len(q['running']),'done',len(q['done']),'T-left',len(q['translate']),'R1q',len(q['review1']),'R2q',len(q['review2']))
