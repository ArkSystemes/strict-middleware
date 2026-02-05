#!/bin/bash
set -euo pipefail

BASE_REF="${1:-origin/main}"

mkdir -p artifacts
git fetch --all --prune >/dev/null 2>&1 || true

git format-patch --stdout "$BASE_REF"..HEAD > artifacts/change.patch
sha256sum artifacts/change.patch > artifacts/change.patch.sha256

echo "Wrote artifacts/change.patch and artifacts/change.patch.sha256"
