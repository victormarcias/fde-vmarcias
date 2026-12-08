#!/usr/bin/env bash
# Publishes this app/ folder to the public repo, as fde-<delivery>/, through a
# temporary clone. Local secrets and environments stay behind.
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
folder=fde-$delivery

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
dest=$tmp/$repo
"${remote_git[@]}" clone --quiet "$url" "$dest"

cp "$(git -C "$here" rev-parse --show-toplevel)/.gitignore" "$dest/"
rsync -a --delete \
  --include .env.example --exclude '.env*' --exclude .venv \
  --exclude __pycache__ --exclude .DS_Store \
  "$here/" "$dest/$folder/"

index="# $repo

| Entrega | Qué es |
| --- | --- |"
for readme in "$dest"/fde-pe*/README.md; do
  name=$(basename "$(dirname "$readme")")
  title=$(head -n 1 "$readme" | sed 's/^# //')
  index+="
| [$name]($name/README.md) | $title |"
done
echo "$index" > "$dest/README.md"

git -C "$dest" add -A
if git -C "$dest" diff --cached --quiet; then
  echo "No changes to publish."
  exit 0
fi
git -C "$dest" status --short
git -C "$dest" commit --quiet -m "Publishes $delivery."
"${remote_git[@]}" -C "$dest" push --quiet origin HEAD
echo "Published to $repo/$folder."
