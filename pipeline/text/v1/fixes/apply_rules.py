#!/usr/bin/env python3
# apply_rules.py <rules.json> <zh_map.json> <strings.json> <out.fix.json>
# 把替换规则作用于合并后的译文（zh_map），输出 consist 修正文件（{字符串id: 新译文}），由 merge.py 叠加。
# 规则字段：old/new 子串替换；exact=true 时仅替换整串等于 old 的字符串。每条规则须至少命中一次。
import json, sys
rules, zmap, strings, out = sys.argv[1:5]
R = json.load(open(rules)); M = json.load(open(zmap)); S = json.load(open(strings))
cur = {s['id']: M[s['src']] for s in S}
fix = {}; bad = 0
for r in R:
    hit = 0
    for i, z in cur.items():
        z2 = fix.get(i, z)
        if r.get('exact'):
            if z2 != r['old']: continue
            n = 1; z3 = r['new']
        else:
            n = z2.count(r['old'])
            if not n: continue
            z3 = z2.replace(r['old'], r['new'])
        fix[i] = z3; hit += n
    print(f"{r['issue']:4} {hit:3}  {r['old'][:40]}")
    if not hit: bad += 1
json.dump({str(k): v for k, v in sorted(fix.items())}, open(out, 'w'), ensure_ascii=False, indent=1)
print('strings changed', len(fix)); sys.exit(1 if bad else 0)
