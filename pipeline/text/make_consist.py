#!/usr/bin/env python3
# make_consist.py <n_slices> -- slice term_check.json deviations into consist/cNN.json
import json, sys, os, re
N = int(sys.argv[1])
d = json.load(open('term_check.json'))
S = json.load(open('strings.json')); byid = {s['id']: s['src'] for s in S}
cur = {}
for b in sorted(set(d['id2batch'].values())):
    for st in ('rev2', 'rev1', 'tr'):
        f = f'{st}/{b}.json'
        if os.path.exists(f):
            for k, v in json.load(open(f)).items(): cur[int(k)] = v
            break
SKIP = {'Total', 'Outstanding', 'General', 'Other', 'Business', 'Management', 'certain', 'offerings',
        'Transfer', 'Trigger', 'memory', 'Personnel', 'Other assets', 'at scale', 'profitability',
        'Alignment', 'acceleration', 'tranche', 'RSUs', 'GAAP', 'Securities Act', 'Our Customers', 'Fiscal Year'}
groups = []
for t in d['terms']:
    if t['en'] in SKIP or re.match(r'(As of|Year Ended|Six Months Ended|Three Months Ended)', t['en']): continue
    items = [{'id': i, 'batch': d['id2batch'][str(i)], 'src': byid[i], 'zh': cur[i]} for i in t['ids']]
    groups.append({'en': t['en'], 'zh': t['zh'], 'items': items})
ban = []
for w, ids in d['banned'].items():
    if w in ('本公司', '承销商'): continue
    ban.append({'en': f'(禁用词：{w})', 'zh': '按总体约定替换', 'items': [
        {'id': i, 'batch': d['id2batch'][str(i)], 'src': byid[i], 'zh': cur[i]} for i in ids]})
groups += ban
os.makedirs('consist', exist_ok=True)
tot = sum(len(g['items']) for g in groups); per = tot / N
sl, acc, k = [[]], 0, 0
for g in groups:
    if acc >= per * (k + 1) and k < N - 1: sl.append([]); k += 1
    sl[-1].append(g); acc += len(g['items'])
for j, s in enumerate(sl):
    json.dump(s, open(f'consist/c{j+1:02d}.json', 'w'), ensure_ascii=False, indent=1)
    print(f'c{j+1:02d}', len(s), 'terms', sum(len(g['items']) for g in s), 'items')
