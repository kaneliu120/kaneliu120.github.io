#!/usr/bin/env bash
# Mirror main and tags of GitHub repositories to existing GitLab projects.
# GitHub is the source of truth. Pushes are plain (never forced), so a diverged
# GitLab main or a tag that points elsewhere fails that repository loudly.
#
# Usage: mirror-repos-to-gitlab.sh <list-file>
# List lines: "<github owner/repo> <gitlab namespace/project>"; '#' starts a comment.
# Env: GITLAB_MIRROR_TOKEN (required for GitLab access unless GITLAB_BASE is local),
#      GITHUB_BASE (default https://github.com), GITLAB_BASE (default https://gitlab.com).
set -uo pipefail

list="${1:?usage: $0 <list-file>}"
GITHUB_BASE="${GITHUB_BASE:-https://github.com}"
GITLAB_BASE="${GITLAB_BASE:-https://gitlab.com}"
summary="${GITHUB_STEP_SUMMARY:-/dev/null}"
export GIT_TERMINAL_PROMPT=0

if [ -n "${GITLAB_MIRROR_TOKEN:-}" ]; then
  auth="$(printf 'oauth2:%s' "$GITLAB_MIRROR_TOKEN" | base64 | tr -d '\n')"
  [ -n "${GITHUB_ACTIONS:-}" ] && echo "::add-mask::$auth"
  # Scoped to GitLab so the credential is never sent to GitHub.
  export GIT_CONFIG_COUNT=1
  export GIT_CONFIG_KEY_0="http.${GITLAB_BASE}/.extraHeader"
  export GIT_CONFIG_VALUE_0="Authorization: Basic $auth"
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

failed=0 synced=0 current=0
printf '| GitHub | GitLab | Result |\n|---|---|---|\n' >> "$summary"

fail() {
  echo "::error title=$1::$2"
  printf '| %s | %s | FAILED: %s |\n' "$1" "$3" "$2" >> "$summary"
  failed=$((failed + 1))
}

while read -r src dst _; do
  case "$src" in ''|\#*) continue ;; esac
  gh_url="$GITHUB_BASE/$src.git"
  gl_url="$GITLAB_BASE/$dst.git"
  echo "::group::$src -> $dst"

  if ! gh_refs="$(git ls-remote --refs "$gh_url" refs/heads/main 'refs/tags/*' 2>&1)"; then
    fail "$src" "cannot read GitHub repository" "$dst"; echo "::endgroup::"; continue
  fi
  # A failed ls-remote usually means the GitLab project does not exist. Never push
  # in that case: GitLab would auto-create a private project.
  if ! gl_refs="$(git ls-remote --refs "$gl_url" refs/heads/main 'refs/tags/*' 2>&1)"; then
    fail "$src" "cannot read GitLab project (create it first)" "$dst"; echo "::endgroup::"; continue
  fi
  if ! grep -q $'\trefs/heads/main$' <<<"$gh_refs"; then
    fail "$src" "GitHub repository has no main branch" "$dst"; echo "::endgroup::"; continue
  fi
  if [ "$(sort <<<"$gh_refs")" = "$(sort <<<"$gl_refs")" ]; then
    echo "up to date: $(awk '$2=="refs/heads/main"{print $1}' <<<"$gh_refs")"
    printf '| %s | %s | up to date |\n' "$src" "$dst" >> "$summary"
    current=$((current + 1)); echo "::endgroup::"; continue
  fi

  repo="$work/${src//\//__}.git"
  if ! { git init -q --bare "$repo" &&
         git -C "$repo" fetch -q --no-tags "$gh_url" \
           'refs/heads/main:refs/heads/main' 'refs/tags/*:refs/tags/*'; }; then
    fail "$src" "fetch from GitHub failed" "$dst"; echo "::endgroup::"; continue
  fi
  if ! git -C "$repo" push "$gl_url" refs/heads/main:refs/heads/main; then
    fail "$src" "push of main rejected (GitLab main diverged from GitHub?)" "$dst"
    rm -rf "$repo"; echo "::endgroup::"; continue
  fi
  if ! git -C "$repo" push "$gl_url" 'refs/tags/*:refs/tags/*'; then
    fail "$src" "push of tags rejected (a tag on GitLab points elsewhere?)" "$dst"
    rm -rf "$repo"; echo "::endgroup::"; continue
  fi
  main_sha="$(git -C "$repo" rev-parse refs/heads/main)"
  echo "mirrored main at $main_sha"
  printf '| %s | %s | synced main %s |\n' "$src" "$dst" "${main_sha:0:7}" >> "$summary"
  synced=$((synced + 1))
  rm -rf "$repo"
  echo "::endgroup::"
done < "$list"

echo "synced=$synced up_to_date=$current failed=$failed"
printf '\nsynced=%s up_to_date=%s failed=%s\n' "$synced" "$current" "$failed" >> "$summary"
[ "$failed" -eq 0 ]
