import json,re,os
W='/home/claude/work/v2'
S=json.load(open('/home/claude/work/strings.json')); byid={s['id']:s['src'] for s in S}
zh={int(k):v for k,v in json.load(open(f'{W}/zh_v2.json')).items()}
d=json.load(open(f'{W}/term_check_v2.json')); id2b=d['id2b']
strip=lambda s: re.sub(r'</?[sa]\d+>','',s)
carried=[i for i in zh if str(i) not in id2b and i not in map(int,id2b)]
cset=set(int(k) for k in id2b)
carried=[i for i in zh if i not in cset]
def examples(en,n=3):
    pat=re.compile(r'(?<![A-Za-z])'+re.escape(en)+r'(?![a-z])',re.I)
    ex=[i for i in carried if pat.search(strip(byid[i]))]
    ex.sort(key=lambda i:len(byid[i]))
    return [{'id':i,'src':byid[i][:400],'zh':zh[i][:400]} for i in ex[:n]]
groups=[]
for t in d['terms']:
    groups.append({'en':t['en'],'zh':t['zh'],'v1_examples':examples(t['en']),
        'items':[{'id':i,'batch':id2b[str(i)],'src':byid[i],'zh':zh[i]} for i in t['ids']]})
MANUAL=[('Note Capitalization','定义术语；请在全文（含沿用条目）找出定义处，统一译法'),
 ('RSU Modification','定义术语，暂译“RSU修改”，请查定义处统一'),
 ('Restricted Period','暂译“限制期”'),('deferral right','暂译“推迟权”'),
 ('Google Purchase Agreement','暂译“Google购买协议”'),('Matching Issuance','匹配发行'),
 ('Vested Matching Obligation','已归属匹配义务'),('Acquisition Issuance','收购发行'),
 ('retail investor','散户投资者'),('Executive Order 14434','第14434号行政令'),
 ('lock-up','锁定'),('super intelligence','超级智能')]
for en,note in MANUAL:
    pat=re.compile(r'(?<![A-Za-z])'+re.escape(en)+r'(?![a-z])',re.I)
    ids=[i for i in sorted(zh) if pat.search(strip(byid[i]))]
    if not ids: continue
    if len(ids)>60:  # keep changed ones + few carried
        ids=[i for i in ids if i in cset]
    groups.append({'en':en,'zh':note,'manual':True,'items':[{'id':i,'batch':id2b.get(str(i),'carry'),'src':byid[i],'zh':zh[i]} for i in ids]})
os.makedirs(f'{W}/consist',exist_ok=True)
N=5; tot=sum(len(g['items']) for g in groups); per=tot/N
sl=[[]];acc=0;k=0
for g in groups:
    if acc>=per*(k+1) and k<N-1: sl.append([]);k+=1
    sl[-1].append(g); acc+=len(g['items'])
for j,s in enumerate(sl):
    json.dump(s,open(f'{W}/consist/v{j+1:02d}.json','w'),ensure_ascii=False,indent=1)
    print(f'v{j+1:02d}',len(s),'groups',sum(len(g['items']) for g in s),'items')
