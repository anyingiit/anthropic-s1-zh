#!/usr/bin/env python3
"""Validate a translation file against its batch.
usage: python3 check.py batches/b001.json tr/b001.json"""
import json, re, sys
src=json.load(open(sys.argv[1])); tr=json.load(open(sys.argv[2]))
TAG=re.compile(r'</?[sa]\d+>')
bad=0
for it in src:
    k=str(it['id'])
    if k not in tr: print('MISSING',k); bad+=1; continue
    s,z=it['src'],tr[k]
    if sorted(TAG.findall(s))!=sorted(TAG.findall(z)): print('TAGS',k,TAG.findall(s),TAG.findall(z)); bad+=1
    for tok in ('{{BLANK}}','⟪P⟫'):
        if s.count(tok)!=z.count(tok): print('TOKEN',tok,k,s.count(tok),z.count(tok)); bad+=1
    if re.search('[A-Za-z]{4,}',s) and not re.search('[一-鿿]',z):
        # allowed for pure names; just warn
        print('WARN-UNTRANSLATED?',k,z[:80])
    # numbers: every digit-group of src (excluding those followed by million/billion conversions) should appear
    nums=set(re.findall(r'\d[\d,.]*\d|\d',re.sub(r'\$?[\d,.]+\s*(million|billion|trillion)','',TAG.sub('',s))))
    zz=TAG.sub('',z)
    for n in nums:
        n2=n.rstrip('.,')
        if n2 and n2 not in zz and n2.replace(',','') not in zz:
            print('NUM?',k,n2); 
extra=set(tr)-{str(i['id']) for i in src}
if extra: print('EXTRA ids',sorted(extra)[:10]); bad+=1
print('ERRORS',bad,'of',len(src))
