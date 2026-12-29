#!/bin/bash
# https://sfgiant.app/skill.md — one release provides the CLI, guide and all three skills.
# Re-run with chezmoi cat ~/install-sf-builder.sh | /bin/bash to update to the latest stable tag.
set -euo pipefail

if [[ $(uname -s) != Darwin || $(uname -m) != arm64 ]]; then
  exit 0
fi
macos=$(sw_vers -productVersion 2>/dev/null) || macos=
if ! [[ "$macos" =~ ^[0-9]+(\.[0-9]+)*$ ]] || [ "${macos%%.*}" -lt 27 ]; then
  echo "SF Builder requires macOS 27 or later. Detected ${macos:-an unknown version}." >&2
  exit 0
fi
if ! xcodebuild -version >/dev/null || ! command -v git >/dev/null; then
  echo "SF Builder requires Git and full Xcode. Install both and retry chezmoi apply." >&2
  exit 1
fi

url=https://github.com/edwardsanchez/sf-builder.git
version=$(git ls-remote --tags --refs --sort=-v:refname "$url" |
  awk -F/ 'NF == 3 && $3 ~ /^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$/ && !found { print $3; found = 1 }')
[ -n "$version" ] || { echo "No SF Builder release found." >&2; exit 1; }
echo "Installing SF Builder $version"
root="$HOME/.local/share/sf-builder"
builder_skills=(sf-builder sf-builder-gptimage sf-builder-quiver)
for dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  for name in "${builder_skills[@]}"; do
    dest="$dir/$name"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      src="$root/skills/$name"
      [ -L "$dest" ] && { [ "$(readlink "$dest")" = "$src" ] || [ "$dest" -ef "$src" ]; } ||
        { echo "Conflict at $dest" >&2; exit 1; }
    fi
  done
done
# Validate a separate copy before changing the installed tool or any skill links.
(
mkdir -p "$HOME/.local/share"
tmp=$(mktemp -d "$HOME/.local/share/.sf-builder.XXXXXX")
candidate="$tmp/release"
added=()
cleanup() {
  local link
  for link in "${added[@]-}"; do
    if [ -L "$link" ] && [ "$(readlink "$link")" = "$root/skills/${link##*/}" ]; then
      rm "$link"
    fi
  done
  rm -rf "$tmp"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
ref="refs/tags/$version"
previous=
check_clean() {
  changes=$(git -C "$root" status --porcelain --untracked-files=all)
  [ -z "$changes" ] || { echo "Local changes in $root" >&2; exit 1; }
}
if [ -e "$root" ] || [ -L "$root" ]; then
  test ! -L "$root"
  test -d "$root/.git" && test ! -L "$root/.git" || exit 1
  test "$(git -C "$root" config --get remote.origin.url)" = "$url"
  check_clean
  git -C "$root" describe --tags --exact-match HEAD >/dev/null
  previous=$(git -C "$root" rev-parse HEAD)
  cp -cR "$root" "$candidate"
  git -C "$candidate" fetch --depth 1 --no-tags origin "$ref:$ref"
else
  git clone --depth 1 --branch "$version" "$url" "$candidate"
fi
git -C "$candidate" switch --detach --no-overwrite-ignore "$ref"
declared=$(cat "$candidate/VERSION")
[ "$declared" = "$version" ] || { echo "Unexpected SF Builder VERSION." >&2; exit 1; }
for name in "${builder_skills[@]}"; do
  file="$candidate/skills/$name/SKILL.md"
  [ -f "$file" ] && awk -v name="$name" '
    NR == 1 { if ($0 != "---") exit; next }
    $0 == "---" { closed = 1; exit }
    $0 == "name: " name { named = 1 }
    /^description: [^[:space:]]/ { described = 1 }
    END { exit !(named && described && closed) }
  ' "$file" || { echo "Missing or invalid skill $name." >&2; exit 1; }
done
reported=$("$candidate/bin/sfbuilder" --version)
[ "$reported" = "$version" ] || { echo "Unexpected SF Builder version." >&2; exit 1; }
result=$("$candidate/bin/sfbuilder" search bee --limit 1)
[ "${result%% *}" = bee ] || { echo "SF Builder search failed." >&2; exit 1; }
for dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  mkdir -p "$dir"
  for name in "${builder_skills[@]}"; do
    if [ ! -L "$dir/$name" ]; then
      ln -s "$root/skills/$name" "$dir/$name"
      added+=("$dir/$name")
    fi
  done
done
if [ -z "$previous" ]; then
  test ! -e "$root" && test ! -L "$root" || exit 1
  mv "$candidate" "$root"
else
  check_clean
  test "$(git -C "$root" rev-parse HEAD)" = "$previous"
  # Swap the two directories in one filesystem operation, even if interrupted.
  xcrun swift -e 'import Darwin
    let args = CommandLine.arguments
    if renamex_np(args[1], args[2], UInt32(RENAME_SWAP)) != 0 {
      perror("SF Builder update"); exit(1)
    }' "$candidate" "$root"
fi
added=()
)
