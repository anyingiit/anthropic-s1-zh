import re,json,glob,os
rows=[];head=[]
for line in open('glossary/GLOSSARY.md'):
    if line.startswith('|') and '---' not in line:
        c=[x.strip() for x in line.strip().strip('|').split('|')]
        if c[0] in ('English',''): continue
        rows.append((c[0],line.rstrip()))
    elif not line.startswith('|'): head.append(line)
os.makedirs('glossary/per_batch',exist_ok=True)
def variants(term):
    out=[]
    for t in re.split(r'\s*/\s*|；|;',term):
        t=t.strip().strip('“”"')
        if len(t)>=2: out.append(t)
    return out
pats=[(line,[re.compile(r'(?<![A-Za-z])'+re.escape(v)+r'(?:s|es)?(?![A-Za-z])',re.I if not v.isupper() else 0) for v in variants(t)]) for t,line in rows]
for f in sorted(glob.glob('batches/b*.json')):
    txt='\n'.join(x['src'] for x in json.load(open(f)))
    hit=[line for line,ps in pats if any(p.search(txt) for p in ps)]
    name=os.path.basename(f).replace('.json','.md')
    open('glossary/per_batch/'+name,'w').write(''.join(head)+'\n| English | 中文 | 备注 |\n|---|---|---|\n'+'\n'.join(hit)+'\n')
    print(name,len(hit))
