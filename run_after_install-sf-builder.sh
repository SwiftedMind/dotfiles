#!/bin/bash
# https://sfgiant.app/skill.md — one release provides the CLI, guide and all three skills.
# Check on every full apply. To check just SF Builder, run chezmoi apply ~/install-sf-builder.sh.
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
root="$HOME/.local/share/sf-builder"
builder_skills=(sf-builder sf-builder-gptimage sf-builder-quiver)
links_complete=true
for dir in "$HOME/.claude/skills" "$HOME/.agents/skills"; do
  for name in "${builder_skills[@]}"; do
    dest="$dir/$name"
    if [ -e "$dest" ] || [ -L "$dest" ]; then
      src="$root/skills/$name"
      if [[ ! -L "$dest" || ( "$(readlink "$dest")" != "$src" && ! "$dest" -ef "$src" ) ]]; then
        echo "Conflict at $dest" >&2
        exit 1
      fi
    else
      links_complete=false
    fi
  done
done

previous=
installed=
check_clean() {
  changes=$(git -C "$root" status --porcelain --untracked-files=all)
  [ -z "$changes" ] || { echo "Local changes in $root" >&2; exit 1; }
}
if [ -e "$root" ] || [ -L "$root" ]; then
  if [[ -L "$root" || ! -d "$root/.git" || -L "$root/.git" || "$(git -C "$root" config --get remote.origin.url)" != "$url" ]]; then
    echo "Unexpected SF Builder checkout at $root. Check its location and Git origin before retrying." >&2
    exit 1
  fi
  check_clean
  installed=$(git -C "$root" describe --tags --exact-match HEAD)
  previous=$(git -C "$root" rev-parse HEAD)
fi

# Report a failed lookup once, without Git's fatal error on a working offline install.
if ! version=$(GIT_TERMINAL_PROMPT=0 timeout 15 git ls-remote --tags --refs --sort=-v:refname "$url" 2>/dev/null |
  awk -F/ 'NF == 3 && $3 ~ /^(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)$/ && !found { print $3; found = 1 }') || [ -z "$version" ]; then
  if [[ -n "$installed" && -x "$root/bin/sfbuilder" && "$links_complete" == true ]]; then
    echo "Could not check GitHub for SF Builder updates. Keeping $installed and retrying on the next chezmoi apply." >&2
    exit 0
  fi
  echo "Could not find a stable SF Builder release. Check GitHub access and retry chezmoi apply." >&2
  exit 1
fi
if [[ "$installed" == "$version" && "$links_complete" == true && -x "$root/bin/sfbuilder" ]]; then
  exit 0
fi

echo "Installing SF Builder $version"
# Validate a separate copy before changing the installed tool or any skill links.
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
if [ -n "$previous" ]; then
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
  if [ ! -f "$file" ] || ! awk -v name="$name" '
    NR == 1 { if ($0 != "---") exit; next }
    $0 == "---" { closed = 1; exit }
    $0 == "name: " name { named = 1 }
    /^description: [^[:space:]]/ { described = 1 }
    END { exit !(named && described && closed) }
  ' "$file"; then
    echo "Missing or invalid skill $name." >&2
    exit 1
  fi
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
