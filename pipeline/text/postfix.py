#!/usr/bin/env python3
# postfix.py <in.html> <out.html> <in.md> <out.md>
# 对排版后的译文做少量定点修正：处理不属于翻译单元（strings.json）的原文残留文字，
# 以及 MD 中缺失的标题。每条替换都校验命中次数，不符即报错退出。（v1.1.0 引入，对应审校清单 G2、G3、W5、W6）
import re, sys
fin, fout, mdin, mdout = sys.argv[1:5]
ZHF = "font-family:'Georgia','Songti SC','STSong','Noto Serif CJK SC','Source Han Serif SC','SimSun',serif"
ITEMS = [('13', 'Other Expenses of Issuance and Distribution. ', '发行及分销的其他费用'),
         ('14', 'Indemnification of Directors and Officers. ', '董事及高级职员的赔偿'),
         ('15', 'Recent Sales of Unregistered Securities. ', '近期未注册证券销售'),
         ('16', 'Exhibits and Financial Statement Schedules. ', '附件及财务报表附表'),
         ('17', None, '承诺事项')]
H = []  # (issue, pattern, replacement, expected count) —— 作用于 HTML
for n, en, zh in ITEMS:
    H.append(('G3', re.escape('<font style="left:72pt;position:absolute">Item\xa0' + n + '.'),
              f'<font style="left:72pt;position:absolute;{ZHF}">第{n}项', 1))
    if en:
        H.append(('G3', re.escape('<font style="left:144pt;position:absolute">' + en + '</font>'),
                  f'<font style="left:144pt;position:absolute;{ZHF}">{zh}</font>', 1))
# W5：薪酬汇总表“股票奖励 ($)”列头，与同表其他列统一为“（美元）”，上标随之右移
H.append(('W5', r'(left:)15\.42pt(;position:absolute;text-decoration:none;white-space:pre">)\(\$\)(</font><font style="[^"]*?left:)26\.14pt',
          r'\g<1>4.5pt\g<2>（美元）\g<3>34.5pt', 1))
# W6：第176–178页 NPA 表“$15.0 十亿美元”→“150亿 美元”（“十亿美元”行由 fixes/v1.1.0.rules.json 改为“美元”）
for a, b in [('15.0', '150'), ('42.0', '420'), ('20.0', '200')]:
    H.append(('W6', re.escape(f'>${a} </font>'), f'>{b}亿</font>', 2))
M = [('G2', re.escape('| 紧随我们公开发布<br>季度财务业绩<br>（截至2027年6月30日止财政季度）之后'),
      '| 紧随我们公开发布季度财务业绩（截至2027年6月30日止财政季度）之后', 1),
     ('W5', re.escape('股票奖励<br>($)<br>(1)(2)'), '股票奖励（美元）<sup>(1)(2)</sup>', 1)]
for a, b in [('15.0', '150'), ('42.0', '420'), ('20.0', '200')]:
    M.append(('W6', re.escape(f'${a}<br>美元'), f'{b}亿美元', 2))
# G3：MD 中第二部分 Item 13–16 标题缺失（原文为未切分的标题行），Item 17 原为粗体段落
M += [('G3', r'(#### 招股说明书无需载列的信息\n\n)', r'\1## 第13项　发行及分销的其他费用\n\n', 1),
      ('G3', r'(\* 将以修订方式提交。\n\n)(《特拉华州普通公司法》第145条)', r'\1## 第14项　董事及高级职员的赔偿\n\n\2', 1),
      ('G3', r'(<!-- 原文第 414 页 / page 414 -->\n\n)', r'\1## 第15项　近期未注册证券销售\n\n', 1),
      ('G3', r'(<!-- 原文第 416 页 / page 416 -->\n\n)(#### 附件)', r'\1## 第16项　附件及财务报表附表\n\n\2', 1),
      ('G3', r'\*\*承诺事项\*\*\n', '## 第17项　承诺事项\n', 1)]
def run(path, out, rules):
    s = open(path, encoding='utf8').read()
    for issue, pat, rep, exp in rules:
        s, k = re.subn(pat, rep, s)
        if k != exp: sys.exit(f'{issue}: 期望 {exp} 处，实际 {k} 处：{pat[:60]}')
    open(out, 'w', encoding='utf8').write(s)
run(fin, fout, H); run(mdin, mdout, M)
print('postfix ok', len(H), len(M))
