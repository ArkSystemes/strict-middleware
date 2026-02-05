#!/bin/bash
set -euo pipefail

BASE_REF="${BASE_REF:-origin/main}"

if [[ ! -f "ci/patch_scope.txt" ]]; then
  echo "ci/patch_scope.txt missing"
  exit 1
fi

git fetch --all --prune >/dev/null 2>&1 || true

CHANGED="$(git diff --name-only "$BASE_REF"...HEAD || true)"
if [[ -z "$CHANGED" ]]; then
  echo "OK: no changes"
  exit 0
fi

allowed() {
  local f="$1"
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    if [[ "$line" == */ ]]; then
      if [[ "$f" == "$line"* ]]; then
        return 0
      fi
    else
      if [[ "$f" == "$line" ]] || [[ "$f" == "$line"* && "$line" == *"/" ]]; then
        return 0
      fi
      if [[ "$line" == *"/" && "$f" == "$line"* ]]; then
        return 0
      fi
      if [[ "$line" == */* && "$f" == "$line"* ]]; then
        return 0
      fi
    fi
  done < ci/patch_scope.txt
  return 1
}

fail=0
while IFS= read -r f; do
  [[ -z "$f" ]] && continue
  if ! allowed "$f"; then
    echo "FAIL: out-of-scope file modified: $f"
    fail=1
  fi
done <<< "$CHANGED"

if [[ "$fail" -ne 0 ]]; then
  echo "Patch-only check failed"
  exit 1
fi

echo "OK: patch-only scope respected"
