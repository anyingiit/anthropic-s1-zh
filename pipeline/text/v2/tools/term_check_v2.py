import json,re,collections,sys
W='/home/claude/work/v2'
S=json.load(open('/home/claude/work/strings.json')); byid={s['id']:s['src'] for s in S}
zh={int(k):v for k,v in json.load(open(f'{W}/zh_v2.json')).items()}
changed=set()
import glob,os
id2b={}
for b in glob.glob(f'{W}/batches/d*.json'):
    for it in json.load(open(b)): changed.add(it['id']); id2b[it['id']]=os.path.basename(b)[:-5]
strip=lambda s: re.sub(r'</?[sa]\d+>','',s)
def load(path):
    out={}
    for line in open(path):
        m=re.match(r'\|\s*(.+?)\s*\|\s*(.+?)\s*\|(.*)\|\s*$',line)
        if not m or m.group(1) in ('English','---'): continue
        out[m.group(1)]=m.group(2)
    return out
g=load('/home/claude/anthropic-s1-zh/pipeline/text/glossary/GLOSSARY.md'); g.update(load(f'{W}/glossary/V2_ADDENDUM.md'))
SKIP={'Total','Outstanding','General','Other','Business','Management','certain','offerings','Transfer','Trigger','memory','Personnel','Other assets','at scale','profitability','Alignment','acceleration','tranche','RSUs','GAAP','Securities Act','Our Customers','Fiscal Year'}
viol=collections.defaultdict(list)
for en,cn in g.items():
    if len(en)<4 or not re.search('[A-Za-z]',en) or en in SKIP or re.match(r'(As of|Year Ended|Six Months|Nine Months|Three Months)',en): continue
    alts=[re.sub(r'（.*?）|\(.*?\)','',a.strip()) or a.strip() for a in re.split(r'[／/；;]|或',cn) if a.strip()]
    pat=re.compile(r'(?<![A-Za-z])'+re.escape(en)+r'(?![a-z])',re.I)
    for i in changed:
        if pat.search(strip(byid[i])) and not any(a in strip(zh[i]) for a in alts if a):
            viol[(en,cn)].append(i)
spec=collections.defaultdict(list)
for i in changed:
    s,t=strip(byid[i]),strip(zh[i])
    if re.search(r'super intelligence',s,re.I) and '超级智能' not in t: spec['super intelligence 未译超级智能'].append(i)
    if re.search(r'\bSIs?\b',s) and 'SI' not in t: spec['SI 丢失'].append(i)
    if '超级智能' in t and not re.search(r'super intelligence|\bSI\b',s,re.I): spec['超级智能但原文无 super intelligence/SI'].append(i)
    if re.search(r'systems integrators',s,re.I) and ('系统集成商' not in t or '（SI）' in t): spec['systems integrators'].append(i)
    if re.search(r'September 30',s) and '9月30日' not in t: spec['September 30'].append(i)
    if re.search(r'June 30',t+s) and False: pass
    if re.search(r'\bnine months\b',s,re.I) and '九个月' not in t: spec['nine months'].append(i)
    if '6月30日' in t and 'June 30' not in s: spec['6月30日残留'].append(i)
    if '六个月' in t and not re.search(r'six months',s,re.I): spec['六个月残留'].append(i)
    if re.search(r'concurrent private placement',s,re.I) and '同步私募配售' not in t: spec['concurrent private placement'].append(i)
    for w in ['禁售','亏绌','弥偿','溢利','毋须','受信责任','调整后','承销商','本公司']:
        if w in t: spec['禁用词 '+w].append(i)
# also carried strings for residual old-period text in zh where src changed nothing (sanity)
out={'terms':[{'en':en,'zh':cn,'ids':v} for (en,cn),v in sorted(viol.items(),key=lambda x:-len(x[1]))],'spec':spec,'id2b':id2b}
json.dump(out,open(f'{W}/term_check_v2.json','w'),ensure_ascii=False,indent=0)
print('term groups',len(viol),'items',sum(map(len,viol.values())))
for (en,cn),v in sorted(viol.items(),key=lambda x:-len(x[1]))[:60]: print(len(v),en,'=>',cn)
print({k:len(v) for k,v in spec.items()})
