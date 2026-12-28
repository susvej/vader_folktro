#!/usr/bin/env bash
# Prove that both backups can be restored: restore the latest snapshot and clone the
# mirror, check them, build the site from the restored copy and compare it with the
# live site. Any failure stops the script with a non-zero exit.
#
# Usage: restore-test.sh
# Environment: the restic variables (see snapshot.sh), SOURCE_URL (the GitHub
# repository), MIRROR_URL, SITE_URL and optionally MAX_AGE_DAYS (default 8).
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
fail() { echo "::error::$*"; exit 1; }

echo '== The latest snapshot is recent'
restic snapshots --tag vaderlore --json | python3 "$here/snapshot_age.py" "${MAX_AGE_DAYS:-8}"

echo '== The backup store is intact (a quarter of the data is read back each month)'
restic check --read-data-subset "$((10#$(date -u +%m) % 4 + 1))/4"

echo '== Restore the snapshot'
restic restore latest --tag vaderlore --target "$work/restored"
git -C "$work/restored/repo.git" fsck --full --no-progress

echo '== Clone the mirror'
git clone --quiet --mirror "$MIRROR_URL" "$work/mirror.git"
git -C "$work/mirror.git" fsck --full --no-progress

echo '== All copies have the same main'
expected=$(git ls-remote "$SOURCE_URL" refs/heads/main | cut -f1)
[ -n "$expected" ] || fail 'cannot read main from the source'
for copy in restored/repo.git mirror.git; do
  found=$(git -C "$work/$copy" rev-parse refs/heads/main)
  [ "$found" = "$expected" ] || fail "$copy has main at $found, the source has $expected"
done

echo '== Build the site from the restored snapshot'
git clone --quiet --branch main "$work/restored/repo.git" "$work/tree"
(cd "$work/tree" && uv sync --locked && uv run vaderlore-site --out "$work/site")

echo '== The built site matches the live site'
python3 "$here/compare_site.py" "$work/site" "$SITE_URL"
echo 'Restore test passed.'
