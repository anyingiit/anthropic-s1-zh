#!/usr/bin/env bash
# 发布一个 Release：先建草稿、传齐附件，再公开，中途失败不会留下残缺的 Release。只由 release.yml 调用。
# 用法：publish.sh vX.Y.Z 提交号 说明.md 附件目录
set -euo pipefail
tag="$1" sha="$2" notes="$3" dist="$4"

# 不指定提交，由 GitHub 在 main 最新的提交上打 tag，所以先确认它就是检查过的这个提交；
# 不是的话说明 main 上又有新提交，后面那次运行会发布
head="$(gh api "repos/$GH_REPO/commits/main" --jq .sha)"
if [ "$head" != "$sha" ]; then
  echo "::notice::main 已有更新的提交 ${head:0:7}，$tag 由后面那次运行发布"
  exit 0
fi

# 上次运行中断留下的草稿：只清理本工作流自己建的
gh api --paginate "repos/$GH_REPO/releases?per_page=100" \
  --jq ".[] | select(.draft and .tag_name == \"$tag\") | \"\(.id) \(.author.login)\"" |
while read -r id author; do
  [ "$author" = "github-actions[bot]" ] || { echo "::error::已有 $author 建的 $tag 草稿，请先处理它"; exit 1; }
  gh api -X DELETE "repos/$GH_REPO/releases/$id"
done

shopt -s nullglob
gh release create "$tag" --draft --title "$tag" --notes-file "$notes" "$dist"/*
gh release edit "$tag" --draft=false --latest

tagged="$(gh api "repos/$GH_REPO/commits/$tag" --jq .sha)"
[ "$tagged" = "$sha" ] || { echo "::error::$tag 打在了 ${tagged:0:7}，应为 ${sha:0:7}"; exit 1; }
echo "::notice::已发布 $tag"
