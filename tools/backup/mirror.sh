#!/usr/bin/env bash
# Copy every branch and tag from SOURCE to TARGET. It never forces, prunes or deletes,
# so a rewritten or deleted branch on the source stays as it was on the target.
# A rewritten branch or tag is also saved under diverged/, and the script fails.
#
# Usage: mirror.sh SOURCE_URL TARGET_URL
set -euo pipefail
source_url=${1:?source URL}
target_url=${2:?target URL}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

git clone --quiet --mirror "$source_url" "$work/repo.git"
cd "$work/repo.git"

status=0
git push --porcelain "$target_url" 'refs/heads/*:refs/heads/*' 'refs/tags/*:refs/tags/*' \
  > "$work/push.txt" || status=$?
cat "$work/push.txt"
[ "$status" = 0 ] && exit 0

# Porcelain output: "!<TAB>from:to<TAB>reason" for every ref the target refused.
while IFS=$'\t' read -r flag refs _; do
  [ "$flag" = '!' ] || continue
  ref=${refs%%:*}
  kind=${ref%/"${ref#refs/*/}"}
  name=${ref#"$kind"/}
  sha=$(git rev-parse "$ref")
  copy="$kind/diverged/$name-${sha:0:12}"
  echo "::error::$ref was refused by the mirror; saving it as $copy"
  git push --quiet "$target_url" "$ref:$copy" || echo "::error::could not save $copy"
done < "$work/push.txt"
echo "::error::the mirror did not take every ref. See README, 'Backup and restore'."
exit 1
