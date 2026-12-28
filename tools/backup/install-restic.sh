#!/usr/bin/env bash
# Install a pinned restic on a Linux CI runner, checked against its published SHA-256.
set -euo pipefail
version=0.20.0
sha256=0ccd9fa7885074a24603b051e01bf9bd8b5e45d6a1791e9d9887e9e9372107f7
file="restic_${version}_linux_amd64.bz2"
cd "$(mktemp -d)"
curl -fsSLO --retry 3 "https://github.com/restic/restic/releases/download/v${version}/${file}"
echo "${sha256}  ${file}" | sha256sum -c -
bunzip2 "$file"
sudo install -m 755 "restic_${version}_linux_amd64" /usr/local/bin/restic
restic version
