#!/usr/bin/env python3
# term_check.py <out.json>  -- glossary adherence + banned wording across merged translation
import json, re, glob, os, sys, collections
S = json.load(open('strings.json')); byid = {s['id']: s['src'] for s in S}
zh = {}
for b in sorted(glob.glob('batches/b*.json')):
    n = os.path.basename(b)
    for d in ('rev2', 'rev1', 'tr'):
        if os.path.exists(f'{d}/{n}'):
            for k, v in json.load(open(f'{d}/{n}')).items(): zh[int(k)] = (v, d, n[:-5])
            break
strip = lambda s: re.sub(r'</?[sa]\d+>', '', s)
terms = []
for line in open('glossary/GLOSSARY.md'):
    m = re.match(r'\|\s*(.+?)\s*\|\s*(.+?)\s*\|(.*)\|\s*$', line)
    if not m or m.group(1) in ('English', '---'): continue
    en, cn = m.group(1), m.group(2)
    if len(en) < 4 or not re.search(r'[A-Za-z]', en): continue
    alts = [a.strip() for a in re.split(r'[／/；;]|或', cn) if a.strip()]
    alts = [re.sub(r'（.*?）|\(.*?\)', '', a) or a for a in alts]
    terms.append((en, cn, alts))
viol = collections.defaultdict(list)
for en, cn, alts in terms:
    pat = re.compile(r'(?<![A-Za-z])' + re.escape(en) + r'(?![a-z])', re.I)
    for i, (t, d, b) in zh.items():
        if pat.search(strip(byid[i])):
            tt = strip(t)
            if not any(a in tt for a in alts if a):
                viol[(en, cn)].append(i)
BANNED = ['禁售', '亏绌', '弥偿', '溢利', '毋须', '受信责任', '调整后', '承销商', '本公司']
ban = collections.defaultdict(list)
for i, (t, d, b) in zh.items():
    for w in BANNED:
        if w in t: ban[w].append(i)
    if re.search(r'(?<![首席主要])执行官', t): ban['执行官(非职务名)'].append(i)
out = {'terms': [{'en': en, 'zh': cn, 'n_viol': len(v), 'ids': v} for (en, cn), v in
                 sorted(viol.items(), key=lambda x: -len(x[1]))],
       'banned': {w: v for w, v in ban.items()},
       'id2batch': {i: zh[i][2] for i in zh}}
json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else 'term_check.json', 'w'), ensure_ascii=False, indent=0)
print('terms checked', len(terms), 'terms with deviations', len(viol), 'total deviations', sum(map(len, viol.values())))
print('banned', {w: len(v) for w, v in ban.items()})
