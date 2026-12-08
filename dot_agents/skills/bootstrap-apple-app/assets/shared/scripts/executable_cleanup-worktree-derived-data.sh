#!/bin/sh

set -eu

worktree_root="$(pwd -P)"
git_dir="$(git rev-parse --path-format=absolute --git-dir)"
common_dir="$(git rev-parse --path-format=absolute --git-common-dir)"

# The primary checkout owns long-lived build caches. Only temporary worktrees
# should remove Derived Data during teardown.
[ "$git_dir" != "$common_dir" ] || exit 0

project_name="__APP_MODULE__"
project_path="$worktree_root/$project_name.xcodeproj"

cleanup_derived_data_root() {
  derived_data_root="$1"
  [ -d "$derived_data_root" ] || return 0

  for candidate in "$derived_data_root"/"$project_name"-*; do
    [ -d "$candidate" ] || continue

    workspace_path=$(
      /usr/libexec/PlistBuddy \
        -c 'Print :WorkspacePath' \
        "$candidate/info.plist" 2>/dev/null || true
    )
    pif_root="$candidate/Build/Intermediates.noindex/XCBuildData/PIFCache/project"

    if [ "$workspace_path" = "$project_path" ] ||
      { [ -d "$pif_root" ] &&
        /usr/bin/grep -R -a -F -q -- "$project_path" "$pif_root" 2>/dev/null; }
    then
      case "$candidate" in
        "$derived_data_root"/"$project_name"-*)
          echo "Removing worktree Derived Data: $candidate"
          /bin/rm -rf "$candidate"
          ;;
      esac
    fi
  done
}

cleanup_derived_data_root "$HOME/Library/Developer/Xcode/DerivedData"

for derived_data_root in "$HOME"/Library/Developer/MobileBuildMCP/workspaces/*/DerivedData; do
  [ -d "$derived_data_root" ] || continue
  cleanup_derived_data_root "$derived_data_root"
done
