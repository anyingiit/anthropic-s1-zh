"""发版脚本的测试：python3 -m unittest discover -s pipeline/release"""
import json, os, re, sys, tempfile, unittest, zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "text"))
import blog, check, download, notice, preview  # noqa: E402

LOG = """# 更新日志

## [未发布]

### 新增
- 还没发的

## [2.0.1] - 2026-12-31

只改版式。

### 变更
- 放宽行距

## [2.0.0] - 2026-12-30

### 变更

## [1.0.0]

旧版

[1.0.0]: https://example.com
"""


class Changelog(unittest.TestCase):
    def bad(self, text, version, message):
        with self.assertRaisesRegex(check.Problem, message):
            check.changelog_section(text, version)

    def test_section_only(self):
        date, body = check.changelog_section(LOG, "2.0.1")
        self.assertEqual(date, "2026-12-31")
        self.assertEqual(body, "只改版式。\n\n### 变更\n- 放宽行距\n")

    def test_missing_empty_or_malformed(self):
        self.bad(LOG, "2.0.2", "现在有 0 节")
        self.bad(LOG + "\n## [2.0.1] - 2026-12-31\n\n重复\n", "2.0.1", "现在有 2 节")
        self.bad(LOG.replace("## [2.0.1] - 2026-12-31\n\n只改版式。\n\n### 变更\n- 放宽行距\n\n", ""), "2.0.0", "是空的")
        self.bad(LOG.replace("## [2.0.1] - 2026-12-31", "## [2.0.1]"), "2.0.1", "YYYY-MM-DD")

    def test_newer_section_above(self):
        self.bad(LOG, "2.0.0", "2.0.1 排在 2.0.0 前面")


class State(unittest.TestCase):
    TAGS = {"v2.0.0": "a" * 40}

    def test_released_is_noop(self):
        # 同一版本再次运行（例如合并了不升版本号的改动）
        self.assertEqual(check.release_state("2.0.0", "b" * 40, self.TAGS, {"v2.0.0"}), "released")

    def test_new(self):
        self.assertEqual(check.release_state("2.0.1", "b" * 40, self.TAGS, {"v2.0.0"}), "new")
        # 上次只打了 tag 就中断：同一个提交可以接着发
        self.assertEqual(check.release_state("2.0.1", "b" * 40, {"v2.0.1": "b" * 40}, {"v2.0.0"}), "new")

    def test_refuses(self):
        with self.assertRaisesRegex(check.Problem, "指向别的提交"):
            check.release_state("2.0.1", "b" * 40, {"v2.0.1": "c" * 40}, {"v2.0.0"})
        with self.assertRaisesRegex(check.Problem, "比已发布的 v2.0.10 旧"):
            check.release_state("2.0.9", "b" * 40, {}, {"v2.0.10", "v2.0.2"})
        with self.assertRaises(check.Problem):
            check.semver("2.0")


class Files(unittest.TestCase):
    def test_repo(self):
        version, _, notes = check.check_files(check.ROOT)
        self.assertTrue(version and notes)

    def test_wrong_checksum_and_date(self):
        with tempfile.TemporaryDirectory() as d:
            def write(name, text):
                with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                    f.write(text)
            write("t.html", "x")
            write("t.md", "x")
            sha = "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881"
            tr = {"version": "2.0.1", "released": "2026-12-31", "summary": "说明",
                  "files": {"html": {"path": "t.html", "sha256": sha}, "markdown": {"path": "t.md", "sha256": sha}}}
            write("README.md", "| 译文版本 | **v2.0.1** |")
            write("CHANGELOG.md", LOG)

            def run(**change):
                write("metadata.json", json.dumps({"translation": {**tr, **change}}))
                return check.check_files(d)
            self.assertEqual(run()[0], "2.0.1")
            for change, message in (({"released": "2027-01-01"}, "日期不一致"), ({"summary": ""}, "summary"),
                                    ({"files": {**tr["files"], "html": {"path": "t.html", "sha256": "0"}}}, "sha256 应为")):
                with self.assertRaisesRegex(check.Problem, message):
                    run(**change)


class Blog(unittest.TestCase):
    def compare(self, commits, **change):
        files = {"html": {"sha256": "h"}, "markdown": {"sha256": "m"}}
        entry = {"tag": "v2.0.1", "commit": "c1", "sha256": {"html": "h", "markdown": "m"}, **change}
        return [level for level, _ in blog.compare({"versions": {"v2.0.1": entry}}, commits, lambda tag: {"translation": {"files": files}})]

    def test_compare(self):
        self.assertEqual(self.compare({"v2.0.1": "c1"}), ["notice"])
        self.assertEqual(self.compare({"v2.0.1": "c1", "v2.0.10": "c2"}), ["notice"], "博客落后只提示")
        self.assertEqual(self.compare({"v2.0.1": "c9"}), ["error"], "tag 被挪动")
        self.assertEqual(self.compare({"v2.0.1": "c1"}, sha256={"html": "x", "markdown": "m"}), ["error"], "译文不同")
        self.assertEqual(self.compare({"v2.0.0": "c1"}), ["error", "notice"], "来源 tag 不存在")


class Notice(unittest.TestCase):
    """译文文件开头的译者声明：一定有，而且不碰到任何一页"""

    def setUp(self):
        self.meta = json.loads(check.read(check.ROOT, "metadata.json"))
        files = self.meta["translation"]["files"]
        self.html, self.md = (check.read(check.ROOT, files[k]["path"]) for k in ("html", "markdown"))

    def test_present_once_and_before_first_page(self):
        for text, block, first in ((self.html, notice.html_block(self.meta), download.PAGE_START), (self.md, notice.md_block(self.meta), "![](")):
            self.assertEqual(text.count(block), 1, "声明和 metadata.json 对不上：先改版本号，再运行 pipeline/build.sh")
            self.assertLess(text.index(block) + len(block), text.index(first) + 1)
            for word in ("非官方中文译本", "AI 翻译", "未经人工逐句校对", "v" + self.meta["translation"]["version"], self.meta["source"]["url"],
                         self.meta["translation"]["online_url"], self.meta["translation"]["download_url"]):
                self.assertIn(word, block)

    def test_pages_and_chapters_unchanged(self):
        titles = self.meta["translation"]["chapter_titles"]
        self.assertNotIn(notice.BEGIN, notice.strip(self.html) + notice.strip(self.md))
        self.assertEqual(download.split_pages(self.html), download.split_pages(notice.strip(self.html)))
        self.assertEqual(download.chapters(self.md, titles), download.chapters(notice.strip(self.md), titles))


class Download(unittest.TestCase):
    def test_radicals(self):
        # Chrome 的 PDF 文字层里出现过的部首字符改回汉字；⺀ 没有对应汉字，保持原样
        self.assertEqual(download.fix_tounicode(b"<0001> <2EDA>\n<0002> <2F00>\n<0004> <2E80>\n"),
                         b"<0001> <9875>\n<0002> <4E00>\n<0004> <2E80>\n")

    def test_html(self):
        doc = download.build_html()
        meta = json.loads(check.read(check.ROOT, "metadata.json"))
        self.assertEqual(doc.count('<div class="s1-sheet"'), meta["source"]["files"]["pages"])
        self.assertEqual(doc.count("人工没有检查、也没有能力检查译文与原文的一致性"), 2, "首末各一份完整声明")
        self.assertIn('<meta name="robots" content="noindex">', doc)
        self.assertNotRegex(doc, r'<(img|script|iframe)[^>]+src="(?!data:)', "图片都要内嵌")
        self.assertNotRegex(doc, r"@@[A-Z]+@@")
        # 下载指向 Release，在线阅读指向博客，都不带版本号：带版本号的博客网址在博客同步前打不开
        tr = meta["translation"]
        for url in (tr["online_url"], tr["download_url"]):
            self.assertIn(f'<a href="{url}">', doc)
        self.assertNotIn(tr["online_url"] + "v", doc)
        # 目录和页内链接都有落点
        ids = set(re.findall(r'\bid="([^"]+)"', doc))
        lost = {x for x in re.findall(r'href="#([^"]+)"', doc) if x not in ids}
        self.assertEqual(lost, set())

    def test_markdown(self):
        meta = json.loads(check.read(check.ROOT, "metadata.json"))["translation"]
        with tempfile.TemporaryDirectory() as d:
            paths = [os.path.join(d, n) for n in ("a.zip", "b.zip")]
            for p in paths:
                download.build_markdown(p)
            a, b = (open(p, "rb").read() for p in paths)
            self.assertEqual(a, b, "同一版本每次生成的内容应当相同")
            with zipfile.ZipFile(paths[0]) as z:
                stem = f"anthropic-s1-zh-unofficial-v{meta['version']}"
                md = z.read(f"{stem}/{stem}.md").decode()
                source = check.read(check.ROOT, meta["files"]["markdown"]["path"])
                self.assertEqual(download.IMAGE.sub("", md), download.IMAGE.sub("", source), "除了图片链接，和仓库里的 MD 相同")
                links = download.MD_IMAGE.findall(md)
                self.assertEqual(len(links), len(download.IMAGE.findall(source)))
                self.assertNotIn("../", "".join(links))
                self.assertEqual(set(z.namelist()), {f"{stem}/{n}" for n in [stem + ".md", *links]}, "配图齐全，不多不少")


class Preview(unittest.TestCase):
    """PR 页面的预览：preview.py"""
    MD = "# 甲\n\n一\n\n<!-- 原文第 1 页 -->\n\n二\n\n<!-- 原文第 2 页 -->\n\n三\n"

    def test_split_at_pages(self):
        parts = preview.split(self.MD, 30)
        self.assertEqual("".join(parts), self.MD)
        self.assertEqual(len(parts), 3)
        self.assertTrue(all(p.rstrip().endswith("-->") for p in parts[:-1]))
        self.assertEqual(preview.split(self.MD), [self.MD])
        with open(os.path.join(download.ROOT, "translation/Anthropic S-1 中文译文.md"), encoding="utf-8") as f:
            md = f.read()
        parts = preview.split(md)
        self.assertEqual("".join(parts), md)
        self.assertLess(max(len(json.dumps(p)) for p in parts), 400_000)

    def test_embeds_local_images(self):
        with tempfile.TemporaryDirectory() as d:
            from PIL import Image
            Image.new("RGB", (4, 4), "red").save(os.path.join(d, "图 1.png"))
            page = preview.embed('<p><a href="x"><img src="%E5%9B%BE%201.png" alt="a"></a><img src="https://e.com/b.png"></p>', d)
            self.assertRegex(page, r'^<p><img src="data:image/jpeg;base64,[^"]+" alt="a"><img src="https://e.com/b.png"></p>$')
            with self.assertRaises(FileNotFoundError):
                preview.embed('<img src="缺.png">', d)

    def test_comment(self):
        env = {"VERSION": "v2.0.2", "SHA": "a" * 40, "DAYS": "7", "IMAGES": "https://e.com/raw/b",
               "HTML_URL": "https://e.com/1", "PDF_URL": "https://e.com/2", "MARKDOWN_URL": "https://e.com/3"}
        body = preview.comment({"html": 1048576, "pdf": 2097152, "markdown": 524288}, env)
        self.assertTrue(body.startswith(preview.MARK + "\n"))
        for text in ("[**打开 HTML**](https://e.com/1)<br>1.0 MB", "[**打开 PDF**](https://e.com/2)<br>2.0 MB",
                     '<a href="https://e.com/3"><img src="https://e.com/raw/b/markdown.jpg"'):
            self.assertIn(text, body)
        with open(os.path.join(os.path.dirname(preview.__file__), "preview.sh"), encoding="utf-8") as f:
            self.assertIn(preview.MARK, f.read())  # 两处的标记要一致，否则每次都会新发一条


if __name__ == "__main__":
    unittest.main()
