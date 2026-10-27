#!/usr/bin/env python3
# usage: next.py done <batch>   -> marks stage done for batch (based on running), prints next jobs to launch (N=free slots, default 1)
import json,sys,os
q=json.load(open('queue.json'))
cmd=sys.argv[1]
if cmd=='done':
    b=sys.argv[2]; st=q['running'].pop(b,None)
    if st=='T': q['review1'].append(b)
    elif st=='R1': q['review2'].append(b)
    elif st=='R2': q['done'].append(b)
    print('finished',b,st)
n=int(sys.argv[3]) if len(sys.argv)>3 else 1
jobs=[]
for _ in range(n):
    if q['review2']: b=q['review2'].pop(0); q['running'][b]='R2'
    elif q['review1']: b=q['review1'].pop(0); q['running'][b]='R1'
    elif q['translate']: b=q['translate'].pop(0); q['running'][b]='T'
    else: break
    jobs.append((b,q['running'][b]))
json.dump(q,open('queue.json','w'),indent=0)
for b,s in jobs: print('LAUNCH',b,s)
print('status: running',len(q['running']),'done',len(q['done']),'pendingT',len(q['translate']))
