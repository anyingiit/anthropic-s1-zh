#!/usr/bin/env python3
# postfix.py <in.html> <out.html> <in.md> <out.md>
# 对排版后的译文做少量定点修正：处理不属于翻译单元（strings.json）的原文残留文字。
# 每条替换都校验命中次数，不符即报错退出。（v1.1.0 引入，对应审校清单 W5、W6）
# v2.0.0：424B4 不含第二部分（Item 13–17），G3 规则删除；锁定期表单元格在原文中已是单段，G2 的 MD 规则删除。
import re, sys
fin, fout, mdin, mdout = sys.argv[1:5]
H = []  # (issue, pattern, replacement, expected count) —— 作用于 HTML
# W5：薪酬汇总表“股票奖励 ($)”列头，与同表其他列统一为“（美元）”，上标随之右移
H.append(('W5', r'(left:)15\.42pt(;position:absolute;text-decoration:none;white-space:pre">)\(\$\)(</font><font style="[^"]*?left:)26\.14pt',
          r'\g<1>4.5pt\g<2>（美元）\g<3>34.5pt', 1))
# W6：NPA 表“$15.0 十亿美元”→“150亿 美元”（“十亿美元”行由 v1 的 fixes/v1.1.0.rules.json 改为“美元”，v2 沿用）
for a, b in [('15.0', '150'), ('42.0', '420'), ('20.0', '200')]:
    H.append(('W6', re.escape(f'>${a} </font>'), f'>{b}亿</font>', 2))
M = [('W5', re.escape('股票奖励<br>($)<br>(1)(2)'), '股票奖励（美元）<sup>(1)(2)</sup>', 1)]
for a, b in [('15.0', '150'), ('42.0', '420'), ('20.0', '200')]:
    M.append(('W6', re.escape(f'${a}<br>美元'), f'{b}亿美元', 2))
def run(path, out, rules):
    s = open(path, encoding='utf8').read()
    for issue, pat, rep, exp in rules:
        s, k = re.subn(pat, rep, s)
        if k != exp: sys.exit(f'{issue}: 期望 {exp} 处，实际 {k} 处：{pat[:60]}')
    open(out, 'w', encoding='utf8').write(s)
run(fin, fout, H); run(mdin, mdout, M)
print('postfix ok', len(H), len(M))
