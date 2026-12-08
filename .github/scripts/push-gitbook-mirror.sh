#!/usr/bin/env bash
# Rebuild the gitbook-mirror branch from a checkout of main and push it as a
# plain commit. Never force-pushes: if GitBook or another run moved the branch
# meanwhile, rebuild on the new tip and try again.
# Usage: push-gitbook-mirror.sh SRC_DIR REMOTE_URL [BRANCH]
set -euo pipefail

src=$(cd "$1" && pwd)
remote=$2
branch=${3:-gitbook-mirror}
src_sha=$(git -C "$src" rev-parse --short HEAD)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

for attempt in 1 2 3; do
  rm -rf "$work/mirror"
  if git ls-remote --exit-code --heads "$remote" "$branch" >/dev/null 2>&1; then
    git clone --quiet --single-branch --branch "$branch" "$remote" "$work/mirror"
  else
    git init --quiet -b "$branch" "$work/mirror"
    git -C "$work/mirror" remote add origin "$remote"
  fi

  python3 "$src/.github/scripts/build_gitbook_mirror.py" "$src" "$work/mirror"

  git -C "$work/mirror" add -A
  if git -C "$work/mirror" diff --cached --quiet; then
    echo "$branch already matches main $src_sha"
    exit 0
  fi
  git -C "$work/mirror" commit --quiet -m "Mirror main $src_sha for GitBook"
  if git -C "$work/mirror" push --quiet origin "HEAD:refs/heads/$branch"; then
    echo "Pushed $branch for main $src_sha"
    exit 0
  fi
  echo "Push rejected (attempt $attempt), rebuilding on the new branch tip"
  sleep 5
done
echo "Could not push $branch after 3 attempts" >&2
exit 1
