#!/usr/bin/env bash
# Deploy the built site to the web root on the own server (spike 1.5, option A).
#
#   DEPLOY_HOST=... DEPLOY_USER=... DEPLOY_PATH=... DEPLOY_SSH_KEY="$(cat key)" \
#   DEPLOY_KNOWN_HOSTS="$(ssh-keyscan -t ed25519 host)" deploy/deploy.sh [site]
#
# rsync --delete makes the web root an exact copy of site/ (the argument, default
# site/). The private key and the known-hosts line come from the environment (GitHub
# secrets in CI), are written to a temporary directory and removed on exit. The host
# key is checked strictly against DEPLOY_KNOWN_HOSTS, never accepted on first use.
# DEPLOY_PORT is optional (default 22).
#
# On the server the deploy key should be restricted to the web root with rrsync
# (see README.md, "Deploy"); then DEPLOY_PATH is relative to that root, usually ".".
set -euo pipefail

: "${DEPLOY_HOST:?DEPLOY_HOST is not set}"
: "${DEPLOY_USER:?DEPLOY_USER is not set}"
: "${DEPLOY_PATH:?DEPLOY_PATH is not set}"
: "${DEPLOY_SSH_KEY:?DEPLOY_SSH_KEY is not set}"
: "${DEPLOY_KNOWN_HOSTS:?DEPLOY_KNOWN_HOSTS is not set}"
port="${DEPLOY_PORT:-22}"
src="${1:-site}"

if [ ! -f "$src/index.html" ] || [ ! -f "$src/.vaderlore-site" ]; then
  echo "deploy: $src is not a built site (run: uv run vaderlore-site --out $src)" >&2
  exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
umask 077
printf '%s\n' "$DEPLOY_SSH_KEY" > "$tmp/key"
printf '%s\n' "$DEPLOY_KNOWN_HOSTS" > "$tmp/known_hosts"

ssh_cmd="ssh -p $port -i $tmp/key -o IdentitiesOnly=yes -o BatchMode=yes \
-o StrictHostKeyChecking=yes -o UserKnownHostsFile=$tmp/known_hosts"

# --checksum: a fresh CI checkout has new mtimes, so compare content, not times.
# --chmod: files world-readable for the web server, whatever the runner's umask.
rsync --recursive --links --perms --checksum --delete --delay-updates \
  --chmod=D755,F644 --exclude=.vaderlore-site \
  --itemize-changes -e "$ssh_cmd" \
  "$src/" "$DEPLOY_USER@$DEPLOY_HOST:${DEPLOY_PATH%/}/"

echo "deploy: $src/ synced to $DEPLOY_HOST:$DEPLOY_PATH"
