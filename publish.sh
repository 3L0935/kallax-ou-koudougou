#!/usr/bin/env bash
# Publie le jeu sur GitHub Pages : commit + push, le site se reconstruit en ~40 s.
# usage : ./publish.sh "message de commit"
set -euo pipefail
cd "$(dirname "$0")"

msg="${1:-mise à jour}"

# régénère les données si les sources ont bougé
if [ "${REBUILD:-0}" = "1" ]; then
  python3 tools/select_pool.py
  python3 tools/build_deck.py
  python3 tools/fetch_images.py
fi

git add -A
if git diff --cached --quiet; then
  echo "rien à publier"
else
  git commit -m "$msg"
fi
git push

echo "poussé. Rebuild en cours : https://3l0935.github.io/kallax-ou-koudougou/"
for i in $(seq 1 24); do
  sleep 5
  st=$(gh api repos/3L0935/kallax-ou-koudougou/pages --jq .status 2>/dev/null || echo "?")
  printf '  %2d s  %s\n' "$((i * 5))" "$st"
  [ "$st" = "built" ] && { echo "en ligne."; exit 0; }
done
echo "toujours en build, vérifie le site dans une minute."
