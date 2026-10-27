import lxml.html, json, re, sys
tr=json.load(open(sys.argv[1])); OUT=sys.argv[2]
IMGPREFIX=sys.argv[3] if len(sys.argv)>3 else '../source/Anthropic, PBC - S-1 (Q2)_files/'
doc=lxml.html.parse('tagged2.html').getroot()
units=json.load(open('units.json')); raw=json.load(open('units_raw.json'))
UZH={}; HEAD={}
for u in units:
    if 'prev' in u: continue
    chain=[u]
    while 'next' in chain[-1]: chain.append(units[chain[-1]['next']])
    key=' ⟪P⟫ '.join(c['src'] for c in chain)
    zh=tr.get(key)
    if zh is None: zh=key
    UZH[u['i']]=zh.replace('⟪P⟫','').replace('  ',' ')
    for c in chain[1:]: UZH[c['i']]=None
FIRSTLINE={}
for u,r in zip(units,raw): FIRSTLINE[r['lines'][0]]=u['i']
RUN={f.get('data-r'):f for f in doc.xpath('//font[@data-r]')}
INUNIT=set()
for r in raw:
    for lr in r['lruns']: INUNIT.update(lr)
    if r.get('marker'): INUNIT.update(r['marker'])
def pt(v,d=0.0):
    try: return float(str(v).replace('pt',''))
    except: return d
TAG=re.compile(r'<(/?)([sa]\d+)>')
def inline(zh,u):
    tags=u['tags']; base=dict(zip(('ff','fs','st','fw','td','c','top'),u['base']))
    def rep(m):
        close,name=m.group(1),m.group(2)
        if name not in tags: return ''
        key=dict(zip(('ff','fs','st','fw','td','c','top'),tags[name][0]))
        mk=''
        if key['top'] and key['top'].startswith('-'): return '</sup>' if close else '<sup>'
        if key['fw']=='bold' and base['fw']!='bold': mk+='**'
        if key['st']=='italic' and base['st']!='italic': mk+='*'
        return mk[::-1] if close else mk
    s=TAG.sub(rep,zh)
    s=s.replace('{{BLANK}}','\\_\\_\\_\\_')
    s=re.sub(r'\*\*\s*\*\*','',s)
    return s.strip()
def unit_md(i, in_table=False):
    u=units[i]; zh=UZH.get(i)
    if zh is None: return None
    text=inline(zh,u)
    if in_table: return text.replace('|','\\|')
    r=raw[i]
    marker=''.join(RUN[x].text_content() for x in r['marker']).strip() if r.get('marker') else ''
    plain=re.sub(r'</?[sa]\d+>','',u['src'])
    if re.fullmatch(r'(Table of Contents|[ivxlc]+|F-\d+|II-\d+|\d+)',plain.strip()): return ''
    fs=pt(u['base'][1]); bold=u['base'][3]=='bold'; ital=u['base'][2]=='italic'
    if marker:
        m='-' if marker in '•●◦▪–-' else marker
        return f'{m} {text}'
    if (bold or (ital and fs>=10)) and len(plain)<160 and not plain.endswith('.'):
        lvl=1 if fs>=14 else 2 if fs>=12 else 3 if fs>=10.5 else 4
        if fs<9: return f'**{text}**'
        return '#'*lvl+' '+text.replace('**','')
    if bold: return f'**{text}**'
    if ital: return f'*{text}*'
    return text
def cell_text(td):
    parts=[]
    for el in td.iter():
        if el.tag=='div' and el.get('data-l') in FIRSTLINE:
            t=unit_md(FIRSTLINE[el.get('data-l')],True)
            if t: parts.append(t)
        elif el.tag=='font' and el.getparent().tag!='font' and el.get('data-r') not in INUNIT:
            t=el.text_content().replace(' ',' ').strip()
            if t: parts.append(t.replace('|','\\|'))
    return '<br>'.join(parts)
def table_md(tb):
    rows=[]
    for tr_ in tb.xpath('./tbody/tr|./tr'):
        row=[]
        for td in tr_.xpath('./td'):
            row.append(cell_text(td))
            for _ in range(int(td.get('colspan','1'))-1): row.append('')
        rows.append(row)
    rows=[r for r in rows if any(c for c in r)]
    if not rows: return ''
    n=max(len(r) for r in rows)
    rows=[r+['']*(n-len(r)) for r in rows]
    keep=[j for j in range(n) if any(r[j] for r in rows)]
    rows=[[r[j] for j in keep] for r in rows]
    # merge lone currency/percent/paren cells into neighbours
    if not keep: return ''
    out=['| '+' | '.join(rows[0])+' |','|'+'---|'*len(rows[0])]
    for r in rows[1:]: out.append('| '+' | '.join(r)+' |')
    return '\n'.join(out)
md=[]
pages=[d for d in doc.iter('div') if 'margin:10px auto' in (d.get('style') or '')]
def walk(el):
    for ch in el:
        if not isinstance(ch.tag,str): continue
        if ch.tag=='table':
            t=table_md(ch)
            if t: md.append(t)
            continue
        if ch.tag=='img':
            src=ch.get('src','')
            if '_files/' in src: md.append(f'![](<{IMGPREFIX}{src.split("_files/",1)[1]}>)')
            continue
        if ch.tag=='div' and ch.get('data-l') in FIRSTLINE:
            t=unit_md(FIRSTLINE[ch.get('data-l')])
            if t: md.append(t)
            continue
        walk(ch)
for n,p in enumerate(pages):
    walk(p)
    md.append(f'<!-- 原文第 {n+1} 页 / page {n+1} -->')
txt='\n\n'.join(md)
txt=re.sub(r'\n{3,}','\n\n',txt)
open(OUT,'w',encoding='utf-8').write('# Anthropic, PBC — S-1 注册声明（中文译本）\n\n'+txt+'\n')
print('md chars',len(txt))
