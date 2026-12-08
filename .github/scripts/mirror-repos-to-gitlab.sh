#!/usr/bin/env bash
# Mirror main and tags of GitHub repositories to existing GitLab projects.
# GitHub is the source of truth. main and ordinary tags are pushed plainly (never
# forced), so a diverged GitLab main or a moved release tag fails that repository
# loudly. The only exception is major version tags (names matching ^v[0-9]+$,
# e.g. v1): by GitHub Actions convention they move to each new release, so each
# one that moved is updated on GitLab with its own +refs/tags/vN:refs/tags/vN refspec.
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

failed=0 synced=0 current=0 followed=0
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

  # Major version tags that already exist on GitLab at another object get a forced
  # single-tag refspec; every other tag is pushed plainly.
  plain_tags=() major_tags=() moved=()
  while read -r sha ref; do
    case "$ref" in refs/tags/*) ;; *) continue ;; esac
    if [[ "${ref#refs/tags/}" =~ ^v[0-9]+$ ]]; then
      old="$(awk -v r="$ref" '$2==r{print $1}' <<<"$gl_refs")"
      if [ -n "$old" ] && [ "$old" != "$sha" ]; then
        major_tags+=("+$ref:$ref")
        moved+=("${ref#refs/tags/} ${old:0:7}->${sha:0:7}")
        continue
      fi
    fi
    plain_tags+=("$ref:$ref")
  done <<<"$gh_refs"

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
  if [ "${#plain_tags[@]}" -gt 0 ] && ! git -C "$repo" push "$gl_url" "${plain_tags[@]}"; then
    fail "$src" "push of tags rejected (a tag on GitLab points elsewhere?)" "$dst"
    rm -rf "$repo"; echo "::endgroup::"; continue
  fi
  if [ "${#major_tags[@]}" -gt 0 ]; then
    if ! git -C "$repo" push "$gl_url" "${major_tags[@]}"; then
      fail "$src" "update of major version tag rejected (protected tag on GitLab?)" "$dst"
      rm -rf "$repo"; echo "::endgroup::"; continue
    fi
    echo "::notice title=$src::major version tag followed GitHub: ${moved[*]}"
    printf '| %s | %s | major version tag followed: %s |\n' "$src" "$dst" "${moved[*]}" >> "$summary"
    followed=$((followed + 1))
  fi
  main_sha="$(git -C "$repo" rev-parse refs/heads/main)"
  echo "mirrored main at $main_sha"
  printf '| %s | %s | synced main %s |\n' "$src" "$dst" "${main_sha:0:7}" >> "$summary"
  synced=$((synced + 1))
  rm -rf "$repo"
  echo "::endgroup::"
done < "$list"

echo "synced=$synced up_to_date=$current failed=$failed major_tags_followed=$followed"
printf '\nsynced=%s up_to_date=%s failed=%s major_tags_followed=%s\n' "$synced" "$current" "$failed" "$followed" >> "$summary"
[ "$failed" -eq 0 ]
