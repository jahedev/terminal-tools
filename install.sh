#!/bin/bash
# Installs tools from this repository into ~/scripts, so they work as Terminal commands.
#   install.sh              list the tools
#   install.sh NAME...      install or update some
#   install.sh all          install or update every tool
#   install.sh --remove NAME...
# Must run on the bash 3.2 that comes with macOS.
set -euo pipefail

REPO="jahedev/terminal-tools"
BRANCH="main"

# Everything is in a function so that a half-finished download can't run
main() {
  local root="${HOME:?}/scripts" src="" name file listed added=no
  local bin="$root/bin" docs="$root/docs" list="$root/.installed"

  if [ "${1:-}" = "--remove" ]; then
    shift
    [ $# -gt 0 ] || { echo "Which tool? Example: --remove vidsum" >&2; exit 1; }
    for name in "$@"; do
      if [ -f "$list" ] && grep -qxF -- "$name" "$list"; then
        rm -f -- "${bin:?}/${name:?}" "${docs:?}/${name:?}.md"
        grep -vxF -- "$name" "$list" > "$list.new" || true
        mv "$list.new" "$list"
        echo "Removed $name"
      else
        echo "$name was not installed from here" >&2
      fi
    done
    return
  fi

  # Use the copy beside this script if there is one, otherwise download the repository.
  # The download stays in the system's temporary folder, which macOS empties by itself.
  if [ -n "${BASH_SOURCE[0]:-}" ] && [ -d "$(dirname "${BASH_SOURCE[0]}")/tools" ]; then
    src="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  else
    src="$(mktemp -d)"
    curl -fsSL "https://codeload.github.com/$REPO/tar.gz/refs/heads/$BRANCH" -o "$src/repo.tgz" ||
      { echo "Could not download $REPO. Is it public?" >&2; exit 1; }
    tar -xzf "$src/repo.tgz" -C "$src" --strip-components 1
  fi

  if [ $# -eq 0 ]; then
    echo "Tools:"
    for file in "$src"/tools/*/; do
      name="$(basename "$file")"
      # The first plain line of a README describes the tool
      printf '  %-14s %s\n' "$name" "$(grep -m1 '^[A-Za-z]' "$file/README.md" || true)"
    done
    echo
    echo "Add a name to install one, or: all"
    return
  fi

  if [ "$1" = "all" ]; then
    set --
    for file in "$src"/tools/*/; do set -- "$@" "$(basename "$file")"; done
  fi

  # Check every name first, so a typo doesn't leave the job half done
  for name in "$@"; do
    case "$name" in
      ""|*/*|.*|-*) echo "Not a tool name: $name" >&2; exit 1 ;;
    esac
    [ -f "$src/tools/$name/$name" ] || { echo "There is no tool called $name" >&2; exit 1; }
  done

  mkdir -p "$bin" "$docs"
  touch "$list"
  for name in "$@"; do
    listed=yes
    grep -qxF -- "$name" "$list" || listed=no
    if [ "$listed" = no ] && [ -e "$bin/$name" ] && ! cmp -s "$src/tools/$name/$name" "$bin/$name"; then
      mkdir -p "$root/backup"
      cp "$bin/$name" "$root/backup/$name.$(date +%Y%m%d-%H%M%S)"
      echo "Kept your earlier $name in $root/backup"
    fi
    # Copy beside the target and rename, so a running tool is never half replaced
    cp "$src/tools/$name/$name" "$bin/.$name.new"
    chmod 755 "$bin/.$name.new"
    mv -f "$bin/.$name.new" "$bin/$name"
    cp "$src/tools/$name/README.md" "$docs/$name.md"
    [ "$listed" = yes ] || echo "$name" >> "$list"
    echo "Installed $name"
    if [ -f "$src/tools/$name/requires" ]; then
      while IFS='|' read -r need how; do
        [ -z "$need" ] || command -v "$need" >/dev/null 2>&1 || echo "  It also needs $need. Run: $how"
      done < "$src/tools/$name/requires"
    fi
  done

  local line='export PATH="$HOME/scripts/bin:$PATH"'
  if ! grep -qsxF -- "$line" "$HOME/.zshrc"; then
    printf '\n# My own scripts\n%s\n' "$line" >> "$HOME/.zshrc"
    added=yes
  fi

  # Offer each tool's own setup. In "curl | bash" the input is this script, so ask the Terminal
  # itself, and skip this where there is nobody to answer.
  if [ -t 1 ] && (: < /dev/tty) 2>/dev/null; then
    for name in "$@"; do
      [ -f "$src/tools/$name/setup" ] || continue
      echo
      "$bin/$name" "$(head -n 1 "$src/tools/$name/setup")" < /dev/tty || true
    done
  fi

  if [ "$added" = yes ]; then
    echo
    echo "Added ~/scripts/bin to your PATH. Open a new Terminal window to use it."
  fi
}

main "$@"
