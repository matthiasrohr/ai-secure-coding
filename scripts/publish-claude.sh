#!/bin/sh
# Publish the Claude Code build for a release tag vX.Y.Z to the dist/claude
# branch and tag that commit claude-vX.Y.Z. Managed settings and CI pin the tag.
set -eu

tag=${1:?usage: publish-claude.sh vX.Y.Z}
case $tag in
  v[0-9]*.[0-9]*.[0-9]*) ;;
  *) echo "Not a release tag: $tag" >&2; exit 2 ;;
esac
remote=${PUBLISH_REMOTE:-origin}
branch=dist/claude
manifest=adapters/claude/plugins/secure-coding/.claude-plugin/plugin.json

# Claude Code updates installed plugins only when the version changes.
version=$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["version"])' "$manifest")
if [ "v$version" != "$tag" ]; then
  echo "Tag $tag does not match version $version in $manifest" >&2
  exit 1
fi

python3 scripts/check.py
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
python3 scripts/build.py claude "$work/build"

parent=
if git ls-remote --exit-code --heads "$remote" "refs/heads/$branch" >/dev/null; then
  git fetch --quiet "$remote" "refs/heads/$branch"
  parent=$(git rev-parse FETCH_HEAD)
else
  status=$?
  [ "$status" -eq 2 ] || exit "$status"
fi

gitdir=$(git rev-parse --absolute-git-dir)
GIT_INDEX_FILE="$work/index" git --git-dir="$gitdir" --work-tree="$work/build" add --all --force -- "$work/build"
tree=$(GIT_INDEX_FILE="$work/index" git --git-dir="$gitdir" write-tree)
commit=$(git commit-tree "$tree" ${parent:+-p "$parent"} -m "Claude Code plugin $tag")
# Atomic and without force: an existing tag or a diverged branch rejects both refs.
git push --atomic "$remote" "$commit:refs/heads/$branch" "$commit:refs/tags/claude-$tag"
