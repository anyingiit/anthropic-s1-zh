#!/usr/bin/env python3
"""发版检查：版本号、CHANGELOG、校验和是否一致，这个版本要不要发 Release。只用标准库。

    python3 pipeline/release/check.py                   # 本地检查（不联网）
    python3 pipeline/release/check.py --notes notes.md  # 另把这个版本的 CHANGELOG 一节写成 Release 说明

在 GitHub Actions 里（有 GITHUB_REPOSITORY 和 GH_TOKEN）还会查这个版本发过没有，把结果写进 GITHUB_OUTPUT：
  version   如 v2.0.2
  state     new：还没发过，合并进 main 就会发布；released：已经发过，什么都不做
  downloads true：这个版本的下载文件由本仓库生成，作为 Release 附件
"""
import argparse, hashlib, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# 这个版本及更早的下载文件由博客生成、已经公开，Release 只放说明；之后的版本由本仓库生成
LAST_WITHOUT_DOWNLOADS = (2, 0, 1)


class Problem(Exception):
    pass


def read(*path):
    with open(os.path.join(*path), encoding="utf-8", newline="") as f:
        return f.read()


def semver(text):
    m = re.fullmatch(r"v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", text)
    if not m:
        raise Problem(f"版本号 {text} 不是 X.Y.Z 的形式")
    return tuple(map(int, m.groups()))


def changelog_section(text, version):
    """返回 (日期, 正文)：CHANGELOG 里 `## [X.Y.Z] - 日期` 这一节去掉标题行的内容"""
    heads = list(re.finditer(r"^## \[([^\]]+)\](.*)$", text, re.M))
    found = [i for i, h in enumerate(heads) if h.group(1) == version]
    if len(found) != 1:
        raise Problem(f"CHANGELOG.md 里应当有且只有一节「## [{version}] - 日期」，现在有 {len(found)} 节")
    i = found[0]
    date = re.fullmatch(r" - (\d{4}-\d{2}-\d{2})\s*", heads[i].group(2))
    if not date:
        raise Problem(f"CHANGELOG.md 的标题应写成「## [{version}] - YYYY-MM-DD」")
    newer = [h.group(1) for h in heads[:i] if re.fullmatch(r"\d+\.\d+\.\d+", h.group(1))]
    if newer:
        raise Problem(f"CHANGELOG.md 里 {newer[0]} 排在 {version} 前面，但 metadata.json 的版本是 {version}")
    body = text[heads[i].end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
    body = re.sub(r"^\[[^\]]+\]: \S+$", "", body, flags=re.M).strip()  # 文件末尾的链接定义不算
    if not re.sub(r"^#+ .*$", "", body, flags=re.M).strip():
        raise Problem(f"CHANGELOG.md 里 {version} 这一节是空的")
    return date.group(1), body + "\n"


def check_files(root):
    """返回 (版本号, 拆成数字的版本号, Release 说明)"""
    meta = json.loads(read(root, "metadata.json"))
    tr = meta["translation"]
    version = tr["version"]
    number = semver(version)
    date, notes = changelog_section(read(root, "CHANGELOG.md"), version)
    if date != tr["released"]:
        raise Problem(f"{version} 的日期不一致：CHANGELOG.md 是 {date}，metadata.json 是 {tr['released']}")
    if not tr.get("summary", "").strip() or "\n" in tr["summary"]:
        raise Problem("metadata.json 的 translation.summary 要写一句话的本版说明（博客版本表用）")
    if f"**v{version}**" not in read(root, "README.md"):
        raise Problem(f"README.md「版本信息」表里的译文版本不是 v{version}")
    for kind in ("html", "markdown"):
        f = tr["files"][kind]
        digest = hashlib.sha256(read(root, f["path"]).encode()).hexdigest()
        if digest != f["sha256"]:
            raise Problem(f"{f['path']} 的 sha256 应为 {digest}，metadata.json 里是 {f['sha256']}")
    return version, number, notes


def release_state(version, commit, tags, releases):
    """tags：{名字: 提交号}；releases：已公开的 Release 对应的 tag 名"""
    tag, number = "v" + version, semver(version)
    if tag in releases:
        return "released"
    if tag in tags and tags[tag] != commit:
        raise Problem(f"tag {tag} 已存在但没有 Release，而且指向别的提交 {tags[tag][:7]}：先弄清它是怎么来的，再删掉 tag 或升版本号")
    newer = [t for t in releases if re.fullmatch(r"v\d+\.\d+\.\d+", t) and semver(t) > number]
    if newer:
        raise Problem(f"{tag} 比已发布的 {max(newer, key=semver)} 旧")
    return "new"


def github_state(version, commit):
    repo = os.environ["GITHUB_REPOSITORY"]

    def api(path, jq):
        out = subprocess.run(["gh", "api", "--paginate", f"repos/{repo}/{path}", "--jq", jq], check=True, capture_output=True, text=True).stdout
        return out.split("\n")[:-1]

    tags = dict(line.split(" ") for line in api("tags?per_page=100", '.[] | .name + " " + .commit.sha'))
    releases = set(api("releases?per_page=100", ".[] | select(.draft | not) | .tag_name"))
    return release_state(version, commit, tags, releases)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--notes", help="把 Release 说明写到这个文件")
    a = ap.parse_args()
    try:
        version, number, notes = check_files(ROOT)
        state = "未查（不在 GitHub Actions 里）"
        if os.environ.get("GITHUB_REPOSITORY"):
            state = github_state(version, os.environ["GITHUB_SHA"])
    except Problem as e:
        sys.exit(("::error::" if os.environ.get("GITHUB_ACTIONS") else "") + f"发版检查没过：{e}")
    if a.notes:
        with open(a.notes, "w", encoding="utf-8") as f:
            f.write(notes)
    out = {"version": "v" + version, "state": state, "downloads": str(number > LAST_WITHOUT_DOWNLOADS).lower()}
    print("\n".join(f"{k}={v}" for k, v in out.items()))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.writelines(f"{k}={v}\n" for k, v in out.items())


if __name__ == "__main__":
    main()
