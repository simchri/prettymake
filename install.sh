#!/bin/sh
# Install or update pmake for the current user. No root needed.
set -eu

fail() { echo "pmake install: $*" >&2; exit 1; }

# Everything runs from main, so a truncated download does nothing.
main() {
    repo=${PRETTYMAKE_REPO:-https://github.com/simchri/prettymake.git}
    dir=$HOME/.local/share/prettymake
    bin=$HOME/.local/bin
    link=$bin/pmake

    [ "$(uname -s)" = Linux ] || fail "only Linux is supported"
    for tool in git make python3; do
        command -v "$tool" >/dev/null || fail "'$tool' is required but was not found"
    done
    make --version | grep -q "GNU Make" || fail "GNU make is required"
    python3 -c 'import sys; sys.exit(sys.version_info < (3, 8))' || fail "Python 3.8+ is required"
    if [ -e "$link" ] || [ -L "$link" ]; then
        [ "$(readlink "$link")" = "$dir/pmake" ] ||
            fail "$link already exists and was not created by this script; remove it first"
    fi

    if [ -d "$dir/.git" ]; then
        git -C "$dir" pull --quiet --ff-only
    else
        git clone --quiet "$repo" "$dir"
    fi
    mkdir -p "$bin"
    ln -sfn "$dir/pmake" "$link"
    echo "Installed $link"

    case ":$PATH:" in
        *":$bin:"*) ;;
        *) echo "Note: add this to your shell profile: export PATH=\"\$HOME/.local/bin:\$PATH\"" ;;
    esac
}

main
