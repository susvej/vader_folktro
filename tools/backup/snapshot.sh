#!/usr/bin/env bash
# Put an encrypted restic snapshot of a bare copy of the repository in the backup
# store. Nothing is ever forgotten or pruned.
#
# Usage: snapshot.sh SOURCE_URL
# Environment: RESTIC_REPOSITORY, RESTIC_PASSWORD, and for R2 AWS_ACCESS_KEY_ID,
# AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION=auto.
set -euo pipefail
source_url=${1:?source URL}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

# Exit code 10 means "there is no repository yet". Anything else is a real failure.
code=0
restic cat config > /dev/null || code=$?
if [ "$code" = 10 ]; then
  restic init
elif [ "$code" != 0 ]; then
  exit "$code"
fi

git clone --quiet --mirror "$source_url" "$work/repo.git"
git -C "$work/repo.git" fsck --full --no-progress
cd "$work"
restic backup repo.git --tag vaderlore
