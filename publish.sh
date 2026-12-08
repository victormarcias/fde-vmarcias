#!/usr/bin/env bash
# Publishes this app/ folder as the whole public repo, through a temporary
# clone, and tags that commit with the delivery's name. Local secrets and
# environments stay behind.
set -euo pipefail

repo=fde-vmarcias
url=https://github.com/victormarcias/$repo.git
# HTTPS with the login of the GitHub CLI
remote_git=(git -c credential.helper=
  -c 'credential.helper=!gh auth git-credential')
here=$(cd "$(dirname "$0")" && pwd)

if [ "$(basename "$here")" != app ]; then
  echo "This publishes only from a delivery's app/ folder." >&2
  exit 1
fi
delivery=$(basename "$(dirname "$here")")

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
dest=$tmp/$repo
"${remote_git[@]}" clone --quiet "$url" "$dest"

# an older delivery would overwrite a newer one
latest=$(git -C "$dest" tag -l 'pe*' | sed 's/^pe//' | sort -n | tail -n 1)
if [ -n "$latest" ] && [ "$latest" -gt "${delivery#pe}" ]; then
  echo "pe$latest is already published." >&2
  exit 1
fi

rsync -a --delete --exclude .git \
  --include .env.example --exclude '.env*' --exclude .venv \
  --exclude __pycache__ --exclude .DS_Store \
  "$here/" "$dest/"
cp "$(git -C "$here" rev-parse --show-toplevel)/.gitignore" "$dest/"

git -C "$dest" add -A
if git -C "$dest" diff --cached --quiet; then
  echo "No code changes to publish."
else
  git -C "$dest" status --short
  git -C "$dest" commit --quiet -m "Publishes $delivery."
  "${remote_git[@]}" -C "$dest" push --quiet origin HEAD
fi

# the tag follows the latest publication of this delivery
git -C "$dest" tag -f "$delivery" >/dev/null
"${remote_git[@]}" -C "$dest" push --quiet --force origin "refs/tags/$delivery"
echo "Published to $repo with tag $delivery."
