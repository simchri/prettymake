#!/bin/sh
# Remove what install.sh created, and pmake's logs.
set -eu

# Everything runs from main, so a truncated download does nothing.
main() {
    dir=$HOME/.local/share/prettymake
    link=$HOME/.local/bin/pmake
    case ${XDG_STATE_HOME:-} in
        /*) logs=$XDG_STATE_HOME/pmake ;;
        *) logs=$HOME/.local/state/pmake ;;
    esac

    if [ "$(readlink "$link" || true)" = "$dir/pmake" ]; then
        rm "$link"
        echo "Removed $link"
    elif [ -e "$link" ] || [ -L "$link" ]; then
        echo "Kept $link: it was not created by install.sh"
    fi

    if [ -d "$dir/.git" ] && [ -n "$(git -C "$dir" status --porcelain --untracked-files=no)" ]; then
        echo "Kept $dir: it has local changes"
    elif [ -d "$dir" ]; then
        rm -rf "$dir"
        echo "Removed $dir"
    fi

    if [ -d "$logs" ]; then
        rm -rf "$logs"
        echo "Removed $logs"
    fi
}

main
