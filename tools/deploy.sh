#!/usr/bin/env bash
# Deploy script for THIS project only: commits, pushes and waits for the
# GitHub Pages build of 3L0935/kallax-ou-koudougou. The target repo is hardcoded
# on purpose: this is not a generic template, running it against another account
# is expected to fail.
# usage: tools/deploy.sh "commit message"
set -euo pipefail
cd "$(dirname "$0")/.."

REPO="3L0935/kallax-ou-koudougou"
msg="${1:-update}"

# regenerate data first when the raw sources changed
if [ "${REBUILD:-0}" = "1" ]; then
  python3 tools/select_pool.py
  python3 tools/build_deck.py
  python3 tools/expand_deck.py
  python3 tools/build_fakes.py
  python3 tools/fetch_images.py
fi

git add -A
if git diff --cached --quiet; then
  echo "nothing to deploy"
else
  git commit -m "$msg"
fi
git push

echo "pushed. Pages rebuild in progress: https://3l0935.github.io/kallax-ou-koudougou/"
for i in $(seq 1 24); do
  sleep 5
  st=$(gh api "repos/$REPO/pages" --jq .status 2>/dev/null || echo "?")
  printf '  %2d s  %s\n' "$((i * 5))" "$st"
  [ "$st" = "built" ] && { echo "live."; exit 0; }
done
echo "still building, check the site in a minute."
