#!/usr/bin/env bash
# 在 PR 上发一条译文预览的评论，已经发过就更新那一条。只由 release.yml 调用。
# 用法：preview.sh PR号 预览目录（images/ 和 sizes.json）；环境变量见 preview.py 的 comment()
set -euo pipefail
pr="$1" dir="$2" repo="repos/$GH_REPO"

# 图片存成一个提交，挂在 refs/previews/pr-N 下：不是分支，分支列表里看不到，克隆时也不会下载；每次更新接在上一次的后面
tree='[]'
for f in "$dir"/images/*.jpg; do
  sha="$(base64 -w0 "$f" | jq -Rs '{content: ., encoding: "base64"}' | gh api "$repo/git/blobs" --input - --jq .sha)"
  tree="$(jq -c --arg p "$(basename "$f")" --arg s "$sha" '. + [{path: $p, mode: "100644", type: "blob", sha: $s}]' <<<"$tree")"
done
tree="$(jq '{tree: .}' <<<"$tree" | gh api "$repo/git/trees" --input - --jq .sha)"
old="$(gh api "$repo/git/matching-refs/previews/pr-$pr" --jq ".[] | select(.ref == \"refs/previews/pr-$pr\") | .object.sha")"
commit="$(gh api "$repo/git/commits" -f message="PR #$pr 的预览图" -f tree="$tree" ${old:+-f "parents[]=$old"} --jq .sha)"
if [ -n "$old" ]; then
  gh api -X PATCH "$repo/git/refs/previews/pr-$pr" -f sha="$commit" --silent
else
  gh api "$repo/git/refs" -f ref="refs/previews/pr-$pr" -f sha="$commit" --silent
fi

export IMAGES="$GITHUB_SERVER_URL/$GH_REPO/raw/$commit"
python3 pipeline/release/preview.py comment "$dir/sizes.json" > "$RUNNER_TEMP/comment.md"
id="$(gh api --paginate "$repo/issues/$pr/comments?per_page=100" \
  --jq '.[] | select(.user.login == "github-actions[bot]" and (.body | startswith("<!-- s1-preview -->"))) | .id' | head -n1)"
if [ -n "$id" ]; then
  gh api -X PATCH "$repo/issues/comments/$id" -F body=@"$RUNNER_TEMP/comment.md" --jq .html_url
else
  gh api "$repo/issues/$pr/comments" -F body=@"$RUNNER_TEMP/comment.md" --jq .html_url
fi
