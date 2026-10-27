#!/usr/bin/env python3
"""Convert block text to JSON. Input format (one or more files, concatenated in order):
@@<id>
<translation, may span lines; newlines are joined with no space>
usage: python3 txt2json.py out.json part1.txt [part2.txt ...]"""
import sys,json,re
out={}
for f in sys.argv[2:]:
    cur=None;buf=[]
    for line in open(f,encoding='utf-8'):
        m=re.match(r'^@@(\d+)\s*$',line)
        if m:
            if cur is not None: out[cur]=''.join(buf).strip()
            cur=m.group(1);buf=[]
        elif cur is not None: buf.append(line.rstrip('\n'))
    if cur is not None: out[cur]=''.join(buf).strip()
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out),'entries')
