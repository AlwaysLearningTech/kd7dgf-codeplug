#!/usr/bin/env bash
# Download the latest encrypted full build (with RepeaterBook regions) from
# GitHub Actions and decrypt it into OUTPUT/full. Needs gh and age.
#   AGE_KEY   age identity file (default ~/.config/age/key.txt)
#   RUN_ID    a specific workflow run (default: latest successful run on main)
set -euo pipefail

repo=AlwaysLearningTech/kd7dgf-codeplug
key="${AGE_KEY:-$HOME/.config/age/key.txt}"
dest="$(cd "$(dirname "$0")/.." && pwd)/OUTPUT/full"

run="${RUN_ID:-$(gh run list -R "$repo" -w codeplugs.yml -b main -s success \
  --limit 1 --json databaseId -q '.[0].databaseId')}"
if [ -z "$run" ]; then
  echo "No successful build on main. Start one: gh workflow run codeplugs.yml -R $repo" >&2
  exit 1
fi

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
if ! gh run download "$run" -R "$repo" -n codeplugs-full-encrypted -D "$tmp"; then
  echo "Run $run has no encrypted build (artifacts expire after 1 day)." >&2
  echo "Start a new one: gh workflow run codeplugs.yml -R $repo" >&2
  exit 1
fi
age -d -i "$key" -o "$tmp/codeplugs-full.zip" "$tmp/codeplugs-full.zip.age"
rm -rf "$dest"
mkdir -p "$dest"
unzip -q "$tmp/codeplugs-full.zip" -d "$dest"
echo "Decrypted run $run into $dest"
