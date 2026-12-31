#!/usr/bin/env python3
"""看博客上的译文是不是来自本仓库、有没有落后。只用标准库，只读，不改任何东西。

博客把每个版本的来源记在 tools/s1-import/sources.json（tag、提交、译文 sha256），由它的 sync.py 写入；
博客自己的测试保证页面内容和这份记录一致。博客是公开仓库，这里不需要令牌；反过来博客读不到本仓库（私有）。

用法：python3 pipeline/release/blog.py [sources.json 的本地路径]
结果：已同步/落后 → 提示；同一版本内容不同 → 报错退出；读不到 → 警告
"""
import json, os, subprocess, sys, urllib.request

import check

URL = "https://raw.githubusercontent.com/anyingiit/leo-blog/main/tools/s1-import/sources.json"


def compare(sources, commits, metadata):
    """commits：本仓库 {tag: 提交号}；metadata(tag)：那个 tag 的 metadata.json。返回 (级别, 说明) 列表"""
    out = []
    for name, s in sources["versions"].items():
        if s["tag"] not in commits:
            out.append(("error", f"博客的 {name} 记的来源是 {s['tag']}，本仓库没有这个 tag"))
            continue
        files = metadata(s["tag"])["translation"]["files"]
        if commits[s["tag"]] != s["commit"]:
            out.append(("error", f"博客的 {name} 记的提交是 {s['commit'][:7]}，本仓库 {s['tag']} 是 {commits[s['tag']][:7]}"))
        for kind in ("html", "markdown"):
            if files[kind]["sha256"] != s["sha256"][kind]:
                out.append(("error", f"博客的 {name} 和本仓库 {s['tag']} 的译文不同（{kind}）"))
    latest = max(commits, key=check.semver)
    if latest not in {s["tag"] for s in sources["versions"].values()}:
        out.append(("notice", f"博客还没有 {latest}：在博客仓库运行 python3 tools/s1-import/sync.py {latest}，开 PR 看过预览再合并"))
    return out or [("notice", f"博客各版本都和本仓库的 tag 一致，最新 {latest}")]


def git(*args):
    return subprocess.run(["git", "-C", check.ROOT, *args], check=True, capture_output=True, text=True).stdout


def main():
    try:
        if len(sys.argv) > 1:
            sources = json.loads(check.read(sys.argv[1]))
        else:
            with urllib.request.urlopen(URL, timeout=30) as r:
                sources = json.load(r)
    except (OSError, ValueError) as e:
        print(f"::warning::读不到博客的 sources.json：{e}")
        return
    tags = [t for t in git("tag", "--list", "v*").split() if check.re.fullmatch(r"v\d+\.\d+\.\d+", t)]
    result = compare(sources, {t: git("rev-parse", t + "^{commit}").strip() for t in tags},
                     lambda t: json.loads(git("show", f"{t}:metadata.json")))
    for level, text in result:
        print(f"::{level}::{text}")
    sys.exit(any(level == "error" for level, _ in result))


if __name__ == "__main__":
    main()
