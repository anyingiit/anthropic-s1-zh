#!/usr/bin/env python3
# prep_edgar.py <EDGAR 原文.htm> <输出.html>
# v2.0.0：把 EDGAR 下载的 424B4 原文整理成可直接在浏览器打开的本地副本。
#   1. 去掉 EDGAR 的 SGML 外壳（<DOCUMENT>…<TEXT> 与 </TEXT></DOCUMENT>），只留 <html>…</html>；
#   2. 去掉 EDGAR 页面末尾注入的统计脚本；
#   3. 图片地址从同目录文件名改为 “<输出文件名去掉 .html>_files/<图名>”，图片本身与 EDGAR 逐字节相同。
# 文字内容不做任何改动。
import os, re, sys
raw, out = sys.argv[1:3]
b = open(raw, 'rb').read()
i = b.find(b'<html'); j = b.rfind(b'</html>') + len(b'</html>')
assert i >= 0 and j > i, 'no <html> in input'
h = b[i:j].decode('ascii')  # 424B4 原文为纯 ASCII（非 ASCII 字符均为 &#…; 实体）
h = re.sub(r'<script type="text/javascript"\s+src="/[^"]*"></script>', '', h)
folder = os.path.basename(out)[:-5] + '_files/'
h, n = re.subn(r'(<img [^>]*?src=")([^"/]+\.jpg")', lambda m: m.group(1) + folder + m.group(2), h)
open(out, 'w', encoding='utf-8').write(h)
print('images', n)
