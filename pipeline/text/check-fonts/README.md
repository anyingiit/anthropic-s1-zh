# 检查用字体

`check_overlap.js` 查文字重叠，结果取决于字宽，所以默认不用机器上装的字体，而是把译文 HTML 用到的每个字体名都换成这里的文件：
本机、CI、别人的电脑上查出来都一样。都是 SIL Open Font License 1.1。与博客仓库 leo-blog 的 `tests/fixtures/fonts` 相同。

| 译文里的字体 | 换成 | 来源 |
| --- | --- | --- |
| Georgia | `gelasio/`：Gelasio（字宽与 Georgia 相同） | npm `@fontsource/gelasio@5.3.0` 的 latin 子集 |
| Times New Roman | `liberation/LiberationSerif-*`（字宽与 Times New Roman 相同） | Ubuntu noble `fonts-liberation2`，取拉丁字符子集 |
| Helvetica | `liberation/LiberationSans-*`（字宽与 Arial/Helvetica 相同） | 同上 |
| 宋体类（Songti SC、STSong、Noto Serif CJK SC 等） | `noto-cjk/NotoSerifCJK-*-s1.woff2` | Ubuntu noble `fonts-noto-cjk` 1:20230817，按 `noto-cjk/chars.txt` 取子集 |
| 黑体类（PingFang SC、Noto Sans CJK SC 等） | `noto-cjk/NotoSansCJK-*-s1.woff2` | 同上 |

注意：字宽相同的替代字体也不能百分之百重现 Mac 上的结果（v1.1.0 封面那一处，Mac 的 Safari 不加字距就重叠，这里要加 0.02em 才查出），
所以检查同时用加宽的字距找“恰好卡边”的位置。

`noto-cjk/chars.txt` 是译文里出现的全部汉字和全角符号。译文出现新字时 `npm test` 会提示，按下面重新生成：

```bash
pip install fonttools brotli   # 另需 apt install fonts-noto-cjk
cd pipeline/text/check-fonts
python3 - <<'PY' > /tmp/new.txt
import re; t = open('../../../translation/Anthropic S-1 中文译文.html', encoding='utf-8').read()
old = open('noto-cjk/chars.txt', encoding='utf-8').read()
print(''.join(sorted(set(old) | set(re.findall(r'[⺀-鿿＀-￯　-〿]', t)))), end='')
PY
mv /tmp/new.txt noto-cjk/chars.txt
for f in SerifCJK-Regular SerifCJK-Bold SansCJK-Regular SansCJK-Bold; do
  pyftsubset /usr/share/fonts/opentype/noto/Noto$f.ttc --font-number=2 --text-file=noto-cjk/chars.txt \
    --flavor=woff2 --layout-features='*' --output-file=noto-cjk/Noto$f-s1.woff2
done
```
